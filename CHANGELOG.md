# Changelog

## 2026-07-15

### Added

- Windows-native PowerShell helpers for script generation:
  - `scripts/run-script.ps1`
  - `scripts/run-script-warm.ps1`
- VS Code workspace configuration for Python development:
  - `.vscode/settings.json`
  - `.vscode/tasks.json`
  - `.vscode/extensions.json`

### Changed

- Updated cross-platform setup instructions in `README.md`.
- Updated run instructions in `RUNNING.md` for Ubuntu/Linux and Windows PowerShell.
- Added Windows alternatives for `make` commands.

### Notes

- On Windows PowerShell, `make` is typically not installed by default. Use the PowerShell helper scripts instead.
- For real audio generation, configure Google Cloud ADC first:

```bash
gcloud auth application-default login
gcloud config set project chronicles-of-the-unseen-yt
gcloud auth application-default set-quota-project chronicles-of-the-unseen-yt
```
