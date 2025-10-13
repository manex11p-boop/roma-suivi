param(
    [string]$entry = "main.app.py"
)
Write-Host "Activating .venv and launching $entry"
if (-Not (Test-Path .\.venv\Scripts\python.exe)) {
    Write-Error ".venv not found. Run 'python -m venv .venv' first."; exit 1
}
& .\.venv\Scripts\python.exe $entry
