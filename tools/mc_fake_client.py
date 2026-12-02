#!/usr/bin/env python3
"""Minimal Minecraft Java client: handshake -> status -> login -> stay alive.
Keeps one fake player connected so a headless server does not pause ticks.
Reconnects automatically if the server restarts or drops the socket.
"""
import socket, struct, sys, time, json, uuid as uuidlib

HOST, PORT = '127.0.0.1', 25565
NAME = 'EngineTester'


def read_varint(f):
    result = 0; shift = 0
    while True:
        b = f.read(1)[0]
        result |= (b & 0x7F) << shift
        if not (b & 0x80):
            return result
        shift += 7


def write_varint(v):
    out = bytearray()
    while True:
        b = v & 0x7F
        v >>= 7
        if v:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def write_string(s):
    b = s.encode('utf-8')
    return write_varint(len(b)) + b


def read_string(f):
    n = read_varint(f)
    return f.read(n).decode('utf-8')


def send_packet(sock, pid, payload=b''):
    body = write_varint(pid) + payload
    sock.sendall(struct.pack('>i', len(body)) + body)


def recv_packet(f):
    hdr = f.read(4)
    if len(hdr) < 4:
        return None, None
    length = struct.unpack('>i', hdr)[0]
    body = f.read(length)
    if len(body) < 1:
        return None, None
    pid = read_varint_from(body)
    return pid, body


def read_varint_from(b):
    result = 0; shift = 0; i = 0
    while i < len(b):
        byte = b[i]; i += 1
        result |= (byte & 0x7F) << shift
        if not (byte & 0x80):
            return result, i
        shift += 7
    return result, i


def try_session():
    sock = socket.create_connection((HOST, PORT), timeout=20)
    f = sock.makefile('rb')
    # Handshake: protocol 767 (status phase is lenient), host, port, next=1 (STATUS)
    send_packet(sock, 0x00, write_varint(767) + write_string(HOST) + struct.pack('>H', PORT) + write_varint(1))
    pid, body = recv_packet(f)
    if pid != 0x00:
        return None, 'no status response pid=%s' % pid
    # Skip packet id, parse JSON
    _, i = read_varint_from(body)
    info = json.loads(body[i:].decode('utf-8', 'replace'))
    proto = info.get('protocol', 767)
    # Request status
    send_packet(sock, 0x00)
    pid, body = recv_packet(f)
    if pid != 0x00:
        return None, 'no status pid=%s' % pid
    # Ping
    send_packet(sock, 0x02, struct.pack('>q', 12345))
    pid, body = recv_packet(f)
    # Login
    u = str(uuidlib.uuid4())
    send_packet(sock, 0x00, write_varint(proto) + write_string(NAME) + write_string(u))
    # Read until login ack (0x00) or disconnect (0x01)
    for _ in range(20):
        pid, body = recv_packet(f)
        if pid is None:
            return None, 'connection closed during login'
        if pid == 0x00:
            return (sock, f), 'logged in (protocol %d)' % proto
        if pid == 0x01:
            _, i = read_varint_from(body)
            return None, 'disconnected: %s' % body[i:].decode('utf-8', 'replace')
        # ignore other packets (compression, etc.)
    return (sock, f), 'logged in'


def keep_alive(sock, f):
    """Echo keep-alive/ping packets so the server keeps the player."""
    try:
        pid, body = recv_packet(f)
        if pid is None:
            return False
        if len(body) == 8:
            send_packet(sock, pid, body)
        return True
    except (OSError, socket.timeout):
        return False


def main():
    while True:
        try:
            res, msg = try_session()
            print('[client] %s' % msg, flush=True)
            if res is None:
                raise RuntimeError(msg)
            sock, f = res
            while True:
                ok = keep_alive(sock, f)
                if not ok:
                    break
        except Exception as e:
            print('[client] session ended: %r' % e, flush=True)
        time.sleep(3)


if __name__ == '__main__':
    main()
