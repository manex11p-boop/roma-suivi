$pythonExecutable = "c:\Users\manex\OneDrive\Bureau\SUIVI\SUIVI_clean\.venv\Scripts\python.exe"
$files = Get-ChildItem -Path . -Filter *.py -Recurse | Where-Object { $_.FullName -notlike "*\_backups\*" -and $_.FullName -notlike "*\.venv\*" }
$errors = @()

foreach ($file in $files) {
    try {
        & $pythonExecutable -m py_compile $file.FullName
    } catch {
        $errors += "Error compiling $($file.FullName): $_"
    }
}

if ($errors.Count -gt 0) {
    Write-Output "Compilation errors found:"
    $errors
} else {
    Write-Output "All files compiled successfully."
}
