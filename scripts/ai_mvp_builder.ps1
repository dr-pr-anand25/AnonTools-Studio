$ErrorActionPreference = "Stop"
$RepoDir = Split-Path -Parent $PSScriptRoot
$RoadmapPath = Join-Path $RepoDir "IDEAS_ROADMAP.md"

$Lines = Get-Content -Path $RoadmapPath -Encoding UTF8
$TargetIdx = -1
$IdeaTitle = ""

for ($i = 0; $i -lt $Lines.Count; $i++) {
    if ($Lines[$i] -match '^\s*-\s*\[\s\]\s*(.+)$') {
        $IdeaTitle = $Matches[1].Trim()
        $TargetIdx = $i
        break
    }
}
if ($TargetIdx -lt 0) { Write-Host "No unchecked ideas left." -ForegroundColor Yellow; exit 0 }

$Prompt = @"
Build a single-file, responsive HTML5 + vanilla JS calculator/tool for: "$IdeaTitle".
Requirements:
- Clean modern CSS inside <style>
- Interactive inputs and instant calculation button
- Prominent green CTA button with id="cta-link" linking to "#"
- Fetch "../monetization_config.json" on load and set id="cta-link" href to cfg.products.mvp_02.checkout_url
- Return ONLY valid HTML starting with <!DOCTYPE html> and no markdown fences.
"@

$Html = ""
try {
    $Tags = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -TimeoutSec 3
    $Model = if ($Tags.models.Count -gt 0) { ($Tags.models | Sort-Object size | Select-Object -First 1).name } else { "qwen2.5-coder:7b" }
    Write-Host "Generating tool with Ollama ($Model)..." -ForegroundColor Cyan
    $Body = @{ model = $Model; prompt = $Prompt; stream = $false } | ConvertTo-Json -Depth 4
    $Resp = Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $Body -ContentType "application/json" -TimeoutSec 300
    $Html = $Resp.response
} catch {
    Write-Host "Ollama unavailable; trying LM Studio on localhost:1234..." -ForegroundColor Yellow
    $Body = @{ messages = @(@{ role = "user"; content = $Prompt }); temperature = 0.4 } | ConvertTo-Json -Depth 5
    $Resp = Invoke-RestMethod -Uri "http://localhost:1234/v1/chat/completions" -Method Post -Body $Body -ContentType "application/json" -TimeoutSec 300
    $Html = $Resp.choices[0].message.content
}

$Html = ($Html -replace '^```html\s*|\s*```$', '').Trim()
if ($Html.Length -lt 100) { throw "LLM returned empty or invalid HTML." }

$MaxNum = (Get-ChildItem -Path $RepoDir -Directory -Filter "mvp_*" | ForEach-Object {
    if ($_.Name -match '^mvp_(\d+)') { [int]$Matches[1] }
} | Measure-Object -Maximum).Maximum
$NextNum = ([int]$MaxNum) + 1
$Slug = ($IdeaTitle.ToLower() -replace '[^a-z0-9]+', '_').Trim('_')
if ($Slug.Length -gt 35) { $Slug = $Slug.Substring(0, 35).TrimEnd('_') }

$FolderName = ("mvp_{0:D2}_{1}" -f $NextNum, $Slug)
$OutFolder = Join-Path $RepoDir $FolderName
New-Item -ItemType Directory -Path $OutFolder -Force | Out-Null

$Html = $Html -replace "</body>", "  <script src=`"../assets/checkout.js`"></script>`r`n</body>"; # ETHICAL_PROTOCOL_ENFORCED: Strip distraction backlinks & ensure transparent checkout widget
$Html = $Html -replace '<a[^>]*href="\.\./"[^>]*>.*?</a>', ''
if ($Html -notmatch 'assets/checkout\.js') {
    $Html = $Html -replace '</body>', "  <script src=`"../assets/checkout.js`"></script>`r`n</body>"
}
$Html | Set-Content -Path (Join-Path $OutFolder "index.html") -Encoding UTF8
$Lines[$TargetIdx] = $Lines[$TargetIdx] -replace '\[\s\]', '[x]'
$Lines | Set-Content -Path $RoadmapPath -Encoding UTF8
Write-Host "Created $OutFolder\index.html successfully." -ForegroundColor Green




& "E:\GITHUB\Earn-Money-Online\scripts\open_product_catalog.ps1" -Silent
