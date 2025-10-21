#!/usr/bin/env python3
"""
Outlook Account Creation - Fixed Version
Handles ChromeDriver issues and provides better error handling
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import time
import csv
import json
import os
from datetime import datetime

class OutlookAccountCreator:
    def __init__(self, headless=False):
        """Initialize the browser with better error handling"""
        self.chrome_options = Options()
        
        # Options to make browser look more human-like
        if headless:
            self.chrome_options.add_argument("--headless")
        
        # Avoid detection and improve stability
        self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        self.chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.chrome_options.add_experimental_option('useAutomationExtension', False)
        self.chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Additional stability options
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument("--disable-gpu")
        self.chrome_options.add_argument("--remote-debugging-port=9222")
        
        # Try to create driver with multiple fallback methods
        self.driver = None
        self._create_driver()
        
        if self.driver:
            # Remove automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.wait = WebDriverWait(self.driver, 20)
        else:
            raise Exception("Failed to create Chrome driver")
    
    def _create_driver(self):
        """Try multiple methods to create Chrome driver"""
        methods = [
            self._method_webdriver_manager,
            self._method_system_chrome,
            self._method_portable_chrome
        ]
        
        for method in methods:
            try:
                print(f"Trying {method.__name__}...")
                self.driver = method()
                if self.driver:
                    print(f"[OK] Success with {method.__name__}")
                    return
            except Exception as e:
                print(f"[X] Failed {method.__name__}: {e}")
                continue
        
        print("All methods failed. Please check Chrome installation.")
    
    def _method_webdriver_manager(self):
        """Method 1: Use webdriver-manager"""
        try:
            driver_path = ChromeDriverManager().install()
            service = Service(driver_path)
            return webdriver.Chrome(service=service, options=self.chrome_options)
        except Exception as e:
            print(f"WebDriver Manager failed: {e}")
            return None
    
    def _method_system_chrome(self):
        """Method 2: Use system Chrome"""
        try:
            # Try common Chrome paths
            chrome_paths = [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
            ]
            
            for chrome_path in chrome_paths:
                if os.path.exists(chrome_path):
                    self.chrome_options.binary_location = chrome_path
                    return webdriver.Chrome(options=self.chrome_options)
            
            # Try without specifying path
            return webdriver.Chrome(options=self.chrome_options)
        except Exception as e:
            print(f"System Chrome method failed: {e}")
            return None
    
    def _method_portable_chrome(self):
        """Method 3: Try with minimal options"""
        try:
            minimal_options = Options()
            minimal_options.add_argument("--no-sandbox")
            minimal_options.add_argument("--disable-dev-shm-usage")
            return webdriver.Chrome(options=minimal_options)
        except Exception as e:
            print(f"Portable Chrome method failed: {e}")
            return None
    
    def create_account_semi_automated(self, email, password, first_name, last_name, 
                                    birth_day="14", birth_month="March", birth_year="1990", 
                                    country="US"):
        """
        Semi-automated account creation that stops before CAPTCHA
        """
        try:
            print(f"Creating account: {email}")
            
            # Navigate to signup page
            self.driver.get("https://signup.live.com/")
            print("Opened signup page")
            time.sleep(2)
            
            # Fill email
            email_input = self.wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
            email_input.clear()
            email_input.send_keys(email)
            
            # Click Next
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Email entered")
            time.sleep(2)
            
            # Fill password
            password_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput13")))
            password_input.clear()
            password_input.send_keys(password)
            
            # Click Next
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Password entered")
            time.sleep(2)
            
            # Handle country selection
            try:
                dropdown_button = self.wait.until(EC.element_to_be_clickable((By.ID, "countryDropdownId")))
                self.driver.execute_script("""
                    const dropdown = document.getElementById('countryDropdownId');
                    dropdown.setAttribute('value', arguments[0]);
                    dropdown.querySelector('span[data-testid="truncatedSelectedText"]').textContent = arguments[1];
                    const event = new Event('change', { bubbles: true });
                    dropdown.dispatchEvent(event);
                """, country, "United States" if country == "US" else "Canada")
                print(f"Country set to {country}")
                time.sleep(1)
            except Exception as e:
                print(f"Country selection failed: {e}")
            
            # Handle birthday
            self._handle_birthday(birth_day, birth_month, birth_year)
            time.sleep(2)
            
            # Click Next
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Birthday entered")
            time.sleep(2)
            
            # Fill names
            first_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
            first_name_input.clear()
            first_name_input.send_keys(first_name)
            
            last_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
            last_name_input.clear()
            last_name_input.send_keys(last_name)
            
            # Click Next - This is where CAPTCHA usually appears
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Names entered - stopping before CAPTCHA")
            
            # Check for CAPTCHA
            time.sleep(3)
            if self._check_for_captcha():
                print("[WARNING] CAPTCHA detected! Manual intervention required.")
                print("Please complete the CAPTCHA manually and press Enter to continue...")
                input("Press Enter after completing CAPTCHA...")
                
                # Wait for next page or completion
                try:
                    self.wait.until(lambda d: "account" in d.current_url.lower() or "signin" in d.current_url.lower())
                    print("[SUCCESS] Account creation appears successful!")
                    return True
                except:
                    print("[FAILED] Account creation may have failed. Check the page.")
                    return False
            else:
                print("[SUCCESS] Account creation completed without CAPTCHA!")
                return True
                
        except Exception as e:
            print(f"[ERROR] Error creating account {email}: {e}")
            return False
    
    def _handle_birthday(self, day, month, year):
        """Handle birthday dropdowns"""
        try:
            # Day
            self._open_dropdown("BirthDayDropdown")
            time.sleep(0.5)
            day_container = self._find_dropdown_with_option(day)
            if day_container:
                self._select_option_text(day_container, day)
            
            # Month
            self._open_dropdown("BirthMonthDropdown")
            time.sleep(0.5)
            month_container = self._find_dropdown_with_option(month)
            if month_container:
                self._select_option_text(month_container, month)
            
            # Year
            year_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
            year_input.clear()
            year_input.send_keys(year)
            
        except Exception as e:
            print(f"Birthday handling error: {e}")
    
    def _open_dropdown(self, dropdown_id):
        """Open a dropdown menu"""
        dropdown = self.wait.until(EC.element_to_be_clickable((By.ID, dropdown_id)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown)
        time.sleep(0.3)
        try:
            dropdown.click()
        except:
            self.driver.execute_script("arguments[0].click();", dropdown)
        self.wait.until(lambda d: d.find_element(By.ID, dropdown_id).get_attribute("aria-expanded") == "true")
    
    def _select_option_text(self, container, option_text):
        """Select an option from dropdown"""
        option = container.find_element(By.XPATH, f".//*[normalize-space(text()) = '{option_text}']")
        self.driver.execute_script("arguments[0].scrollIntoView(true);", option)
        time.sleep(0.2)
        try:
            option.click()
        except:
            self.driver.execute_script("arguments[0].click();", option)
    
    def _find_dropdown_with_option(self, option_text):
        """Find dropdown containing specific option"""
        menus = self.driver.find_elements(By.CSS_SELECTOR, "div[role='listbox']")
        for menu in menus:
            try:
                menu.find_element(By.XPATH, f".//*[normalize-space(text())='{option_text}']")
                return menu
            except:
                continue
        return None
    
    def _check_for_captcha(self):
        """Check if CAPTCHA is present on the page"""
        captcha_indicators = [
            "captcha",
            "robot",
            "verify",
            "challenge",
            "security check"
        ]
        
        page_source = self.driver.page_source.lower()
        return any(indicator in page_source for indicator in captcha_indicators)
    
    def create_multiple_accounts(self, accounts_data):
        """Create multiple accounts with manual CAPTCHA handling"""
        results = []
        
        for i, account in enumerate(accounts_data, 1):
            print(f"\n{'='*50}")
            print(f"Creating account {i}/{len(accounts_data)}")
            print(f"{'='*50}")
            
            success = self.create_account_semi_automated(
                email=account['email'],
                password=account['password'],
                first_name=account['first_name'],
                last_name=account['last_name'],
                birth_day=account.get('birth_day', '14'),
                birth_month=account.get('birth_month', 'March'),
                birth_year=account.get('birth_year', '1990')
            )
            
            account['status'] = 'created' if success else 'failed'
            account['created_date'] = datetime.now().isoformat()
            results.append(account)
            
            # Wait between accounts to avoid rate limiting
            if i < len(accounts_data):
                print(f"Waiting 30 seconds before next account...")
                time.sleep(30)
        
        return results
    
    def save_results(self, results, filename="outlook_accounts_results.csv"):
        """Save creation results to CSV"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['email', 'password', 'first_name', 'last_name', 'status', 'created_date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        
        print(f"Results saved to {filename}")
    
    def quit(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()

def create_account_data_from_csv(csv_filename):
    """Load account data from CSV file"""
    accounts = []
    
    try:
        with open(csv_filename, 'r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                accounts.append({
                    'email': row['Email'],
                    'password': row.get('Password', 'TempPassword123!'),
                    'first_name': row['Name'].split()[0] if ' ' in row['Name'] else row['Name'],
                    'last_name': row['Name'].split()[-1] if ' ' in row['Name'] else '',
                    'birth_day': row.get('Birth Day', '14'),
                    'birth_month': row.get('Birth Month', 'March'),
                    'birth_year': row.get('Birth Year', '1990')
                })
    except FileNotFoundError:
        print(f"CSV file {csv_filename} not found.")
    
    return accounts

def main():
    """Main function to run the account creation process"""
    print("Outlook Account Creation - Fixed Semi-Automated Tool")
    print("=" * 55)
    print()
    
    # Check if we have account data
    csv_file = "sales_team_accounts.csv"
    accounts = create_account_data_from_csv(csv_file)
    
    if not accounts:
        print("No account data found. Please run the setup script first to generate account data.")
        print("Run: python simple-setup.py")
        return
    
    print(f"Found {len(accounts)} accounts to create")
    print()
    print("IMPORTANT NOTES:")
    print("- This tool will stop at CAPTCHA pages for manual completion")
    print("- You'll need to complete CAPTCHAs manually")
    print("- Rate limiting may apply (30-second delays between accounts)")
    print("- Keep the browser window visible during the process")
    print()
    
    confirm = input("Do you want to proceed? (y/n): ").lower().strip()
    if confirm != 'y':
        print("Cancelled by user.")
        return
    
    # Initialize the creator
    creator = OutlookAccountCreator(headless=False)
    
    try:
        # Create accounts
        results = creator.create_multiple_accounts(accounts)
        
        # Save results
        creator.save_results(results)
        
        # Summary
        successful = sum(1 for r in results if r['status'] == 'created')
        failed = len(results) - successful
        
        print(f"\n{'='*50}")
        print("CREATION SUMMARY")
        print(f"{'='*50}")
        print(f"Total accounts: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {failed}")
        print(f"Results saved to: outlook_accounts_results.csv")
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        creator.quit()

if __name__ == "__main__":
    main()

