# PAKAMNO AI — Desktop Development Build v1.1

Tagline: **Pakistan's Next Generation AI**

This build adds a Windows desktop-window launcher around the existing local-first PAKAMNO AI prototype.

## What changed
- `desktop_launcher.py` starts the local app and opens it in a desktop window using pywebview.
- If pywebview is unavailable, it falls back to the default browser.
- The app binds only to `127.0.0.1` (your own computer), not the public network.
- Existing chat, PDF text extraction and basic web research remain as in v1.0.

## Requirements
- Windows 10/11
- Python 3.10+
- A local model runtime such as Ollama or LM Studio
- Enough RAM and disk space for the selected model

## Install and run
See `START-HERE.txt`.

## Important limitations
- This is a desktop-window development build, not yet a compiled `.exe` installer.
- The existing chat backend in `app.py` currently calls the Ollama API. LM Studio compatibility is not wired in yet.
- Do not expose the local server to the public internet.
- Do not use confidential files until privacy and storage behavior have been reviewed.
- The app is an interface connected to an existing model, not a newly trained foundation model.
