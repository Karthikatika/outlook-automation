@echo off
echo Starting Chrome with remote debugging enabled...
echo This will allow the automation to connect to your existing Chrome browser
echo.
echo Chrome will open with debugging port 9222
echo You can then use the web interface to automate account creation
echo.
start chrome.exe --remote-debugging-port=9222 --user-data-dir="%TEMP%\chrome-debug"
echo.
echo Chrome started with debugging enabled!
echo You can now go to http://localhost:5003 and upload your CSV file
echo The automation will use this Chrome window instead of opening a new one
echo.
pause