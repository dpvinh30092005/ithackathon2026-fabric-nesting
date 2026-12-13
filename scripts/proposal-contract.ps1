# Executable contract checks for the proposal. Uses the C++ validator, not an independent checker.
[CmdletBinding()]
param([string]$Solver = './build/nest.exe', [string]$OutputDir = './runs/proposal-contract')
$ErrorActionPreference = 'Stop'
$solverPath = (Resolve-Path -LiteralPath $Solver).Path
$root = [IO.Path]::GetFullPath($OutputDir)
if (Test-Path -LiteralPath $root) { throw 'OutputDir must not exist; preserve earlier evidence.' }
[void][IO.Directory]::CreateDirectory($root)
$utf8 = [Text.UTF8Encoding]::new($false)
function SaveJson($path, $obj) { [IO.File]::WriteAllText($path, ($obj | ConvertTo-Json -Depth 30), $utf8) }
function Digest($path) {
    $h=[Security.Cryptography.SHA256]::Create(); $f=[IO.File]::OpenRead($path)
    try { return ([BitConverter]::ToString($h.ComputeHash($f))).Replace('-','').ToLowerInvariant() }
    finally { $f.Dispose(); $h.Dispose() }
}
$cases = @(
    @{name='gap_above_threshold'; valid=$true; sets=1; dx=11.001; missing=$false; deform=$false; outside=$false},
    @{name='gap_below_threshold'; valid=$false; sets=0; dx=10.999; missing=$false; deform=$false; outside=$false},
    @{name='overlap'; valid=$false; sets=0; dx=5; missing=$false; deform=$false; outside=$false},
    @{name='incomplete_set'; valid=$false; sets=0; dx=15; missing=$true; deform=$false; outside=$false},
    @{name='not_rigid'; valid=$false; sets=0; dx=15; missing=$false; deform=$true; outside=$false},
    @{name='out_of_bounds'; valid=$false; sets=0; dx=15; missing=$false; deform=$false; outside=$true}
)
$inputDoc=@{L=30; W=12; pieces=@(@{id='R';quantity=2;vertices=@(@(0,0),@(10,0),@(10,10),@(0,10))})}
$inputPath=Join-Path $root 'input.json'; SaveJson $inputPath $inputDoc
$results=@()
foreach ($c in $cases) {
    $x=1.0; if ($c.outside) {$x=-1.0}
    $edge=$x+10.0; if ($c.deform) {$edge+=0.25}
    $pieces=@(@{set_id=1;piece_id='R';vertices=@(@($x,1),@($edge,1),@(($x+10),11),@($x,11))})
    if (!$c.missing) { $q=1.0+$c.dx; $pieces+=@{set_id=1;piece_id='R';vertices=@(@($q,1),@(($q+10),1),@(($q+10),11),@($q,11))} }
    $layout=Join-Path $root ($c.name+'.json'); SaveJson $layout @{placements=$pieces}
    $reportPath=Join-Path $root ($c.name+'.report.json')
    $text=& $solverPath --validate $inputPath $layout 2> (Join-Path $root ($c.name+'.stderr.log'))
    $rc=$LASTEXITCODE
    [IO.File]::WriteAllText($reportPath,($text -join "`n"),$utf8)
    $report=($text -join "`n") | ConvertFrom-Json
    $expectedExit=1; if ($c.valid) {$expectedExit=0}
    $ok=($rc -eq $expectedExit -and $report.valid -eq $c.valid -and $report.n -eq $c.sets)
    $results+=@{case=$c.name;passed=$ok;input_layout_sha256=(Digest $layout);expected_valid=$c.valid;actual_valid=$report.valid;exit=$rc;report_sha256=(Digest $reportPath)}
}
# Small real solve: budgeted run must produce at least one complete set, then revalidate its output.
$solveOut=Join-Path $root 'solve.json'
$watch=[Diagnostics.Stopwatch]::StartNew()
$ErrorActionPreference = 'Continue' # Windows PowerShell treats native stderr as ErrorRecord.
& $solverPath $inputPath $solveOut --time 2 --threads 1 --seed 7 1> (Join-Path $root 'solve.stdout.log') 2> (Join-Path $root 'solve.stderr.log')
$solveExit=$LASTEXITCODE; $watch.Stop()
$ErrorActionPreference = 'Stop'
$text=& $solverPath --validate $inputPath $solveOut 2> (Join-Path $root 'solve.validate.stderr.log')
$validateExit=$LASTEXITCODE
[IO.File]::WriteAllText((Join-Path $root 'solve.report.json'),($text -join "`n"),$utf8)
$rep=($text -join "`n") | ConvertFrom-Json
$results+=@{case='real_solve_complete_set';passed=($solveExit -eq 0 -and $validateExit -eq 0 -and $rep.valid -and $rep.n -ge 1);n=$rep.n;wall_seconds=$watch.Elapsed.TotalSeconds;layout_sha256=(Digest $solveOut)}
$failed=@($results | Where-Object {!$_.passed}).Count
SaveJson (Join-Path $root 'summary.json') @{created=[DateTime]::UtcNow.ToString('o');solver_sha256=(Digest $solverPath);script_sha256=(Digest $PSCommandPath);input_sha256=(Digest $inputPath);source_revision=((& git rev-parse HEAD) -join '');working_tree_dirty=([bool]((& git status --porcelain) -join ''));cases=$results;failed=$failed;limitation='C++ validator self-check on controlled fixtures, not independent Python checker, not general correctness or performance proof.'}
$results | ForEach-Object { Write-Output ("{0}: {1}" -f $_.case,$_.passed) }
if ($failed -gt 0) { throw "$failed contract check(s) failed; see $root" }
Write-Output "All $($results.Count) contract checks passed. Evidence: $root"