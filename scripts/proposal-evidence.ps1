# Summarize saved bench CSVs for a proposal. Does not run the solver or revalidate layouts.
[CmdletBinding()]
param(
    [Parameter(Mandatory=$true)][string[]]$RunDirs,
    [Parameter(Mandatory=$true)][string]$OutputPath
)
$ErrorActionPreference = 'Stop'
$inv = [Globalization.CultureInfo]::InvariantCulture
function Number([string]$s) { return [double]::Parse($s, $inv) }
function Hash([string]$path) {
    $h = [Security.Cryptography.SHA256]::Create()
    $f = [IO.File]::OpenRead($path)
    try { return ([BitConverter]::ToString($h.ComputeHash($f))).Replace('-','').ToLowerInvariant() }
    finally { $f.Dispose(); $h.Dispose() }
}
function Fmt([double]$x) { return $x.ToString('F3', $inv) }
if ($RunDirs.Count -lt 2) { throw 'Provide at least two runs; first run is the baseline.' }
$runs = @()
$expected = $null
foreach ($dir in $RunDirs) {
    $path = (Resolve-Path -LiteralPath $dir).Path
    $csv = Join-Path $path 'results.csv'
    $metaPath = Join-Path $path 'meta.json'
    $rows = @(Import-Csv -LiteralPath $csv)
    if ($rows.Count -eq 0) { throw "Empty CSV: $csv" }
    $map = @{}
    foreach ($r in $rows) {
        if (!$r.file -or $map.ContainsKey($r.file)) { throw "Missing/duplicate file in $csv" }
        foreach ($field in @('n','WA','time_s','sheet_area','A_set')) {
            $value = Number $r.$field
            if ([double]::IsNaN($value) -or [double]::IsInfinity($value) -or $value -lt 0) { throw "Invalid $field in $csv" }
        }
        if ($r.valid -notin @('True','False') -or $r.timeout -notin @('True','False')) { throw "Invalid boolean in $csv" }
        $map[$r.file] = $r
    }
    $keys = @($map.Keys | Sort-Object)
    if ($null -eq $expected) { $expected = $keys }
    elseif (@(Compare-Object $expected $keys).Count -ne 0) { throw 'Runs must contain exactly the same files; refusing a silent intersection.' }
    $meta = Get-Content -LiteralPath $metaPath -Raw -Encoding UTF8 | ConvertFrom-Json
    $runs += [pscustomobject]@{Name=(Split-Path $path -Leaf); Path=$path; Rows=$map; CsvHash=(Hash $csv); MetaHash=(Hash $metaPath); Meta=$meta}
}
$lines = [Collections.Generic.List[string]]::new()
$lines.Add('# Evidence from saved benchmark runs')
$lines.Add('')
$lines.Add('Generated from saved CSV/meta files, not a fresh solve or checker run. Validity and timeout columns are reported as recorded. SHA-256 binds these input files, not the solver binary or source revision used in the historical runs.')
$lines.Add('')
$lines.Add('| Run | Files | Total WA (mm²) | Sets | Valid | Timeouts | Max seconds | Better/worse/same vs first |')
$lines.Add('|---|---:|---:|---:|---:|---:|---:|---|')
$base = $runs[0].Rows
foreach ($run in $runs) {
    $wa=0.0; $sets=0; $valid=0; $timeouts=0; $max=0.0; $better=0; $worse=0; $same=0
    foreach ($key in $expected) {
        $r=$run.Rows[$key]; $b=$base[$key]
        if ([math]::Abs((Number $r.sheet_area)-(Number $b.sheet_area)) -gt 0.01 -or [math]::Abs((Number $r.A_set)-(Number $b.A_set)) -gt 0.01) { throw "Input geometry metrics differ for $key" }
        $wa += Number $r.WA; $sets += [int]$r.n
        if ($r.valid -eq 'True') { $valid++ }
        if ($r.timeout -eq 'True') { $timeouts++ }
        $max=[math]::Max($max,(Number $r.time_s))
        $delta=(Number $r.WA)-(Number $b.WA)
        if ($delta -lt -0.01) {$better++} elseif ($delta -gt 0.01) {$worse++} else {$same++}
    }
    $lines.Add("| $($run.Name) | $($expected.Count) | $(Fmt $wa) | $sets | $valid | $timeouts | $(Fmt $max) | $better / $worse / $same |")
}
$lines.Add('')
$lines.Add('## Provenance')
foreach ($run in $runs) {
    $lines.Add('')
    $lines.Add("### $($run.Name)")
    $lines.Add("- Recorded start: $($run.Meta.started)")
    $lines.Add("- Jobs: $($run.Meta.jobs); solver args: $($run.Meta.solver_args -join ' ')")
    $lines.Add("- results.csv SHA-256: ``$($run.CsvHash)``")
    $lines.Add("- meta.json SHA-256: ``$($run.MetaHash)``")
}
$lines.Add('')
$lines.Add('## Interpretation limits')
$lines.Add('A single candidate run and two baseline runs do not establish statistical significance. A fixed biased sample does not establish hidden-test performance. Compare like-for-like builds and time budgets; retain default-off experiments until repeated measurements support a gain.')
[IO.File]::WriteAllLines([IO.Path]::GetFullPath($OutputPath),$lines,[Text.UTF8Encoding]::new($false))
Write-Output "Wrote $OutputPath"