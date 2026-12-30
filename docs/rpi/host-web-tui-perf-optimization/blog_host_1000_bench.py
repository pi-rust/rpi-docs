#!/usr/bin/env python3
"""Reproduce blog article: 1000 concurrent Mini agents, standalone vs 4 local Hosts.

Reference: https://blog.bigfisharc.cn/blog/rpi-host-1000-agent/
- 1000 Mini prompts of 1024 bytes, tools/extensions/saved session disabled.
- standalone: 1000 `rpi --mini` processes, 1 Tokio worker each.
- host_socket: 4 `rpi __rpi_local_host <area>` daemons (250 slots/area) + 1 Python batch client.
- Local HTTP/1.1 fixture holds all first model requests until 1000 are in flight,
  samples 3x, then releases; 3 alternating rounds per mode.
- Linux measurement: /proc process-tree VmRSS+RssAnon sums and cgroup v2 memory.current/peak.
  macOS phys_footprint is unavailable on Linux, so cross-OS absolute values are not compared.
"""
import resource
resource.setrlimit(resource.RLIMIT_NOFILE, (65536, 65536))
import threading
import concurrent.futures as futures
import hashlib, json, os, pathlib, shutil, signal, socket, subprocess, sys, threading, time, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

CG_BASE = pathlib.Path("/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/app.slice/rpi-agent.service")
N = 1000
AREAS = 4
CAPACITY = 250
PROMPT_BYTES = 1024
ROUNDS = 3

try:
    pathlib.Path(str(CG_BASE) + "/cgroup.subtree_control").write_text("+memory +pids")
except OSError:
    pass

class Cg:
    def __init__(self, tag):
        self.path = CG_BASE / f"rpi-blog1000-{tag}-{os.getpid()}-{time.time_ns()%1000000}"
        self.path.mkdir(parents=True, exist_ok=True)
    def enroll(self, pid):
        try: (self.path / "cgroup.procs").write_text(str(pid))
        except OSError: pass
    def snap(self):
        cur = int((self.path / "memory.current").read_text().strip())
        peak = int((self.path / "memory.peak").read_text().strip())
        stat = dict(line.split() for line in (self.path / "memory.stat").read_text().splitlines())
        return {"cg_current_mib": round(cur/1048576,2), "cg_peak_mib": round(peak/1048576,2),
                "cg_anon_mib": round(int(stat.get("anon",0))/1048576,2)}
    def cleanup(self):
        for _ in range(4):
            try:
                for pid in (self.path/"cgroup.procs").read_text().split():
                    try: os.kill(int(pid), 9)
                    except OSError: pass
            except OSError: pass
            time.sleep(0.1)
        try: self.path.rmdir()
        except OSError: pass

def proc_mem(pid):
    try:
        kv = dict(line.split(":",1) for line in open(f"/proc/{pid}/status") if ":" in line)
        rss = int(kv["VmRSS"].split()[0]) * 1024
        anon = int(kv["RssAnon"].split()[0]) * 1024
        threads = int(kv["Threads"].strip())
        fds = len(os.listdir(f"/proc/{pid}/fd"))
        return rss, anon, threads, fds
    except OSError:
        return 0, 0, 0, 0

def scan_pids(root_tag):
    out = []
    for p in pathlib.Path('/proc').iterdir():
        if not p.name.isdigit(): continue
        try:
            if root_tag in (p/'environ').read_bytes().decode(errors='ignore'):
                out.append(int(p.name))
        except Exception: pass
    return out

class Fixture:
    def __init__(self, expected=N):
        self.expected = expected
        self.status = f"/tmp/blog1000-fixture-{os.getpid()}-{time.time_ns()}.json"
        self.proc = subprocess.Popen([sys.executable, "/tmp/blog_fixture.py", "--expected", str(expected), "--status", self.status],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        t0=time.time()
        while not os.path.exists(self.status) and time.time()-t0 < 10: time.sleep(0.02)
        self.port = json.load(open(self.status))["port"]
        self.t0 = time.time()
        self.barrier_s = None
        self.total_requests = 0
        self.errors = []
        self.bodies = []
    def wait_barrier(self, timeout=180):
        t0=time.time()
        while time.time()-t0 < timeout:
            try:
                st=json.load(open(self.status))
                if st.get("barrier_s") is not None:
                    self.barrier_s = st["barrier_s"]
                    self.total_requests = st.get("total_requests", 0)
                    return self.barrier_s
            except Exception: pass
            time.sleep(0.05)
        raise RuntimeError("barrier timeout")
    def release(self):
        try: os.kill(self.proc.pid, signal.SIGUSR1)
        except Exception: pass
        time.sleep(0.05)
        try:
            st=json.load(open(self.status))
            self.total_requests=st.get("total_requests", self.total_requests)
        except Exception: pass
    def close(self):
        try: os.killpg(self.proc.pid, 9)
        except Exception: pass
        try: self.proc.wait(timeout=3)
        except: pass

def setup_home(d, fixture_port, mode):
    agent = pathlib.Path(d, "agent"); agent.mkdir(mode=0o700)
    # models.json with custom fixture provider
    models = {
        "providers": {
            "fixture": {
                "api": "openai-completions",
                "baseUrl": f"http://127.0.0.1:{fixture_port}/v1",
                "apiKey": "fixture-key",
                "models": [{"id": "blog-fixture", "name": "blog-fixture", "contextWindow": 128000, "maxTokens": 4096}]
            }
        }
    }
    (agent / "models.json").write_text(json.dumps(models))
    (agent / "settings.json").write_text(json.dumps({
        "defaultProvider": "fixture", "defaultModel": "blog-fixture", "defaultThinkingLevel": "off"
    }))
    if mode == "host_socket":
        areas = {}
        for i in range(AREAS):
            areas[f"h{i}"] = {"maxAgents": CAPACITY, "idleTimeoutSeconds": 0}
        (agent / "host.json").write_text(json.dumps({"defaultArea": "h0", "areas": areas}))
    ws = pathlib.Path(d, "workspace"); ws.mkdir()
    env = os.environ.copy()
    env.update({"HOME": d, "RPI_CODING_AGENT_DIR": str(agent), "TOKIO_WORKER_THREADS": "1",
                "NO_COLOR": "1", "NO_PROXY": "127.0.0.1,localhost", "BLOG1000_TAG": f"blog1000-{d}"})
    for k in ("RPI_SHARED_HOST", "RPI_RPC_SHARED_HOST", "RPI_WEB_PASSWORD", "RPI_HTTP_PASSWORD"):
        env.pop(k, None)
    return env, ws, agent

def make_open_session(ws, prompt, provider=None, model=None):
    return {
        "version": 1, "workspace": str(ws),
        "mini": {
            "input": {"prompts": [prompt], "images": []},
            "provider": provider, "model": model,
            "api_key": None, "base_url": None, "thinking": None,
            "timeout": None, "stream_idle_timeout": None, "trust_override": None,
            "tools": None, "exclude_tools": None, "no_tools": True, "no_builtin_tools": True,
            "no_skills": True, "no_prompt_templates": True, "no_context_files": True,
            "system_prompt": None, "append_system_prompt": [], "debug_system_prompt": False,
        }, "terminal": None, "rpc": None
    }

def send_json_line(s, obj):
    s.sendall((json.dumps(obj, separators=(',', ':')) + '\n').encode())

def recv_json_line(f):
    line = f.readline()
    if not line: return None
    return json.loads(line)

def read_exact_closed(sock):
    buf = bytearray()
    sock.settimeout(60)
    while True:
        try:
            chunk = sock.recv(65536)
            if not chunk: break
            buf.extend(chunk)
        except socket.timeout:
            break
    return bytes(buf)

def run_round(label, rpi_bin, mode, round_no):
    fixture = Fixture()
    d = f"/tmp/blog1000-{label}-{mode}-r{round_no}-{os.getpid()}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d, mode=0o700)
    env, ws, agent = setup_home(d, fixture.port, mode)
    cg = Cg(f"{label}-{mode}-r{round_no}")
    daemon_cg = Cg(f"{label}-{mode}-r{round_no}-daemons")
    procs = []
    sockets = []
    try:
        prompt = f"probe-agent:0 " + ("x" * (PROMPT_BYTES - len("probe-agent:0 ")))
        t0 = time.time()
        if mode == "standalone":
            # start 1000 rpi --mini processes in bounded thread pool
            def spawn_one(i):
                p = subprocess.Popen([rpi_bin, "--mini", "--no-tools", "--no-skills",
                                      "--no-prompt-templates", "--no-context-files", prompt],
                                     env=env, cwd=str(ws), stdin=subprocess.DEVNULL,
                                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                cg.enroll(p.pid)
                return p
            with futures.ThreadPoolExecutor(max_workers=96) as ex:
                procs = list(ex.map(spawn_one, range(N)))
        else:
            # start 4 host daemons
            for i in range(AREAS):
                area = f"h{i}"
                p = subprocess.Popen([rpi_bin, "__rpi_local_host", area], env=env, cwd=str(ws),
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL, start_new_session=True)
                cg.enroll(p.pid)
                daemon_cg.enroll(p.pid)
                procs.append(p)
            for i in range(AREAS):
                sock = agent / "local-host-v1" / f"area-h{i}" / "rpc.sock"
                t1 = time.time()
                while not sock.exists() and time.time() - t1 < 20:
                    time.sleep(0.02)
                if not sock.exists(): raise RuntimeError(f"daemon socket missing {sock}")
            daemon_ready_s = time.time() - t0
            # Python batch client submits all 1000 over unix sockets
            def submit_one(i):
                area = f"h{i % AREAS}"
                sock = agent / "local-host-v1" / f"area-{area}" / "rpc.sock"
                s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                s.settimeout(120)
                s.connect(str(sock))
                send_json_line(s, make_open_session(ws, f"probe-agent:{i} " + "x"*(PROMPT_BYTES-len(f"probe-agent:{i} "))))
                sockets.append(s)
                return s
            with futures.ThreadPoolExecutor(max_workers=96) as ex:
                list(ex.map(submit_one, range(N)))
        barrier_s = fixture.wait_barrier(timeout=120)
        # 3 samples while all 1000 requests are held
        samples = []
        time.sleep(1.0)
        for k in range(3):
            live = []
            for cg_ in (cg, daemon_cg):
                try:
                    live += [int(x) for x in (cg_.path / "cgroup.procs").read_text().split()]
                except OSError: pass
            rss = anon = threads = fds = 0
            for pid in live:
                r, a, t, f = proc_mem(pid)
                rss += r; anon += a; threads += t; fds += f
            s = {"rss_sum_mib": round(rss/1048576,2), "anon_sum_mib": round(anon/1048576,2),
                 "threads": threads, "fds": fds, "processes": len(live)}
            samples.append(s)
            time.sleep(0.2)
        cpu0 = sum(int(open(f"/proc/{p.pid}/stat").read().rsplit(')',1)[1].split()[11]) +
                   int(open(f"/proc/{p.pid}/stat").read().rsplit(')',1)[1].split()[12])
                   for p in procs if p.poll() is None)
        t_rel = time.time()
        fixture.release()
        # wait completion
        if mode == "standalone":
            for p in procs: p.wait(timeout=120)
            completed = sum(1 for p in procs if p.returncode == 0)
        else:
            outs = []
            with futures.ThreadPoolExecutor(max_workers=32) as ex:
                outs = list(ex.map(read_exact_closed, sockets))
            completed = sum(1 for o in outs if b'"exit_code":0' in o or b'"exit_code": 0' in o)
        cpu1 = 0
        post_s = time.time() - t_rel
        out = {
            "label": label, "mode": mode, "round": round_no, "completed": completed,
            "barrier_s": round(barrier_s,2), "samples": samples,
            "median_rss_mib": sorted(s["rss_sum_mib"] for s in samples)[1],
            "median_anon_mib": sorted(s["anon_sum_mib"] for s in samples)[1],
            "threads": samples[0]["threads"], "threads_series": [x["threads"] for x in samples], "fds": samples[0]["fds"],
            "processes": len(procs), "post_release_completion_s": round(post_s,2),
            "daemon_ready_s": round(daemon_ready_s,2) if mode=="host_socket" else None,
            "fixture_requests": fixture.total_requests, "fixture_errors": fixture.errors,
        }
        print(json.dumps(out, ensure_ascii=False), flush=True)
        return out
    finally:
        fixture.close()
        for s in sockets:
            try: s.close()
            except: pass
        for p in procs:
            try:
                if p.poll() is None:
                    os.killpg(p.pid, 9)
            except: pass
        for p in procs:
            try: p.wait(timeout=3)
            except: pass
        # kill any children carrying our tag
        for pid in scan_pids(f"blog1000-{d}"):
            try: os.kill(pid, 9)
            except: pass
        cg.cleanup(); daemon_cg.cleanup()
        shutil.rmtree(d, ignore_errors=True)
        time.sleep(0.5)

if __name__ == "__main__":
    orig = "/tmp/blog-orig-dist/rpi"
    opt = "/tmp/final-dist/rpi"
    results = []
    for r in range(1, ROUNDS+1):
        results.append(run_round("orig-0.31.0", orig, "standalone", r))
        results.append(run_round("opt-1.5.0",  opt,  "standalone", r))
        results.append(run_round("orig-0.31.0", orig, "host_socket", r))
        results.append(run_round("opt-1.5.0",  opt,  "host_socket", r))
    pathlib.Path("/tmp/blog-1000-repro.json").write_text(json.dumps(results, indent=2))
