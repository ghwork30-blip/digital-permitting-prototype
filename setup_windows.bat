@echo off
setlocal
cd /d "%~dp0"

echo Creating a local virtual environment...
if not exist ".venv\Scripts\python.exe" (
    python -m venv .venv
    if errorlevel 1 (
        echo.
        echo Python could not create the virtual environment.
        echo Try replacing "python" with "py" in this file.
        pause
        exit /b 1
    )
)

echo Installing application and test dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt

echo.
echo Setup complete.
echo Run run_app_windows.bat to start the Streamlit application.
pause
