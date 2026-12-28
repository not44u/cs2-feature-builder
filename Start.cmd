@echo off
cd /d "%~dp0"
python -B -m cs2_feature_builder
if errorlevel 1 pause
