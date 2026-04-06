# GPU Dashboard – Quick Start

Local dashboard that streams GPU/CPU stats from your Windows machine to a Flask backend and shows them in `dashboard.html`. Includes an optional hard‑coded mode switcher.

## Requirements
- Windows with NVIDIA GPU + drivers (NVML available)
- Python 3.10+ on PATH
- Port 5000 free locally

## Setup
```bash
git clone https://github.com/yourname/gpu-dashboard.git
cd gpu-dashboard
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### One-command install + autostart
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1
```
What it does: creates venv, installs requirements, writes helper launchers, and registers Task Scheduler tasks (backend, sender, optional mode switcher if present).

## Hosting the frontend (e.g., Vercel)
- This repo includes `vercel.json` to rewrite `/` → `dashboard.html`.
- The frontend is static; the backend must be reachable over the network.
- When hosting, set the backend base via query param:  
  `https://your-vercel-site.vercel.app/?api=https://your-backend-host:5000`
- On the GPU machine, still run `gpu_sender.py` pointing to your backend URL, and keep the backend server reachable (open firewall for TCP 5000 or your chosen port).
- Each viewer only sees metrics that `gpu_sender.py` uploads. To see their own live stats, they must run `gpu_sender.py` on their PC with `SERVER_URL` set to your backend; otherwise the dashboard stays empty/stale for them.

## Make a release with the bundled mode switcher
1) Build (already done locally: `dist/mode_switcher.exe`).  
2) Create a GitHub release and upload `dist/mode_switcher.exe` as an asset. Example with GitHub CLI:
   ```bash
   gh release create v0.1.0 dist/mode_switcher.exe --notes "Adds hardcoded foreground-app mode switcher."
   ```
   If you don’t use `gh`, create a release on GitHub’s web UI and drag-drop the exe.
3) Keep `dist/` out of source control (see `.gitignore`).

## Quick demo recipe (for judges)
On the GPU machine (your laptop):
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\install.ps1      # sets up venv and Task Scheduler for backend/sender
# or run manually in two terminals:
# .venv\Scripts\activate; python backend.py
# .venv\Scripts\activate; python gpu_sender.py
```
Find your local IP (e.g., `ipconfig` → 192.168.x.x). Share a link to your hosted frontend (or open locally) with the backend param:
```
https://<your-vercel-site>.vercel.app/?api=http://192.168.x.x:5000
```
That URL will show live GPU/CPU metrics from the machine running `gpu_sender.py`. Each participant can do the same on their PC by running `gpu_sender.py` pointing to your backend, then opening the URL with their backend host.

## Run (local, manual)
In one terminal (backend API):
```bash
.venv\Scripts\activate
python backend.py
```

In another terminal (GPU metrics sender):
```bash
.venv\Scripts\activate
python gpu_sender.py
```

Then open `dashboard.html` in your browser. Real‑time cards and charts should start updating within a few seconds.

## Autostart (Task Scheduler)
Create two actions on “At log on”:
1) `python backend.py` (Start in: repo folder, window hidden)
2) `python gpu_sender.py` (Start in: repo folder, window hidden)

If you use the mode switcher, add a third action for `mode_switcher.exe` (see below).

## Remote / different host
- Set `SERVER_URL` in `gpu_sender.py` to `http://your-server:5000/upload`.
- Allow inbound TCP 5000 on the backend host.
- `dashboard.html` can be served as static content anywhere that can reach the backend (CORS is already open).

## Optional: Hard‑coded mode switcher
- File: `mode_switcher.py`
- Build one-file exe (optional): `pyinstaller --onefile mode_switcher.py`
- Configure process buckets and mode commands at the top of the file.

## Troubleshooting
- No data? Check that `backend.py` is listening on 127.0.0.1:5000 and that `gpu_sender.py` prints or logs posts.
- Ensure NVIDIA drivers are installed; `pynvml` needs NVML.
- Ports in use: change `SERVER_URL` and `app.run(port=...)` if 5000 is occupied.

## Repository contents (key files)
- `backend.py` — Flask API storing and serving metrics
- `gpu_sender.py` — collects GPU/CPU/VRAM/temperature via NVML + psutil
- `dashboard.html`, `app.js`, `styles.css` — static frontend
- `mode_switcher.py` — optional foreground-app based mode toggler
