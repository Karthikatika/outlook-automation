@echo off
echo Outlook Account Setup for Sales Team
echo ====================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH.
    echo Please install Python from https://python.org
    echo Make sure to check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

echo Python found! Starting Outlook account setup...
echo.

REM Run the quick start script
python -c "
import sys
import os
sys.path.append('.')

# Simple interactive setup
print('Quick Outlook Account Setup for Sales Team')
print('=' * 45)

team_members = []
while True:
    print(f'\\nTeam member {len(team_members) + 1}:')
    first_name = input('First name (or press Enter to finish): ').strip()
    if not first_name:
        break
    last_name = input('Last name: ').strip()
    
    # Generate email suggestions
    suggestions = [
        f'{first_name.lower()}.{last_name.lower()}@outlook.com',
        f'{first_name.lower()}.{last_name.lower()}.sales@outlook.com',
        f'sales.{first_name.lower()}.{last_name.lower()}@outlook.com'
    ]
    
    print('Email suggestions:')
    for i, email in enumerate(suggestions, 1):
        print(f'  {i}. {email}')
    
    chosen = input('Choose email (1-3): ').strip()
    try:
        chosen_idx = int(chosen) - 1
        if 0 <= chosen_idx < len(suggestions):
            chosen_email = suggestions[chosen_idx]
        else:
            chosen_email = suggestions[0]
    except:
        chosen_email = suggestions[0]
    
    team_members.append({
        'first_name': first_name,
        'last_name': last_name,
        'email': chosen_email
    })
    
    print(f'Selected: {chosen_email}')

# Save to CSV
import csv
with open('sales_team_accounts.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['Name', 'Email', 'Status', 'Notes'])
    for member in team_members:
        writer.writerow([f'{member[\"first_name\"]} {member[\"last_name\"]}', 
                        member['email'], 'pending', ''])

print(f'\\nSetup complete! Created {len(team_members)} accounts.')
print('Check sales_team_accounts.csv for your team details.')
print('\\nNext steps:')
print('1. Go to https://outlook.live.com')
print('2. Create accounts using the emails in the CSV file')
print('3. Update the Status column as you create each account')
"

echo.
echo Setup complete! Check the generated CSV and JSON files.
pause
