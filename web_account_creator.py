#!/usr/bin/env python3
"""
Web Interface for Outlook Account Creation
Upload CSV file and automatically create accounts with manual CAPTCHA solving
"""

from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
import threading
import time
import json
from datetime import datetime
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import random

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'data/uploads'

# Global variables for automation
automation_status = {
    'running': False,
    'current_account': None,
    'progress': 0,
    'total_accounts': 0,
    'completed': 0,
    'failed': 0,
    'results': []
}

driver = None
wait = None

def ensure_upload_folder():
    """Ensure upload folder exists"""
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

def human_type(element, text, delay_range=(0.05, 0.15)):
    """Type text with human-like delays"""
    for char in text:
        element.send_keys(char)
        time.sleep(random.uniform(*delay_range))

def setup_driver():
    """Setup undetected Chrome driver"""
    global driver, wait
    options = uc.ChromeOptions()
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--disable-web-security")
    options.add_argument("--disable-features=VizDisplayCompositor")
    options.add_argument("--remote-debugging-port=9222")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-plugins")
    options.add_argument("--disable-images")
    options.add_argument("--disable-javascript")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-software-rasterizer")
    
    # Create a separate profile directory for automation
    import tempfile
    temp_dir = tempfile.mkdtemp()
    options.add_argument(f"--user-data-dir={temp_dir}")
    
    try:
        driver = uc.Chrome(options=options, version_main=None)
        wait = WebDriverWait(driver, 20)
        
        # Remove automation indicators
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
        driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
        
        print("Chrome driver setup successful")
            return True
        except Exception as e:
        print(f"Failed to setup Chrome driver: {e}")
            return False
    
def create_single_account(username, password, country, dob, first_name, last_name):
        """Create a single Outlook account"""
    global driver, wait
    
    try:
        print(f"Creating account for {username}@outlook.com")
        print(f"Password: {password}, Country: {country}, DOB: {dob}")
        print(f"Name: {first_name} {last_name}")
        
        # Navigate to signup
        driver.get("https://signup.live.com/")
        time.sleep(3 + random.uniform(0, 1))
        
        # Step 1: Email
        print("Step 1: Filling email...")
        email_input = wait.until(EC.element_to_be_clickable((By.NAME, "Email")))
        email_input.clear()
        email_input.click()
        time.sleep(0.5)
        human_type(email_input, f"{username}@outlook.com")
        time.sleep(1)
        
        next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
        next_btn.click()
        time.sleep(3)
        
        # Step 2: Password
        print("Step 2: Filling password...")
        password_input = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'input[type="password"]')))
        password_input.clear()
        password_input.click()
        time.sleep(0.5)
        human_type(password_input, password)
        time.sleep(1)
        
        next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
        next_btn.click()
            time.sleep(3)
            
        # Step 3: Country (if needed)
        try:
            country_dropdown = driver.find_element(By.ID, "countryDropdownId")
            country_dropdown.click()
            time.sleep(1)
            us_option = wait.until(EC.element_to_be_clickable((By.XPATH, "//*[text()='United States']")))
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
                    day_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "BirthDayDropdown")))
                    day_dropdown.click()
                    time.sleep(0.5)
                    
                    day_option = wait.until(EC.element_to_be_clickable((By.XPATH, f"//*[text()='{day}']")))
                    day_option.click()
                    time.sleep(0.5)
                    print(f"Day {day} selected")
                except Exception as e:
                    print(f"Day selection failed: {e}")
                
                # Month dropdown
                try:
                    month_dropdown = wait.until(EC.element_to_be_clickable((By.ID, "BirthMonthDropdown")))
                    month_dropdown.click()
                    time.sleep(0.5)
                    
                    month_option = wait.until(EC.element_to_be_clickable((By.XPATH, f"//*[text()='{month}']")))
                    month_option.click()
                    time.sleep(0.5)
                    print(f"Month {month} selected")
                except Exception as e:
                    print(f"Month selection failed: {e}")
                
                # Year input
                try:
                    year_input = wait.until(EC.element_to_be_clickable((By.ID, "floatingLabelInput23")))
                    year_input.click()
                    time.sleep(0.3)
                    year_input.clear()
                    human_type(year_input, year)
                    time.sleep(0.5)
                    print(f"Year {year} filled")
                except Exception as e:
                    print(f"Year input failed: {e}")
                
                # Click Next
                next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
                next_btn.click()
            time.sleep(2)
            
        # Step 5: Names
        print("Filling names...")
        
        # First name
        try:
            first_name_input = wait.until(EC.element_to_be_clickable((By.ID, "firstNameInput")))
            first_name_input.click()
            time.sleep(0.3)
            first_name_input.clear()
            human_type(first_name_input, first_name)
            time.sleep(0.5)
            print(f"First name '{first_name}' filled")
        except Exception as e:
            print(f"First name failed: {e}")
        
        # Last name
        try:
            last_name_input = wait.until(EC.element_to_be_clickable((By.ID, "lastNameInput")))
            last_name_input.click()
            time.sleep(0.3)
            last_name_input.clear()
            human_type(last_name_input, last_name)
            time.sleep(0.5)
            print(f"Last name '{last_name}' filled")
        except Exception as e:
            print(f"Last name failed: {e}")
        
        # Click Next
        try:
            next_btn = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, 'button[data-testid="primaryButton"]')))
            next_btn.click()
            time.sleep(3)
            print("Next button clicked after names")
        except Exception as e:
            print(f"Next button failed: {e}")
        
        # Check for CAPTCHA
            time.sleep(3)
        page_source = driver.page_source.lower()
        captcha_indicators = ['captcha', 'verify', 'robot', 'challenge', 'press and hold', 'i\'m not a robot']
        
        if any(indicator in page_source for indicator in captcha_indicators):
            print("CAPTCHA detected! Please solve it manually and press Enter to continue...")
            # This will be handled by the web interface
            return "captcha_required"
        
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

def process_accounts_thread(csv_file_path):
    """Process accounts in a separate thread"""
    global automation_status, driver, wait
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file_path)
        
        # Validate required columns
        required_columns = ['id', 'password', 'country', 'dob', 'firstname', 'lastname']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            automation_status['error'] = f"Missing columns: {', '.join(missing_columns)}"
            return
        
        automation_status['total_accounts'] = len(df)
        automation_status['running'] = True
        
        # Setup driver
        if not setup_driver():
            automation_status['error'] = "Failed to setup Chrome driver. Please make sure Chrome is installed and not running."
            return
        
        # Process each account
        for index, row in df.iterrows():
            if not automation_status['running']:
                break
                
            automation_status['current_account'] = f"{row['id']}@outlook.com"
            automation_status['progress'] = (index + 1) / len(df) * 100
            
            result = create_single_account(
                row['id'], 
                row['password'], 
                row['country'], 
                row['dob'], 
                row['firstname'], 
                row['lastname']
            )
            
            if result == "captcha_required":
                automation_status['captcha_required'] = True
                automation_status['current_account'] = f"{row['id']}@outlook.com"
                # Wait for user to solve CAPTCHA
                while automation_status.get('captcha_required', False):
                    time.sleep(1)
                continue
            
            # Record result
            result_data = {
                'account': f"{row['id']}@outlook.com",
                'status': result,
                'timestamp': datetime.now().isoformat()
            }
            automation_status['results'].append(result_data)
            
            if result == "success":
                automation_status['completed'] += 1
            else:
                automation_status['failed'] += 1
                
        automation_status['running'] = False
            
        except Exception as e:
        automation_status['error'] = str(e)
        automation_status['running'] = False
    finally:
        if driver:
            driver.quit()

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle CSV file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
        if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Please upload a CSV file'}), 400
    
    ensure_upload_folder()
    
    # Save file
    filename = f"{int(time.time())}_{file.filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # Start processing in background
    thread = threading.Thread(target=process_accounts_thread, args=(file_path,))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'File uploaded and processing started', 'filename': filename})

@app.route('/status')
def get_status():
    """Get automation status"""
    return jsonify(automation_status)

@app.route('/continue')
def continue_automation():
    """Continue after CAPTCHA is solved"""
    automation_status['captcha_required'] = False
    return jsonify({'message': 'Continuing automation...'})

@app.route('/stop')
def stop_automation():
    """Stop automation"""
    automation_status['running'] = False
    if driver:
        driver.quit()
    return jsonify({'message': 'Automation stopped'})

@app.route('/download_results')
def download_results():
    """Download results as CSV"""
    if not automation_status['results']:
        return jsonify({'error': 'No results available'}), 400
    
    # Create results DataFrame
    df = pd.DataFrame(automation_status['results'])
    
    # Save to CSV
    results_file = 'account_creation_results.csv'
    df.to_csv(results_file, index=False)
    
    return send_file(results_file, as_attachment=True)

if __name__ == '__main__':
    ensure_upload_folder()
    app.run(debug=True, host='0.0.0.0', port=5000)