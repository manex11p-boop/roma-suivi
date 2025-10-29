$p = "main_app.py"
$t = Get-Content $p -Raw
# Convert to UTF8 no BOM and normalize newlines
$t = $t -replace "`r`n", "`n"
$enc = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($p, $t, $enc)
