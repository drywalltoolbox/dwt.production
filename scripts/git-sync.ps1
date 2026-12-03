$ErrorActionPreference = 'Stop'

& git fetch --all
if ($LASTEXITCODE -ne 0) { throw "git fetch failed with exit code $LASTEXITCODE" }

& git pull --ff-only origin main
if ($LASTEXITCODE -ne 0) { throw "git pull failed with exit code $LASTEXITCODE" }

& pwsh -NoProfile -File (Join-Path $PSScriptRoot 'push-git.ps1')
if ($LASTEXITCODE -ne 0) { throw "push-git.ps1 failed with exit code $LASTEXITCODE" }
