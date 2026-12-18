param([string]$Cxx = '', [switch]$SkipTests, [ValidatePattern('^[A-Za-z0-9_-]+$')][string]$OutputName = 'nest')
$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path -Parent $PSScriptRoot
if (-not $Cxx) {
    $taskFound = Get-Command g++.exe -ErrorAction SilentlyContinue
    if ($taskFound) { $Cxx = $taskFound.Source }
    else {
        $taskParent = Split-Path -Parent $taskRoot
        foreach ($taskBase in @($taskParent, (Split-Path -Parent $taskParent))) {
            $taskCandidate = Join-Path $taskBase 'setup/w64devkit/bin/g++.exe'
            if (Test-Path -LiteralPath $taskCandidate) { $Cxx = $taskCandidate; break }
        }
    }
}
if (-not (Test-Path -LiteralPath $Cxx)) { throw 'Pass -Cxx <path-to-g++.exe> (C++17 compiler required).' }
$taskBuild = Join-Path $taskRoot 'build'
$taskObj = Join-Path $taskBuild 'portable-obj'
Set-Location -LiteralPath $taskRoot
New-Item -ItemType Directory -Force $taskObj | Out-Null
$taskFlags = @('-std=c++17', '-O2', '-pthread', '-D_USE_MATH_DEFINES',
    '-Isolver/src', '-Isolver/third_party/Clipper2/include', '-Isolver/third_party/nlohmann_json')
$taskHeaders = Get-ChildItem "$taskRoot/solver" -Recurse -File | Where-Object Extension -In '.hpp', '.h'
$taskHeaderTime = ($taskHeaders | Sort-Object LastWriteTimeUtc -Descending | Select-Object -First 1).LastWriteTimeUtc
$taskSources = @(Get-ChildItem "$taskRoot/solver/src" -Recurse -Filter *.cpp | Where-Object Name -NE 'main.cpp') +
    @(Get-ChildItem "$taskRoot/solver/third_party/Clipper2/src" -Filter *.cpp)
$taskObjects = @()
foreach ($taskSource in $taskSources) {
    $taskObject = Join-Path $taskObj ($taskSource.BaseName + '.o')
    $taskObjects += $taskObject
    if (-not (Test-Path $taskObject) -or (Get-Item $taskObject).LastWriteTimeUtc -lt $taskSource.LastWriteTimeUtc -or
        (Get-Item $taskObject).LastWriteTimeUtc -lt $taskHeaderTime) {
        Write-Host "Compiling $($taskSource.Name)"
        $taskRelativeSource = [IO.Path]::GetRelativePath($taskRoot, $taskSource.FullName)
        $taskRelativeObject = [IO.Path]::GetRelativePath($taskRoot, $taskObject)
        & $Cxx @taskFlags -c $taskRelativeSource -o $taskRelativeObject
        if ($LASTEXITCODE) { throw "Compilation failed: $($taskSource.Name)" }
    }
}
$taskRelativeObjects = @($taskObjects | ForEach-Object { [IO.Path]::GetRelativePath($taskRoot, $_) })
& $Cxx @taskFlags solver/src/main.cpp @taskRelativeObjects -o "build/$OutputName.exe"
if ($LASTEXITCODE) { throw 'Linking nest failed' }
if (-not $SkipTests) {
    $taskRootDefine = '-DNEST_ROOT="."'
    & $Cxx @taskFlags $taskRootDefine solver/tests/test_main.cpp @taskRelativeObjects -o build/nest_tests.exe
    if ($LASTEXITCODE) { throw 'Linking nest_tests failed' }
}
$taskPthread = Join-Path (Split-Path -Parent $Cxx) 'libwinpthread-1.dll'
if (Test-Path $taskPthread) { Copy-Item -LiteralPath $taskPthread -Destination $taskBuild -Force }
Write-Host "Built $taskBuild/$OutputName.exe"
