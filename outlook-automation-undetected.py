#!/usr/bin/env python3
"""
Outlook Account Creation with Undetected Chrome
Uses undetected-chromedriver to avoid bot detection
"""

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import random
import json
import sys

class OutlookAutomation:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def setup_driver(self):
        """Setup undetected Chrome driver"""
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-web-security")
        options.add_argument("--disable-features=VizDisplayCompositor")
        
        # Use your existing Chrome profile
        options.add_argument("--user-data-dir=C:\\Users\\SIS241\\AppData\\Local\\Google\\Chrome\\User Data")
        options.add_argument("--profile-directory=Default")
        
        # Use undetected Chrome without experimental options
        self.driver = uc.Chrome(options=options, version_main=None)
        self.wait = WebDriverWait(self.driver, 20)
        
        # Remove automation indicators
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
        self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
        
    def human_type(self, element, text, delay_range=(0.05, 0.15)):
        """Type text with human-like delays"""
        for char in text:
            element.send_keys(char)
            time.sleep(random.uniform(*delay_range))
    
    def create_account(self, username, password, country, dob, first_name, last_name):
        """Create Outlook account with all details"""
        try:
            print(f"Creating account for {username}@outlook.com")
            
            # Navigate to signup
            self.driver.get("https://signup.live.com/")
            time.sleep(2 + random.uniform(0, 1))
            
            # Step 1: Email
            email_input = self.wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
            email_input.click()
            time.sleep(0.5)
            self.human_type(email_input, f"{username}@outlook.com")
            time.sleep(1)
            
            next_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
            next_btn.click()
            time.sleep(3)
            
            # Step 2: Password
            password_input = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="password"]')))
            password_input.click()
            time.sleep(0.5)
            self.human_type(password_input, password)
            time.sleep(1)
            
            next_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
            next_btn.click()
            time.sleep(3)
            
            # Step 3: Country (if needed)
            try:
                country_dropdown = self.driver.find_element(By.ID, "countryDropdownId")
                country_dropdown.click()
                time.sleep(1)
                us_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, "//*[text()='United States']")))
                us_option.click()
                time.sleep(1)
            except:
                print("Country selection skipped")
            
            # Step 4: Date of Birth
            if dob:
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
                    
                    print(f"Filling DOB: Day={day}, Month={month}, Year={year}")
                    
                    # Day dropdown
                    try:
                        day_dropdown = self.wait.until(EC.element_to_be_clickable((By.ID, "BirthDayDropdown")))
                        day_dropdown.click()
                        time.sleep(0.5)
                        
                        day_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, f"//*[text()='{day}']")))
                        day_option.click()
                        time.sleep(0.5)
                        print(f"Day {day} selected")
                    except Exception as e:
                        print(f"Day selection failed: {e}")
                    
                    # Month dropdown
                    try:
                        month_dropdown = self.wait.until(EC.element_to_be_clickable((By.ID, "BirthMonthDropdown")))
                        month_dropdown.click()
                        time.sleep(0.5)
                        
                        month_option = self.wait.until(EC.element_to_be_clickable((By.XPATH, f"//*[text()='{month}']")))
                        month_option.click()
                        time.sleep(0.5)
                        print(f"Month {month} selected")
                    except Exception as e:
                        print(f"Month selection failed: {e}")
                    
                    # Year input
                    try:
                        year_input = self.wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
                        year_input.click()
                        time.sleep(0.3)
                        year_input.clear()
                        self.human_type(year_input, year)
                        time.sleep(0.5)
                        print(f"Year {year} filled")
                    except Exception as e:
                        print(f"Year input failed: {e}")
                    
                    # Click Next
                    next_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
                    next_btn.click()
                    time.sleep(2)
            
            # Step 5: Names
            print("Filling names...")
            
            # First name
            try:
                first_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
                first_name_input.click()
                time.sleep(0.3)
                first_name_input.clear()
                self.human_type(first_name_input, first_name)
                time.sleep(0.5)
                print(f"First name '{first_name}' filled")
            except Exception as e:
                print(f"First name failed: {e}")
            
            # Last name
            try:
                last_name_input = self.wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
                last_name_input.click()
                time.sleep(0.3)
                last_name_input.clear()
                self.human_type(last_name_input, last_name)
                time.sleep(0.5)
                print(f"Last name '{last_name}' filled")
            except Exception as e:
                print(f"Last name failed: {e}")
            
            # Click Next
            try:
                next_btn = self.wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
                next_btn.click()
                time.sleep(3)
                print("Next button clicked after names")
            except Exception as e:
                print(f"Next button failed: {e}")
            
            # Check for CAPTCHA
            time.sleep(3)
            page_source = self.driver.page_source.lower()
            captcha_indicators = ['captcha', 'verify', 'robot', 'challenge', 'press and hold', 'i\'m not a robot']
            
            if any(indicator in page_source for indicator in captcha_indicators):
                print("CAPTCHA detected! Please solve it manually and press Enter to continue...")
                input("Press Enter after solving CAPTCHA...")
            
            # Check if account creation was successful
            current_url = self.driver.current_url
            if 'signin' in current_url or 'account' in current_url or 'welcome' in current_url:
                print("Account created successfully!")
                return True
            else:
                print("Account creation may have failed or requires manual intervention")
                return False
                
        except Exception as e:
            print(f"Error creating account: {e}")
            return False
    
    def close(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()

def main():
    if len(sys.argv) != 7:
        print("Usage: python outlook-automation-undetected.py <username> <password> <country> <dob> <first_name> <last_name>")
        sys.exit(1)
    
    username, password, country, dob, first_name, last_name = sys.argv[1:7]
    
    automation = OutlookAutomation()
    try:
        automation.setup_driver()
        success = automation.create_account(username, password, country, dob, first_name, last_name)
        if success:
            print("Account creation completed successfully!")
        else:
            print("Account creation failed or requires manual intervention")
    finally:
        automation.close()

if __name__ == "__main__":
    main()
