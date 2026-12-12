# Troubleshooting

**Windows can't find start_windows.bat** — Open Command Prompt inside the extracted `day-065` directory, not the home directory. Run `dir` to confirm the launcher exists.

**Python not found** — Check `py --version` and `python --version`; ensure Python is installed and available on PATH.

**Port already in use** — Close older servers or set `PORT=4266` for a new port in Command Prompt before starting.

**Dashboard seems blank** — Open http://127.0.0.1:4265/api/health and inspect the browser developer console. Ensure the `web` and `samples` folders were copied.

**Audit says mismatch** — The engine compares normalized string representations; units and numerically equivalent formatting are not automatically reconciled.
