#!/usr/bin/env python3
"""
send2wifi — serve a folder over your local Wi-Fi so a phone (or any device on
the same network) can download files by scanning a QR code.

Usage:
    ./send2wifi.py                 # serve ./storage on port 8000
    ./send2wifi.py <dir>           # serve <dir> on port 8000
    ./send2wifi.py <dir> -p 9000   # serve <dir> on port 9000

Then scan the QR code with your phone, or open the printed URL in its browser.
Press Ctrl-C to stop the server.
"""

import argparse
import socket
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def local_ip() -> str:
    """Best-effort LAN IPv4 address of this machine."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            # No packets are actually sent; this just picks the outbound iface.
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except OSError:
            return "localhost"


def print_qr(url: str) -> None:
    """Print a scannable QR code, or fall back to just the URL."""
    try:
        import qrcode  # type: ignore
    except ImportError:
        print("(install the 'qrcode' package for a scannable QR code)\n")
        return
    qr = qrcode.QRCode(border=1)
    qr.add_data(url)
    qr.print_ascii(invert=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Send files to a phone over Wi-Fi.")
    parser.add_argument(
        "directory", nargs="?", default="storage",
        help="folder to serve (default: storage)",
    )
    parser.add_argument(
        "-p", "--port", type=int, default=8000,
        help="port to serve on (default: 8000)",
    )
    args = parser.parse_args()

    directory = Path(args.directory)
    if not directory.is_dir():
        sys.exit(f"error: directory '{directory}' does not exist")

    url = f"http://{local_ip()}:{args.port}/"

    print(f"\nServing '{directory}' at:  {url}")
    print("Scan this QR code with your phone (same Wi-Fi), or open the URL above:\n")
    print_qr(url)
    print("Press Ctrl-C to stop.\n")

    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    server = ThreadingHTTPServer(("0.0.0.0", args.port), handler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
        server.shutdown()


if __name__ == "__main__":
    main()
