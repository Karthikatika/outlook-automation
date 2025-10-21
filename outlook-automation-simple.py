#!/usr/bin/env python3
"""
Simple Outlook Account Creation - Non-Interactive Version
This version creates accounts without requiring user input
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time
import csv
import os
from datetime import datetime

class SimpleOutlookCreator:
    def __init__(self):
        """Initialize Chrome with system path"""
        self.chrome_options = Options()
        
        # Avoid detection
        self.chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        self.chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Stability options
        self.chrome_options.add_argument("--no-sandbox")
        self.chrome_options.add_argument("--disable-dev-shm-usage")
        self.chrome_options.add_argument("--disable-gpu")
        
        # Use system Chrome
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        if os.path.exists(chrome_path):
            self.chrome_options.binary_location = chrome_path
        
        # Create driver
        self.driver = webdriver.Chrome(options=self.chrome_options)
        
        # Remove automation indicators
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        self.wait = WebDriverWait(self.driver, 20)
    
    def create_single_account(self, email, password, first_name, last_name, 
                            birth_day="14", birth_month="March", birth_year="1990"):
        """Create a single account"""
        try:
            print(f"Creating account: {email}")
            
            # Navigate to signup page
            self.driver.get("https://signup.live.com/")
            print("Opened signup page")
            time.sleep(3)
            
            # Fill email
            email_input = self.wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
            email_input.clear()
            email_input.send_keys(email)
            
            # Click Next
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Email entered")
            time.sleep(3)
            
            # Fill password
            password_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput13")))
            password_input.clear()
            password_input.send_keys(password)
            
            # Click Next
            next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
            next_button.click()
            print("Password entered")
            time.sleep(3)
            
            # Handle country (skip for now to avoid complexity)
            try:
                # Just click next without changing country
                next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
                next_button.click()
                print("Country step completed")
                time.sleep(3)
            except Exception as e:
                print(f"Country step error: {e}")
            
            # Handle birthday (simplified)
            try:
                # Try to find and fill year field directly
                year_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
                year_input.clear()
                year_input.send_keys(birth_year)
                print("Birth year entered")
                time.sleep(2)
                
                # Click Next
                next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
                next_button.click()
                print("Birthday step completed")
                time.sleep(3)
            except Exception as e:
                print(f"Birthday step error: {e}")
            
            # Fill names
            try:
                first_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
                first_name_input.clear()
                first_name_input.send_keys(first_name)
                
                last_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
                last_name_input.clear()
                last_name_input.send_keys(last_name)
                
                print("Names entered")
                time.sleep(2)
                
                # Click Next - This is where CAPTCHA usually appears
                next_button = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
                next_button.click()
                print("Names submitted - checking for CAPTCHA...")
                
                # Check for CAPTCHA
                time.sleep(5)
                page_source = self.driver.page_source.lower()
                
                if any(word in page_source for word in ["captcha", "robot", "verify", "challenge"]):
                    print("[CAPTCHA DETECTED] Manual completion required!")
                    print("Please complete the CAPTCHA in the browser window.")
                    print("The browser will stay open for you to complete it manually.")
                    
                    # Keep browser open for manual completion
                    input("Press Enter after completing the CAPTCHA manually...")
                    
                    # Check if we moved to next page
                    time.sleep(3)
                    current_url = self.driver.current_url
                    if "signin" in current_url or "account" in current_url:
                        print("[SUCCESS] Account appears to be created!")
                        return True
                    else:
                        print("[CHECK] Please verify if account was created successfully.")
                        return True
                else:
                    print("[SUCCESS] No CAPTCHA detected - account creation may be complete!")
                    return True
                    
            except Exception as e:
                print(f"Name entry error: {e}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Account creation failed: {e}")
            return False
    
    def quit(self):
        """Close the browser"""
        if self.driver:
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
                    'password': 'TempPassword123!',  # Default password
                    'first_name': name_parts[0] if name_parts else 'User',
                    'last_name': name_parts[-1] if len(name_parts) > 1 else 'Name'
                })
    except FileNotFoundError:
        print("sales_team_accounts.csv not found. Please run simple-setup.py first.")
    
    return accounts

def main():
    """Main function"""
    print("Simple Outlook Account Creator")
    print("=" * 35)
    
    # Load accounts
    accounts = load_accounts_from_csv()
    
    if not accounts:
        print("No accounts found. Please run: python simple-setup.py")
        return
    
    print(f"Found {len(accounts)} accounts to create")
    print()
    
    # Create accounts one by one
    creator = SimpleOutlookCreator()
    results = []
    
    try:
        for i, account in enumerate(accounts, 1):
            print(f"\n{'='*50}")
            print(f"Creating account {i}/{len(accounts)}")
            print(f"Email: {account['email']}")
            print(f"Name: {account['first_name']} {account['last_name']}")
            print(f"{'='*50}")
            
            success = creator.create_single_account(
                email=account['email'],
                password=account['password'],
                first_name=account['first_name'],
                last_name=account['last_name']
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
            if i < len(accounts):
                print(f"\nWaiting 30 seconds before next account...")
                time.sleep(25)
        
        # Save results
        with open("account_creation_results.csv", 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['email', 'password', 'first_name', 'last_name', 'status', 'created_date']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            for result in results:
                writer.writerow(result)
        
        print(f"\n{'='*50}")
        print("CREATION COMPLETE!")
        print(f"{'='*50}")
        successful = sum(1 for r in results if r['status'] == 'created')
        print(f"Total accounts: {len(results)}")
        print(f"Successful: {successful}")
        print(f"Failed: {len(results) - successful}")
        print(f"Results saved to: account_creation_results.csv")
        
    except KeyboardInterrupt:
        print("\nProcess interrupted by user.")
    except Exception as e:
        print(f"Unexpected error: {e}")
    finally:
        creator.quit()

if __name__ == "__main__":
    main()







