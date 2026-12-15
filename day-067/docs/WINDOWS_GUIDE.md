# Windows startup guide

1. Ensure Python 3.10+ is available; run `py --version` to confirm.
2. Download or clone the repository and enter the `day-067` directory.
3. Double-click `start_windows.bat` or open Command Prompt there and run `py -3 app.py`.
4. Visit http://127.0.0.1:4267.
5. Edit the part mass or robot rating to recompute GripCheck.
6. Run RevisionRadar against the included example data.
7. Stop the server with Ctrl+C.

If another app occupies the port, in Command Prompt run `set PORT=4268` before launching and visit that port instead.
