#!/usr/bin/env python3
"""启动局域网静态服务，供电视「游戏中心 → 设置目录」加载本仓库的 games.json 与 ROM。

用法：python tools/serve.py [端口] [绑定地址]
默认端口 18080，绑定本机第一个 192.168.* 地址（找不到则 0.0.0.0）。
仅建议在可信局域网内用于测试。
"""
import http.server
import os
import socket
import socketserver
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("192.168.1.1", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "0.0.0.0"


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 18080
    host = sys.argv[2] if len(sys.argv) > 2 else lan_ip()
    with socketserver.TCPServer((host, port), QuietHandler) as httpd:
        print("serving %s at http://%s:%d/games.json" % (ROOT, host, port), flush=True)
        httpd.serve_forever()


if __name__ == "__main__":
    main()
