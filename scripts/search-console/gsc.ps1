param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]] $GscArguments
)

$ErrorActionPreference = 'Stop'
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$python = Join-Path $repoRoot '.venv-gsc\Scripts\python.exe'
$requirements = Join-Path $PSScriptRoot 'requirements.txt'
$program = Join-Path $PSScriptRoot 'gsc.py'

if (-not (Test-Path -LiteralPath $python)) {
    Write-Host 'Creating the local Search Console Python environment...'
    Push-Location $repoRoot
    try {
        python -m venv .venv-gsc
        if ($LASTEXITCODE -ne 0) { throw 'Python virtual environment creation failed.' }
        & $python -m pip install -r $requirements
        if ($LASTEXITCODE -ne 0) { throw 'Search Console package installation failed.' }
    }
    finally {
        Pop-Location
    }
}

& $python $program @GscArguments
exit $LASTEXITCODE
