param([switch]$Silent)
$RepoDir = @('E:\GITHUB\Earn-Money-Online', 'E:\Earn-Money-Online', 'D:\GITHUB\Earn-Money-Online') |
    Where-Object { Test-Path $_ } | Select-Object -First 1
$Cfg = Get-Content -Path (Join-Path $RepoDir "monetization_config.json") -Raw -Encoding UTF8 | ConvertFrom-Json
$BaseUrl = "https://" + "dr-pr-anand25.github.io/" + "Earn-Money-Online/"

$Rows = @()
# Row 0: Central Hub
$Rows += "<tr><td><strong>00</strong></td><td><strong>Central Storefront Hub</strong></td><td>All Calculators &amp; Compliance Pages</td><td>&mdash;</td><td><a href=`"$BaseUrl`" target=`"_blank`">$BaseUrl</a></td><td><span class=`"badge ok`">Live</span></td></tr>"

$Idx = 1
Get-ChildItem -Path $RepoDir -Directory -Filter "mvp_*" | Sort-Object Name | ForEach-Object {
    $Slug = $_.Name
    $Url  = $BaseUrl + $Slug + "/"
    $HtmlFile = Join-Path $_.FullName "index.html"
    $PageTitle = $Slug
    if ((Test-Path $HtmlFile) -and ((Get-Content $HtmlFile -Raw -Encoding UTF8) -match '<title>(.*?)</title>')) {
        $PageTitle = $Matches[1]
    }

    # Map folder to product pricing & checkout status in monetization_config.json
    $Key = "business_ai"
    if ($Slug -match 'gym|fit|calorie|macro|workout') { $Key = "fitness" }
    elseif ($Slug -match 'absentee|parent|school|ivr') { $Key = "parent_notifier" } elseif ($Slug -match 'syllabus|tutor|quiz|prep') { $Key = "syllabus_factory" } elseif ($Slug -match 'youtube|watch|transcript|archiver') { $Key = "yt_archiver" }
    elseif ($Slug -match 'saas|churn|ltv|open|docusign|security') { $Key = "open_source_playbook" }

    $Prod = $Cfg.products.$Key
    $ProdName = if ($Prod) { $Prod.title } else { "Default Pro Toolkit" }
    $PriceTag = if ($Prod) { "$($Prod.usd_price) / $($Prod.inr_price)" } else { "$19 / ₹1,615" }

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




