#!/usr/bin/env python3
"""Receive a built static site over authenticated HTTPS and forward it to the internal deployer."""

import hmac
import os
import re
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn

CONFIG_DIR = os.environ.get('RPI_DOCS_GATEWAY_CONFIG', '/etc/rpi-docs-gateway')
LISTEN_HOST = os.environ.get('RPI_DOCS_GATEWAY_HOST', '127.0.0.1')
LISTEN_PORT = int(os.environ.get('RPI_DOCS_GATEWAY_PORT', '8891'))
TARGET_HOST = os.environ.get('RPI_DOCS_TARGET_HOST', '')
TARGET_USER = os.environ.get('RPI_DOCS_TARGET_USER', '')
MAX_BODY_BYTES = 16 * 1024 * 1024
SSH_TIMEOUT_SECONDS = 120

if not re.match(r'^[A-Za-z0-9][A-Za-z0-9.-]*$', TARGET_HOST):
    raise SystemExit('RPI_DOCS_TARGET_HOST is invalid.')
if not re.match(r'^[A-Za-z0-9_][A-Za-z0-9_.-]*$', TARGET_USER):
    raise SystemExit('RPI_DOCS_TARGET_USER is invalid.')

with open(os.path.join(CONFIG_DIR, 'token'), 'rb') as token_file:
    DEPLOY_TOKEN = token_file.read().strip()
if len(DEPLOY_TOKEN) < 32:
    raise SystemExit('Deployment token is missing or too short.')

SSH_COMMAND = [
    '/usr/bin/ssh',
    '-F', '/dev/null',
    '-i', os.path.join(CONFIG_DIR, 'ssh_key'),
    '-o', 'IdentitiesOnly=yes',
    '-o', 'BatchMode=yes',
    '-o', 'StrictHostKeyChecking=yes',
    '-o', 'UserKnownHostsFile=' + os.path.join(CONFIG_DIR, 'known_hosts'),
    '-o', 'GlobalKnownHostsFile=/dev/null',
    '-o', 'ConnectTimeout=15',
    '%s@%s' % (TARGET_USER, TARGET_HOST),
]
DEPLOY_LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'rpi-docs-gateway'
    sys_version = ''

    def log_message(self, message, *args):
        sys.stderr.write('%s - - [%s] %s\n' % (
            self.address_string(), self.log_date_time_string(), message % args
        ))

    def send_plain(self, status, message):
        body = (message.rstrip('\n') + '\n').encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def authorized(self):
        header = self.headers.get('Authorization', '')
        if not header.startswith('Bearer '):
            return False
        presented = header[7:].encode('utf-8')
        return hmac.compare_digest(presented, DEPLOY_TOKEN)

    def do_HEAD(self):
        self.send_plain(404, 'Not found.')

    def do_GET(self):
        self.send_plain(404, 'Not found.')

    def do_POST(self):
        if self.path != '/':
            self.send_plain(404, 'Not found.')
            return
        if not self.authorized():
            self.close_connection = True
            self.send_plain(401, 'Unauthorized.')
            return
        content_type = self.headers.get('Content-Type', '').split(';', 1)[0].strip().lower()
        if content_type != 'application/x-tar':
            self.close_connection = True
            self.send_plain(415, 'Content-Type must be application/x-tar.')
            return
        content_length = self.headers.get('Content-Length', '')
        try:
            length = int(content_length)
        except ValueError:
            self.close_connection = True
            self.send_plain(411, 'A valid Content-Length is required.')
            return
        if length <= 0 or length > MAX_BODY_BYTES:
            self.close_connection = True
            self.send_plain(413, 'Payload size is outside the allowed range.')
            return
        if not DEPLOY_LOCK.acquire(False):
            self.close_connection = True
            self.send_plain(409, 'A deployment is already in progress.')
            return

        try:
            chunks = []
            remaining = length
            while remaining > 0:
                chunk = self.rfile.read(min(65536, remaining))
                if not chunk:
                    self.close_connection = True
                    self.send_plain(400, 'Incomplete request body.')
                    return
                chunks.append(chunk)
                remaining -= len(chunk)
            payload = b''.join(chunks)

            try:
                result = subprocess.run(
                    SSH_COMMAND,
                    input=payload,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    timeout=SSH_TIMEOUT_SECONDS,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                self.send_plain(504, 'Deployment timed out.')
                return
            except OSError as error:
                sys.stderr.write('Failed to start ssh: %s\n' % error)
                self.send_plain(500, 'Failed to start deployment.')
                return

            output = (result.stdout + result.stderr).decode('utf-8', 'replace').strip()
            if result.returncode == 0:
                self.send_plain(200, output or 'Deployment succeeded.')
            else:
                sys.stderr.write('Deployment failed (exit %s): %s\n' % (result.returncode, output))
                self.send_plain(502, 'Deployment failed.\n' + output[:4000])
        finally:
            DEPLOY_LOCK.release()


class ThreadingHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    server = ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), Handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
