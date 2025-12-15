@echo off
chcp 65001 >nul
echo Starting Firefly Desktop Pet...
cd /d "%~dp0"
set PYTHONPATH=%~dp0packages;%PYTHONPATH%
python "%~dp0MyFlowingFireflyWife.py" 2>&1
echo.
echo Program exited with code: %errorlevel%
pause
