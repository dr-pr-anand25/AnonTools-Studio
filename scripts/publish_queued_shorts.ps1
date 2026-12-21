Set-Location "E:\GITHUB\Earn-Money-Online"
python scripts/youtube_uploader.py 13 public
Start-Sleep -Seconds 10
python scripts/youtube_uploader.py 07 public
Unregister-ScheduledTask -TaskName "AnonTools_UploadQueuedShorts" -Confirm:$false -ErrorAction SilentlyContinue
