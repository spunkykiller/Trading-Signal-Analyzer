@echo off
cd /d "%~dp0"
echo Running Signal Analyzer...
python signal_analyzer.py
if %errorlevel% neq 0 (
    echo Error running signal_analyzer.py
    pause
    exit /b %errorlevel%
)
echo Opening Dashboard...
start chrome "%~dp0signal_dashboard.html"
echo Done.
pause
