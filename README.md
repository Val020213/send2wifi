# send2wifi

Send files (videos, photos, anything) from this computer to a phone over your
local Wi-Fi — no cables, no cloud, no accounts, no size limits.

## How it works

It serves a folder over HTTP on your LAN and prints a QR code. You scan the code
with your phone (on the same Wi-Fi) and download the files from its browser.

## Usage

```bash
./send2wifi.py                 # serve ./storage on port 8000
./send2wifi.py ~/Videos        # serve a different folder
./send2wifi.py ~/Videos -p 9000  # ...on a different port
```

To get the scannable QR code, run it with `uv` (installs `qrcode` on the fly):

```bash
uv run --with qrcode ./send2wifi.py
```

Without `qrcode` it still works — it just prints the URL for you to type.

Then on your phone:
1. Scan the QR code (or type the printed `http://<ip>:<port>/` URL into a browser).
2. Tap a file to open it, or long-press → **Download** to save it.

Press **Ctrl-C** to stop the server.

## Requirements

- `python3` (standard library only — for the built-in HTTP server).
- Optional, for the QR code: the `qrcode` package (e.g. via `uv run --with qrcode`).
  Without it the script still works — you just type the URL manually.

## Notes

- Both devices must be on the **same Wi-Fi network**.
- This exposes the served folder to anyone on that network while it runs, so
  don't run it on untrusted networks and stop it when you're done.
- Drop the files you want to send into the `storage/` folder (or point the
  script at any folder you like).
