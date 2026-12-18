param(
    [ValidateSet('train','holdout','all')][string]$Group = 'train',
    [double]$Time = 12,
    [int]$Jobs = 8,
    [int]$Threads = 2,
    [string[]]$Configs = @('contact','large25','large50'),
    [string]$Output = ''
)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Output) { $Output = Join-Path $taskRoot ("runs/multisize_20261213/$Group") }
$taskArgs = @("$taskRoot/tools/experiment.py", '--solver', "$taskRoot/build/nest_largefirst.exe",
    '--data', "$taskRoot/data/generated_multisize", '--split', "$taskRoot/research/multisize_benchmark_split.json",
    '--group', $Group, '--time', "$Time", '--jobs', "$Jobs", '--threads', "$Threads",
    '--output', $Output, '--configs') + $Configs
& "$PSScriptRoot/python.ps1" @taskArgs
exit $LASTEXITCODE
