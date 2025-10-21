#!/usr/bin/env python3
"""
Outlook Account Automation - Uses Existing Chrome Browser
This version will try to use your existing Chrome browser instead of opening a new one
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import sys
import subprocess
import os

def create_outlook_account(username, password, country, dob, first_name, last_name):
    """Create a single Outlook account with all fields using existing Chrome"""
    
    print(f"Creating account: {username}@outlook.com")
    print(f"Email: {username}@outlook.com")
    print(f"Password: {password}")
    print(f"Country: {country}")
    print(f"DOB: {dob}")
    print(f"Name: {first_name} {last_name}")
    
    driver = None
    try:
        # Setup Chrome driver to use existing Chrome
        print("Setting up Chrome driver to use existing Chrome...")
        options = webdriver.ChromeOptions()
        
        # Try to connect to existing Chrome first
        options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        
        try:
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
            print("✅ Connected to existing Chrome browser")
        except Exception as e:
            print(f"❌ Could not connect to existing Chrome: {e}")
            print("🔄 Starting new Chrome instance...")
            # Remove debugger address for new instance
            options = webdriver.ChromeOptions()
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-blink-features=AutomationControlled")
            options.add_experimental_option("excludeSwitches", ["enable-automation"])
            options.add_experimental_option('useAutomationExtension', False)
            driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
            print("✅ Started new Chrome instance")
        
        wait = WebDriverWait(driver, 20)
        
        # Navigate to signup
        print("🌐 Opening Outlook signup page...")
        driver.get("https://signup.live.com/")
        print("✅ Opened signup page.")
        
        # Step 1: Email
        print("📧 Step 1: Filling email address...")
        email_input = wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
        email_input.clear()
        email_input.send_keys(f"{username}@outlook.com")
        print(f"✅ Email entered: {username}@outlook.com")
        
        # Click Next
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']"))).click()
        print("✅ Email step completed")
        
        # Step 2: Password
        print("🔒 Step 2: Filling password...")
        password_input = wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput13")))
        password_input.send_keys(password)
        print("✅ Password entered")
        
        # Click Next
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']"))).click()
        print("✅ Password step completed")
        
        # Step 3: Country
        print("🌍 Step 3: Setting country...")
        try:
            dropdown_button = wait.until(EC.element_to_be_clickable((By.ID, "countryDropdownId")))
            driver.execute_script("""
                const dropdown = document.getElementById('countryDropdownId');
                dropdown.setAttribute('value', 'US');
                dropdown.querySelector('span[data-testid="truncatedSelectedText"]').textContent = 'United States';
                const event = new Event('change', { bubbles: true });
                dropdown.dispatchEvent(event);
            """)
            print("✅ Country set to United States")
        except Exception as e:
            print(f"⚠️ Country selection failed: {e}")
        
        # Step 4: Date of Birth
        print("📅 Step 4: Filling date of birth...")
        if dob:
            try:
                import re
                dob_parts = re.split(r'[-\/]', dob)
                if len(dob_parts) >= 3:
                    day, month, year = dob_parts
                    
                    # Convert month number to name
                    month_names = {
                        '01': 'January', '02': 'February', '03': 'March', '04': 'April',
                        '05': 'May', '06': 'June', '07': 'July', '08': 'August',
                        '09': 'September', '10': 'October', '11': 'November', '12': 'December'
                    }
                    if month_names.get(month):
                        month = month_names[month]
                    
                    print(f"📅 DOB: Day={day}, Month={month}, Year={year}")
                    
                    # Day dropdown
                    print(f"📅 Setting day to {day}...")
                    try:
                        day_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "BirthDayDropdown")))
                        day_dropdown.click()
                        time.sleep(1)
                        
                        day_option = wait.until(EC.element_to_be_clickable((By.XPATH, f"//div[@role='listbox']//*[text()='{day}']")))
                        day_option.click()
                        print(f"✅ Day {day} selected")
                    except Exception as e:
                        print(f"⚠️ Day selection failed: {e}")
                    
                    # Month dropdown
                    print(f"📅 Setting month to {month}...")
                    try:
                        month_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "BirthMonthDropdown")))
                        month_dropdown.click()
                        time.sleep(1)
                        
                        month_option = wait.until(EC.element_to_be_clickable((By.XPATH, f"//div[@role='listbox']//*[text()='{month}']")))
                        month_option.click()
                        print(f"✅ Month {month} selected")
                    except Exception as e:
                        print(f"⚠️ Month selection failed: {e}")
                    
                    # Year input
                    print(f"📅 Setting year to {year}...")
                    year_input = wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
                    year_input.send_keys(year)
                    print(f"✅ Year {year} entered")
                    
            except Exception as e:
                print(f"⚠️ DOB filling failed: {e}")
        
        # Click Next
        print("➡️ Clicking Next after DOB...")
        next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
        next_button.click()
        print("✅ DOB step completed")
        
        # Step 5: Names
        print("👤 Step 5: Filling names...")
        
        # First name
        print(f"👤 Setting first name to {first_name}...")
        first_name_input = wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
        first_name_input.send_keys(first_name)
        print(f"✅ First name '{first_name}' entered")
        
        # Last name
        print(f"👤 Setting last name to {last_name}...")
        last_name_input = wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
        last_name_input.send_keys(last_name)
        print(f"✅ Last name '{last_name}' entered")
        
        # Click Next
        print("➡️ Clicking Next after names...")
        next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
        next_button.click()
        print("✅ Names step completed")
        
        # Check for CAPTCHA
        print("🤖 Step 6: Checking for CAPTCHA...")
        time.sleep(3)
        page_source = driver.page_source.lower()
        captcha_indicators = ['captcha', 'verify', 'robot', 'challenge', 'press and hold', 'i\'m not a robot']
        
        if any(indicator in page_source for indicator in captcha_indicators):
            print("🤖 CAPTCHA detected! Please solve it manually...")
            print("⏳ Waiting for you to solve CAPTCHA...")
            input("Press Enter after solving CAPTCHA...")
        
        # Check if account creation was successful
        current_url = driver.current_url
        if 'signin' in current_url or 'account' in current_url or 'welcome' in current_url:
            print("🎉 Account created successfully!")
            return "success"
        else:
            print("⚠️ Account creation may have failed or requires manual intervention")
            return "failed"
            
    except Exception as e:
        print(f"❌ Error creating account: {e}")
        return "error"
    finally:
        if driver:
            print("🔒 Closing browser...")
            # Don't quit the driver if it's connected to existing Chrome
            try:
                if "debuggerAddress" not in str(driver.capabilities):
                    driver.quit()
                else:
                    print("🔗 Keeping existing Chrome browser open")
            except:
                pass

def main():
    if len(sys.argv) != 7:
        print("Usage: python outlook_existing_chrome_automation.py <username> <password> <country> <dob> <first_name> <last_name>")
        sys.exit(1)
    
    username, password, country, dob, first_name, last_name = sys.argv[1:7]
    
    # Debug output to see what we're receiving
    print(f"🔍 DEBUG - Received parameters:")
    print(f"  username: '{username}'")
    print(f"  password: '{password}'")
    print(f"  country: '{country}'")
    print(f"  dob: '{dob}'")
    print(f"  first_name: '{first_name}'")
    print(f"  last_name: '{last_name}'")
    
    result = create_outlook_account(username, password, country, dob, first_name, last_name)
    
    if result == "success":
        print("🎉 Account creation completed successfully!")
    elif result == "captcha_required":
        print("🤖 CAPTCHA required - please solve it manually and try again")
    else:
        print(f"❌ Account creation failed: {result}")

if __name__ == "__main__":
    main()
