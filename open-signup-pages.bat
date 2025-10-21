@echo off
echo Opening Outlook signup pages for manual account creation
echo.

REM Open signup page
start "" "https://signup.live.com/"

REM Wait a bit
timeout /t 5 /nobreak >nul

REM Open another tab (optional)
start "" "https://signup.live.com/"

echo Signup pages opened in your default browser.
echo Use the same browser window/tab for all accounts.
echo.
pause
