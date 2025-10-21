#!/usr/bin/env python3
"""
Manual Outlook Account Creator
Generates step-by-step instructions for creating accounts manually
"""

import pandas as pd
import os
import webbrowser
import time
from datetime import datetime

def create_manual_instructions(csv_file_path):
    """Create manual instructions for account creation"""
    
    # Read CSV file
    df = pd.read_csv(csv_file_path)
    
    # Validate required columns
    required_columns = ['id', 'password', 'country', 'dob', 'firstname', 'lastname']
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        print(f"Error: Missing columns: {', '.join(missing_columns)}")
        return
    
    print("=" * 60)
    print("OUTLOOK ACCOUNT CREATION - MANUAL PROCESS")
    print("=" * 60)
    print()
    print("This will guide you through creating each account manually.")
    print("You'll need to solve CAPTCHAs and complete the signup process.")
    print()
    
    # Create results tracking
    results = []
    
    for index, row in df.iterrows():
        print(f"\n{'='*50}")
        print(f"ACCOUNT {index + 1} of {len(df)}")
        print(f"{'='*50}")
        print()
        
        # Account details
        email = f"{row['id']}@outlook.com"
        password = row['password']
        first_name = row['firstname']
        last_name = row['lastname']
        dob = row['dob']
        country = row['country']
        
        print(f"📧 Email: {email}")
        print(f"🔑 Password: {password}")
        print(f"👤 Name: {first_name} {last_name}")
        print(f"🎂 DOB: {dob}")
        print(f"🌍 Country: {country}")
        print()
        
        # Open browser
        print("🌐 Opening Outlook signup page...")
        webbrowser.open("https://signup.live.com/")
        
        print("\n📋 MANUAL STEPS:")
        print("1. Fill in the email address:", email)
        print("2. Click 'Next'")
        print("3. Enter password:", password)
        print("4. Click 'Next'")
        print("5. Select country:", country)
        print("6. Enter date of birth:", dob)
        print("7. Enter first name:", first_name)
        print("8. Enter last name:", last_name)
        print("9. Click 'Next'")
        print("10. Solve any CAPTCHA if required")
        print("11. Complete any additional verification steps")
        print()
        
        # Wait for user input
        input("Press Enter when you've completed this account (or type 'skip' to skip): ")
        
        # Ask for result
        result = input("Was the account created successfully? (y/n): ").lower()
        
        if result == 'y':
            status = "success"
            print("✅ Account created successfully!")
        else:
            status = "failed"
            print("❌ Account creation failed")
        
        # Record result
        results.append({
            'account': email,
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'password': password,
            'name': f"{first_name} {last_name}"
        })
        
        print(f"\nStatus: {status}")
        print("-" * 50)
        
        # Ask if user wants to continue
        if index < len(df) - 1:
            continue_choice = input("\nContinue to next account? (y/n): ").lower()
            if continue_choice != 'y':
                print("Stopping account creation process.")
                break
    
    # Save results
    results_df = pd.DataFrame(results)
    results_file = f"manual_account_results_{int(time.time())}.csv"
    results_df.to_csv(results_file, index=False)
    
    print(f"\n{'='*60}")
    print("ACCOUNT CREATION COMPLETE!")
    print(f"{'='*60}")
    print(f"📊 Results saved to: {results_file}")
    print(f"✅ Successful: {len([r for r in results if r['status'] == 'success'])}")
    print(f"❌ Failed: {len([r for r in results if r['status'] == 'failed'])}")
    print(f"📈 Total: {len(results)}")
    print()

def main():
    print("Manual Outlook Account Creator")
    print("=" * 40)
    print()
    
    # Get CSV file path
    csv_file = input("Enter path to your CSV file: ").strip()
    
    if not os.path.exists(csv_file):
        print(f"Error: File '{csv_file}' not found!")
        return
    
    try:
        create_manual_instructions(csv_file)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
