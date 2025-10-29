$p = ".\.venv\Scripts\python.exe"
if (-Not (Test-Path $p)) { $p = "python" }
Write-Output $p
