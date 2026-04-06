"""
Hardcoded foreground-app mode switcher for Windows.

How it works:
- Polls the foreground window every POLL_SECONDS.
- Maps the active process name to a power mode using APP_MODE_MAP.
- Falls back to DEFAULT_MODE, and forces PowerSaving after idle timeout.
- Calls set_mode() only when the target mode changes (with dwell protection).

To actually change power/GPU profile, fill MODE_COMMANDS with your commands
or edit set_mode() to call your dashboard/CLI/SDK.

Turn into an .exe with: pyinstaller --onefile mode_switcher.py
"""

from __future__ import annotations

import ctypes
import logging
import subprocess
import time
from pathlib import Path
from typing import Optional

import psutil

# --- Configuration ---------------------------------------------------------
POLL_SECONDS = 3                # How often to sample the active window.
MIN_DWELL_SECONDS = 8           # Minimum time between mode changes.
IDLE_TO_POWER_SAVING_MIN = 15   # Force PowerSaving after this many idle minutes.
DEFAULT_MODE = "Balanced"

# Hardcoded process name buckets (names without .exe, all lowercase).
APP_MODE_MAP = {
    "High": {
        "eldenring", "gta5", "cyberpunk2077", "valorant", "apex", "cs2",
        "bf2042", "cod", "fortnite", "rdr2", "blender", "premiere",
        "davinciresolve", "afterfx", "maya", "ue4editor", "ue5editor", "unity"
    },
    "Balanced": {
        "chrome", "msedge", "firefox", "steam", "discord", "teams", "slack",
        "obs64", "code", "idea64", "pycharm64", "studio64", "excel",
        "powerpnt", "outlook", "explorer"
    },
    "PowerSaving": {
        "winword", "onenote", "notepad", "notepad++", "sumatrapdf",
        "foxitreader", "todo", "keepass", "calc"
    },
}

# Optional commands to run per mode. Leave as None to just log.
# Example (fill with your powercfg GUIDs or vendor CLI):
# MODE_COMMANDS = {
#     "High": ["powercfg", "/S", "GUID-HIGH"],
#     "Balanced": ["powercfg", "/S", "GUID-BALANCED"],
#     "PowerSaving": ["powercfg", "/S", "GUID-POWER"],
# }
MODE_COMMANDS: dict[str, Optional[list[str]]] = {
    "High": None,
    "Balanced": None,
    "PowerSaving": None,
}

# --- Win32 interop ---------------------------------------------------------
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


def get_idle_seconds() -> float:
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(LASTINPUTINFO)
    if not user32.GetLastInputInfo(ctypes.byref(info)):
        return 0.0
    millis = kernel32.GetTickCount() - info.dwTime
    return millis / 1000.0


def get_foreground_process_name() -> str:
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return "unknown"
    pid = ctypes.c_uint()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    try:
        return psutil.Process(pid.value).name().rsplit(".exe", 1)[0].lower()
    except psutil.Error:
        return "unknown"


# --- Mode logic ------------------------------------------------------------
def classify_mode(proc_name: str, idle_seconds: float) -> str:
    if idle_seconds >= IDLE_TO_POWER_SAVING_MIN * 60:
        return "PowerSaving"
    for mode, names in APP_MODE_MAP.items():
        if proc_name in names:
            return mode
    return DEFAULT_MODE


def set_mode(mode: str) -> None:
    cmd = MODE_COMMANDS.get(mode)
    if not cmd:
        logging.info("Mode -> %s (dry run, no command configured)", mode)
        return
    try:
        subprocess.run(
            cmd,
            check=False,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        logging.info("Mode -> %s (command executed: %s)", mode, " ".join(cmd))
    except Exception as exc:  # noqa: BLE001
        logging.error("Failed to run mode command for %s: %s", mode, exc)


def main() -> None:
    log_path = Path(__file__).with_name("mode_switcher.log")
    logging.basicConfig(
        filename=log_path,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
    )

    last_mode = None
    last_switch = 0.0

    while True:
        proc = get_foreground_process_name()
        idle = get_idle_seconds()
        mode = classify_mode(proc, idle)

        now = time.time()
        if mode != last_mode and (now - last_switch) >= MIN_DWELL_SECONDS:
            set_mode(mode)
            last_mode = mode
            last_switch = now

        time.sleep(POLL_SECONDS)


if __name__ == "__main__":
    main()
