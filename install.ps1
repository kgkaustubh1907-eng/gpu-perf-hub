<#
Installs GPU Dashboard locally and registers logon tasks.

What it does:
- Creates a Python venv (.venv) if missing
- Installs requirements.txt
- Writes helper launch scripts (run_backend.ps1, run_sender.ps1, run_mode_switcher.ps1)
- Registers Task Scheduler entries to auto-start backend and sender at user logon
  (adds mode switcher task only if mode_switcher.py or mode_switcher.exe is present)

Usage (PowerShell):
  Set-ExecutionPolicy -Scope Process Bypass
  .\install.ps1
#>

$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
Set-Location $repoRoot

function Ensure-Venv {
    $venv = Join-Path $repoRoot ".venv"
    if (-not (Test-Path $venv)) {
        Write-Host "Creating virtualenv..."
        python -m venv $venv
    }

    $py = Join-Path $venv "Scripts\python.exe"
    $pip = Join-Path $venv "Scripts\pip.exe"

    Write-Host "Upgrading pip..."
    & $py -m pip install --upgrade pip

    Write-Host "Installing requirements..."
    & $pip install -r (Join-Path $repoRoot "requirements.txt")

    return @{ Py = $py; Pip = $pip }
}

function Write-LauncherScripts($pyPath) {
    $commonHeader = @"
Set-Location "$repoRoot"
$env:PYTHONPATH = "$repoRoot"
"@

    $backendLauncher = @"
$commonHeader
& "$pyPath" backend.py
"@
    Set-Content -Path (Join-Path $repoRoot "run_backend.ps1") -Value $backendLauncher -Encoding ASCII

    $senderLauncher = @"
$commonHeader
& "$pyPath" gpu_sender.py
"@
    Set-Content -Path (Join-Path $repoRoot "run_sender.ps1") -Value $senderLauncher -Encoding ASCII

    if (Test-Path (Join-Path $repoRoot "mode_switcher.exe") -or Test-Path (Join-Path $repoRoot "mode_switcher.py")) {
        $modeCmd = if (Test-Path (Join-Path $repoRoot "mode_switcher.exe")) {
            'mode_switcher.exe'
        } else {
            "`"$pyPath`" mode_switcher.py"
        }
        $modeLauncher = @"
$commonHeader
& $modeCmd
"@
        Set-Content -Path (Join-Path $repoRoot "run_mode_switcher.ps1") -Value $modeLauncher -Encoding ASCII
    }
}

function Register-Task($name, $script) {
    $taskPath = Join-Path $repoRoot $script
    $action = "powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File `"$taskPath`""
    Write-Host "Registering task '$name' -> $script"
    schtasks /Create /F /SC ONLOGON /TN $name /TR $action /RL LIMITED | Out-Null
}

try {
    $venv = Ensure-Venv
    Write-LauncherScripts $venv.Py

    Register-Task "GPU Dashboard Backend" "run_backend.ps1"
    Register-Task "GPU Dashboard Sender" "run_sender.ps1"

    if (Test-Path (Join-Path $repoRoot "run_mode_switcher.ps1")) {
        Register-Task "GPU Dashboard Mode Switcher" "run_mode_switcher.ps1"
    } else {
        Write-Host "Mode switcher not found; skipping task."
    }

    Write-Host "Done. Reboot or log off/on to auto-start, or run the scripts directly."
} catch {
    Write-Error $_
    exit 1
}
