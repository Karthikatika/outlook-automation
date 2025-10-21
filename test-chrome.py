#!/usr/bin/env python3
"""
Test Chrome Driver Setup
This script tests if Chrome and ChromeDriver are working properly
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os

def test_chrome_setup():
    """Test different Chrome setup methods"""
    print("Testing Chrome Driver Setup")
    print("=" * 30)
    
    methods = [
        ("WebDriver Manager", test_webdriver_manager),
        ("System Chrome", test_system_chrome),
        ("Minimal Setup", test_minimal_setup)
    ]
    
    for method_name, test_func in methods:
        print(f"\nTesting {method_name}...")
        try:
            driver = test_func()
            if driver:
                print(f"[OK] {method_name} - SUCCESS")
                driver.get("https://www.google.com")
                print(f"  Page title: {driver.title}")
                driver.quit()
                return True
            else:
                print(f"[X] {method_name} - FAILED")
        except Exception as e:
            print(f"[X] {method_name} - ERROR: {e}")
    
    print("\nAll methods failed. Please check your Chrome installation.")
    return False

def test_webdriver_manager():
    """Test webdriver-manager method"""
    try:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        driver_path = ChromeDriverManager().install()
        service = Service(driver_path)
        return webdriver.Chrome(service=service, options=options)
    except Exception as e:
        print(f"  WebDriver Manager error: {e}")
        return None

def test_system_chrome():
    """Test system Chrome method"""
    try:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Try common Chrome paths
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
        ]
        
        for chrome_path in chrome_paths:
            if os.path.exists(chrome_path):
                print(f"  Found Chrome at: {chrome_path}")
                options.binary_location = chrome_path
                return webdriver.Chrome(options=options)
        
        # Try without specifying path
        return webdriver.Chrome(options=options)
    except Exception as e:
        print(f"  System Chrome error: {e}")
        return None

def test_minimal_setup():
    """Test minimal setup"""
    try:
        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        
        return webdriver.Chrome(options=options)
    except Exception as e:
        print(f"  Minimal setup error: {e}")
        return None

def check_chrome_installation():
    """Check if Chrome is installed"""
    print("Checking Chrome Installation...")
    
    chrome_paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe")
    ]
    
    found = False
    for path in chrome_paths:
        if os.path.exists(path):
            print(f"[OK] Chrome found at: {path}")
            found = True
        else:
            print(f"[X] Chrome not found at: {path}")
    
    if not found:
        print("\nChrome not found! Please install Google Chrome from:")
        print("https://www.google.com/chrome/")
        return False
    
    return True

def main():
    """Main test function"""
    print("Chrome Driver Test Suite")
    print("=" * 25)
    
    # Check Chrome installation
    if not check_chrome_installation():
        return
    
    print("\nChrome is installed. Testing driver setup...")
    
    # Test Chrome setup
    if test_chrome_setup():
        print("\n[SUCCESS] Chrome setup is working!")
        print("You can now run the automation script.")
    else:
        print("\n[FAILED] Chrome setup failed.")
        print("Please try:")
        print("1. Reinstall Chrome")
        print("2. Update Chrome to latest version")
        print("3. Run: pip install --upgrade selenium webdriver-manager")

if __name__ == "__main__":
    main()
