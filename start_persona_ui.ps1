# Standalone launcher for PERSONA UI (survives Antigravity session restarts)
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

Start-Process -FilePath "$root\backend\.venv\Scripts\uvicorn.exe" `
    -ArgumentList "app.main:app --host 127.0.0.1 --port $backendPort --reload" `
    -WorkingDirectory "$root\backend" `
    -WindowStyle Minimized

Start-Process -FilePath "npm.cmd" `
    -ArgumentList "run dev -- -p $frontendPort" `
    -WorkingDirectory "$root\frontend" `
    -WindowStyle Minimized

Write-Host "PERSONA UI Backend  -> http://127.0.0.1:$backendPort (Docs: http://127.0.0.1:$backendPort/docs)"
Write-Host "PERSONA UI Frontend -> http://localhost:$frontendPort"
