$ErrorActionPreference = "Stop"

# Ensure environment is loaded in the integrated terminal
# If running from VS Code with launch.json envFile, this is not necessary.

$h = @{
  apikey        = $env:SUPABASE_ANON_KEY
  Authorization = "Bearer $env:SUPABASE_ANON_KEY"
  Prefer        = "count=exact"
}

$base = $env:SUPABASE_URL.TrimEnd('/')
$endpoint = "$base/rest/v1/envois?select=id&limit=1"

Write-Host "GET $endpoint" -ForegroundColor Cyan

# Force curl.exe (not the PowerShell alias)
curl.exe -i `
  -H "apikey: $($h.apikey)" `
  -H "Authorization: $($h.Authorization)" `
  -H "Prefer: $($h.Prefer)" `
  "$endpoint"
