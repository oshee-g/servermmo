#!/usr/bin/env python3
"""Minimal Minecraft RCON client (no external deps)."""
import socket, struct, sys, time

HOST, PORT = '127.0.0.1', 25575
PASSWORD = 'harbortest2026'


def send(sock, payload, ident=1):
    body = payload + b'\x00'
    header = struct.pack('<iii', len(body), ident, 3)  # 3 = server response
    sock.sendall(header + body)


def recv(sock):
    hdr = b''
    while len(hdr) < 4:
        chunk = sock.recv(4 - len(hdr))
        if not chunk: return None
        hdr += chunk
    length, ident, rtype = struct.unpack('<iii', hdr)
    body = b''
    while len(body) < length:
        chunk = sock.recv(length - len(body))
        if not chunk: return None
        body += chunk
    return rtype, body


def main():
    sock = socket.create_connection((HOST, PORT), timeout=30)
    # Login
    body = PASSWORD.encode() + b'\x00'
    sock.sendall(struct.pack('<iii', len(body), 1, 3) + body)
    rtype, data = recv(sock)
    if rtype == 1:
        print('LOGIN_FAILED', data, file=sys.stderr); sys.exit(1)
    for cmd in sys.argv[1:]:
        body = cmd.encode() + b'\x00'
        sock.sendall(struct.pack('<iii', len(body), 2, 2) + body)
        rtype, data = recv(sock)
        text = data.decode('utf-8', 'replace').rstrip('\x00')
        print(f'>>> {cmd}\n{text}')
        time.sleep(0.2)
    sock.close()


if __name__ == '__main__':
    main()
