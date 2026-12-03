$ErrorActionPreference = 'Stop'

& git add -A
if ($LASTEXITCODE -ne 0) { throw "git add failed with exit code $LASTEXITCODE" }

& git diff --cached --quiet
$diffExitCode = $LASTEXITCODE
if ($diffExitCode -eq 1) {
    & git commit -m "UPDATE - CHECKPOINT"
    if ($LASTEXITCODE -ne 0) { throw "git commit failed with exit code $LASTEXITCODE" }
} elseif ($diffExitCode -ne 0) {
    throw "git diff failed with exit code $diffExitCode"
}

& git push origin main
if ($LASTEXITCODE -ne 0) { throw "git push failed with exit code $LASTEXITCODE" }
