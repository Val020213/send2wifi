# send2wifi

Send files (videos, photos, anything) from this computer to a phone over your
local Wi-Fi — no cables, no cloud, no accounts, no size limits.

## How it works

It serves a folder over HTTP on your LAN. Open the printed URL or scan the QR
code on a device connected to the same Wi-Fi.

## Installation

For QR codes, run this once from the project folder on Linux or macOS.

```bash
./install.sh
```

The installer uses Python 3.9+ and `uv` if available, or Python's `venv` and
`pip`. It installs `requirements.txt` into a local `.venv/`. The script uses
that environment automatically. Run the installer again after dependency updates.

You can also skip installation. The server uses Python's standard library and
prints a URL. It can display a QR code if `qrcode` or `qrencode` is already
available.

## Usage

Put the files in `storage/` next to the script and run

```bash
./send2wifi.py
```

Keep the terminal open while downloading. The server uses port **25005** by
default and automatically picks a free port if it's busy.

1. On your phone, scan the QR code or open the printed URL, including
   `http://` and the port.
2. Tap a file to open it, or long-press → **Download** to save it.
3. Press **Ctrl-C** on the computer to stop sharing.

To serve another folder or require a particular port, run

```bash
./send2wifi.py ~/Videos
./send2wifi.py ~/Videos -p 9000
```

If a port specified with `-p` is busy, the command exits with an error.

## Notes

- Both devices must be on the **same Wi-Fi network**.
- This exposes the served folder to anyone on that network while it runs, so
  don't run it on untrusted networks and stop it when you're done.
