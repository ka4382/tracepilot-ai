param([ValidateRange(1024,65535)][int]$Port = 8000)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$runtime = Join-Path $root '.runtime'
[IO.Directory]::CreateDirectory($runtime) | Out-Null
$recordPath = Join-Path $runtime 'server.json'
if (Test-Path $recordPath) {
    $record = Get-Content -Raw $recordPath | ConvertFrom-Json
    $existing = Get-Process -Id $record.pid -ErrorAction SilentlyContinue
    if ($existing -and $existing.StartTime.ToUniversalTime().Ticks.ToString() -eq $record.started) {
        Write-Output "TracePilot is running at http://127.0.0.1:$($record.port)"
        return
    }
}
if (!(Test-Path (Join-Path $root 'frontend/out/index.html'))) { throw 'Run scripts/setup.ps1 to build the dashboard.' }
# Use a module entry point so the saved PID owns the server even on Windows.
$env:TRACEPILOT_LOCAL_PORT = $Port
$python = Join-Path $root '.venv/Scripts/python.exe'
$process = Start-Process -FilePath $python -ArgumentList @('-m','scripts.serve') -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $runtime 'server.out.log') -RedirectStandardError (Join-Path $runtime 'server.err.log')
for ($attempt=0; $attempt -lt 80; $attempt++) {
    Start-Sleep -Milliseconds 250
    $process.Refresh()
    if ($process.HasExited) { throw "Server exited. See $runtime/server.err.log" }
    try {
        $status = Invoke-RestMethod "http://127.0.0.1:$Port/ready" -TimeoutSec 2
        if ($status.status -eq 'ready') {
            @{pid=$process.Id; started=$process.StartTime.ToUniversalTime().Ticks.ToString(); port=$Port} | ConvertTo-Json | Set-Content -LiteralPath $recordPath
            Write-Output "TracePilot is ready at http://127.0.0.1:$Port"
            return
        }
    } catch [System.Net.WebException] { continue }
}
throw 'Startup timed out. Inspect .runtime/server.err.log.'
