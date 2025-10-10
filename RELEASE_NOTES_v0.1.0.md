roma-suivi v0.1.0 release notes

Summary
-------
This release bundles the recent cleanup and privacy/UX changes:

- Internal IDs removed from UI and exports; user-facing label "Référence" used.
- ETA input replaced by relative days/hours controls in shipment dialogs; stored as ISO8601 UTC.
- Centralized export sanitation in `src/export_utils.py` (strips internal ids for CSV/PDF/XLSX/Excel).
- Repo formatting and lint fixes applied; unit tests updated and passing.
- Windows build (one-dir) created and placed in `dist/roma_suivi_build/` and zipped at `dist_builds/roma-suivi-win.zip`.

Build artifacts
---------------
- Dist folder: `dist/roma_suivi_build/`
- ZIP: `dist_builds/roma-suivi-win.zip`
- PyInstaller spec: `roma_suivi_build.spec`
- Build warnings/logs: `build/roma_suivi_build/warn-roma_suivi_build.txt`

Notes / Known issues
--------------------
- PyInstaller emitted a warning about a missing hidden import `sip`. This is common with PyQt5; if the built app fails at runtime with an ImportError for `sip` or similar, re-run the build with:

```powershell
.\.venv\Scripts\pyinstaller.exe -y -D -w --hidden-import=sip --name roma_suivi_build main.py
```

- UPX was not used during the build.

Manual release upload
---------------------
I couldn't create the GitHub release programmatically because there is no GitHub personal access token available in the environment. To publish the release for reviewers, either:

1) (Recommended) Use the GitHub web UI:
   - Go to: https://github.com/manex11p-boop/roma-suivi/releases/new
   - Tag version: `v0.1.0`
   - Title: `roma-suivi v0.1.0 — Windows one-dir build`
   - Upload asset: `dist_builds/roma-suivi-win.zip`
   - Publish release

2) Or provide a GitHub PAT (repo scope) in the environment variable `GITHUB_TOKEN` or `GH_TOKEN`, then run the PowerShell steps in the repository root to create a release and upload the zip via the REST API.

Commands to run locally (PowerShell)
-----------------------------------
# Create a release with the GitHub API (if you set $env:GITHUB_TOKEN)
```powershell
$tag = 'v0.1.0'
$body = @{ tag_name = $tag; name = $tag; body = 'Windows build (one-dir)'; draft = $false; prerelease = $false } | ConvertTo-Json
$repo = 'manex11p-boop/roma-suivi'
$headers = @{ Authorization = "token $env:GITHUB_TOKEN"; 'User-Agent' = 'roma-suivi-build-script' }
$release = Invoke-RestMethod -Method Post -Uri "https://api.github.com/repos/$repo/releases" -Headers $headers -Body $body -ContentType 'application/json'
$upload_url = $release.upload_url -replace '\{\?name,label\}',''
$file = 'dist_builds/roma-suivi-win.zip'
Invoke-RestMethod -Method Post -Uri ("$upload_url?name=$(Split-Path $file -Leaf)") -Headers $headers -InFile $file -ContentType 'application/zip'
```

Verification
------------
- Unit tests passed when run in the created venv.
- A smoke export test (`scripts/smoke_export_check.py`) was added and confirms internal ids are stripped from CSV exports.

If you want, I can now (after you confirm):
- use a provided token to create the GitHub Release and upload the zip, or
- create a GitHub Release draft via a helper script for you to publish manually.

