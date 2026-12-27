param(
    [int]$Seed = 1,
    [int]$Budget = 200,
    [int]$Epochs = 250,
    [int]$WarmEpochs = 100,
    [string]$TestStart = "2013-01",
    [string]$TestEnd = "2018-12",
    [string]$SaveDir = "",
    [int]$TtaEpochs = 3,
    [double]$TtaLr = 0.00001,
    [int]$TtaAnchorBatch = 128,
    [double]$TtaAnchorW = 10,
    [int]$Shuffle = 0,
    [int]$AnchorOnly = 0,
    [int]$ResetTta = 0,
    [double]$GuardRatio = 0,
    [int]$NoTta = 0,
    [int]$SaveScores = 0,
    [string]$Python = "python"
)
$ErrorActionPreference = "Continue"
$env:CUDA_DEVICE_ORDER = "PCI_BUS_ID"
$env:CUDA_VISIBLE_DEVICES = "0"
$root = Split-Path -Parent $PSScriptRoot
$repo = Join-Path $root '03_代码\active-learning-copy'
if ([string]::IsNullOrWhiteSpace($SaveDir)) {
    $SaveDir = Join-Path $root ("rerun_results\apigraph_seed" + $Seed)
}
New-Item -ItemType Directory -Force -Path $SaveDir | Out-Null

$tag = ""
if ($Shuffle -eq 1) { $tag += "_shuf" }
if ($AnchorOnly -eq 1) { $tag += "_ao" }
if ($ResetTta -eq 1) { $tag += "_rst" }
if ($GuardRatio -gt 0) { $tag += "_g$GuardRatio" }
if ($NoTta -eq 1) { $tag += "_notta" }

$name = "apigraph_tta_seed${Seed}_cnt${Budget}_e${Epochs}_we${WarmEpochs}_ep${TtaEpochs}_lr${TtaLr}_aw${TtaAnchorW}${tag}_test_${TestStart}_${TestEnd}"
$ts = Get-Date -Format "MM.dd-HH.mm.ss"

$ablateArgs = @()
if ($Shuffle -eq 1) { $ablateArgs += '--tta_shuffle_lab' }
if ($AnchorOnly -eq 1) { $ablateArgs += '--tta_anchor_only' }
if ($ResetTta -eq 1) { $ablateArgs += '--tta_reset' }
if ($GuardRatio -gt 0) { $ablateArgs += '--tta_guard_ratio'; $ablateArgs += "$GuardRatio" }
if ($SaveScores -eq 1) { $ablateArgs += '--tta_save_scores' }

$ttaArgs = @()
if ($NoTta -eq 0) {
    $ttaArgs += '--tta_cluster'
    $ttaArgs += '--tta_epochs'; $ttaArgs += "$TtaEpochs"
    $ttaArgs += '--tta_lr'; $ttaArgs += "$TtaLr"
    $ttaArgs += '--tta_anchor_batch'; $ttaArgs += "$TtaAnchorBatch"
    $ttaArgs += '--tta_anchor_w'; $ttaArgs += "$TtaAnchorW"
    $ttaArgs += $ablateArgs
}

Set-Location $repo
& $Python -u relabel.py `
    --data gen_apigraph_drebin `
    --benign_zero `
    --mdate 20230501 `
    --seed $Seed `
    --train_start 2012-01 `
    --train_end 2012-12 `
    --test_start $TestStart `
    --test_end $TestEnd `
    --encoder simple-enc-mlp `
    --classifier simple-enc-mlp `
    --loss_func hi-dist-xent `
    --enc-hidden 512-384-256-128 `
    --mlp-hidden 100-100 `
    --mlp-dropout 0.2 `
    --sampler half `
    --bsize 1024 `
    --optimizer sgd `
    --scheduler step `
    --learning_rate 0.003 `
    --lr_decay_rate 0.95 `
    --lr_decay_epochs "10,500,10" `
    --epochs $Epochs `
    --encoder-retrain `
    --al_optimizer adam `
    --warm_learning_rate 0.00015 `
    --al_epochs $WarmEpochs `
    --xent-lambda 100 `
    --display-interval 180 `
    --al `
    --count $Budget `
    --cluster_cap_select `
    @ttaArgs `
    --reduce none `
    --sample_reduce mean `
    --result "$SaveDir\$name.csv" `
    --log_path "$SaveDir\${name}_$ts.log" *>> "$SaveDir\run.log"
"APIGRAPH DONE exit=$LASTEXITCODE $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Tee-Object -FilePath "$SaveDir\progress.txt" -Append
