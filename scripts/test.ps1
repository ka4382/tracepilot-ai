$ErrorActionPreference='Stop'
Push-Location (Split-Path $PSScriptRoot)
try {
    & '.venv/Scripts/ruff.exe' check backend simulator benchmarks mcp_server tests migrations scripts
    if ($LASTEXITCODE) { throw 'Backend lint failed' }
    & '.venv/Scripts/mypy.exe' backend
    if ($LASTEXITCODE) { throw 'Backend type check failed' }
    & '.venv/Scripts/python.exe' -m pytest -q --cov=backend --cov-report=term-missing
    if ($LASTEXITCODE) { throw 'Backend tests failed' }
    Push-Location frontend
    try {
        npm.cmd run lint
        if ($LASTEXITCODE) { throw 'Frontend lint failed' }
        npm.cmd run build
        if ($LASTEXITCODE) { throw 'Frontend build failed' }
        npm.cmd test
        if ($LASTEXITCODE) { throw 'Browser tests failed' }
    } finally { Pop-Location }
} finally { Pop-Location }
