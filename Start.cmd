@echo off
cd /d "%~dp0"
python -B -m cs2kit builder
if errorlevel 1 pause
