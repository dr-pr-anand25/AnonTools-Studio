param(
    [Parameter(Mandatory=$true)][string]$TargetUrl,
    [Parameter(Mandatory=$true)][string]$NewSlug
)

$RepoDir = Split-Path -Parent $PSScriptRoot
$OutPlan = Join-Path $RepoDir "PRODUCT_PLAN.md"

Write-Host "Fetching public surface from $TargetUrl ..." -ForegroundColor Cyan
$Resp = Invoke-WebRequest -Uri $TargetUrl -UseBasicParsing -TimeoutSec 20
$CleanText = ($Resp.Content -replace '<script[^>]*>.*?</script>', ' ' -replace '<style[^>]*>.*?</style>', ' ' -replace '<[^>]+>', ' ' -replace '\s+', ' ').Trim()
if ($CleanText.Length -gt 2200) { $CleanText = $CleanText.Substring(0, 2200) }

$Prompt = @"
Create a concise PRODUCT_PLAN.md for AnonTools Studio micro-tool '$NewSlug' (`$9 USD) inspired ONLY by these public features:
1. Original Product Name & Target Buyer
2. Inputs, Formulas & Outputs
3. 15 Key Features (Free Web Calculator + Offline Paid ZIP)
4. 4 E2E Pytest Test Cases
5. Brand Compliance (0 copied names/logos)

PUBLIC TEXT:
$CleanText
"@

$Model = "qwen2.5-coder:1.5b"
Write-Host "Generating PRODUCT_PLAN.md using $Model (takes ~25-40s on CPU)..." -ForegroundColor Cyan
$Body = @{ model = $Model; prompt = $Prompt; stream = $false; options = @{ num_predict = 800; num_ctx = 2048 } } | ConvertTo-Json -Depth 4
$AiResp = Invoke-RestMethod -Method Post -Uri "http://localhost:11434/api/generate" -Body $Body -ContentType "application/json" -TimeoutSec 300

[System.IO.File]::WriteAllText($OutPlan, $AiResp.response, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Saved $OutPlan!" -ForegroundColor Green
Start-Process $OutPlan