<#
start-local.ps1

Helper script to install dependencies and start the web server for the Outlook signup interface.
Run this from the repository root in PowerShell after you have installed Node.js (LTS).
#>

function ExitWithMessage($msg) {
    Write-Host $msg -ForegroundColor Yellow
    exit 1
}

Write-Host "Checking for Node and npm..." -ForegroundColor Cyan
try {
    $nodeVer = & node --version 2>$null
    $npmVer = & npm --version 2>$null
} catch {
    ExitWithMessage "Node.js and npm were not found. Please install Node.js LTS from https://nodejs.org and re-run this script."
}

if (-not $nodeVer -or -not $npmVer) {
    ExitWithMessage "Node.js and npm were not found. Please install Node.js LTS from https://nodejs.org and re-run this script."
}

Write-Host "Node found:" $nodeVer "npm:" $npmVer -ForegroundColor Green

Write-Host "Installing npm dependencies..." -ForegroundColor Cyan
npm install
if ($LASTEXITCODE -ne 0) { ExitWithMessage "npm install failed. Check the output above and try again." }

Write-Host "Installing Playwright browsers (this may take a few minutes)..." -ForegroundColor Cyan
npx playwright install
if ($LASTEXITCODE -ne 0) { Write-Host "Playwright install failed or was cancelled. You may still try starting the server, but Playwright may not work." -ForegroundColor Yellow }

Write-Host "Starting the server (npm start)..." -ForegroundColor Cyan
npm start
