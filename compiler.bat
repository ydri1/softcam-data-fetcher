@echo off
REM Build the Python script into an executable
pyinstaller --onefile fetch.py

REM Check for errors using %ERRORLEVEL%
IF %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Build failed. Check the output above for details.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [SUCCESS] Build complete.
pause
