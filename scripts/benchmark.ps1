param([switch]$Smoke,[ValidateSet('dev','test')][string]$Split='test')
Push-Location (Split-Path $PSScriptRoot)
try {
    $options=@('--split',$Split)
    if ($Smoke) {$options+='--smoke'}
    & '.venv/Scripts/python.exe' -m benchmarks.evaluate @options
    if ($LASTEXITCODE) {throw 'Benchmark failed'}
} finally {Pop-Location}
