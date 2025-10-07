param(
    [string]$BaseDir = (Get-Location)
)

$logPath = Join-Path $BaseDir 'logs/healthcheck.log'
$logDir = Split-Path $logPath
if (-not (Test-Path $logDir)) {
    New-Item -ItemType Directory -Path $logDir | Out-Null
}

function Write-Log($message) {
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    "$timestamp`t$message" | Add-Content -Path $logPath
    Write-Host $message
}

Write-Log "--- Début réparation ---"

$envFile = Join-Path $BaseDir '.env'
if (-not (Test-Path $envFile)) {
    Write-Log ".env manquant"
} else {
    Write-Log ".env trouvé"
}

$dbPath = Join-Path $BaseDir 'db/roma.db'
if (-not (Test-Path $dbPath)) {
    Write-Log "Base locale absente, création du fichier"
    New-Item -Path $dbPath -ItemType File -Force | Out-Null
}

try {
    $supabaseUrl = (Select-String -Path $envFile -Pattern 'SUPABASE_URL=(.*)').Matches[0].Groups[1].Value
    $response = Invoke-WebRequest -Uri "$supabaseUrl/rest/v1/?select=1" -Method Get -TimeoutSec 5
    Write-Log "Supabase OK: $($response.StatusCode)"
} catch {
    Write-Log "Supabase indisponible: $($_.Exception.Message)"
}

Write-Log "--- Fin réparation ---"
