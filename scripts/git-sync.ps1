$ErrorActionPreference = 'Stop'

$repositoryRoot = if ($PSScriptRoot) {
    (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..')).Path
} else {
    $gitRoot = & git rev-parse --show-toplevel
    if ($LASTEXITCODE -ne 0 -or -not $gitRoot) {
        throw 'git-sync.ps1 must be run from inside a Git working tree.'
    }
    (Resolve-Path -LiteralPath $gitRoot).Path
}

$pushScriptPath = Join-Path $repositoryRoot 'scripts\push-git.ps1'
if (-not (Test-Path -LiteralPath $pushScriptPath -PathType Leaf)) {
    throw "Could not find push-git.ps1 at '$pushScriptPath'."
}

Push-Location -LiteralPath $repositoryRoot
try {
    & git fetch --all
    if ($LASTEXITCODE -ne 0) { throw "git fetch failed with exit code $LASTEXITCODE" }

    & git pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw "git pull failed with exit code $LASTEXITCODE" }

    & $pushScriptPath
    if ($LASTEXITCODE -ne 0) { throw "push-git.ps1 failed with exit code $LASTEXITCODE" }
} finally {
    Pop-Location
}
