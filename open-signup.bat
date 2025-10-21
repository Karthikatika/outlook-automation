@echo off
echo Opening Outlook Signup in Your Existing Browser
echo ================================================
echo.

REM Open signup page in default browser
start "" "https://signup.live.com/"

echo Signup page opened in your default browser!
echo.
echo IMPORTANT TIPS:
echo 1. Use the SAME browser tab/window for all accounts
echo 2. Don't open new Chrome windows
echo 3. Clear cookies/cache if CAPTCHA keeps failing
echo 4. Try incognito mode if needed
echo 5. Wait 30-60 seconds between accounts
echo.

REM Wait a moment
timeout /t 3 /nobreak >nul

echo You can now create accounts manually.
echo Keep using the same browser window to avoid detection.
echo.
pause


















