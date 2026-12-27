param(
    [string]$Python = "python",
    [string]$OutRoot = ""
)
$ErrorActionPreference = "Continue"
$base = $PSScriptRoot
$root = Split-Path -Parent $base
if ([string]::IsNullOrWhiteSpace($OutRoot)) {
    $OutRoot = Join-Path $root 'rerun_results'
}
New-Item -ItemType Directory -Force -Path $OutRoot | Out-Null
$log = Join-Path $OutRoot 'queue_final_3seeds.log'
"=== final 3-seed queue start $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File -FilePath $log -Encoding utf8 -Append

foreach ($seed in 1, 2, 3) {
    $sd = Join-Path $OutRoot ("androzoo_final_seed" + $seed)
    & (Join-Path $base 'run_tta_androzoo.ps1') -Seed $seed -SaveDir $sd -ResetTta 1 -GuardRatio 2 -SaveScores 1 -Python $Python
    $e = $LASTEXITCODE
    "AndroZoo final seed$seed exit=$e $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -FilePath $log -Encoding utf8 -Append
}

foreach ($seed in 1, 2, 3) {
    $sd = Join-Path $OutRoot ("apigraph_final_seed" + $seed)
    & (Join-Path $base 'run_tta_apigraph.ps1') -Seed $seed -SaveDir $sd -ResetTta 1 -GuardRatio 2 -SaveScores 1 -Python $Python
    $e = $LASTEXITCODE
    "APIGraph final seed$seed exit=$e $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File -FilePath $log -Encoding utf8 -Append
}

"=== final 3-seed queue finished $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File -FilePath $log -Encoding utf8 -Append
