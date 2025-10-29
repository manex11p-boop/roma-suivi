$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$files = Get-ChildItem -Path . -Filter *.py -Recurse | Where-Object { $_.LastWriteTime -gt (Get-Date).AddDays(-7) -and $_.FullName -notlike "*\_backups\*" -and $_.FullName -notlike "*\.venv\*" }
foreach ($file in $files) {
    Copy-Item -Path $file.FullName -Destination "$($file.FullName).BAK_AUTOFIX_$timestamp"
    Write-Output "Backed up $($file.FullName)"
}
