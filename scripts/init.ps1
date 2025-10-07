param(
    [string]$BaseDir = (Get-Location)
)

Write-Host "Initialisation ROMA Suivi dans $BaseDir"

$folders = @('logs','exports','imports','pdf','config','db')
foreach ($folder in $folders) {
    $path = Join-Path $BaseDir $folder
    if (-not (Test-Path $path)) {
        New-Item -ItemType Directory -Path $path | Out-Null
        Write-Host "Créé: $path"
    }
}

$envFile = Join-Path $BaseDir '.env'
if (-not (Test-Path $envFile)) {
    @(
        'SUPABASE_URL=https://votre-instance.supabase.co',
        'SUPABASE_ANON_KEY=cle-anon',
        'SUPABASE_SERVICE_ROLE=',
        'ROMA_DATASTORE=supabase'
    ) | Set-Content -Path $envFile -Encoding UTF8
    Write-Host ".env généré"
}

$configFile = Join-Path $BaseDir 'config/config.yaml'
$configTemplate = Join-Path $BaseDir 'config/config.example.yaml'
if (-not (Test-Path $configFile) -and (Test-Path $configTemplate)) {
    Copy-Item $configTemplate $configFile
}

setx ROMA_DATASTORE supabase | Out-Null
Write-Host "Variable d'environnement ROMA_DATASTORE définie à supabase"
