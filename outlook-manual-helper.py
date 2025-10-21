#!/usr/bin/env python3
"""
Outlook Account Creation - Manual Helper
This version prepares everything for manual creation in your existing Chrome browser
"""

import csv
import webbrowser
import time
from datetime import datetime

class OutlookManualHelper:
    def __init__(self):
        self.accounts = []
        self.results = []
    
    def load_accounts_from_csv(self):
        """Load account data from CSV file"""
        try:
            with open("sales_team_accounts.csv", 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    name_parts = row['Name'].split()
                    self.accounts.append({
                        'email': row['Email'],
                        'password': 'TempPassword123!',  # You can change this
                        'first_name': name_parts[0] if name_parts else 'User',
                        'last_name': name_parts[-1] if len(name_parts) > 1 else 'Name',
                        'status': 'pending'
                    })
            print(f"Loaded {len(self.accounts)} accounts from CSV")
            return True
        except FileNotFoundError:
            print("sales_team_accounts.csv not found. Please run simple-setup.py first.")
            return False
    
    def create_manual_guide(self):
        """Create a step-by-step manual guide"""
        guide = []
        
        for i, account in enumerate(self.accounts, 1):
            guide.append(f"""
{'='*60}
ACCOUNT {i} of {len(self.accounts)}
{'='*60}

Email: {account['email']}
Password: {account['password']}
First Name: {account['first_name']}
Last Name: {account['last_name']}

STEPS:
1. Go to: https://signup.live.com/
2. Enter email: {account['email']}
3. Click Next
4. Enter password: {account['password']}
5. Click Next
6. Select Country: United States (or your country)
7. Click Next
8. Enter birth date:
   - Day: 14
   - Month: March
   - Year: 1990
9. Click Next
10. Enter names:
    - First Name: {account['first_name']}
    - Last Name: {account['last_name']}
11. Click Next
12. Complete CAPTCHA manually
13. Complete any additional verification

IMPORTANT TIPS:
- Use your existing Chrome browser (don't open a new one)
- Clear cookies/cache if CAPTCHA keeps failing
- Try incognito mode if needed
- Wait 30-60 seconds between accounts
- Use a VPN if you get rate limited

Press Enter when you've completed this account...
""")
        
        return guide
    
    def save_results(self):
        """Save creation results"""
        with open("manual_account_results.csv", 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['email', 'password', 'first_name', 'last_name', 'status', 'notes', 'created_date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for result in self.results:
                writer.writerow(result)
        
        print(f"\nResults saved to manual_account_results.csv")
    
    def run_manual_process(self):
        """Run the manual account creation process"""
        print("Outlook Account Creation - Manual Helper")
        print("=" * 45)
        print()
        
        if not self.load_accounts_from_csv():
            return
        
        print("This helper will guide you through creating accounts manually.")
        print("Using your existing Chrome browser should help avoid CAPTCHA issues.")
        print()
        
        # Open signup page in existing browser
        print("Opening Microsoft signup page in your default browser...")
        webbrowser.open("https://signup.live.com/")
        time.sleep(2)
        
        print("\nIMPORTANT: Use your existing Chrome browser tab/window.")
        print("Don't open a new Chrome window for each account.")
        print()
        
        guide = self.create_manual_guide()
        
        for i, account in enumerate(self.accounts):
            print(guide[i])
            
            # Wait for user to complete account
            status = input("Enter status (success/failed/skip): ").lower().strip()
            notes = input("Enter any notes (optional): ").strip()
            
            result = {
                'email': account['email'],
                'password': account['password'],
                'first_name': account['first_name'],
                'last_name': account['last_name'],
                'status': status,
                'notes': notes,
                'created_date': datetime.now().isoformat()
            }
            
            self.results.append(result)
            
            # Wait between accounts
            if i < len(self.accounts) - 1:
                print(f"\nWaiting 30 seconds before next account...")
                time.sleep(30)
        
        # Save results
        self.save_results()
        
        # Summary
        successful = sum(1 for r in self.results if r['status'] == 'success')
        failed = sum(1 for r in self.results if r['status'] == 'failed')
        skipped = sum(1 for r in self.results if r['status'] == 'skip')
        
        print(f"\n{'='*50}")
        print("MANUAL CREATION SUMMARY")
        print(f"{'='*50}")
        print(f"Total accounts: {len(self.results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Skipped: {skipped}")

def create_batch_script():
    """Create a batch file to open multiple signup pages"""
    batch_content = """@echo off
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
"""
    
    with open("open-signup-pages.bat", 'w') as f:
        f.write(batch_content)
    
    print("Created open-signup-pages.bat - double-click to open signup pages")

def create_html_helper():
    """Create an HTML helper page with account details"""
    html_content = """<!DOCTYPE html>
<html>
<head>
    <title>Outlook Account Creation Helper</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        .account { border: 1px solid #ccc; margin: 20px 0; padding: 15px; border-radius: 5px; }
        .success { background-color: #d4edda; border-color: #c3e6cb; }
        .failed { background-color: #f8d7da; border-color: #f5c6cb; }
        .pending { background-color: #fff3cd; border-color: #ffeaa7; }
        button { padding: 10px 20px; margin: 5px; cursor: pointer; }
        .copy-btn { background-color: #007bff; color: white; border: none; border-radius: 3px; }
    </style>
</head>
<body>
    <h1>Outlook Account Creation Helper</h1>
    <p>Use this page to track your account creation progress.</p>
    
    <div id="accounts"></div>
    
    <script>
        // Account data (replace with your actual data)
        const accounts = [
            {"email": "kannie.kassy@outlook.com", "password": "TempPassword123!", "first_name": "Kannie", "last_name": "kassy"},
            {"email": "dannie.essa@outlook.com", "password": "TempPassword123!", "first_name": "dannie", "last_name": "essa"},
            {"email": "marrie.jessi@outlook.com", "password": "TempPassword123!", "first_name": "marrie", "last_name": "jessi"}
        ];
        
        function createAccountHTML(account, index) {
            return `
                <div class="account pending" id="account-${index}">
                    <h3>Account ${index + 1}</h3>
                    <p><strong>Email:</strong> <span id="email-${index}">${account.email}</span> 
                       <button class="copy-btn" onclick="copyToClipboard('email-${index}')">Copy</button></p>
                    <p><strong>Password:</strong> <span id="password-${index}">${account.password}</span> 
                       <button class="copy-btn" onclick="copyToClipboard('password-${index}')">Copy</button></p>
                    <p><strong>First Name:</strong> <span id="first-${index}">${account.first_name}</span> 
                       <button class="copy-btn" onclick="copyToClipboard('first-${index}')">Copy</button></p>
                    <p><strong>Last Name:</strong> <span id="last-${index}">${account.last_name}</span> 
                       <button class="copy-btn" onclick="copyToClipboard('last-${index}')">Copy</button></p>
                    <p>
                        <button onclick="markSuccess(${index})">Mark as Success</button>
                        <button onclick="markFailed(${index})">Mark as Failed</button>
                        <button onclick="openSignup()">Open Signup Page</button>
                    </p>
                </div>
            `;
        }
        
        function copyToClipboard(elementId) {
            const element = document.getElementById(elementId);
            navigator.clipboard.writeText(element.textContent).then(() => {
                alert('Copied to clipboard!');
            });
        }
        
        function markSuccess(index) {
            const account = document.getElementById(`account-${index}`);
            account.className = 'account success';
        }
        
        function markFailed(index) {
            const account = document.getElementById(`account-${index}`);
            account.className = 'account failed';
        }
        
        function openSignup() {
            window.open('https://signup.live.com/', '_blank');
        }
        
        // Initialize page
        document.addEventListener('DOMContentLoaded', function() {
            const accountsDiv = document.getElementById('accounts');
            accounts.forEach((account, index) => {
                accountsDiv.innerHTML += createAccountHTML(account, index);
            });
        });
    </script>
</body>
</html>"""
    
    with open("account-helper.html", 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print("Created account-helper.html - open this file in your browser")

def main():
    """Main function"""
    print("Outlook Account Creation - Manual Helper")
    print("=" * 45)
    print()
    
    # Create helper files
    create_batch_script()
    create_html_helper()
    
    print("\nHelper files created:")
    print("- open-signup-pages.bat (opens signup pages)")
    print("- account-helper.html (tracking page)")
    print()
    
    # Run manual process
    helper = OutlookManualHelper()
    helper.run_manual_process()

if __name__ == "__main__":
    main()

















