@echo off
cd /d "%~dp0"
if not exist "training.sqlite3" (
  python cli.py --db training.sqlite3 demo
  if errorlevel 1 goto failed
)
echo Visit http://127.0.0.1:8000/ in your browser. Press Ctrl+C to stop.
echo Training only: reader, jun, mei, desk / CatalogDemo!
python cli.py --db training.sqlite3 serve
:failed
pause
