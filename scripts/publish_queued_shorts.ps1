$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

$PromoDir = Join-Path $RepoRoot "promo_kits"
$StateFile = Join-Path $PromoDir "published_shorts.json"
$LogFile   = Join-Path $PromoDir "autopilot_upload.log"
$Ts        = Get-Date -Format "yyyy-MM-dd HH:mm:ss"

if (-not (Test-Path $PromoDir)) {
    Add-Content -Path $LogFile -Value "[$Ts] WARN: promo_kits folder not found."
    exit 0
}

$Published = @()
if (Test-Path $StateFile) {
    $Raw = Get-Content $StateFile -Raw | ConvertFrom-Json
    if ($Raw) { $Published = @($Raw) }
}

# Find all numbered promo kits (e.g. 07, 13, 14...) not yet in published_shorts.json
$Queued = Get-ChildItem -Path $PromoDir -Directory | ForEach-Object {
    if ($_.Name -match '(\d{2})') { $Matches[1] }
} | Sort-Object -Unique | Where-Object { $Published -notcontains $_ }

if ($Queued.Count -eq 0) {
    Add-Content -Path $LogFile -Value "[$Ts] IDLE: All queued promo_kits are already published ($($Published -join ', '))."
    exit 0
}

$NextId = $Queued | Select-Object -First 1
Add-Content -Path $LogFile -Value "[$Ts] UPLOADING: Promo Kit #$NextId..."
python scripts/youtube_uploader.py $NextId public 2>&1 | Tee-Object -FilePath $LogFile -Append

if ($LASTEXITCODE -eq 0) {
    $Published += $NextId
    $Published | ConvertTo-Json | Set-Content -Path $StateFile -Encoding UTF8
    Add-Content -Path $LogFile -Value "[$Ts] SUCCESS: Published Promo Kit #$NextId."
} else {
    Add-Content -Path $LogFile -Value "[$Ts] ERROR: Upload failed for Promo Kit #$NextId (exit $LASTEXITCODE)."
}