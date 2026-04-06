import time

import psutil
import requests
from pynvml import (
    NVMLError,
    NVML_TEMPERATURE_GPU,
    nvmlDeviceGetHandleByIndex,
    nvmlDeviceGetMemoryInfo,
    nvmlDeviceGetTemperature,
    nvmlDeviceGetUtilizationRates,
    nvmlInit,
    nvmlShutdown,
)

SERVER_URL = "http://127.0.0.1:5000/upload"
GPU_INDEX = 0
POLL_INTERVAL_SECONDS = 3


def classify_mode(usage: int) -> str:
    if usage > 70:
        return "High (Performance Priority)"
    if usage < 30:
        return "Low (Energy Saving)"
    return "Medium (Balanced)"


def read_gpu_metrics(index: int = GPU_INDEX) -> dict:
    handle = nvmlDeviceGetHandleByIndex(index)
    usage = int(nvmlDeviceGetUtilizationRates(handle).gpu)
    temperature = int(nvmlDeviceGetTemperature(handle, NVML_TEMPERATURE_GPU))
    mem = nvmlDeviceGetMemoryInfo(handle)
    vram_used_gb = round(mem.used / (1024**3), 2)
    vram_total_gb = round(mem.total / (1024**3), 2)
    vram_usage = round((mem.used / mem.total) * 100, 1) if mem.total else 0.0
    cpu_usage = int(psutil.cpu_percent(interval=0.2))
    return {
        "gpu_usage": usage,
        "cpu_usage": cpu_usage,
        "vram_usage": vram_usage,
        "vram_used_gb": vram_used_gb,
        "vram_total_gb": vram_total_gb,
        "temperature": temperature,
        "mode": classify_mode(usage),
        "timestamp": time.time(),
    }


def send_data(data: dict) -> None:
    try:
        response = requests.post(SERVER_URL, json=data, timeout=5)
        response.raise_for_status()
        print(data)
    except requests.RequestException as error:
        print(f"Server not reachable: {error}")


def main() -> None:
    try:
        nvmlInit()
        while True:
            send_data(read_gpu_metrics())
            time.sleep(POLL_INTERVAL_SECONDS)
    except KeyboardInterrupt:
        print("GPU sender stopped.")
    except NVMLError as error:
        print(f"Unable to read NVIDIA GPU data: {error}")
    finally:
        try:
            nvmlShutdown()
        except NVMLError:
            pass


if __name__ == "__main__":
    main()
