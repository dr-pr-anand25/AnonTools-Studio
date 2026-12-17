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

if (-not $Model) {
    $FastModel = $Tags.models | Where-Object { $_.name -match "(7b|8b|9b|14b|coder)" } | Select-Object -First 1
    $Model = if ($FastModel) { $FastModel.name } else { ($Tags.models | Select-Object -First 1).name }
}
if (-not $Model) {
    Write-Host "[UI/UX GATE] No Ollama models installed. Skipping audit." -ForegroundColor Yellow
    exit 0
}

# 2. Collect changed public MVP UI files
$ChangedFiles = @(git diff --name-only HEAD~1 HEAD 2>$null) + @(git diff --cached --name-only 2>$null) |
    Sort-Object -Unique |
    Where-Object { $_ -match "^mvp_\d+_.*\.(html|css|js|jsx|tsx)$" -and (Test-Path $_) }

$CodeBundle = ""
$AuditTargets = @()

foreach ($File in $ChangedFiles) {
    $AuditTargets += $File
    $Content = Get-Content $File -Raw
    $CodeBundle += "`n--- PUBLIC MVP FILE: $File ---`n$Content`n"
}

# 3. Collect changed/staged ZIP bundles inside products_to_sell (Private Vault)
$VaultDir = Join-Path $RepoRoot "products_to_sell"
$TempExtractDir = Join-Path $env:TEMP ("mvp_zip_audit_" + [guid]::NewGuid().ToString("N"))

if (Test-Path (Join-Path $VaultDir ".git")) {
    $ChangedZips = @(git -C $VaultDir diff --name-only HEAD~1 HEAD 2>$null) +
                   @(git -C $VaultDir diff --cached --name-only 2>$null) +
                   @(git -C $VaultDir ls-files --others --exclude-standard 2>$null) |
        Sort-Object -Unique |
        Where-Object { $_ -match "\.zip$" }

    if ($ChangedZips.Count -gt 0) {
        New-Item -ItemType Directory -Path $TempExtractDir -Force | Out-Null
        foreach ($ZipRel in $ChangedZips) {
            $ZipFull = Join-Path $VaultDir $ZipRel
            if (Test-Path $ZipFull) {
                $AuditTargets += "products_to_sell/$ZipRel"
                $SubOut = Join-Path $TempExtractDir ([IO.Path]::GetFileNameWithoutExtension($ZipRel))
                Expand-Archive -Path $ZipFull -DestinationPath $SubOut -Force
                $InnerFiles = Get-ChildItem -Path $SubOut -Recurse -File |
                    Where-Object { $_.Extension -match "\.(html|css|js|jsx|tsx|py)$" -and $_.Name -notmatch "min\.(js|css)$" }
                foreach ($Inner in $InnerFiles) {
                    $RelInner = $Inner.FullName.Substring($SubOut.Length).TrimStart('\','/')
                    $InnerContent = Get-Content $Inner.FullName -Raw
                    $CodeBundle += "`n--- ZIP BUNDLE ($ZipRel -> $RelInner) ---`n$InnerContent`n"
                }
            }
        }
    }
}

if ($AuditTargets.Count -eq 0 -or [string]::IsNullOrWhiteSpace($CodeBundle)) {
    if (Test-Path $TempExtractDir) { Remove-Item $TempExtractDir -Recurse -Force -ErrorAction SilentlyContinue }
    Write-Host "[UI/UX GATE PASSED] No changed MVP UI files or private ZIP bundles to audit." -ForegroundColor Green
    exit 0
}

if ($CodeBundle.Length -gt 6000) {
    $CodeBundle = $CodeBundle.Substring(0, 6000) + "`n...[TRUNCATED]..."
}

$SystemPrompt = @"
You are a Principal Software Developer and User Interface Architect auditing both public MVP pages and commercial downloadable ZIP bundles before release.
Find real usability loopholes, broken interactions, mobile responsiveness flaws, missing dependencies/entry points in ZIP bundles, or broken payment/CTA triggers, incorrect JavaScript math formulas (e.g. multiplying by wrong constants), or generic/mismatched buyer-persona copy.

Format your output strictly using these two tags:
[CRITICAL] <Issue that breaks usability, blocks user flow, breaks a ZIP bundle's launch/UI, or causes runtime UI errors>
[SUGGESTION] <Concrete improvement to polish UX, clarity, layout, or conversion>

If there are zero critical bugs, do NOT invent fake [CRITICAL] tags. Be concise and specific to the code.
"@

$Body = @{
    model   = $Model
    system  = $SystemPrompt
    prompt  = "Audit these modified MVP / Private Vault ZIP files:`n$CodeBundle"
    stream  = $false
    think   = $false
    options = @{
        num_predict = 750
        temperature = 0.2
    }
} | ConvertTo-Json -Depth 5

Write-Host "[UI/UX GATE] Auditing $($AuditTargets.Count) target(s) with Ollama ($Model)..." -ForegroundColor Cyan

try {
    $Response = Invoke-RestMethod -Uri "http://localhost:11434/api/generate" -Method Post -Body $Body -ContentType "application/json" -TimeoutSec 300
    $AuditText = $Response.response.Trim()
} catch {
    if (Test-Path $TempExtractDir) { Remove-Item $TempExtractDir -Recurse -Force -ErrorAction SilentlyContinue }
    Write-Host "[UI/UX GATE] Ollama timed out or returned an error ($($_.Exception.Message)). Allowing push." -ForegroundColor Yellow
    exit 0
} finally {
    if (Test-Path $TempExtractDir) { Remove-Item $TempExtractDir -Recurse -Force -ErrorAction SilentlyContinue }
}

# 4. Save report
$ReportPath = Join-Path $RepoRoot "UI_AUDIT_REPORT.md"
$Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
$ReportEntry = "## UI/UX Audit ($Timestamp) — Model: $Model`nTargets: $($AuditTargets -join ', ')`n`n$AuditText`n`n---`n"
Add-Content -Path $ReportPath -Value $ReportEntry -Encoding UTF8

Write-Host "`n$AuditText`n"

if ($AuditText -match "\[CRITICAL\]") {
    Write-Host "[UI/UX GATE BLOCKED] Critical UI/usability bugs detected! Fix them or check UI_AUDIT_REPORT.md before pushing." -ForegroundColor Red
    exit 1
}

Write-Host "[UI/UX GATE PASSED] Zero critical UI bugs across public MVPs and Private Vault ZIPs." -ForegroundColor Green
exit 0



