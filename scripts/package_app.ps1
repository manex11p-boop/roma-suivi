param(
    [string]$Entry = 'main.py',
    [string]$DistFolder = 'dist'
)

if (-not (Get-Command pyinstaller -ErrorAction SilentlyContinue)) {
    Write-Error "PyInstaller doit être installé (pip install pyinstaller)"
    exit 1
}

pyinstaller $Entry --name "ROMA-Suivi" --onefile --noconfirm --clean

Write-Host "Exécutable généré dans $DistFolder"
