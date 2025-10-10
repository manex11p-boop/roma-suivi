Title: feat(ui): hide internal ID & ETA improvements + exports cleanup

Summary:

- Hide internal database ID from UI lists and dialogs.
- Replace ETA QDateTimeEdit with relative days/hours spinboxes and live preview; store ETA as ISO8601 UTC.
- Ensure CSV/PDF/XLSX exports omit internal ID (first column). Centralized logic in `src/export_utils.py`.
- Add basic unit tests for export utilities.
- Fix duplicated VS Code user settings JSON.

Files of interest:
- `main.app.py`, `romalogistics/gestion_envois.py`, `roma_suivi/roma_suiviuidialogsshipment_form.py`, `src/export_utils.py`, `tests/test_export_utils.py`

Testing instructions included in PR template.
