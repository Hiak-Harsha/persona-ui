# Standalone OS-detached launcher for PERSONA UI (survives terminal & Antigravity restarts)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path

function Get-FreePort([int]$StartPort) {
    for ($p = $StartPort; $p -lt ($StartPort + 50); $p++) {
        $listener = $null
        try {
            $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, $p)
            $listener.Start()
            $listener.Stop()
            return $p
        } catch {
            if ($listener) { $listener.Stop() }
        }
    }
    throw "No free port found near $StartPort"
}

$backendPort = Get-FreePort 8020
$frontendPort = Get-FreePort 3020

Set-Content -Path "$root\frontend\.env.local" -Value "NEXT_PUBLIC_API_URL=http://127.0.0.1:$backendPort/api/v1" -Encoding UTF8

# Spawn via Win32_Process so processes are completely detached from parent job object
$backendCmd = "cmd.exe /c cd /d `"$root\backend`" && `"$root\backend\.venv\Scripts\uvicorn.exe`" app.main:app --host 127.0.0.1 --port $backendPort --reload"
$frontendCmd = "cmd.exe /c cd /d `"$root\frontend`" && npm.cmd run dev -- -p $frontendPort"

Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $backendCmd } | Out-Null
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $frontendCmd } | Out-Null

Write-Host "PERSONA UI Backend  -> http://127.0.0.1:$backendPort (Docs: http://127.0.0.1:$backendPort/docs)"
Write-Host "PERSONA UI Frontend -> http://localhost:$frontendPort"
