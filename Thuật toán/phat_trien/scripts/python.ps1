# Run repository tooling with the local dependencies, without installing into system Python.
# No param block: forward Python flags such as -m and -o without parameter binding.
# Pass a literal separator in an array, e.g. @('tools/bench.py','--all','--','--threads','4').
$taskForward = @($args)
$taskWorkspace = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$taskPackages = Join-Path $taskWorkspace 'setup/python-packages'
if (-not (Test-Path -LiteralPath $taskPackages)) {
    $taskPackages = Join-Path (Split-Path -Parent $taskWorkspace) 'setup/python-packages'
}
if (Test-Path $taskPackages) { $env:PYTHONPATH = "$taskPackages;$env:PYTHONPATH" }
$taskPython = Get-Command python.exe -ErrorAction SilentlyContinue
if ($taskPython) { & $taskPython.Source @taskForward }
else {
    $taskRuntime = Get-ChildItem 'C:/Program Files/WindowsApps' -Directory -Filter 'OpenAI.CodexPrimaryRuntime*' |
        Sort-Object Name -Descending | Where-Object { Test-Path "$($_.FullName)/dependencies/python/python.exe" } |
        Select-Object -First 1
    if (-not $taskRuntime) { throw 'Python not found. Install Python or add it to PATH.' }
    & "$($taskRuntime.FullName)/dependencies/python/python.exe" @taskForward
}
exit $LASTEXITCODE
