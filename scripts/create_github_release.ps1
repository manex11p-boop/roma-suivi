# create_github_release.ps1
# Usage: set $env:GITHUB_TOKEN (or GH_TOKEN) in the session, then run this script from the repo root.
# Example:
#   $env:GITHUB_TOKEN = 'ghp_...'
#   .\scripts\create_github_release.ps1 -Tag v0.1.0 -FilePath 'dist_builds/roma-suivi-win.zip' -Repo 'manex11p-boop/roma-suivi'

param(
    [Parameter(Mandatory=$true)]
    [string]$Tag,

    [Parameter(Mandatory=$true)]
    [string]$FilePath,

    [Parameter(Mandatory=$false)]
    [string]$Repo = 'manex11p-boop/roma-suivi',

    [Parameter(Mandatory=$false)]
    [string]$Title = '',

    [Parameter(Mandatory=$false)]
    [string]$Body = 'Release created via scripts/create_github_release.ps1'
)

if (-not $env:GITHUB_TOKEN -and -not $env:GH_TOKEN) {
    Write-Error 'GITHUB_TOKEN or GH_TOKEN must be set in the environment. See README for instructions.'
    exit 1
}

$token = $env:GITHUB_TOKEN
if (-not $token) { $token = $env:GH_TOKEN }
$headers = @{ Authorization = "token $token"; 'User-Agent' = 'roma-suivi-build-script' }

$payload = @{ tag_name = $Tag; name = ($Title -ne '' ? $Title : $Tag); body = $Body; draft = $false; prerelease = $false } | ConvertTo-Json

$releaseUri = "https://api.github.com/repos/$Repo/releases"
Write-Output "Creating release $Tag on $Repo..."
$release = Invoke-RestMethod -Method Post -Uri $releaseUri -Headers $headers -Body $payload -ContentType 'application/json'

if (-not $release) { Write-Error 'Failed to create release'; exit 1 }
$uploadUrl = $release.upload_url -replace '\{\?name,label\}',''

if (-not (Test-Path $FilePath)) { Write-Error "File $FilePath not found"; exit 1 }

$assetName = Split-Path $FilePath -Leaf
$uploadUri = "$uploadUrl?name=$assetName"
Write-Output "Uploading asset $assetName to release..."
Invoke-RestMethod -Method Post -Uri $uploadUri -Headers $headers -InFile $FilePath -ContentType 'application/zip'

Write-Output "Release $Tag created and asset uploaded. Open https://github.com/$Repo/releases/tag/$Tag"; exit 0
