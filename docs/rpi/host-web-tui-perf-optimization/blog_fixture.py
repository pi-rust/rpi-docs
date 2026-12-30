#!/usr/bin/env python3
"""Standalone HTTP/1.1 model fixture for blog 1000-agent benchmark.

Separate controller process (excluded from measured processes), matching the blog's
measurementBoundary. Holds all first 1000 requests until all arrive, samples 3 times,
then releases SSE responses. Writes results to a status file for the controller.
"""
import argparse, http.server, json, os, signal, socketserver, sys, threading, time

class State:
    def __init__(self, expected, status_file):
        self.expected = expected
        self.status_file = status_file
        self.lock = threading.Lock()
        self.cv = threading.Condition(self.lock)
        self.inflight = 0
        self.total_requests = 0
        self.barrier_s = None
        self.released = False
        self.t0 = time.time()

class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    def log_message(self, *a): pass
    def do_POST(self):
        st = self.server.state
        n = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(n)
        with st.cv:
            st.total_requests += 1
            st.inflight += 1
            if st.inflight == st.expected:
                st.barrier_s = time.time() - st.t0
                json.dump({'port': srv.server_address[1], 'barrier_s': st.barrier_s, 'total_requests': st.total_requests}, open(st.status_file, 'w'))
                st.cv.notify_all()
            if st.barrier_s is None:
                # early requests wait here; thread per request
                pass
            while not st.released:
                st.cv.wait(timeout=0.05)
            st.inflight -= 1
        try:
            if b'"stream":true' in body.replace(b' ', b''):
                ctype = 'text/event-stream'
                resp = ''.join([
                    'data: {"id":"chatcmpl-blog","object":"chat.completion.chunk","created":1,"model":"blog-fixture","choices":[{"index":0,"delta":{"role":"assistant","content":"completed"},"finish_reason":null}]}\n\n',
                    'data: {"id":"chatcmpl-blog","object":"chat.completion.chunk","created":1,"model":"blog-fixture","choices":[{"index":0,"delta":{},"finish_reason":"stop"}]}\n\n',
                    'data: [DONE]\n\n',
                ]).encode()
            else:
                ctype = 'application/json'
                resp = json.dumps({
                    "id":"chatcmpl-blog","object":"chat.completion","created":1,"model":"blog-fixture",
                    "choices":[{"index":0,"message":{"role":"assistant","content":"completed"},"finish_reason":"stop"}],
                    "usage":{"prompt_tokens":1,"completion_tokens":1,"total_tokens":2}
                }).encode()
            self.send_response(200)
            self.send_header('Content-Type', ctype)
            self.send_header('Content-Length', str(len(resp)))
            self.send_header('Connection', 'close')
            self.end_headers()
            self.wfile.write(resp)
        except OSError:
            pass

class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    request_queue_size = 8192
    allow_reuse_address = True

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--expected', type=int, default=1000)
    ap.add_argument('--port', type=int, default=0)
    ap.add_argument('--status', required=True)
    ap.add_argument('--release', action='store_true')
    args = ap.parse_args()
    st = State(args.expected, args.status)
    srv = Server(('127.0.0.1', args.port), Handler)
    srv.state = st
    json.dump({'port': srv.server_address[1]}, open(args.status, 'w'))
    if args.release:
        # release-only mode: signal existing fixture? unused
        pass
    def on_release(signum, frame):
        with st.cv:
            st.released = True
            json.dump({'port': srv.server_address[1], 'barrier_s': st.barrier_s, 'total_requests': st.total_requests, 'released': True}, open(st.status_file, 'w'))
            st.cv.notify_all()
    signal.signal(signal.SIGUSR1, on_release)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
