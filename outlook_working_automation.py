#!/usr/bin/env python3
"""
Working Outlook Account Automation
Based on the user's proven working code
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import sys

def create_outlook_account(username, password, country, dob, first_name, last_name):
    """Create a single Outlook account with all fields using the working method"""
    
    print(f"Creating account: {username}@outlook.com")
    print(f"Email: {username}@outlook.com")
    print(f"Password: {password}")
    print(f"Country: {country}")
    print(f"DOB: {dob}")
    print(f"Name: {first_name} {last_name}")
    
    driver = None
    try:
        # Setup Chrome driver
        print("Setting up Chrome driver...")
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
        wait = WebDriverWait(driver, 20)
        
        # Navigate to signup
        print("Opening Outlook signup page...")
        driver.get("https://signup.live.com/")
        print("Opened signup page.")
        
        # Step 1: Email
        print("Step 1: Filling email address...")
        email_input = wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
        email_input.send_keys(f"{username}@outlook.com")
        
        # Click Next
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']"))).click()
        print("Email entered and Next clicked.")
        
        # Step 2: Password
        print("Step 2: Filling password...")
        password_input = wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput13")))
        password_input.send_keys(password)
        
        # Click Next
        wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']"))).click()
        print("Password entered and Next clicked.")
        
        # Step 3: Country
        print("Step 3: Setting country...")
        try:
            dropdown_button = wait.until(EC.element_to_be_clickable((By.ID, "countryDropdownId")))
            driver.execute_script("""
                const dropdown = document.getElementById('countryDropdownId');
                dropdown.setAttribute('value', 'US');
                dropdown.querySelector('span[data-testid="truncatedSelectedText"]').textContent = 'United States';
                const event = new Event('change', { bubbles: true });
                dropdown.dispatchEvent(event);
            """)
            print("Country set to United States via JS.")
        except Exception as e:
            print("Country selection failed", e)
        
        # Step 4: Date of Birth
        print("Step 4: Filling date of birth...")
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
                    
                    # Helper functions for dropdown handling
                    def open_dropdown(dropdown_id):
                        dropdown = wait.until(EC.element_to_be_clickable((By.ID, dropdown_id)))
                        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", dropdown)
                        time.sleep(0.3)
                        try:
                            dropdown.click()
                        except:
                            driver.execute_script("arguments[0].click();", dropdown)
                        wait.until(lambda d: d.find_element(By.ID, dropdown_id).get_attribute("aria-expanded") == "true")
                    
                    def select_option_text(container, option_text):
                        option = container.find_element(By.XPATH, f".//*[normalize-space(text()) = '{option_text}']")
                        driver.execute_script("arguments[0].scrollIntoView(true);", option)
                        time.sleep(0.2)
                        try:
                            option.click()
                        except:
                            driver.execute_script("arguments[0].click();", option)
                    
                    def find_dropdown_with_option(option_text):
                        menus = driver.find_elements(By.CSS_SELECTOR, "div[role='listbox']")
                        for menu in menus:
                            try:
                                menu.find_element(By.XPATH, f".//*[normalize-space(text())='{option_text}']")
                                return menu
                            except:
                                continue
                        return None
                    
                    # Day dropdown
                    print(f"Setting day to {day}...")
                    open_dropdown("BirthDayDropdown")
                    time.sleep(0.5)
                    day_container = find_dropdown_with_option(day)
                    if day_container:
                        select_option_text(day_container, day)
                        print(f"Day {day} selected.")
                    else:
                        print(f"Could not find day '{day}' in any dropdown menu.")
                    
                    # Month dropdown
                    print(f"Setting month to {month}...")
                    open_dropdown("BirthMonthDropdown")
                    time.sleep(0.5)
                    month_container = find_dropdown_with_option(month)
                    if month_container:
                        select_option_text(month_container, month)
                        print(f"Month {month} selected.")
                    else:
                        print(f"Could not find month '{month}' in any dropdown menu.")
                    
                    # Year input
                    print(f"Setting year to {year}...")
                    year_input = wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
                    year_input.send_keys(year)
                    print(f"Year set to {year}.")
                    
            except Exception as e:
                print(f"DOB filling failed: {e}")
        
        # Click Next
        print("Clicking Next after DOB...")
        next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
        next_button.click()
        print("Clicked Next button.")
        
        # Step 5: Names
        print("Step 5: Filling names...")
        
        # First name
        print(f"Setting first name to {first_name}...")
        first_name_input = wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
        first_name_input.send_keys(first_name)
        print(f"First name '{first_name}' entered.")
        
        # Last name
        print(f"Setting last name to {last_name}...")
        last_name_input = wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
        last_name_input.send_keys(last_name)
        print(f"Last name '{last_name}' entered.")
        
        # Click Next
        print("Clicking Next after names...")
        next_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-testid='primaryButton']")))
        next_button.click()
        print("Clicked Next button after entering names.")
        
        # Check for CAPTCHA
        print("Step 6: Checking for CAPTCHA...")
        time.sleep(3)  # Wait for page to load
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
        print("Usage: python outlook_working_automation.py <username> <password> <country> <dob> <first_name> <last_name>")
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
