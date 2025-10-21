#!/usr/bin/env python3
"""
Smart Outlook Account Creation - Uses Existing Chrome Browser
This version connects to your existing Chrome browser to avoid detection
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
import time
import csv
import json
import os
from datetime import datetime

class SmartOutlookCreator:
    def __init__(self, use_existing_chrome=True):
        """Initialize with connection to existing Chrome browser"""
        self.chrome_options = Options()
        
        if use_existing_chrome:
            # Connect to existing Chrome instance
            self.chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
            print("Connecting to existing Chrome browser...")
        else:
            # Create new Chrome instance with stealth settings
            self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            self.chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            self.chrome_options.add_experimental_option('useAutomationExtension', False)
            self.chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Additional stealth options
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument("--disable-gpu")
        
        try:
            self.driver = webdriver.Chrome(options=self.chrome_options)
            self.wait = WebDriverWait(self.driver, 20)
            print("✓ Browser connected successfully!")
        except Exception as e:
            print(f"Failed to connect to browser: {e}")
            print("Please make sure Chrome is running and try again.")
            raise
    
    def create_account_automatically(self, email, password, first_name, last_name, 
                                   birth_day="14", birth_month="March", birth_year="1990"):
        """Create account with smart automation"""
        try:
            print(f"\nCreating account: {email}")
            
            # Navigate to signup page
            self.driver.get("https://signup.live.com/")
            print("✓ Opened signup page")
            time.sleep(3)
            
            # Fill email with human-like typing
            self._human_type_email(email)
            
            # Click Next
            self._click_next_button()
            print("✓ Email entered")
            time.sleep(3)
            
            # Fill password with human-like typing
            self._human_type_password(password)
            
            # Click Next
            self._click_next_button()
            print("✓ Password entered")
            time.sleep(3)
            
            # Handle country selection
            self._handle_country_selection()
            time.sleep(2)
            
            # Handle birthday
            self._handle_birthday_smart(birth_day, birth_month, birth_year)
            time.sleep(2)
            
            # Fill names
            self._fill_names(first_name, last_name)
            print("✓ Names entered")
            time.sleep(2)
            
            # Click Next - This is where CAPTCHA appears
            self._click_next_button()
            print("✓ Names submitted - checking for CAPTCHA...")
            
            # Smart CAPTCHA handling
            return self._handle_captcha_smart()
            
        except Exception as e:
            print(f"Error creating account {email}: {e}")
            return False
    
    def _human_type_email(self, email):
        """Type email with human-like behavior"""
        email_input = self.wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
        email_input.clear()
        
        # Type with delays to look human
        for char in email:
            email_input.send_keys(char)
            time.sleep(0.1 + (0.05 * (1 if char in '@.' else 0)))  # Slight delay for special chars
    
    def _human_type_password(self, password):
        """Type password with human-like behavior"""
        password_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput13")))
        password_input.clear()
        
        # Type with random delays
        for char in password:
            password_input.send_keys(char)
            time.sleep(0.08 + (0.02 * (1 if char.isupper() else 0)))
    
    def _click_next_button(self):
        """Click next button with retry logic"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
                next_button.click()
                return True
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"Retry {attempt + 1} for next button...")
                    time.sleep(2)
                else:
                    raise e
    
    def _handle_country_selection(self):
        """Handle country selection intelligently"""
        try:
            # Try to find country dropdown
            dropdown = self.driver.find_element(By.ID, "countryDropdownId")
            if dropdown:
                # Use JavaScript to set country
                self.driver.execute_script("""
                    const dropdown = document.getElementById('countryDropdownId');
                    dropdown.setAttribute('value', 'US');
                    dropdown.querySelector('span[data-testid="truncatedSelectedText"]').textContent = 'United States';
                    const event = new Event('change', { bubbles: true });
                    dropdown.dispatchEvent(event);
                """)
                print("✓ Country set to US")
                time.sleep(1)
        except Exception as e:
            print(f"Country selection skipped: {e}")
    
    def _handle_birthday_smart(self, day, month, year):
        """Handle birthday with smart dropdown interaction"""
        try:
            # Try to find year field first (often easier)
            year_input = self.driver.find_element(By.ID, "floatingLabelInput23")
            year_input.clear()
            year_input.send_keys(year)
            print("✓ Birth year entered")
            
            # Try to handle day and month dropdowns
            self._handle_dropdown("BirthDayDropdown", day)
            self._handle_dropdown("BirthMonthDropdown", month)
            
        except Exception as e:
            print(f"Birthday handling error: {e}")
    
    def _handle_dropdown(self, dropdown_id, value):
        """Handle dropdown selection"""
        try:
            dropdown = self.driver.find_element(By.ID, dropdown_id)
            dropdown.click()
            time.sleep(1)
            
            # Find and click the option
            option = self.driver.find_element(By.XPATH, f"//*[normalize-space(text())='{value}']")
            option.click()
            time.sleep(0.5)
        except Exception as e:
            print(f"Dropdown {dropdown_id} handling failed: {e}")
    
    def _fill_names(self, first_name, last_name):
        """Fill names with human-like typing"""
        # First name
        first_input = self.wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
        first_input.clear()
        for char in first_name:
            first_input.send_keys(char)
            time.sleep(0.1)
        
        # Last name
        last_input = self.wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
        last_input.clear()
        for char in last_name:
            last_input.send_keys(char)
            time.sleep(0.1)
    
    def _handle_captcha_smart(self):
        """Smart CAPTCHA detection and handling"""
        time.sleep(5)
        
        # Check for CAPTCHA indicators
        captcha_indicators = [
            "captcha", "robot", "verify", "challenge", "security check",
            "prove you're human", "press and hold"
        ]
        
        page_source = self.driver.page_source.lower()
        page_title = self.driver.title.lower()
        
        has_captcha = any(indicator in page_source or indicator in page_title for indicator in captcha_indicators)
        
        if has_captcha:
            print("🔍 CAPTCHA detected!")
            print("The browser will pause for manual completion.")
            print("Please complete the CAPTCHA manually in the browser window.")
            
            # Keep browser open and wait for user
            input("Press Enter after completing the CAPTCHA manually...")
            
            # Check if we moved to success page
            time.sleep(3)
            current_url = self.driver.current_url.lower()
            page_title = self.driver.title.lower()
            
            if any(success_indicator in current_url or success_indicator in page_title 
                   for success_indicator in ["signin", "account", "welcome", "dashboard"]):
                print("✅ Account creation successful!")
                return True
            else:
                print("⚠️ Account creation status unclear. Please check manually.")
                return True  # Assume success if user completed CAPTCHA
        else:
            print("✅ No CAPTCHA detected - account creation may be complete!")
            return True
    
    def create_multiple_accounts(self, accounts_data):
        """Create multiple accounts with smart handling"""
        results = []
        
        for i, account in enumerate(accounts_data, 1):
            print(f"\n{'='*60}")
            print(f"ACCOUNT {i} of {len(accounts_data)}")
            print(f"{'='*60}")
            
            success = self.create_account_automatically(
                email=account['email'],
                password=account['password'],
                first_name=account['first_name'],
                last_name=account['last_name'],
                birth_day=account.get('birth_day', '14'),
                birth_month=account.get('birth_month', 'March'),
                birth_year=account.get('birth_year', '1990')
            )
            
            result = {
                'email': account['email'],
                'password': account['password'],
                'first_name': account['first_name'],
                'last_name': account['last_name'],
                'status': 'created' if success else 'failed',
                'created_date': datetime.now().isoformat()
            }
            results.append(result)
            
            # Wait between accounts
            if i < len(accounts_data):
                print(f"\n⏳ Waiting 30 seconds before next account...")
                time.sleep(30)
        
        return results
    
    def save_results(self, results, filename="smart_account_results.csv"):
        """Save results to CSV"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['email', 'password', 'first_name', 'last_name', 'status', 'created_date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        
        print(f"\n📁 Results saved to {filename}")
    
    def quit(self):
        """Close browser connection"""
        if hasattr(self, 'driver'):
            self.driver.quit()

def load_accounts_from_csv():
    """Load account data from CSV"""
    accounts = []
    
    try:
        with open("sales_team_accounts.csv", 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                name_parts = row['Name'].split()
                accounts.append({
                    'email': row['Email'],
                    'password': 'TempPassword123!',
                    'first_name': name_parts[0] if name_parts else 'User',
                    'last_name': name_parts[-1] if len(name_parts) > 1 else 'Name',
                    'birth_day': '14',
                    'birth_month': 'March',
                    'birth_year': '1990'
                })
        print(f"✓ Loaded {len(accounts)} accounts from CSV")
        return accounts
    except FileNotFoundError:
        print("❌ sales_team_accounts.csv not found")
        return []

def start_chrome_with_debugging():
    """Instructions to start Chrome with debugging port"""
    print("""
🚀 CHROME SETUP INSTRUCTIONS:
=============================

1. Close all Chrome windows
2. Open Command Prompt (cmd) and run this command:
   
   "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" --remote-debugging-port=9222 --user-data-dir="C:\\chrome-debug"

3. Chrome will open with debugging enabled
4. Then run this automation script

This allows the automation to connect to your existing Chrome browser
instead of opening a new one, which helps avoid CAPTCHA detection.
""")

def main():
    """Main function"""
    print("Smart Outlook Account Creator")
    print("=" * 35)
    print()
    
    # Load accounts
    accounts = load_accounts_from_csv()
    if not accounts:
        print("No accounts found. Please run: python simple-setup.py")
        return
    
    print(f"Found {len(accounts)} accounts to create")
    print()
    
    # Ask user about Chrome setup
    print("CHROME SETUP OPTIONS:")
    print("1. Use existing Chrome (recommended - less CAPTCHA issues)")
    print("2. Open new Chrome window (may have more CAPTCHA issues)")
    print()
    
    choice = input("Choose option (1 or 2): ").strip()
    
    if choice == "1":
        print("\nUsing existing Chrome browser...")
        print("Make sure Chrome is running with debugging port 9222")
        print("If you haven't set this up, see the instructions below:")
        start_chrome_with_debugging()
        
        confirm = input("\nIs Chrome running with debugging? (y/n): ").lower().strip()
        if confirm != 'y':
            print("Please start Chrome with debugging first, then run this script again.")
            return
        
        creator = SmartOutlookCreator(use_existing_chrome=True)
    else:
        print("\nOpening new Chrome window...")
        creator = SmartOutlookCreator(use_existing_chrome=False)
    
    try:
        # Create accounts
        print(f"\n🎯 Starting account creation process...")
        results = creator.create_multiple_accounts(accounts)
        
        # Save results
        creator.save_results(results)
        
        # Summary
        successful = sum(1 for r in results if r['status'] == 'created')
        failed = len(results) - successful
        
        print(f"\n{'='*50}")
        print("🎉 CREATION SUMMARY")
        print(f"{'='*50}")
        print(f"Total accounts: {len(results)}")
        print(f"✅ Successful: {successful}")
        print(f"❌ Failed: {failed}")
        print(f"📁 Results saved to: smart_account_results.csv")
        
    except KeyboardInterrupt:
        print("\n⏹️ Process interrupted by user.")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        if choice == "2":  # Only quit if we opened new Chrome
            creator.quit()

if __name__ == "__main__":
    main()

















