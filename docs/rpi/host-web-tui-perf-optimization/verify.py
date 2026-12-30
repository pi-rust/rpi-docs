#!/usr/bin/env python3
"""RPI 功能与真实模型端到端回归（验证优化不破坏任何功能）

用法：
  # 默认跑无需模型的功能回归
  python3 scripts/rpi-perf/verify.py --rpi-bin /path/to/rpi --rpi-web-so /path/to/rpi-web.so [--rpi-tui-bin /path/to/rpi-tui]

  # 加 --model 开启 Xing4.1-Preview 真实模型端到端验证（需要本机已配置该 provider/model）
  python3 scripts/rpi-perf/verify.py --rpi-bin ... --rpi-web-so ... --model Xing4.1-Preview --provider teleai
"""
import argparse
import concurrent.futures as futures
import fcntl
import http.client
import json
import os
import pathlib
import pty
import re


def strip_terminal_codes(raw: bytes) -> str:
    text = raw.decode("utf-8", "replace")
    # Strip OSC (ESC ] ... BEL or ST)
    text = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", text)
    # Strip CSI sequences
    text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text)
    return text
import select
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import termios
import time


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def http_call(port, method, path, body=None, timeout=90):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    headers = {"Content-Type": "application/json", "x-rpi-web": "1"}
    data = json.dumps(body).encode() if body is not None else None
    conn.request(method, path, body=data, headers=headers)
    r = conn.getresponse()
    raw = r.read()
    conn.close()
    try:
        val = json.loads(raw)
    except Exception:
        val = raw.decode("utf-8", "replace")
    return r.status, val


def make_agent_home(d, provider, model):
    agent = pathlib.Path(d, "agent")
    agent.mkdir(mode=0o700)
    src_models = pathlib.Path.home() / ".rpi/agent/models.json"
    if src_models.is_file():
        shutil.copy2(src_models, agent / "models.json")
    (agent / "settings.json").write_text(json.dumps({
        "defaultProvider": provider, "defaultModel": model,
        "defaultThinkingLevel": "low", "theme": "dark", "lastRpiChangelogVersion": "2.0.0",
    }))
    (agent / "host.json").write_text(json.dumps({
        "defaultArea": "default", "areas": {"default": {"maxAgents": 256, "idleTimeoutSeconds": 0}},
    }))
    ws = pathlib.Path(d, "ws")
    ws.mkdir()
    (ws / "a.txt").write_text("project A marker\n")
    ws2 = pathlib.Path(d, "ws2")
    ws2.mkdir()
    (ws2 / "b.txt").write_text("project B marker\n")
    return agent, ws, ws2


def clean_test_processes(agent):
    for p in pathlib.Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        try:
            env = (p / "environ").read_bytes().decode(errors="ignore")
            if f"RPI_CODING_AGENT_DIR={agent}" in env:
                os.kill(int(p.name), signal.SIGKILL)
        except Exception:
            pass


def verify_web(rpi_bin, web_so, provider, model, do_model, failures):
    d = tempfile.mkdtemp(prefix="verify-web-")
    agent, ws1, ws2 = make_agent_home(d, provider, model)
    ext = agent / "extensions"
    ext.mkdir(mode=0o700)
    shutil.copy2(web_so, ext / "rpi-web.so")
    port = free_port()
    registry = pathlib.Path(d, "reg", "sessions.json")
    (agent / "web.json").write_text(json.dumps({
        "project": str(ws1), "projects": [str(ws2)], "registry": str(registry),
        "bind": "127.0.0.1", "port": port,
    }))
    env = os.environ.copy()
    for k in ("RPI_WEB_PASSWORD", "RPI_HTTP_PASSWORD", "RPI_WEB_ALLOWED_HOSTS",
              "RPI_HTTP_ALLOWED_HOSTS"):
        env.pop(k, None)
    env.update({"HOME": d, "RPI_CODING_AGENT_DIR": str(agent), "NO_COLOR": "1",
                "NO_PROXY": "127.0.0.1,localhost"})
    argv = [rpi_bin, "--webserver", "--bind", "127.0.0.1", "--port", str(port)]
    log = open(pathlib.Path(d, "web.log"), "w")
    proc = subprocess.Popen(argv, env=env, cwd=str(ws1), stdout=log, stderr=log, start_new_session=True)

    def check(name, cond, detail=""):
        print(("PASS " if cond else "FAIL ") + name + (f": {detail}" if detail and not cond else ""), flush=True)
        if not cond:
            failures.append(name)

    try:
        ready = False
        for _ in range(300):
            try:
                st, _ = http_call(port, "GET", "/api/v1/health", timeout=2)
                if st == 200:
                    ready = True
                    break
            except Exception:
                time.sleep(0.1)
        if not ready:
            check("web_health_ready", False)
            return
        check("web_health_ready", True)

        _, projs = http_call(port, "GET", "/api/v1/projects")
        default_pid = projs.get("defaultProjectId")
        proj_list = projs.get("projects", [])
        check("projects_listed", len(proj_list) >= 2, str(projs)[:200])
        second_pid = next((p["id"] for p in proj_list if p["id"] != default_pid), None)

        st, s1 = http_call(port, "POST", "/api/v1/sessions", {})
        sid1 = s1.get("sessionId")
        check("create_session", st in (200, 201) and bool(sid1), str(s1)[:200])

        if second_pid:
            st, s2 = http_call(port, "POST", "/api/v1/sessions", {"projectId": second_pid})
            sid2 = s2.get("sessionId")
            check("create_session_in_second_project", st in (200, 201) and s2.get("projectId") == second_pid,
                  str(s2)[:200])
            if sid2:
                http_call(port, "DELETE", f"/api/v1/sessions/{sid2}")

        st, snap = http_call(port, "GET", f"/api/v1/sessions/{sid1}/snapshot")
        check("get_snapshot", st == 200)
        st, _ = http_call(port, "POST", f"/api/v1/sessions/{sid1}/rename", {"title": "VerifyTitle"})
        check("rename_session", st == 200)

        if do_model:
            st, pr = http_call(port, "POST", f"/api/v1/sessions/{sid1}/commands",
                               {"type": "prompt", "message": "Use the bash tool to run `echo rpi-test-marker` and reply with the exact output."})
            check("prompt_accepted", st == 200 and pr.get("success"), str(pr)[:200])
            t0 = time.time()
            found = False
            while time.time() - t0 < 90:
                _, sn = http_call(port, "GET", f"/api/v1/sessions/{sid1}/snapshot")
                if json.dumps(sn).count("rpi-test-marker") >= 2:
                    found = True
                    break
                time.sleep(1)
            check("model_bash_tool_roundtrip", found)
            st, cl = http_call(port, "POST", f"/api/v1/sessions/{sid1}/clone", {})
            check("clone_session", st in (200, 201) and bool(cl.get("sessionId")), str(cl)[:200])
            if cl.get("sessionId"):
                http_call(port, "DELETE", f"/api/v1/sessions/{cl['sessionId']}")

        st, ls = http_call(port, "GET", "/api/v1/sessions")
        check("list_sessions", st == 200)
        st, op = http_call(port, "POST", f"/api/v1/sessions/{sid1}/open", {})
        check("open_live_session_idempotent", st == 200 and op.get("sessionId") == sid1, str(op)[:200])
        # Ensure session is idle before deletion (native idle-close protection
        # intentionally returns 409 when a run or auto-title is still active).
        http_call(port, "POST", f"/api/v1/sessions/{sid1}/commands", {"type": "abort"})
        time.sleep(1.0)
        for _ in range(30):
            st_del, _ = http_call(port, "DELETE", f"/api/v1/sessions/{sid1}")
            if st_del in (200, 202, 204):
                break
            time.sleep(1.0)
        check("close_delete_session", st_del in (200, 202, 204, 404), str(st_del))
    finally:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except Exception:
            pass
        clean_test_processes(agent)
        shutil.rmtree(d, ignore_errors=True)


def verify_shared_host_model(rpi_bin, provider, model, n, failures):
    d = tempfile.mkdtemp(prefix="verify-sh-host-")
    agent, ws, _ = make_agent_home(d, provider, model)
    env = os.environ.copy()
    env.update({"HOME": d, "RPI_CODING_AGENT_DIR": str(agent), "RPI_RPC_EXECUTION_LIFECYCLE": "correlated-v1"})
    daemon = subprocess.Popen([rpi_bin, "__rpi_local_host"], env=env, cwd=str(ws), start_new_session=True,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    sock = agent / "local-host-v1/rpc.sock"

    class Client:
        def __init__(self, sid):
            self.s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            self.s.settimeout(120)
            self.s.connect(str(sock))
            self.buf = bytearray()
            self._send({"version": 1, "workspace": str(ws), "rpc": {
                "provider": provider, "model": model, "session": None, "session_id": sid,
                "session_dir": str(ws / ".rpi/sessions"), "fork": None, "fork_entry": None, "fork_at": None,
                "resource_config": None, "resource_transition": None, "trust_override": None,
                "no_session": False, "native_durable": True, "snapshots": False,
                "permission_gate": False, "bypass": False,
            }})
            self._recv()
            while self._recv().get("type") != "ready":
                pass

        def _send(self, o):
            self.s.sendall((json.dumps(o) + "\n").encode())

        def _recv(self):
            while True:
                i = self.buf.find(b"\n")
                if i >= 0:
                    line = bytes(self.buf[:i])
                    del self.buf[:i + 1]
                    return json.loads(line)
                ch = self.s.recv(65536)
                if not ch:
                    raise EOFError
                self.buf.extend(ch)

        def turn(self, i):
            secret = f"secret-token-{i}-{i * 7919}"
            fp = ws / f"secret_{i}.txt"
            fp.write_text(secret + "\n")
            t0 = time.perf_counter()
            self._send({"type": "prompt", "id": f"p{i}",
                        "message": f"Read {fp} with the read tool and reply with only the exact token inside it."})
            deadline = time.time() + 120
            while time.time() < deadline:
                f = self._recv()
                if f.get("type") == "response" and f.get("id") == f"p{i}" and not f.get("success"):
                    return False, f"rejected: {f}"
                if f.get("type") in ("agent_end", "agent_settled"):
                    self._send({"type": "get_messages", "id": f"g{i}"})
                    # drain until get_messages response
                    inner_deadline = time.time() + 10
                    while time.time() < inner_deadline:
                        g = self._recv()
                        if g.get("type") == "response" and g.get("id") == f"g{i}":
                            txt = json.dumps(g.get("data", {}))
                            return (secret in txt), f"{time.perf_counter() - t0:.1f}s"
            return False, "timeout"

    try:
        t0 = time.time()
        while time.time() - t0 < 15 and not sock.exists():
            time.sleep(0.05)
        clients = [Client(f"11111111-2222-4333-8444-{i:012d}") for i in range(n)]
        with futures.ThreadPoolExecutor(max_workers=n) as ex:
            results = list(ex.map(lambda pair: pair[1].turn(pair[0]), enumerate(clients)))
        passed = sum(1 for ok, _ in results if ok)
        print(("PASS " if passed == n else "FAIL ") + f"shared_host_model_isolation_{n} ({passed}/{n}): {results}", flush=True)
        if passed != n:
            failures.append("shared_host_model_isolation")
        for c in clients:
            c.s.close()
    finally:
        clean_test_processes(agent)
        shutil.rmtree(d, ignore_errors=True)


def verify_tui_live(rpi_bin, tui_bin, provider, model, failures):
    d = tempfile.mkdtemp(prefix="verify-tui-live-")
    agent, ws, _ = make_agent_home(d, provider, model)
    env = os.environ.copy()
    env.pop("NO_COLOR", None)
    env.update({"HOME": d, "RPI_CODING_AGENT_DIR": str(agent), "TERM": "xterm-256color"})
    token = f"TUI_VERIFY_{int(time.time())}"
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 45, 140, 0, 0))
    p = subprocess.Popen([tui_bin, "--rpi", rpi_bin, "--provider", provider, "--model", model],
                         stdin=slave, stdout=slave, stderr=slave, env=env, cwd=str(ws),
                         close_fds=True, preexec_fn=os.setsid)
    os.close(slave)

    def collect(sec):
        nonlocal buf
        end = time.time() + sec
        while time.time() < end:
            if select.select([master], [], [], 0.2)[0]:
                try:
                    b = os.read(master, 65536)
                    if not b:
                        break
                    buf += b
                except OSError:
                    break

    buf = b""
    try:
        collect(4)
        os.write(master, f"Reply with this exact token and nothing else: {token}".encode())
        time.sleep(0.3)
        os.write(master, b"\r")
        ok = False
        for _ in range(60):
            collect(1)
            clean = strip_terminal_codes(buf)
            if clean.count(token) >= 2:
                ok = True
                break
        # Verify no private stdio rpc child was spawned for this TUI
        private_rpc = 0
        for proc_p in pathlib.Path("/proc").iterdir():
            if not proc_p.name.isdigit():
                continue
            try:
                e = (proc_p / "environ").read_bytes().decode(errors="ignore")
                c = (proc_p / "cmdline").read_bytes().decode(errors="ignore")
                if f"RPI_CODING_AGENT_DIR={agent}" in e and "--mode rpc" in c and "python" not in c:
                    private_rpc += 1
            except Exception:
                pass
        cond = ok and private_rpc == 0
        print(("PASS " if cond else "FAIL ") + f"tui_live_model_with_shared_host (model_ok={ok}, private_rpc_children={private_rpc})", flush=True)
        if not cond:
            failures.append("tui_live_model_with_shared_host")
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            pass
        clean_test_processes(agent)
        os.close(master)
        shutil.rmtree(d, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rpi-bin", required=True)
    ap.add_argument("--rpi-web-so", required=True)
    ap.add_argument("--rpi-tui-bin")
    ap.add_argument("--provider", default="teleai")
    ap.add_argument("--model", default="Xing4.1-Preview")
    ap.add_argument("--with-model", action="store_true")
    ap.add_argument("--host-model-concurrency", type=int, default=8)
    args = ap.parse_args()

    failures = []
    verify_web(args.rpi_bin, args.rpi_web_so, args.provider, args.model, args.with_model, failures)
    if args.with_model:
        verify_shared_host_model(args.rpi_bin, args.provider, args.model, args.host_model_concurrency, failures)
        if args.rpi_tui_bin:
            verify_tui_live(args.rpi_bin, args.rpi_tui_bin, args.provider, args.model, failures)
    print("TOTAL FAILURES:", failures, flush=True)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
