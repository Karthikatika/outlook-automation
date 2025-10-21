@echo off
echo Outlook Account Automation Tool
echo ===============================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH.
    echo.
    echo Please install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during installation.
    echo.
    pause
    exit /b 1
)

echo Python found!
echo.

REM Install required packages
echo Installing required packages...
pip install -r requirements.txt
echo.

REM Check if account data exists
if not exist "sales_team_accounts.csv" (
    echo ERROR: sales_team_accounts.csv not found!
    echo.
    echo Please run the setup script first to generate account data:
    echo   python simple-setup.py
    echo.
    pause
    exit /b 1
)

echo Account data found. Starting automation...
echo.
echo IMPORTANT:
echo - This will open a Chrome browser window
echo - You'll need to complete CAPTCHAs manually
echo - Keep the browser window visible
echo - The process will pause for manual CAPTCHA completion
echo.

pause

REM Run the automation
python outlook-automation-solution.py

echo.
echo Automation complete! Check outlook_accounts_results.csv for results.
pause







