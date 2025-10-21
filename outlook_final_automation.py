#!/usr/bin/env python3
"""
Final Outlook Account Automation
Clean version without Unicode issues
"""

import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import sys

def create_outlook_account(username, password, country, dob, first_name, last_name):
    """Create a single Outlook account with all fields"""
    
    print(f"Creating account: {username}@outlook.com")
    print(f"Email: {username}@outlook.com")
    print(f"Password: {password}")
    print(f"Country: {country}")
    print(f"DOB: {dob}")
    print(f"Name: {first_name} {last_name}")
    
    driver = None
    try:
        # Setup Chrome with better options
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--disable-web-security")
        options.add_argument("--disable-features=VizDisplayCompositor")
        options.add_argument("--remote-debugging-port=9225")
        options.add_argument("--disable-extensions")
        options.add_argument("--disable-plugins")
        options.add_argument("--disable-gpu")
        
        # Create separate profile
        import tempfile
        temp_dir = tempfile.mkdtemp()
        options.add_argument(f"--user-data-dir={temp_dir}")
        
        print("Setting up Chrome driver...")
        driver = uc.Chrome(options=options, version_main=None)
        wait = WebDriverWait(driver, 30)
        
        # Remove automation indicators
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
        driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
        
        print("Chrome driver ready!")
        
        # Navigate to signup
        print("Opening Outlook signup page...")
        driver.get("https://signup.live.com/")
        time.sleep(5)
        
        # Step 1: Email
        print("Step 1: Filling email address...")
        email_input = wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
        email_input.clear()
        email_input.click()
        time.sleep(1)
        email_input.send_keys(f"{username}@outlook.com")
        time.sleep(2)
        
        # Click Next
        print("Clicking Next...")
        next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
        next_btn.click()
        time.sleep(5)
        
        # Step 2: Password
        print("Step 2: Filling password...")
        password_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="password"]')))
        password_input.clear()
        password_input.click()
        time.sleep(1)
        password_input.send_keys(password)
        time.sleep(2)
        
        # Click Next
        print("Clicking Next...")
        next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
        next_btn.click()
        time.sleep(5)
        
        # Step 3: Country and DOB (this is where you are now)
        print("Step 3: Filling country and date of birth...")
        
        # Country selection
        try:
            country_selectors = [
                (By.CSS_SELECTOR, 'select[name="Country"]'),
                (By.CSS_SELECTOR, 'select[id*="country"]'),
                (By.CSS_SELECTOR, 'select[data-testid*="country"]')
            ]
            
            country_filled = False
            for selector in country_selectors:
                try:
                    country_element = driver.find_element(*selector)
                    country_element.click()
                    time.sleep(2)
                    
                    # Try to select United States
                    us_options = [
                        "//option[contains(text(), 'United States')]",
                        "//option[contains(text(), 'US')]",
                        "//option[contains(text(), 'USA')]"
                    ]
                    
                    for us_xpath in us_options:
                        try:
                            us_option = driver.find_element(By.XPATH, us_xpath)
                            us_option.click()
                            country_filled = True
                            print("Country selected: United States")
                            break
                        except:
                            continue
                    
                    if country_filled:
                        break
                except:
                    continue
            
            if not country_filled:
                print("Country selection skipped")
        except Exception as e:
            print(f"Country selection failed: {e}")
        
        # Date of Birth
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
                    
                    print(f"DOB: Day={day}, Month={month}, Year={year}")
                    
                    # Month dropdown
                    try:
                        month_selectors = [
                            (By.CSS_SELECTOR, 'select[name*="month"]'),
                            (By.CSS_SELECTOR, 'select[id*="month"]'),
                            (By.CSS_SELECTOR, 'select[data-testid*="month"]')
                        ]
                        
                        month_filled = False
                        for selector in month_selectors:
                            try:
                                month_dropdown = driver.find_element(*selector)
                                month_dropdown.click()
                                time.sleep(1)
                                month_option = driver.find_element(By.XPATH, f"//option[text()='{month}']")
                                month_option.click()
                                month_filled = True
                                print(f"Month {month} selected")
                                break
                            except:
                                continue
                        
                        if not month_filled:
                            print("Month selection failed")
                    except Exception as e:
                        print(f"Month selection failed: {e}")
                    
                    # Day dropdown
                    try:
                        day_selectors = [
                            (By.CSS_SELECTOR, 'select[name*="day"]'),
                            (By.CSS_SELECTOR, 'select[id*="day"]'),
                            (By.CSS_SELECTOR, 'select[data-testid*="day"]')
                        ]
                        
                        day_filled = False
                        for selector in day_selectors:
                            try:
                                day_dropdown = driver.find_element(*selector)
                                day_dropdown.click()
                                time.sleep(1)
                                day_option = driver.find_element(By.XPATH, f"//option[text()='{day}']")
                                day_option.click()
                                day_filled = True
                                print(f"Day {day} selected")
                                break
                            except:
                                continue
                        
                        if not day_filled:
                            print("Day selection failed")
                    except Exception as e:
                        print(f"Day selection failed: {e}")
                    
                    # Year input
                    try:
                        year_selectors = [
                            (By.CSS_SELECTOR, 'input[name*="year"]'),
                            (By.CSS_SELECTOR, 'input[id*="year"]'),
                            (By.CSS_SELECTOR, 'input[data-testid*="year"]')
                        ]
                        
                        year_filled = False
                        for selector in year_selectors:
                            try:
                                year_input = driver.find_element(*selector)
                                year_input.clear()
                                year_input.click()
                                time.sleep(0.5)
                                year_input.send_keys(year)
                                year_filled = True
                                print(f"Year {year} filled")
                                break
                            except:
                                continue
                        
                        if not year_filled:
                            print("Year input failed")
                    except Exception as e:
                        print(f"Year input failed: {e}")
                    
                    # Click Next
                    print("Clicking Next...")
                    next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
                    next_btn.click()
                    time.sleep(5)
            except Exception as e:
                print(f"DOB filling failed: {e}")
        
        # Step 4: Names
        print("Step 4: Filling names...")
        
        # First name
        try:
            first_name_selectors = [
                (By.CSS_SELECTOR, 'input[name*="first"]'),
                (By.CSS_SELECTOR, 'input[id*="first"]'),
                (By.CSS_SELECTOR, 'input[data-testid*="first"]')
            ]
            
            first_name_filled = False
            for selector in first_name_selectors:
                try:
                    first_name_input = driver.find_element(*selector)
                    first_name_input.clear()
                    first_name_input.click()
                    time.sleep(0.5)
                    first_name_input.send_keys(first_name)
                    first_name_filled = True
                    print(f"First name '{first_name}' filled")
                    break
                except:
                    continue
            
            if not first_name_filled:
                print("First name input failed")
        except Exception as e:
            print(f"First name failed: {e}")
        
        # Last name
        try:
            last_name_selectors = [
                (By.CSS_SELECTOR, 'input[name*="last"]'),
                (By.CSS_SELECTOR, 'input[id*="last"]'),
                (By.CSS_SELECTOR, 'input[data-testid*="last"]')
            ]
            
            last_name_filled = False
            for selector in last_name_selectors:
                try:
                    last_name_input = driver.find_element(*selector)
                    last_name_input.clear()
                    last_name_input.click()
                    time.sleep(0.5)
                    last_name_input.send_keys(last_name)
                    last_name_filled = True
                    print(f"Last name '{last_name}' filled")
                    break
                except:
                    continue
            
            if not last_name_filled:
                print("Last name input failed")
        except Exception as e:
            print(f"Last name failed: {e}")
        
        # Click Next
        print("Step 5: Finalizing account creation...")
        try:
            next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
            next_btn.click()
            time.sleep(5)
        except Exception as e:
            print(f"Final Next button failed: {e}")
        
        # Check for CAPTCHA
        print("Step 6: Checking for CAPTCHA...")
        page_source = driver.page_source.lower()
        captcha_indicators = ['captcha', 'verify', 'robot', 'challenge', 'press and hold', 'i\'m not a robot']
        
        if any(indicator in page_source for indicator in captcha_indicators):
            print("CAPTCHA detected! Please solve it manually...")
            print("Waiting for you to solve CAPTCHA...")
            input("Press Enter after solving CAPTCHA...")
        
        # Check if account creation was successful
        current_url = driver.current_url
        if 'signin' in current_url or 'account' in current_url or 'welcome' in current_url:
            print("Account created successfully!")
            return "success"
        else:
            print("Account creation may have failed or requires manual intervention")
            return "failed"
            
    except Exception as e:
        print(f"Error creating account: {e}")
        return "error"
    finally:
        if driver:
            print("Closing browser...")
            driver.quit()

def main():
    if len(sys.argv) != 7:
        print("Usage: python outlook_final_automation.py <username> <password> <country> <dob> <first_name> <last_name>")
        sys.exit(1)
    
    username, password, country, dob, first_name, last_name = sys.argv[1:7]
    
    result = create_outlook_account(username, password, country, dob, first_name, last_name)
    
    if result == "success":
        print("Account creation completed successfully!")
    elif result == "captcha_required":
        print("CAPTCHA required - please solve it manually and try again")
    else:
        print(f"Account creation failed: {result}")

if __name__ == "__main__":
    main()
