"""Minimal FC04-only Modbus/TCP lab, fixed loopback. Not a general PLC server."""

import json
import socket
import socketserver
import struct
import time

from aegisot.simulator import generate

HOST = "127.0.0.1"
PORT = 1502


def read_exact(sock, n):
    data = bytearray()
    while len(data) < n:
        chunk = sock.recv(n - len(data))
        if not chunk:
            raise ConnectionError("Incomplete message")
        data.extend(chunk)
    return bytes(data)


def reply(pdu, registers):
    """Only read three fixed synthetic input registers. Reject all other functions."""
    if not pdu:
        raise ValueError("Empty PDU")
    if pdu[0] != 4:
        return bytes([pdu[0] | 128, 1])
    if pdu != struct.pack(">BHH", 4, 0, 3):
        return bytes([132, 2])
    return struct.pack(">BBHHH", 4, 6, *registers)


class Server(socketserver.TCPServer):
    allow_reuse_address = True

    def __init__(self, port=PORT):
        self.frame = generate()
        self.started = time.monotonic()
        super().__init__((HOST, port), Handler)


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.settimeout(2)
        try:
            tid, protocol, length, unit = struct.unpack(">HHHB", read_exact(self.request, 7))
            if protocol != 0 or unit != 1 or (not 2 <= length <= 254):
                return
            pdu = read_exact(self.request, length - 1)
            row = self.server.frame.iloc[
                int(time.monotonic() - self.server.started) % len(self.server.frame)
            ]
            registers = tuple(
                round(float(row[c]) * 10) for c in ("volume_l", "inflow_lpm", "outflow_lpm")
            )
            answer = reply(pdu, registers)
            self.request.sendall(struct.pack(">HHHB", tid, 0, len(answer) + 1, 1) + answer)
        except (OSError, ValueError, struct.error):
            return


def collect(port=PORT):
    """No remote target parameter, arbitrary functions or control interfaces."""
    request = struct.pack(">HHHBBHH", 1, 0, 6, 1, 4, 0, 3)
    with socket.create_connection((HOST, port), timeout=3) as sock:
        sock.sendall(request)
        tid, protocol, length, unit = struct.unpack(">HHHB", read_exact(sock, 7))
        if (tid, protocol, length, unit) != (1, 0, 9, 1):
            raise ValueError("Unexpected response")
        function, size, vol, qin, qout = struct.unpack(">BBHHH", read_exact(sock, 8))
        if (function, size) != (4, 6):
            raise ValueError("Unexpected response PDU")
    return {"volume_l": vol / 10, "inflow_lpm": qin / 10, "outflow_lpm": qout / 10}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("role", choices=["server", "collect"])
    args = parser.parse_args()
    if args.role == "server":
        with Server() as server:
            print("Read-only synthetic source on 127.0.0.1:1502", flush=True)
            server.serve_forever()
    else:
        print(json.dumps(collect(), indent=2))
