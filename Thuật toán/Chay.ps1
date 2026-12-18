param(
    [Parameter(Mandatory=$true)][string]$InputJson,
    [Parameter(Mandatory=$true)][string]$OutputJson,
    [ValidateRange(0.05,120)][double]$Time = 120,
    [ValidateRange(1,16)][int]$Threads = 16,
    [long]$Seed = 1,
    [switch]$Resume
)
$ErrorActionPreference = 'Stop'
$taskProject = Join-Path $PSScriptRoot 'phat_trien'
$taskInput = (Resolve-Path -LiteralPath $InputJson).Path
$taskProblem = Get-Content -LiteralPath $taskInput -Raw -Encoding UTF8 | ConvertFrom-Json
if ($taskProblem.L -ne 6000 -or $taskProblem.W -ne 1500) {
    throw 'Fabric size differs from the original leader dataset (6000 x 1500 mm). Input has not been changed.'
}
$taskOutput = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputJson)
$taskOutputParent = Split-Path -Parent $taskOutput
New-Item -ItemType Directory -Force -Path $taskOutputParent | Out-Null
$taskFlags = @($taskInput, $taskOutput, '--time', "$Time", '--threads', "$Threads", '--seed', "$Seed",
    '--variants', '32', '--param', 'startSort=1', '--param', 'contactSamples=2')
if ($Resume) { $taskFlags += '--resume' }
& "$taskProject/build/nest_contact.exe" @taskFlags
if ($LASTEXITCODE) { throw "Solver failed with exit code $LASTEXITCODE" }
& "$taskProject/scripts/python.ps1" "$taskProject/tools/checker.py" $taskInput $taskOutput
if ($LASTEXITCODE) { throw 'Output did not pass the checker' }
