$base = 'C:\Users\hp\Desktop\SUIVI_clean'
Set-Location $base
$paths = @('.venv','venv','env','backup','romalogistics\.venv','romalogistics\venv')
foreach ($p in $paths) {
    $full = Join-Path $base $p
    if (Test-Path $full) {
        Write-Output "Removing $full"
        Remove-Item -LiteralPath $full -Recurse -Force -ErrorAction SilentlyContinue
    } else {
        Write-Output "$full not found"
    }
}

Get-ChildItem -Path $base -Recurse -Force -Directory -Filter '__pycache__' -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Output "Removing dir: $($_.FullName)"
        Remove-Item -LiteralPath $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
    }

Get-ChildItem -Path $base -Recurse -Force -Include '*.pyc','*.pyo' -File -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Output "Removing file: $($_.FullName)"
        Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
    }

Get-ChildItem -Path $base -Recurse -Force -Include '*.bak','*.zip' -File -ErrorAction SilentlyContinue |
    ForEach-Object {
        Write-Output "Removing backup/zip: $($_.FullName)"
        Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
    }

$db = Join-Path $base 'roma.db'
if (Test-Path $db) {
    Write-Output "Removing $db"
    Remove-Item -LiteralPath $db -Force -ErrorAction SilentlyContinue
} else {
    Write-Output "$db not present"
}
