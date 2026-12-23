#!/usr/bin/env python3
"""
send2wifi — serve a folder over your local Wi-Fi so a phone (or any device on
the same network) can download files by scanning a QR code.

Usage:
    ./send2wifi.py                 # serve storage/ on port 25005 if available
    ./send2wifi.py <dir>           # serve a different directory
    ./send2wifi.py <dir> -p 9000   # serve <dir> on port 9000

Then scan the QR code with your phone, or open the printed URL in its browser.
Press Ctrl-C to stop the server.
"""

import argparse
import errno
import json
import os
import socket
import subprocess
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Optional

DEFAULT_PORT = 25005
PROJECT_DIR = Path(__file__).resolve().parent


def local_ip() -> Optional[str]:
    # On Linux a VPN can own the default route, and Wi-Fi can work offline.
    try:
        output = subprocess.check_output(
            ["ip", "-j", "-4", "address", "show", "up", "scope", "global"],
            stderr=subprocess.DEVNULL,
        )
        interfaces = json.loads(output)
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        interfaces = []
    for interface in interfaces:
        if not (Path("/sys/class/net") / interface["ifname"] / "wireless").is_dir():
            continue
        for address in interface["addr_info"]:
            return address["local"]

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            # This selects a route without sending any packets.
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return None


def print_qr(url: str) -> None:
    """Print a scannable QR code, or fall back to just the URL."""
    try:
        import qrcode  # type: ignore
    except ImportError:
        try:
            style = "ANSIUTF8" if sys.stdout.isatty() else "UTF8"
            subprocess.run(["qrencode", "-t", style, "-m", "4", url], check=True)
        except (OSError, subprocess.CalledProcessError):
            print("Open the URL above, or run ./install.sh for a QR code.")
        return
    qr = qrcode.QRCode(border=4)
    qr.add_data(url)
    qr.print_ascii(tty=sys.stdout.isatty(), invert=True)


def open_server(directory: Path, port: Optional[int]) -> ThreadingHTTPServer:
    handler = partial(SimpleHTTPRequestHandler, directory=str(directory))
    requested_port = DEFAULT_PORT if port is None else port
    try:
        return ThreadingHTTPServer(("0.0.0.0", requested_port), handler)
    except OSError as error:
        if port is not None or error.errno != errno.EADDRINUSE:
            sys.exit(f"error: cannot listen on port {requested_port}: {error}")
        server = ThreadingHTTPServer(("0.0.0.0", 0), handler)
        print(f"Port {DEFAULT_PORT} is busy. Using port {server.server_port}.")
        return server


def main() -> None:
    parser = argparse.ArgumentParser(description="Send files to a phone over Wi-Fi.")
    parser.add_argument(
        "directory", nargs="?", type=Path, default=PROJECT_DIR / "storage",
        help="folder to serve (default: storage next to this script)",
    )
    parser.add_argument(
        "-p", "--port", type=int,
        help=f"port to serve on (default: {DEFAULT_PORT} or a free port if busy)",
    )
    args = parser.parse_args()

    if not args.directory.is_dir():
        sys.exit(f"error: directory '{args.directory}' does not exist")
    if args.port is not None and not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")

    with open_server(args.directory, args.port) as server:
        ip = local_ip()
        if ip:
            url = f"http://{ip}:{server.server_port}/"
            print(f"\nServing '{args.directory}' at:  {url}")
            print("Open this URL on a device on the same Wi-Fi.\n", flush=True)
            print_qr(url)
        else:
            print(f"Listening on port {server.server_port}. Could not detect a LAN IPv4 address.")
        print("Press Ctrl-C to stop.\n", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    # Keep the direct launch working without shell activation.
    python = PROJECT_DIR / ".venv/bin/python"
    if python.is_file() and Path(sys.executable) != python:
        os.execv(python, [str(python), *sys.argv])
    main()
