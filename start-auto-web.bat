@echo off
echo Starting Automatic Outlook Account Creator...
echo.
echo The web interface will be available at: http://localhost:5003
echo.
echo This version automatically fills ALL fields:
echo - Email address
echo - Password
echo - Country selection
echo - Date of birth
echo - First name
echo - Last name
echo.
echo It will only pause for CAPTCHAs that you need to solve manually.
echo.
python outlook_auto_web.py
pause
