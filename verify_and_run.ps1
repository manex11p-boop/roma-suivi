
param(
  [string]$Root = ".",
  [switch]$SkipTests
)

$ErrorActionPreference = "Stop"
$rootPath = Resolve-Path $Root
Set-Location $rootPath

function Log([string]$msg) {
  $ts = (Get-Date).ToString("s")
  Write-Host "[$ts] $msg"
}
function Warn([string]$msg) {
  Write-Warning $msg
}
function Die([string]$msg, [int]$code=1) {
  Write-Error $msg
  exit $code
}

# --- 1) Python / venv -----------------------------------------------------
Log "Recherche de l'environnement Python..."
$pyCmd = ""
try {
  $ver = & py -3 -V 2>$null
  if ($LASTEXITCODE -eq 0) { $pyCmd = "py -3" }
} catch {}
if (-not $pyCmd) {
  try { $ver = & python -V 2>$null; if ($LASTEXITCODE -eq 0) { $pyCmd = "python" } } catch {}
}
if (-not $pyCmd) { Die "Python 3 introuvable. Installez Python 3.x et relancez." }

Log "Python détecté: $ver"

$venvDir = Join-Path $rootPath ".venv"
$venvPy  = Join-Path $venvDir "Scripts\\python.exe"

if (-not (Test-Path $venvPy)) {
  Log "Création d'un venv local (.venv)..."
  iex "$pyCmd -m venv .venv"
} else {
  Log "venv détecté (.venv)"
}

if (-not (Test-Path $venvPy)) { Die "Impossible de créer/atteindre .venv\Scripts\python.exe" }

# --- 2) Dépendances --------------------------------------------------------
Log "Mise à niveau de pip..."
& $venvPy -m pip install --upgrade pip

$req = Join-Path $rootPath "requirements.txt"
if (Test-Path $req) {
  Log "Installation des dépendances depuis requirements.txt..."
  & $venvPy -m pip install -r $req
} else {
  Log "requirements.txt introuvable → installation minimale (PyQt5, openpyxl, reportlab, python-dotenv)..."
  & $venvPy -m pip install PyQt5 openpyxl reportlab python-dotenv
}

# --- 3) Vérifs de base -----------------------------------------------------
$envPath = Join-Path $rootPath ".env"
if (-not (Test-Path $envPath)) {
  Warn ".env est absent (OK si vous restez en SQLite hors-ligne)."
} else {
  Log ".env présent."
}

# DB possible (racine ou db/)
$dbRoot = Join-Path $rootPath "roma.db"
$dbDir  = Join-Path $rootPath "db\\roma.db"
if ((Test-Path $dbRoot) -or (Test-Path $dbDir)) {
  Log "Base SQLite détectée."
} else {
  Warn "Aucune base SQLite trouvée (roma.db). Elle sera créée au besoin par le code."
}

# --- 4) Compilation (détection erreurs de syntaxe) -------------------------
Log "Compilation des .py (compileall)…"
Push-Location $rootPath
& $venvPy -m compileall -q -f -x ".*(\\\.venv|dist|build|__pycache__).*" .
$compStatus = $LASTEXITCODE
Pop-Location

if ($compStatus -ne 0) {
  Die "Erreurs de compilation détectées (voir messages ci-dessus). Corrigez avant de continuer."
} else {
  Log "Compilation OK (syntaxe valide)."
}

# --- 5) Tests (optionnels) -------------------------------------------------
if (-not $SkipTests) {
  $hasTests = @(Get-ChildItem -Recurse -Include "test_*.py","tests*.py" -File | Where-Object { $_.FullName -notmatch "\\\.venv\\\\" }).Count -gt 0
  if ($hasTests) {
    Log "Tests détectés → installation de pytest et exécution rapide..."
    & $venvPy -m pip install pytest
    & $venvPy -m pytest -q --maxfail=1
    if ($LASTEXITCODE -ne 0) { Die "Des tests ont échoué." }
  } else {
    Log "Aucun test trouvé → étape ignorée."
  }
} else {
  Log "SkipTests activé → tests ignorés."
}

# --- 6) Lancement de l'application ----------------------------------------
# Ordre de préférence: main.py > src\\main_app.py > roma_suivi*main*.py
$entry = $null
if (Test-Path (Join-Path $rootPath "main.py")) { $entry = "main.py" }
elseif (Test-Path (Join-Path $rootPath "src\\main_app.py")) { $entry = "src\\main_app.py" }
else {
  $candidates = Get-ChildItem -Recurse -Include "*main*.py" -File | Where-Object {
    $_.FullName -notmatch "\\\.venv\\\\"
  }
  if ($candidates.Count -gt 0) { $entry = $candidates[0].FullName }
}

if (-not $entry) { Die "Aucun point d'entrée trouvé (main.py ou src\\main_app.py). Spécifiez manuellement." }

Log "Lancement: $entry"
& $venvPy $entry
