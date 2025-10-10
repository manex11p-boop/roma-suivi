<#
.SYNOPSIS
  Installe une configuration "one-time" pour autoriser l'exécution de scripts PowerShell
  et créer la tâche VS Code qui lancera cette configuration au premier open.

.USAGE
  # Lancer en utilisateur normal pour appliquer CurrentUser:
  .\install-autoexec-all.ps1

  # Lancer en administrateur pour appliquer aussi LocalMachine (optionnel):
  Start-Process powershell -Verb runAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PWD\install-autoexec-all.ps1`""
#>

param(
  [string]$ProjectPath = (Get-Location).Path
)

$ErrorActionPreference = 'Stop'
function Info($m){ Write-Host "[INFO]  $m" -ForegroundColor Cyan }
function Ok($m){ Write-Host "[OK]    $m" -ForegroundColor Green }
function Warn($m){ Write-Host "[WARN]  $m" -ForegroundColor Yellow }
function Err($m){ Write-Host "[ERREUR] $m" -ForegroundColor Red }

Info "Dossier projet : $ProjectPath"
if (-not (Test-Path $ProjectPath)) {
  Err "Le chemin projet n'existe pas. Abandon."
  exit 1
}

# -------------------------
# 1) ExecutionPolicy
# -------------------------
try {
  $cu = Get-ExecutionPolicy -Scope CurrentUser -ErrorAction SilentlyContinue
  $lm = Get-ExecutionPolicy -Scope LocalMachine -ErrorAction SilentlyContinue
  $eff = Get-ExecutionPolicy
  Info "ExecutionPolicy (effective) : $eff"
  Info "ExecutionPolicy (CurrentUser) : $cu"
  Info "ExecutionPolicy (LocalMachine) : $lm"

  if ($cu -ne 'RemoteSigned') {
    Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
    Ok "ExecutionPolicy CurrentUser -> RemoteSigned"
  } else {
    Ok "CurrentUser déjà RemoteSigned"
  }

  # Si admin, tenter LocalMachine aussi
  $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
  $principal = New-Object Security.Principal.WindowsPrincipal($identity)
  $isAdmin = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
  if ($isAdmin) {
    if ($lm -ne 'RemoteSigned') {
      Set-ExecutionPolicy RemoteSigned -Scope LocalMachine -Force
      Ok "ExecutionPolicy LocalMachine -> RemoteSigned (admin)"
    } else {
      Ok "LocalMachine déjà RemoteSigned"
    }
  } else {
    Warn "Pas d'élévation admin détectée. LocalMachine non modifié (optionnel)."
  }
} catch {
  Err "Erreur lors du réglage d'ExecutionPolicy : $($_.Exception.Message)"
}

# -------------------------
# 2) Unblock des .ps1 du projet
# -------------------------
try {
  $psFiles = Get-ChildItem -Path $ProjectPath -Include *.ps1 -Recurse -ErrorAction SilentlyContinue
  if ($psFiles -and $psFiles.Count -gt 0) {
    $psFiles | Unblock-File
    Ok "Débloqué $($psFiles.Count) fichier(s) .ps1 dans le projet."
  } else {
    Warn "Aucun .ps1 trouvé à débloquer dans le projet."
  }
} catch {
  Warn "Impossible de débloquer les .ps1 : $($_.Exception.Message)"
}

# -------------------------
# 3) Créer .vscode + tasks.json + settings.json + marqueur
# -------------------------
$vscodeDir = Join-Path $ProjectPath ".vscode"
if (-not (Test-Path $vscodeDir)) { New-Item -Path $vscodeDir -ItemType Directory -Force | Out-Null; Ok "Créé : $vscodeDir" }

# tasks.json (run on folderOpen une seule fois : la tâche appellera le script principal qui fait tout)
$tasksJson = @'
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "Init: Enable PowerShell Auto-Exec (one-time)",
      "type": "shell",
      "problemMatcher": [],
      "windows": {
        "command": "powershell",
        "args": [
          "-NoProfile",
          "-ExecutionPolicy", "Bypass",
          "-Command",
          "if (-not (Test-Path \"${workspaceFolder}\\.vscode\\.autoexec_done\")) { & \"${workspaceFolder}\\install-autoexec-all.ps1\" }"
        ]
      },
      "runOptions": { "runOn": "folderOpen" }
    }
  ]
}
'@

$tasksPath = Join-Path $vscodeDir "tasks.json"
$tasksJson | Out-File -FilePath $tasksPath -Encoding utf8 -Force
Ok "Écrit : $tasksPath"

# settings.json
$settingsJson = @'
{
  "task.allowAutomaticTasks": "on"
}
'@
$settingsPath = Join-Path $vscodeDir "settings.json"
$settingsJson | Out-File -FilePath $settingsPath -Encoding utf8 -Force
Ok "Écrit : $settingsPath"

# Marqueur pour ne pas relancer
$markerPath = Join-Path $vscodeDir ".autoexec_done"
if (-not (Test-Path $markerPath)) {
  "done $(Get-Date -Format s)" | Out-File -FilePath $markerPath -Encoding utf8 -Force
  Ok "Marqueur .autoexec_done créé pour empêcher relance."
} else {
  Ok "Marqueur déjà présent : $markerPath"
}

# -------------------------
# 4) Rapport final & instructions
# -------------------------
$finalCu = Get-ExecutionPolicy -Scope CurrentUser -ErrorAction SilentlyContinue
$finalLm = Get-ExecutionPolicy -Scope LocalMachine -ErrorAction SilentlyContinue
$finalEff = Get-ExecutionPolicy

Write-Host ""
Ok "RÉCAPITULATIF"
Info "Effective ExecutionPolicy : $finalEff"
Info "CurrentUser : $finalCu"
Info "LocalMachine : $finalLm"
Write-Host ""

Write-Host "✅ Tout est configuré pour que VS Code / PowerShell n'affichent plus les popups 'Allow/Skip' pour tes scripts locaux."
Write-Host ""
Write-Host "SUIS CES ÉTAPES APRÈS AVOIR LANCÉ LE SCRIPT :"
Write-Host "1) Ferme VS Code s'il est ouvert."
Write-Host "2) Ouvre VS Code et, si demandé, clique sur 'Trust' (faire confiance au workspace)."
Write-Host "3) Ouvre ton dossier projet : la tâche one-time ne devrait pas te demander d'autorisation."
Write-Host ""
Write-Host "REMARQUES :"
Write-Host "- Si tu veux que ça s'applique pour tous les utilisateurs de la machine, relance ce script en administrateur (clic-droit -> 'Exécuter en tant qu'administrateur')."
Write-Host "- Pour annuler (revenir en arrière) :"
Write-Host "     Set-ExecutionPolicy Restricted -Scope CurrentUser"
Write-Host "     (et si tu as appliqué en admin) Set-ExecutionPolicy Restricted -Scope LocalMachine"
Write-Host " - Pour forcer une ré-exécution : supprime le fichier '.vscode\\.autoexec_done' dans le projet et rouvre le dossier."
Write-Host ""
Ok "Terminé."
