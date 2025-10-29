$files = Get-ChildItem -Path . -Filter *.py -Recurse | Where-Object { $_.FullName -notlike "*\_backups\*" -and $_.FullName -notlike "*\.venv\*" }
$encodingLine = "# -*- coding: utf-8 -*-"

foreach ($file in $files) {
    $content = Get-Content $file.FullName -Raw
    if ($content -notlike "$encodingLine*") {
        Set-Content -Path $file.FullName -Value "$encodingLine`n$content" -Encoding utf8
        Write-Output "Added UTF-8 header to $($file.FullName)"
    }
}
