import getpass
import json
import socket


def check(stream, token):
    def messages():
        for line in stream:
            yield json.loads(line)
        raise ConnectionError('Listener closed the connection')

    def send(number, method, **params):
        body = dict(jsonrpc='2.0', id=number, method=method, params=params)
        stream.write((json.dumps(body) + '\n').encode())
        stream.flush()

    def request(number, method, **params):
        send(number, method, **params)
        for msg in messages():
            if msg.get('id') == number:
                if 'error' in msg:
                    raise RuntimeError(msg['error']['message'])
                return msg['result']

    auth = request(1, 'authenticate', token=token)
    if not auth['authenticated']:
        raise PermissionError('Authentication failed')
    print(request(2, 'ping')['type'])
    sid = request(3, 'start_session')['sessionId']
    print('Session:', sid)
    try:
        sub = request(4, 'subscribe', sessionId=sid)['subscriptionId']
        try:
            send(5, 'send', sessionId=sid, command={'type': 'get_state', 'id': 'check-1'})
            for msg in messages():
                if msg.get('id') == 5 and 'error' in msg:
                    raise RuntimeError(msg['error']['message'])
                params = msg.get('params', {})
                if params.get('subscriptionId') != sub:
                    continue
                event = params['event']
                if event['type'] in ('lagged', 'session_end', 'error'):
                    raise RuntimeError(event['type'])
                if event['type'] == 'response' and event.get('id') == 'check-1':
                    if event.get('status') != 'ok':
                        raise RuntimeError('get_state failed')
                    print('get_state OK')
                    break
        finally:
            request(6, 'unsubscribe', subscriptionId=sub)
    finally:
        print(request(7, 'stop_session', sessionId=sid)['status'])


token = getpass.getpass('Server token: ')
with socket.create_connection(('127.0.0.1', 9800), timeout=15) as conn:
    with conn.makefile('rwb') as stream:
        check(stream, token)
