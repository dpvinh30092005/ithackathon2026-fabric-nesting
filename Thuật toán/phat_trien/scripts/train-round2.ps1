param(
    [ValidateSet('train','holdout','all')][string]$Group = 'train',
    [double]$Time = 60,
    [string[]]$Configs = @('baseline','contact'),
    [int]$Jobs = 4,
    [int]$Threads = 4,
    [string]$Output = ''
)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Output) { $Output = Join-Path $taskRoot ("runs/round2_" + (Get-Date -Format 'yyyyMMdd-HHmmss') + "_$Group") }
$taskArgs = @("$taskRoot/tools/experiment.py", '--solver', "$taskRoot/build/nest_contact.exe",
    '--split', "$taskRoot/research/round2_split.json", '--group', $Group, '--time', "$Time",
    '--sheet-size', '6000', '1500', '--jobs', "$Jobs", '--threads', "$Threads", '--output', $Output, '--configs') + $Configs
& "$PSScriptRoot/python.ps1" @taskArgs
exit $LASTEXITCODE
