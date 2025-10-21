#!/usr/bin/env python3
"""
Quick Start Script for Creating Outlook Accounts
Run this script to quickly set up accounts for your sales team
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the generator class directly
exec(open('outlook-account-generator.py').read())

def quick_setup():
    """Quick setup for common sales team scenarios"""
    generator = OutlookAccountGenerator()
    
    print("Quick Outlook Account Setup for Sales Team")
    print("=" * 45)
    
    # Common sales team scenarios
    scenarios = {
        "1": "Small team (3-5 people)",
        "2": "Medium team (6-10 people)", 
        "3": "Large team (10+ people)",
        "4": "Custom setup"
    }
    
    print("\nChoose your team size:")
    for key, value in scenarios.items():
        print(f"{key}. {value}")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == "1":
        setup_small_team(generator)
    elif choice == "2":
        setup_medium_team(generator)
    elif choice == "3":
        setup_large_team(generator)
    elif choice == "4":
        custom_setup(generator)
    else:
        print("Invalid choice. Starting custom setup...")
        custom_setup(generator)
    
    # Save results
    generator.save_to_csv("sales_team_accounts.csv")
    generator.save_to_json("sales_team_accounts.json")
    
    print("\n" + "="*50)
    print("SETUP COMPLETE!")
    print("="*50)
    print("Your account files have been saved:")
    print("- sales_team_accounts.csv (for tracking)")
    print("- sales_team_accounts.json (detailed data)")
    print("\nNext steps:")
    print("1. Review the accounts in the CSV file")
    print("2. Go to https://outlook.live.com to create accounts")
    print("3. Use the generated email addresses")
    print("4. Update the CSV file as you create each account")

def setup_small_team(generator):
    """Setup for small sales team"""
    print("\nSetting up small sales team...")
    print("Enter details for 3-5 team members:")
    
    for i in range(3):
        print(f"\nTeam member {i+1}:")
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        
        account_data = generator.add_team_member(first_name, last_name, "sales")
        
        print("Suggested emails:")
        for j, email in enumerate(account_data["suggested_emails"][:3], 1):
            print(f"  {j}. {email}")
        
        chosen = input("Choose email (1-3) or press Enter to skip: ").strip()
        if chosen in ["1", "2", "3"]:
            idx = int(chosen) - 1
            account_data["chosen_email"] = account_data["suggested_emails"][idx]
            print(f"Selected: {account_data['chosen_email']}")

def setup_medium_team(generator):
    """Setup for medium sales team"""
    print("\nSetting up medium sales team...")
    team_size = int(input("How many team members? (6-10): ") or "6")
    
    for i in range(min(team_size, 10)):
        print(f"\nTeam member {i+1}:")
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        
        account_data = generator.add_team_member(first_name, last_name, "sales")
        
        # Auto-select first suggestion for speed
        account_data["chosen_email"] = account_data["suggested_emails"][0]
        print(f"Auto-selected: {account_data['chosen_email']}")

def setup_large_team(generator):
    """Setup for large sales team"""
    print("\nSetting up large sales team...")
    team_size = int(input("How many team members? (10+): ") or "10")
    
    print("For large teams, we'll use a simplified naming convention:")
    print("Format: firstname.lastname@outlook.com")
    
    for i in range(min(team_size, 50)):  # Limit to 50 for safety
        print(f"\nTeam member {i+1}:")
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        
        account_data = generator.add_team_member(first_name, last_name, "sales")
        account_data["chosen_email"] = f"{first_name.lower()}.{last_name.lower()}@outlook.com"
        print(f"Generated: {account_data['chosen_email']}")

def custom_setup(generator):
    """Custom setup with full control"""
    print("\nCustom setup...")
    team_size = int(input("How many team members? ") or "1")
    
    for i in range(team_size):
        print(f"\nTeam member {i+1}:")
        first_name = input("First name: ").strip()
        last_name = input("Last name: ").strip()
        role = input("Role (default: sales): ").strip() or "sales"
        
        account_data = generator.add_team_member(first_name, last_name, role)
        
        print("Email suggestions:")
        for j, email in enumerate(account_data["suggested_emails"], 1):
            print(f"  {j}. {email}")
        
        chosen = input("Choose email number or enter custom email: ").strip()
        
        try:
            idx = int(chosen) - 1
            if 0 <= idx < len(account_data["suggested_emails"]):
                account_data["chosen_email"] = account_data["suggested_emails"][idx]
            else:
                print("Invalid choice.")
        except ValueError:
            # Custom email
            if chosen and "@" in chosen:
                account_data["chosen_email"] = chosen
            else:
                print("Invalid email format.")

if __name__ == "__main__":
    quick_setup()
