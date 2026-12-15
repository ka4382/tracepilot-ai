$ErrorActionPreference = 'Stop'
$runtime = Join-Path (Split-Path $PSScriptRoot) '.runtime'
$recordPath = Join-Path $runtime 'server.json'
if (!(Test-Path $recordPath)) { Write-Output 'No managed demo server.'; return }
$record = Get-Content -Raw $recordPath | ConvertFrom-Json
$process = Get-Process -Id $record.pid -ErrorAction SilentlyContinue
if ($process -and $process.StartTime.ToUniversalTime().Ticks.ToString() -eq $record.started) {
    [IO.File]::WriteAllText((Join-Path $runtime "stop-$([int]$record.port).flag"), 'stop')
    if (!$process.WaitForExit(15000)) { throw 'Server did not exit within 15 seconds. Inspect server.err.log.' }
}
Remove-Item -LiteralPath $recordPath
Write-Output 'Managed demo server stopped.'
