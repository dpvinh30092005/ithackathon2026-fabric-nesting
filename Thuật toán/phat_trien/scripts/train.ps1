# Offline heuristic experiments. The solver itself never reads saved layouts unless --resume is explicit.
param(
    [ValidateSet('train', 'holdout', 'all')][string]$Group = 'train',
    [double]$Time = 20,
    [int]$Sample = 50,
    [int]$Jobs = 4,
    [int]$Threads = 4,
    [string]$Data = '',
    [string[]]$Configs = @('baseline', 'jitter035', 'jitter070', 'sorted', 'free_rot'),
    [string]$Output = ''
)
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Output) { $Output = Join-Path $taskRoot ("runs/experiment_" + (Get-Date -Format 'yyyyMMdd-HHmmss') + "_$Group") }
$taskArgs = @("$taskRoot/tools/experiment.py", '--group', $Group, '--time', "$Time", '--sample', "$Sample",
    '--sheet-size', '6000', '1500', '--jobs', "$Jobs", '--threads', "$Threads", '--output', $Output, '--configs') + $Configs
if ($Data) { $taskArgs += @('--data', $Data) }
& "$PSScriptRoot/python.ps1" @taskArgs
exit $LASTEXITCODE
