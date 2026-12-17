param(
    [string]$Model = ""
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $RepoRoot

# 1. Check if Ollama is running
try {
    $Tags = Invoke-RestMethod -Uri "http://localhost:11434/api/tags" -Method Get -TimeoutSec 3
} catch {
    Write-Host "[UI/UX GATE] Ollama not running on localhost:11434. Skipping audit." -ForegroundColor Yellow
    exit 0
}

# Prefer a fast 7B-14B coder/instruct model if available, else fall back to first installed model
if (-not $Model) {
    $FastModel = $Tags.models | Where-Object { $_.name -match "(7b|8b|9b|14b|coder)" } | Select-Object -First 1
    if ($FastModel) {
        $Model = $FastModel.name
    } else {
        $Model = ($Tags.models | Select-Object -First 1).name
    }
}
if (-not $Model) {
    Write-Host "[UI/UX GATE] No Ollama models installed. Skipping audit." -ForegroundColor Yellow
    exit 0
}

# 2. Find changed UI files in mvp_XX_* folders (staged, unstaged, or last commit)
$ChangedFiles = @(git diff --name-only HEAD~1 HEAD 2>$null) + @(git diff --cached --name-only 2>$null) |
    Sort-Object -Unique |
    Where-Object { $_ -match "^mvp_\d+_.*\.(html|css|js|jsx|tsx)$" -and (Test-Path $_) }

if ($ChangedFiles.Count -eq 0) {
    Write-Host "[UI/UX GATE PASSED] No changed MVP UI files to audit." -ForegroundColor Green
    exit 0
}

# 3. Bundle code snippet (capped at 10,000 chars for fast local inference)
$CodeBundle = ""
foreach ($File in $ChangedFiles) {
    $Content = Get-Content $File -Raw
    $CodeBundle += "`n--- FILE: $File ---`n$Content`n"
}
if ($CodeBundle.Length -gt 10000) {
    $CodeBundle = $CodeBundle.Substring(0, 10000) + "`n...[TRUNCATED]..."
}

$SystemPrompt = @"
You are a Principal Software Developer and User Interface Architect auditing a commercial MVP before release.
Find real usability loopholes, broken interactions, mobile responsiveness flaws, unclear user flows, or missing payment/CTA triggers.

Format your output strictly using these two tags:
[CRITICAL] <Issue that breaks usability, blocks user flow, hides/breaks payment CTAs, or causes runtime UI errors>
[SUGGESTION] <Concrete improvement to polish UX, clarity, layout, or conversion>

If there are zero critical bugs, do NOT invent fake [CRITICAL] tags. Be concise and specific to the code.
"@

$Body = @{
    model   = $Model
    system  = $SystemPrompt
    prompt  = "Audit these modified MVP files:`n$CodeBundle"
    stream  = $false
    think   = $false
    options = @{
        num_predict = 700
        temperature = 0.2
    }
} | ConvertTo-Json -Depth 5

Write-Host "[UI/UX GATE] Auditing $($ChangedFiles.Count) file(s) with Ollama ($Model)..." -ForegroundColor Cyan

try {
    $Response = Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $Body -ContentType "application/json" -TimeoutSec 300
    $AuditText = $Response.response.Trim()
} catch {
    Write-Host "[UI/UX GATE] Ollama timed out or returned an error ($($_.Exception.Message)). Allowing push." -ForegroundColor Yellow
    exit 0
}

# 4. Save report
$ReportPath = Join-Path $RepoRoot "UI_AUDIT_REPORT.md"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$ReportEntry = "## UI/UX Audit ($Timestamp) — Model: $Model`nFiles: $($ChangedFiles -join ', ')`n`n$AuditText`n`n---`n"
Add-Content -Path $ReportPath -Value $ReportEntry -Encoding UTF8

Write-Host "`n$AuditText`n"

# 5. Block push if [CRITICAL] found
if ($AuditText -match "\[CRITICAL\]") {
    Write-Host "[UI/UX GATE BLOCKED] Critical UI/usability bugs detected! Fix them or check UI_AUDIT_REPORT.md before pushing." -ForegroundColor Red
    exit 1
}

Write-Host "[UI/UX GATE PASSED] Zero critical UI bugs. Suggestions logged to UI_AUDIT_REPORT.md." -ForegroundColor Green
exit 0
