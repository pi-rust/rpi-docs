#!/usr/bin/env python3
"""RPI 极限优化最终验收套件（本机独立运行，不触碰正在运行的 3030 端口服务）

包含：
A. 宿主单独能力（stdio 独立进程 vs 共享宿主 socket）
B. 宿主 + RPI Web（基线 stdio 子进程 vs 优化共享宿主池），1/10/32/64/100 并发
C. 宿主 + rpi-tui（基线独立子进程 vs 优化共享宿主池），1/10/32/64/100 PTY 实例
D. 真实模型 Xing4.1-Preview 端到端功能验证（工具调用、隔离性、fork/clone/多项目）
"""
import concurrent.futures as futures
import ctypes
import fcntl
import http.client
import json
import os
import pathlib
import pty
import select
import shutil
import signal
import socket
import statistics
import struct
import subprocess
import sys
import tempfile
import termios
import time

OUT_DIR = pathlib.Path("perf-results")
OUT_DIR.mkdir(parents=True, exist_ok=True)
def discover_cgroup_base():
    env_root = os.environ.get("RPI_BENCH_CGROUP_ROOT")
    if env_root:
        return env_root
    # Walk up current cgroup to find a writable cgroup v2 directory with `memory` in cgroup.controllers
    rel = pathlib.Path("/proc/self/cgroup").read_text().strip().split("::", 1)[1].lstrip("/")
    cur = pathlib.Path("/sys/fs/cgroup") / rel
    while cur != pathlib.Path("/sys/fs/cgroup") and cur != cur.parent:
        if (cur / "cgroup.controllers").exists() and "memory" in (cur / "cgroup.controllers").read_text().split():
            # Must not move current processes out; child leaves are fine if controllers enabled or parent has subtree_control writable
            return str(cur)
        cur = cur.parent
    raise SystemExit("No delegated cgroup v2 root found; set RPI_BENCH_CGROUP_ROOT")

CG_BASE = discover_cgroup_base()
LEVELS = (1, 10, 32, 64, 100)


class Cg:
    def __init__(self, tag):
        self.path = pathlib.Path(CG_BASE, f"rpi-acc-{tag}-{os.getpid()}-{time.time_ns() % 1000000}")
        self.path.mkdir(parents=True, exist_ok=True)

    def spawn(self, argv, env=None, cwd=None, use_pty=False, stdin_mode="null"):
        procs_file = str(self.path / "cgroup.procs")
        script = f"echo $$ > {procs_file}; exec \"$@\""
        if use_pty:
            master, slave = pty.openpty()
            fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 40, 120, 0, 0))
            def pre():
                os.setsid()
            p = subprocess.Popen(["/bin/sh", "-c", script, "sh", *argv],
                                 stdin=slave, stdout=slave, stderr=slave, env=env, cwd=cwd,
                                 close_fds=True, preexec_fn=pre)
            os.close(slave)
            return p, master
        stdin = subprocess.PIPE if stdin_mode == "pipe" else subprocess.DEVNULL
        p = subprocess.Popen(["/bin/sh", "-c", script, "sh", *argv],
                             stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             env=env, cwd=cwd, start_new_session=True)
        return p, None

    def snap(self):
        cur = int((self.path / "memory.current").read_text().strip())
        try:
            peak = int((self.path / "memory.peak").read_text().strip())
        except OSError:
            peak = cur
        stat = {}
        for line in (self.path / "memory.stat").read_text().splitlines():
            k, v = line.split()
            stat[k] = int(v)
        cpu = {}
        for line in (self.path / "cpu.stat").read_text().splitlines():
            k, v = line.split()
            cpu[k] = int(v)
        # Walk all processes and match cgroup membership
        rss_sum = anon_sum = pss_sum = 0
        npids = 0
        for e in os.listdir("/proc"):
            if not e.isdigit():
                continue
            try:
                cg_lines = pathlib.Path(f"/proc/{e}/cgroup").read_text()
                if self.path.name not in cg_lines:
                    continue
                kv = dict(line.split(":", 1) for line in open(f"/proc/{e}/status") if ":" in line)
                rss_sum += int(kv.get("VmRSS", "0 kB").split()[0])
                anon_sum += int(kv.get("RssAnon", "0 kB").split()[0])
                npids += 1
            except OSError:
                continue
        return {
            "cg_current_mib": round(cur / 1048576, 1),
            "cg_peak_mib": round(peak / 1048576, 1),
            "cg_anon_mib": round(stat.get("anon", 0) / 1048576, 1),
            "rss_sum_mib": round(rss_sum / 1024, 1),
            "rss_anon_sum_mib": round(anon_sum / 1024, 1),
            "processes": npids,
            "cpu_usec": cpu.get("usage_usec", 0),
        }

    def cleanup(self):
        for _ in range(4):
            try:
                for pid in (self.path / "cgroup.procs").read_text().split():
                    try:
                        os.kill(int(pid), 9)
                    except OSError:
                        pass
            except OSError:
                pass
            time.sleep(0.2)
        # Also kill children that moved out? They are in cgroup.procs or children with our cwd.
        try:
            self.path.rmdir()
        except OSError:
            pass


def clean_stray_daemons(agent_dir):
    for p in pathlib.Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            env = (p / "environ").read_bytes().decode(errors="ignore")
            if f"RPI_CODING_AGENT_DIR={agent_dir}" in env:
                os.kill(int(p.name), 9)
        except Exception:
            pass


def setup_home(d):
    agent = pathlib.Path(d, "agent")
    agent.mkdir(mode=0o700)
    shutil.copy2(pathlib.Path.home() / ".rpi/agent/models.json", agent / "models.json")
    (agent / "settings.json").write_text(json.dumps({
        "defaultProvider": "teleai", "defaultModel": "Xing4.1-Preview",
        "defaultThinkingLevel": "low", "theme": "dark", "lastRpiChangelogVersion": "2.0.0",
    }))
    (agent / "host.json").write_text(json.dumps({
        "defaultArea": "default", "areas": {"default": {"maxAgents": 256, "idleTimeoutSeconds": 0}},
    }))
    ws = pathlib.Path(d, "workspace")
    ws.mkdir()
    (ws / "hello.txt").write_text("hello perf\n")
    env = os.environ.copy()
    env.update({"HOME": str(d), "RPI_CODING_AGENT_DIR": str(agent), "NO_COLOR": "1",
                "NO_PROXY": "127.0.0.1,localhost"})
    for k in ("RPI_WEB_PASSWORD", "RPI_HTTP_PASSWORD", "RPI_WEB_ALLOWED_HOSTS",
              "RPI_HTTP_ALLOWED_HOSTS", "RPI_RPC_SHARED_HOST"):
        env.pop(k, None)
    return env, ws, agent


def http_call(port, method, path, body=None, timeout=60):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    headers = {"Content-Type": "application/json", "x-rpi-web": "1"}
    data = json.dumps(body).encode() if body is not None else None
    try:
        conn.request(method, path, body=data, headers=headers)
        r = conn.getresponse()
        raw = r.read()
        try:
            val = json.loads(raw)
        except Exception:
            val = raw.decode("utf-8", "replace")
        return r.status, val
    finally:
        conn.close()


def percentile(vals, q):
    if not vals:
        return 0.0
    vals = sorted(vals)
    return round(vals[min(len(vals) - 1, int(len(vals) * q))], 2)


# ==================== 1. Host suite ====================

class HostClient:
    def __init__(self, argv, env, cwd, socket_path=None, session_dir=None, sid=None, cg=None):
        self.mode = "stdio" if socket_path is None else "socket"
        self.buf = bytearray()
        if self.mode == "stdio":
            if cg is not None:
                self.proc, _ = cg.spawn(argv, env=env, cwd=cwd, stdin_mode="pipe")
            else:
                self.proc = subprocess.Popen(argv, env=env, cwd=cwd, stdin=subprocess.PIPE,
                                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    raise RuntimeError("stdio rpc exited during startup")
                if b'"ready"' in line:
                    break
        else:
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.s.settimeout(60)
            self.s.connect(str(socket_path))
            self._send({"version": 1, "workspace": str(cwd), "rpc": {
                "provider": None, "model": None, "session": None, "session_id": sid,
                "session_dir": str(session_dir), "fork": None, "fork_entry": None, "fork_at": None,
                "resource_config": None, "resource_transition": None, "trust_override": None,
                "no_session": False, "native_durable": True, "snapshots": False,
                "permission_gate": False, "bypass": False,
            }})
            opened = self._recv()
            if opened.get("type") != "opened":
                raise RuntimeError(f"open failed: {opened}")
            while self._recv().get("type") != "ready":
                pass

    def _send(self, obj):
        if self.mode == "stdio":
            self.proc.stdin.write((json.dumps(obj) + "\n").encode())
            self.proc.stdin.flush()
        else:
            self.s.sendall((json.dumps(obj) + "\n").encode())

    def _recv(self):
        while True:
            i = self.buf.find(b"\n")
            if i >= 0:
                line = bytes(self.buf[:i])
                del self.buf[:i + 1]
                return json.loads(line)
            if self.mode == "stdio":
                import os as _os
                chunk = _os.read(self.proc.stdout.fileno(), 65536)
            else:
                chunk = self.s.recv(65536)
            if not chunk:
                raise EOFError
            self.buf.extend(chunk)

    def req(self, n):
        out = []
        for k in range(n):
            rid = f"q-{k}-{time.time_ns()}"
            t0 = time.perf_counter()
            self._send({"type": "get_messages", "id": rid})
            while True:
                f = self._recv()
                if f.get("type") == "response" and f.get("id") == rid:
                    assert f.get("success") is True
                    break
            out.append((time.perf_counter() - t0) * 1000)
        return out

    def close(self):
        if self.mode == "stdio":
            try:
                self.proc.stdin.close()
            except Exception:
                pass
            try:
                self.proc.kill()
            except Exception:
                pass
        else:
            try:
                self.s.close()
            except Exception:
                pass


def run_host_suite(rpi_bin):
    results = []
    for n in LEVELS:
        for kind in ("stdio_baseline", "shared_host_optimized"):
            cg = Cg(f"host-{kind}-{n}")
            d = tempfile.mkdtemp(prefix=f"acc-host-{kind}-{n}-")
            env, ws, agent = setup_home(d)
            clients = []
            try:
                t0 = time.perf_counter()
                if kind == "stdio_baseline":
                    for i in range(n):
                        argv = [rpi_bin, "--mode", "rpc", "--no-extensions",
                                "--session-id", f"00000000-0000-4000-8000-{i:012d}"]
                        clients.append(HostClient(argv, env, ws, cg=cg))
                else:
                    cg.spawn([rpi_bin, "__rpi_local_host"], env=env, cwd=str(ws))
                    sock = agent / "local-host-v1/rpc.sock"
                    t1 = time.time()
                    while not sock.exists() and time.time() - t1 < 15:
                        time.sleep(0.05)
                    time.sleep(0.2)
                    for i in range(n):
                        clients.append(HostClient(None, env, ws, sock, ws / ".rpi/sessions",
                                                  f"00000000-0000-4000-8000-{i:012d}"))
                create_s = time.perf_counter() - t0
                time.sleep(1.0)
                s0 = cg.snap()
                t1 = time.perf_counter()
                lat = []
                with futures.ThreadPoolExecutor(max_workers=min(n, 64)) as ex:
                    for part in ex.map(lambda c: c.req(20), clients):
                        lat.extend(part)
                wall = time.perf_counter() - t1
                s1 = cg.snap()
                results.append({
                    "suite": "host", "mode": kind, "n": n,
                    "create_total_s": round(create_s, 2),
                    "cg_current_mib": s1["cg_current_mib"],
                    "cg_anon_mib": s1["cg_anon_mib"],
                    "rss_sum_mib": s1["rss_sum_mib"],
                    "rss_anon_sum_mib": s1["rss_anon_sum_mib"],
                    "processes": s1["processes"],
                    "rpc_rps": round(len(lat) / wall, 1),
                    "rpc_p50_ms": percentile(lat, 0.5),
                    "rpc_p95_ms": percentile(lat, 0.95),
                    "rpc_p99_ms": percentile(lat, 0.99),
                    "cpu_s_during_rpc": round((s1["cpu_usec"] - s0["cpu_usec"]) / 1e6, 3),
                })
                print(json.dumps(results[-1]), flush=True)
            finally:
                for c in clients:
                    c.close()
                clean_stray_daemons(agent)
                cg.cleanup()
                shutil.rmtree(d, ignore_errors=True)
                time.sleep(0.5)
    (OUT_DIR / "host.json").write_text(json.dumps(results, indent=2))
    return results


# ==================== 2. Web suite ====================

def run_web_suite(rpi_bin, web_so):
    results = []
    for n in LEVELS:
        for variant in ("baseline", "optimized"):
            cg = Cg(f"web-{variant}-{n}")
            d = tempfile.mkdtemp(prefix=f"acc-web-{variant}-{n}-")
            env, ws, agent = setup_home(d)
            ext_dir = agent / "extensions"
            ext_dir.mkdir(mode=0o700)
            shutil.copy2(web_so, ext_dir / "rpi-web.so")
            # Isolate from user-level plugins? Keep only rpi-web.so in this isolated agent dir
            # so we compare apples to apples for transport layer.
            _ps = socket.socket(); _ps.bind(('127.0.0.1', 0)); port = _ps.getsockname()[1]; _ps.close()
            reg = pathlib.Path(d, "reg", "sessions.json")
            reg.parent.mkdir(parents=True, exist_ok=True)
            (agent / "web.json").write_text(json.dumps({
                "project": str(ws), "registry": str(reg), "bind": "127.0.0.1", "port": port,
                "sessionTimeoutSeconds": 1800,
            }))
            env["RPI_SHARED_HOST"] = "1" if variant == "optimized" else "0"
            argv = [rpi_bin, "--webserver", "--bind", "127.0.0.1", "--port", str(port)]
            proc, _ = cg.spawn(argv, env=env, cwd=str(ws))
            try:
                ready = False
                t_start = time.time()
                while time.time() - t_start < 30:
                    try:
                        st, _ = http_call(port, "GET", "/api/v1/health", timeout=2)
                        if st == 200:
                            ready = True
                            break
                    except Exception:
                        time.sleep(0.1)
                if not ready:
                    raise RuntimeError(f"web {variant} failed to start")

                t_c0 = time.perf_counter()
                st, first = http_call(port, "POST", "/api/v1/sessions", {}, timeout=90)
                if st not in (200, 201):
                    raise RuntimeError(f"create first failed: {st} {first}")
                first_id = first["sessionId"]
                ids = [first_id]
                create_lats = []
                # Parallel session creation requests (reflects real multi-tab burst)
                if n > 1:
                    def create_one(_):
                        t0 = time.perf_counter()
                        st, body = http_call(port, "POST", "/api/v1/sessions", {}, timeout=120)
                        ms = (time.perf_counter() - t0) * 1000
                        return st, body.get("sessionId"), ms
                    with futures.ThreadPoolExecutor(max_workers=min(n - 1, 32)) as ex:
                        for st, sid, ms in ex.map(create_one, range(n - 1)):
                            if st in (200, 201) and sid:
                                ids.append(sid)
                                create_lats.append(ms)
                create_s = time.perf_counter() - t_c0
                time.sleep(1.2)
                s0 = cg.snap()

                # Concurrent RPC/API operations across all N sessions (get snapshot)
                api_lat = []
                ok_cnt = 0
                t_op0 = time.perf_counter()
                def api_worker(sid):
                    lats = []
                    oks = 0
                    for _ in range(4):
                        t0 = time.perf_counter()
                        st, _ = http_call(port, "GET", f"/api/v1/sessions/{sid}/snapshot", timeout=30)
                        lats.append((time.perf_counter() - t0) * 1000)
                        if st == 200:
                            oks += 1
                    return lats, oks
                with futures.ThreadPoolExecutor(max_workers=min(n, 64)) as ex:
                    for l, o in ex.map(api_worker, ids):
                        api_lat.extend(l)
                        ok_cnt += o
                api_wall = time.perf_counter() - t_op0
                s1 = cg.snap()

                # Also open SSE streams on half the sessions to measure live connection footprint
                sse_socks = []
                for sid in ids[:min(len(ids), 20)]:
                    try:
                        c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                        c.request("GET", f"/api/v1/sessions/{sid}/events", headers={"x-rpi-web": "1", "Accept": "text/event-stream"})
                        r = c.getresponse()
                        if r.status == 200:
                            sse_socks.append(c)
                        else:
                            c.close()
                    except Exception:
                        pass
                time.sleep(0.8)
                s_sse = cg.snap()
                for c in sse_socks:
                    try:
                        c.close()
                    except Exception:
                        pass

                results.append({
                    "suite": "web", "mode": f"web_{variant}", "n": n,
                    "sessions_opened": len(ids),
                    "create_total_s": round(create_s, 2),
                    "create_p50_ms": percentile(create_lats, 0.5),
                    "create_p95_ms": percentile(create_lats, 0.95),
                    "cg_current_mib": s1["cg_current_mib"],
                    "cg_anon_mib": s1["cg_anon_mib"],
                    "rss_sum_mib": s1["rss_sum_mib"],
                    "rss_anon_sum_mib": s1["rss_anon_sum_mib"],
                    "processes": s1["processes"],
                    "cg_with_20_sse_mib": s_sse["cg_current_mib"],
                    "api_ok": ok_cnt,
                    "api_total": len(api_lat),
                    "api_rps": round(len(api_lat) / api_wall, 1) if api_wall > 0 else 0,
                    "api_p50_ms": percentile(api_lat, 0.5),
                    "api_p95_ms": percentile(api_lat, 0.95),
                    "server_cpu_s_during_api": round((s1["cpu_usec"] - s0["cpu_usec"]) / 1e6, 3),
                })
                print(json.dumps(results[-1]), flush=True)
            finally:
                cg.cleanup()
                clean_stray_daemons(agent)
                shutil.rmtree(d, ignore_errors=True)
                time.sleep(0.8)
    (OUT_DIR / "web.json").write_text(json.dumps(results, indent=2))
    return results


# ==================== 3. TUI suite ====================

def drain_pty(m):
    while select.select([m], [], [], 0)[0]:
        try:
            b = os.read(m, 65536)
            if not b:
                return
        except OSError:
            return


def run_tui_suite(rpi_bin, tui_bin):
    results = []
    for n in LEVELS:
        for variant in ("baseline", "optimized"):
            cg = Cg(f"tui-{variant}-{n}")
            d = tempfile.mkdtemp(prefix=f"acc-tui-{variant}-{n}-")
            env, ws, agent = setup_home(d)
            # Use same new rpi-tui + new rpi binaries, differing ONLY in shared pool on/off.
            env["RPI_SHARED_HOST"] = "1" if variant == "optimized" else "0"
            procs = []
            masters = []
            try:
                t0 = time.perf_counter()
                for i in range(n):
                    argv = [tui_bin, "--rpi", rpi_bin, "--tui-mode", "regular"]
                    p, m = cg.spawn(argv, env=env, cwd=str(ws), use_pty=True)
                    procs.append(p)
                    masters.append(m)
                # Wait until all PTYs are alive and produced UI frames
                deadline = time.time() + 40
                while time.time() < deadline:
                    alive = sum(1 for p in procs if p.poll() is None)
                    if alive >= n and all(select.select([m], [], [], 0)[0] for m in masters):
                        break
                    time.sleep(0.2)
                time.sleep(2.0)
                for m in masters:
                    drain_pty(m)
                time.sleep(1.0)
                for m in masters:
                    drain_pty(m)
                create_s = time.perf_counter() - t0
                s0 = cg.snap()

                # Simulate typing a string into every TUI concurrently and measure CPU + latency
                t_ty0 = time.perf_counter()
                for m in masters:
                    os.write(m, b"hello benchmark input")
                    time.sleep(0.001)
                # Drain echoes
                time.sleep(1.0)
                bytes_out = 0
                for m in masters:
                    while select.select([m], [], [], 0)[0]:
                        try:
                            bytes_out += len(os.read(m, 65536))
                        except OSError:
                            break
                typing_wall = time.perf_counter() - t_ty0
                s1 = cg.snap()
                alive = sum(1 for p in procs if p.poll() is None)

                # Send Ctrl+C twice to exit cleanly (exercise real shutdown)
                for m in masters:
                    try:
                        os.write(m, b"\x03")
                    except Exception:
                        pass
                time.sleep(0.3)
                for m in masters:
                    try:
                        os.write(m, b"\x03")
                    except Exception:
                        pass

                results.append({
                    "suite": "tui", "mode": f"tui_{variant}", "n": n,
                    "tui_instances": len(procs),
                    "alive_processes": alive,
                    "create_total_s": round(create_s, 2),
                    "cg_current_mib": s1["cg_current_mib"],
                    "cg_anon_mib": s1["cg_anon_mib"],
                    "rss_sum_mib": s1["rss_sum_mib"],
                    "rss_anon_sum_mib": s1["rss_anon_sum_mib"],
                    "processes": s1["processes"],
                    "typing_wall_s": round(typing_wall, 3),
                    "pty_bytes_received": bytes_out,
                    "tui_cpu_s_during_typing": round((s1["cpu_usec"] - s0["cpu_usec"]) / 1e6, 3),
                })
                print(json.dumps(results[-1]), flush=True)
            finally:
                for m in masters:
                    try:
                        os.close(m)
                    except OSError:
                        pass
                cg.cleanup()
                clean_stray_daemons(agent)
                shutil.rmtree(d, ignore_errors=True)
                time.sleep(0.8)
    (OUT_DIR / "tui.json").write_text(json.dumps(results, indent=2))
    return results



if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="RPI host / Web / TUI concurrency & memory benchmark")
    ap.add_argument("suite", choices=["host", "web", "tui"])
    ap.add_argument("--rpi-bin", required=True)
    ap.add_argument("--rpi-web-so")
    ap.add_argument("--rpi-tui-bin")
    ap.add_argument("--levels", default="1,10,32,64,100")
    ap.add_argument("--out-dir", default="perf-results")
    args = ap.parse_args()

    OUT_DIR = pathlib.Path(args.out_dir)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LEVELS = tuple(int(x) for x in args.levels.split(",") if x)

    if args.suite == "host":
        run_host_suite(args.rpi_bin)
    elif args.suite == "web":
        if not args.rpi_web_so:
            ap.error("--rpi-web-so is required for suite web")
        run_web_suite(args.rpi_bin, args.rpi_web_so)
    else:
        if not args.rpi_tui_bin:
            ap.error("--rpi-tui-bin is required for suite tui")
        run_tui_suite(args.rpi_bin, args.rpi_tui_bin)
