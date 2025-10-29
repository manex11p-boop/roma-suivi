# compile_all.ps1
# Usage: ./tools/compile_all.ps1
#
# Compiles all Python files in the project to check for syntax errors.
# This is a quick way to ensure that the entire codebase is syntactically valid
# before running the application or tests.
# It uses the Python interpreter from the virtual environment.

$PSScriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
$WorkspaceRoot = Resolve-Path -Path (Join-Path $PSScriptRoot "..")

Write-Host "Starting compilation of all .py files from root: $WorkspaceRoot"
& "$WorkspaceRoot\.venv\Scripts\python.exe" -m compileall "$WorkspaceRoot"
Write-Host "Compilation finished."
