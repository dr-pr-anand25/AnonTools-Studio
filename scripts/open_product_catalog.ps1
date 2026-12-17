param([switch]$Silent)

$RepoDir = Split-Path -Parent $PSScriptRoot
$Cfg = Get-Content (Join-Path $RepoDir "monetization_config.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$BaseUrl = "https://dr-pr-anand25.github.io/AnonTools-Studio"

$PrefixMap = @{
    "01" = "fitness"
    "02" = "business_ai"
    "03" = "open_source_playbook"
    "04" = "yt_archiver"
    "05" = "syllabus_factory"
    "06" = "parent_notifier"
    "07" = "daily_briefing"
    "08" = "niche_engine"
    "09" = "tool_kit_09"
    "10" = "tool_kit_10"
    "11" = "tool_kit_11"
    "12" = "web_syllabus_factory"
    "13" = "nptel_exam_factory"
    "14" = "syllabus_reveal_pptx_studio"
    "15" = "DDC_NSR_Calculator"
}

$MvpFolders = Get-ChildItem -Path $RepoDir -Directory -Filter "mvp_*" | Sort-Object Name
$Rows = @()
$Idx = 1

foreach ($Dir in $MvpFolders) {
    $Slug = $Dir.Name
    $IndexFile = Join-Path $Dir.FullName "index.html"
    $HtmlRaw = if (Test-Path $IndexFile) { Get-Content $IndexFile -Raw -Encoding UTF8 } else { "" }

    $PageTitle = if ($HtmlRaw -match '<title>(.*?)</title>') { $Matches[1].Trim() } else { $Slug }
    $Url = "$BaseUrl/$Slug/"

    # Resolve exact product key from monetization_config.json
    $Key = $null
    foreach ($Prop in $Cfg.products.PSObject.Properties) {
        if ($Prop.Value.mvp_folder -eq $Slug) { $Key = $Prop.Name; break }
    }
    if (-not $Key -and $HtmlRaw -match 'PRODUCT_KEY\s*=\s*["'']([^"'']+)["'']') {
        $Candidate = $Matches[1].Trim()
        if ($Cfg.products.PSObject.Properties.Name -contains $Candidate) { $Key = $Candidate }
    }
    if (-not $Key -and $Slug -match '^mvp_(\d{2})_') {
        $NumPrefix = $Matches[1]
        if ($PrefixMap.ContainsKey($NumPrefix)) { $Key = $PrefixMap[$NumPrefix] }
    }
    if (-not $Key) { $Key = "default" }

    $Prod = $Cfg.products.$Key
    $ProdName = if ($Prod) { $Prod.title } else { "Default Pro Toolkit" }
    $RawUsd = if ($Prod) { "$($Prod.usd_price)".Trim() } else { '$19' }
    $UsdFormatted = if ($RawUsd -match '^\$') { $RawUsd } elseif ($RawUsd) { "`$$RawUsd" } else { '$19' }
    $InrFormatted = if ($Prod -and $Prod.inr_price) { "$($Prod.inr_price)".Trim() } else { '₹1,752' }
    $PriceTag = "$UsdFormatted / $InrFormatted"

    $DodoReady = ($Prod -and $Prod.dodo_checkout_url -match '/buy/pdt_')
    $RzpReady  = ($Prod -and $Prod.razorpay_checkout_url -match 'rzp\.io|pages\.razorpay\.com/.+')
    $StatusHtml = ""
    $StatusHtml += if ($DodoReady) { '<span class="badge ok">Dodo Live</span> ' } else { '<span class="badge warn">Dodo Pending</span> ' }
    $StatusHtml += if ($RzpReady)  { '<span class="badge ok">Razorpay Live</span>' } else { '<span class="badge warn">Razorpay Pending</span>' }

    $Num = "{0:D2}" -f $Idx
    $Rows += "<tr><td>$Num</td><td><strong>$PageTitle</strong><br><small style=`"color:#64748b`">$Slug</small></td><td>$ProdName</td><td><strong>$PriceTag</strong></td><td><a href=`"$Url`" target=`"_blank`">$Url</a></td><td>$StatusHtml</td></tr>"
    $Idx++
}

$OutHtml = @"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>AnonTools Studio — Live Product &amp; Calculator Catalog</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; max-width: 1120px; margin: 36px auto; padding: 0 20px; background: #f8fafc; color: #0f172a; }
    .header { background: #0f172a; color: #fff; padding: 22px 26px; border-radius: 12px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; }
    .header h1 { margin: 0; font-size: 1.35rem; }
    .header span { font-size: 0.85rem; color: #cbd5e1; }
    table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 10px; overflow: hidden; box-shadow: 0 4px 14px rgba(0,0,0,0.05); }
    th, td { padding: 13px 15px; border-bottom: 1px solid #e2e8f0; text-align: left; font-size: 0.9rem; vertical-align: middle; }
    th { background: #f1f5f9; font-weight: 700; color: #1e293b; }
    tr:hover { background: #f8fafc; }
    a { color: #2563eb; text-decoration: none; font-weight: 600; word-break: break-all; }
    a:hover { text-decoration: underline; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 5px; font-size: 0.76rem; font-weight: 700; }
    .ok { background: #dcfce7; color: #166534; }
    .warn { background: #fef3c7; color: #92400e; }
  </style>
</head>
<body>
  <div class="header">
    <div><h1>AnonTools Studio — Master Product &amp; Calculator Directory</h1><span>Auto-updated from local repository &amp; monetization_config.json</span></div>
    <span>Generated: $(Get-Date -Format "dd MMM yyyy, hh:mm tt")</span>
  </div>
  <table>
    <thead><tr><th>#</th><th>Calculator / Page</th><th>Attached ZIP Toolkit</th><th>Price (USD / INR)</th><th>Live Public URL</th><th>Checkout Status</th></tr></thead>
    <tbody>
$($Rows -join "`n")
    </tbody>
  </table>
</body>
</html>
"@

$OutFile = Join-Path $RepoDir "products_to_sell\_My_Live_Storefront_Catalog.html"
$OutHtml | Set-Content -Path $OutFile -Encoding UTF8
if (-not $Silent) { Start-Process $OutFile }
