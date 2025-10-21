#!/usr/bin/env python3
"""
Outlook Account Creation Web Automation
Simplified version that handles all form fields properly
"""

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import random
import pandas as pd
import sys

class OutlookWebAutomation:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Setup undetected Chrome driver"""
        try:
            options = uc.ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_argument("--disable-web-security")
            options.add_argument("--disable-features=VizDisplayCompositor")
            options.add_argument("--remote-debugging-port=9223")
            options.add_argument("--disable-extensions")
            options.add_argument("--disable-plugins")
            options.add_argument("--disable-gpu")
            
            # Create a separate profile directory for automation
            import tempfile
            temp_dir = tempfile.mkdtemp()
            options.add_argument(f"--user-data-dir={temp_dir}")
            
            self.driver = uc.Chrome(options=options, version_main=None)
            self.wait = WebDriverWait(self.driver, 30)
            
            # Remove automation indicators
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
            self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
            
            print("✅ Chrome driver setup successful")
            return True
        except Exception as e:
            print(f"❌ Failed to setup Chrome driver: {e}")
            return False
    
    def human_type(self, element, text, delay_range=(0.1, 0.3)):
        """Type text with human-like delays"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(*delay_range))
    
    def wait_and_click(self, selector, timeout=10):
        """Wait for element and click it"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(selector)
            )
            element.click()
            return True
        except Exception as e:
            print(f"❌ Failed to click {selector}: {e}")
            return False
    
    def wait_and_type(self, selector, text, timeout=10):
        """Wait for element and type text"""
        try:
            element = WebDriverWait(self.driver, timeout).until(
                EC.element_to_be_clickable(selector)
            )
            element.clear()
            element.click()
            time.sleep(0.5)
            self.human_type(element, text)
            return True
        except Exception as e:
            print(f"❌ Failed to type in {selector}: {e}")
            return False
    
    def create_account(self, username, password, country, dob, first_name, last_name):
        """Create Outlook account with all details"""
        try:
            print(f"\n🚀 Creating account for {username}@outlook.com")
            print(f"📧 Email: {username}@outlook.com")
            print(f"🔑 Password: {password}")
            print(f"🌍 Country: {country}")
            print(f"🎂 DOB: {dob}")
            print(f"👤 Name: {first_name} {last_name}")
            
            # Navigate to signup
            print("\n📱 Step 1: Opening Outlook signup page...")
            self.driver.get("https://signup.live.com/")
            time.sleep(3)
            
            # Step 1: Email
            print("📧 Step 2: Filling email address...")
            if not self.wait_and_type((By.NAME, "Email"), f"{username}@outlook.com"):
                return "email_failed"
            
            # Click Next
            if not self.wait_and_click((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')):
                return "next_failed"
            time.sleep(3)
            
            # Step 2: Password
            print("🔑 Step 3: Filling password...")
            if not self.wait_and_type((By.CSS_SELECTOR, 'input[type="password"]'), password):
                return "password_failed"
            
            # Click Next
            if not self.wait_and_click((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')):
                return "next_failed"
            time.sleep(3)
            
            # Step 3: Country
            print("🌍 Step 4: Selecting country...")
            try:
                country_selectors = [
                    (By.ID, "countryDropdownId"),
                    (By.CSS_SELECTOR, 'select[name="Country"]'),
                    (By.CSS_SELECTOR, 'select[id*="country"]')
                ]
                
                country_filled = False
                for selector in country_selectors:
                    try:
                        if self.wait_and_click(selector):
                            time.sleep(1)
                            # Try to select United States
                            us_option = self.driver.find_element(By.XPATH, "//option[contains(text(), 'United States') or contains(text(), 'US')]")
                            us_option.click()
                            country_filled = True
                            break
                    except:
                        continue
                
                if not country_filled:
                    print("⚠️ Country selection skipped (not found)")
                
                # Click Next
                if not self.wait_and_click((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')):
                    return "next_failed"
                time.sleep(3)
            except Exception as e:
                print(f"⚠️ Country selection failed: {e}")
            
            # Step 4: Date of Birth
            print("🎂 Step 5: Filling date of birth...")
            if dob:
                try:
                    import re
                    dob_parts = re.split(r'[-\/]', dob)
                    if len(dob_parts) >= 3:
                        day, month, year = dob_parts
                        
                        # Convert month number to name if needed
                        month_names = {
                            '01': 'January', '02': 'February', '03': 'March', '04': 'April',
                            '05': 'May', '06': 'June', '07': 'July', '08': 'August',
                            '09': 'September', '10': 'October', '11': 'November', '12': 'December'
                        }
                        if month_names.get(month):
                            month = month_names[month]
                        
                        print(f"📅 DOB: Day={day}, Month={month}, Year={year}")
                        
                        # Day dropdown
                        try:
                            if self.wait_and_click((By.ID, "BirthDayDropdown")):
                                time.sleep(1)
                                day_option = self.driver.find_element(By.XPATH, f"//option[text()='{day}']")
                                day_option.click()
                                time.sleep(0.5)
                        except:
                            print("⚠️ Day selection failed")
                        
                        # Month dropdown
                        try:
                            if self.wait_and_click((By.ID, "BirthMonthDropdown")):
                                time.sleep(1)
                                month_option = self.driver.find_element(By.XPATH, f"//option[text()='{month}']")
                                month_option.click()
                                time.sleep(0.5)
                        except:
                            print("⚠️ Month selection failed")
                        
                        # Year input
                        try:
                            year_selectors = [
                                (By.ID, "floatingLabelInput23"),
                                (By.CSS_SELECTOR, 'input[name*="year"]'),
                                (By.CSS_SELECTOR, 'input[id*="year"]')
                            ]
                            
                            year_filled = False
                            for selector in year_selectors:
                                try:
                                    if self.wait_and_type(selector, year):
                                        year_filled = True
                                        break
                                except:
                                    continue
                            
                            if not year_filled:
                                print("⚠️ Year input failed")
                        except:
                            print("⚠️ Year input failed")
                        
                        # Click Next
                        if not self.wait_and_click((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')):
                            return "next_failed"
                        time.sleep(3)
                except Exception as e:
                    print(f"⚠️ DOB filling failed: {e}")
            
            # Step 5: Names
            print("👤 Step 6: Filling names...")
            
            # First name
            try:
                first_name_selectors = [
                    (By.ID, "firstNameInput"),
                    (By.CSS_SELECTOR, 'input[name*="first"]'),
                    (By.CSS_SELECTOR, 'input[id*="first"]')
                ]
                
                first_name_filled = False
                for selector in first_name_selectors:
                    try:
                        if self.wait_and_type(selector, first_name):
                            first_name_filled = True
                            break
                    except:
                        continue
                
                if not first_name_filled:
                    print("⚠️ First name input failed")
            except:
                print("⚠️ First name input failed")
            
            # Last name
            try:
                last_name_selectors = [
                    (By.ID, "lastNameInput"),
                    (By.CSS_SELECTOR, 'input[name*="last"]'),
                    (By.CSS_SELECTOR, 'input[id*="last"]')
                ]
                
                last_name_filled = False
                for selector in last_name_selectors:
                    try:
                        if self.wait_and_type(selector, last_name):
                            last_name_filled = True
                            break
                    except:
                        continue
                
                if not last_name_filled:
                    print("⚠️ Last name input failed")
            except:
                print("⚠️ Last name input failed")
            
            # Click Next
            print("➡️ Step 7: Finalizing account creation...")
            if not self.wait_and_click((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')):
                return "next_failed"
            time.sleep(5)
            
            # Check for CAPTCHA
            print("🤖 Step 8: Checking for CAPTCHA...")
            page_source = self.driver.page_source.lower()
            captcha_indicators = ['captcha', 'verify', 'robot', 'challenge', 'press and hold', 'i\'m not a robot']
            
            if any(indicator in page_source for indicator in captcha_indicators):
                print("🚨 CAPTCHA detected! Please solve it manually...")
                return "captcha_required"
            
            # Check if account creation was successful
            current_url = self.driver.current_url
            if 'signin' in current_url or 'account' in current_url or 'welcome' in current_url:
                print("✅ Account created successfully!")
                return "success"
            else:
                print("⚠️ Account creation may have failed or requires manual intervention")
                return "failed"
                
        except Exception as e:
            print(f"❌ Error creating account: {e}")
            return "error"
    
    def close(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()

def main():
    if len(sys.argv) != 7:
        print("Usage: python outlook_web_automation.py <username> <password> <country> <dob> <first_name> <last_name>")
        sys.exit(1)
    
    username, password, country, dob, first_name, last_name = sys.argv[1:7]
    
    automation = OutlookWebAutomation()
    try:
        if not automation.setup_driver():
            print("❌ Failed to setup Chrome driver")
            sys.exit(1)
        
        result = automation.create_account(username, password, country, dob, first_name, last_name)
        
        if result == "success":
            print("🎉 Account creation completed successfully!")
        elif result == "captcha_required":
            print("🤖 CAPTCHA required - please solve it manually and try again")
        else:
            print(f"❌ Account creation failed: {result}")
            
    finally:
        automation.close()

if __name__ == "__main__":
    main()
