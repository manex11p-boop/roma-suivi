$ErrorActionPreference = "Stop"
# Résout l'interpréteur de la venv si présent
$PY = (& powershell -ExecutionPolicy Bypass -File tools/venv_python.ps1)
& $PY -V

# Méthode 1: compileall (rapide)
& $PY -m compileall -q .

# Méthode 2 fallback: py_compile fichier par fichier (en cas d'échec étrange)
if ($LASTEXITCODE -ne 0) {
  Write-Host "Fallback: py_compile fichier par fichier…" -ForegroundColor Yellow
  Get-ChildItem -Recurse -Filter *.py | ForEach-Object {
    & $PY -c "import py_compile; py_compile.compile(r'$($_.FullName)', doraise=True)"
  }
}
