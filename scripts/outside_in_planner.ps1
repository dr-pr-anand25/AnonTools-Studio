param(
    [Parameter(Mandatory=$true)][string]$TargetUrl,
    [Parameter(Mandatory=$true)][string]$NewSlug
)

$RepoDir = Split-Path -Parent $PSScriptRoot
$OutPlan = Join-Path $RepoDir "PRODUCT_PLAN.md"

Write-Host "Fetching public surface from $TargetUrl ..." -ForegroundColor Cyan
try {
    $Resp = Invoke-WebRequest -Uri $TargetUrl -UseBasicParsing -TimeoutSec 20
    $CleanText = ($Resp.Content -replace '<script[^>]*>.*?</script>', ' ' -replace '<style[^>]*>.*?</style>', ' ' -replace '<[^>]+>', ' ' -replace '\s+', ' ').Trim()
    if ($CleanText.Length -gt 6000) { $CleanText = $CleanText.Substring(0, 6000) }
} catch {
    throw "Failed to fetch public URL: $_"
}

$Prompt = @"
You are an Outside-In SaaS Product Architect for AnonTools Studio.
Study ONLY the public product text below and create a structured PRODUCT_PLAN.md for an original, legally distinct micro-tool slug '$NewSlug' (priced at `$5-`$19 USD).
Include:
1. Original Product Title & Target Buyer Persona
2. Core Calculator Inputs, Exact Math Formulas & Interactive Outputs
3. 20 Specific Features & Deliverables (Free Web Calculator + Offline Paid ZIP Bundle)
4. 4 Concrete E2E Pytest Verification Cases
5. Legal/Brand Compliance Check (0 copied names/logos)

PUBLIC PAGE TEXT:
$CleanText
"@

# Pick fastest available local Ollama model
$Tags = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 5
$Model = ($Tags.models | Where-Object { $_.name -match '7b|8b|coder' } | Select-Object -First 1 -ExpandProperty name)
if (-not $Model) { $Model = $Tags.models[0].name }

Write-Host "Generating PRODUCT_PLAN.md using local Ollama ($Model)..." -ForegroundColor Cyan
$Body = @{ model = $Model; prompt = $Prompt; stream = $false; options = @{ num_predict = 1800 } } | ConvertTo-Json -Depth 4
$AiResp = Invoke-RestMethod -Method Post -Uri "http://localhost:11434/api/generate" -Body $Body -ContentType "application/json" -TimeoutSec 180

[System.IO.File]::WriteAllText($OutPlan, $AiResp.response, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "Saved $OutPlan! Review and approve before building $NewSlug." -ForegroundColor Green
Start-Process $OutPlan