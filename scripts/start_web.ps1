# Run from the project root after following README setup.
$ErrorActionPreference = "Stop"
if (-not (Test-Path ".venv/Scripts/python.exe")) { throw "Set up .venv first; see README.md." }
& ".venv/Scripts/python.exe" -m uvicorn backend.app.main:create_app --factory --host 127.0.0.1 --port 8000 --no-access-log
