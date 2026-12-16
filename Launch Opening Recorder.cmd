@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
    python tools\record_opening.py
) else (
    py -3 tools\record_opening.py
)
if errorlevel 1 pause
