#!/usr/bin/env python3
"""
Open Outlook Web Suite in Existing Chrome Browser
This opens the Outlook webmail interface in your existing Chrome browser
"""

import webbrowser
import time
import subprocess
import sys

def open_in_existing_chrome():
    """Open Microsoft signup page in existing Chrome browser"""
    print("Opening Outlook signup page in your existing Chrome browser...")
    print("This will help avoid CAPTCHA detection issues.")
    print()
    
    try:
        # Try to open in existing Chrome window
        chrome_paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Users\{}\AppData\Local\Google\Chrome\Application\chrome.exe".format(subprocess.getoutput("whoami").strip())
        ]
        
        chrome_found = False
        for chrome_path in chrome_paths:
            try:
                # Open in existing Chrome window (reuse existing window)
                subprocess.Popen([chrome_path, "--new-tab", "https://signup.live.com/"])
                chrome_found = True
                break
            except FileNotFoundError:
                continue
        
        if not chrome_found:
            # Fallback to default browser
            print("Chrome not found, using default browser...")
            webbrowser.open("https://signup.live.com/")
        
        print("SUCCESS: Signup page opened in Chrome!")
        print()
        print("IMPORTANT SECURITY TIPS:")
        print("1. Use ONLY this Chrome window for all accounts")
        print("2. DON'T open new Chrome windows or incognito")
        print("3. Clear cookies/cache if CAPTCHA keeps failing")
        print("4. Wait 30-60 seconds between each account")
        print("5. Don't switch to other browsers")
        print()
        
        # Wait a moment
        time.sleep(3)
        
        # Ask if user wants to open another tab in same window
        while True:
            another = input("Open another signup tab in the SAME Chrome window? (y/n): ").lower().strip()
            if another == 'y':
                try:
                    for chrome_path in chrome_paths:
                        try:
                            subprocess.Popen([chrome_path, "--new-tab", "https://signup.live.com/"])
                            break
                        except FileNotFoundError:
                            continue
                    print("SUCCESS: Another signup tab opened in same Chrome window!")
                except:
                    webbrowser.open("https://signup.live.com/")
                    print("SUCCESS: Another signup tab opened!")
                break
            elif another == 'n':
                break
            else:
                print("Please enter 'y' or 'n'")
        
        print()
        print("ACCOUNT CREATION INSTRUCTIONS:")
        print("1. Create your first account in the current tab")
        print("2. After completing, use the new tab for the next account")
        print("3. Keep using the SAME Chrome window for all accounts")
        print("4. This helps avoid detection and CAPTCHA issues")
        print()
        print("READY: Create accounts using the same Chrome window only!")
        
    except Exception as e:
        print(f"Error: {e}")
        print("Falling back to default browser...")
        webbrowser.open("https://signup.live.com/")
        print("Signup page opened in default browser.")

if __name__ == "__main__":
    open_in_existing_chrome()












