param(
    [ValidateSet('train','holdout','all')][string]$Group = 'train',
    [double]$Time = 20,
    [int]$Jobs = 8,
    [int]$Threads = 2,
    [string[]]$Configs = @('contact','large25','large50'),
    [string]$Output = ''
)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Output) { $Output = Join-Path $taskRoot "runs/largefirst_20261213/$Group" }
$taskArgs = @("$taskRoot/tools/experiment.py", '--solver', "$taskRoot/build/nest_largefirst.exe",
    '--split', "$taskRoot/research/largefirst_split_20261213.json", '--group', $Group, '--time', "$Time",
    '--sheet-size', '6000', '1500', '--jobs', "$Jobs", '--threads', "$Threads", '--output', $Output,
    '--configs') + $Configs
& "$PSScriptRoot/python.ps1" @taskArgs
exit $LASTEXITCODE
