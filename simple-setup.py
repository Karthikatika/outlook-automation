#!/usr/bin/env python3
"""
Simple Outlook Account Setup for Sales Team
Easy-to-run script that doesn't require external dependencies
"""

import csv
from datetime import datetime

def main():
    print("Simple Outlook Account Setup for Sales Team")
    print("=" * 45)
    print()
    
    team_members = []
    
    print("Enter your sales team members (press Enter with empty name to finish):")
    print()
    
    while True:
        member_num = len(team_members) + 1
        print(f"Team member {member_num}:")
        
        first_name = input("  First name: ").strip()
        if not first_name:
            break
            
        last_name = input("  Last name: ").strip()
        if not last_name:
            print("  Last name is required!")
            continue
        
        # Generate email suggestions
        suggestions = [
            f"{first_name.lower()}.{last_name.lower()}@outlook.com",
            f"{first_name.lower()}.{last_name.lower()}.sales@outlook.com", 
            f"sales.{first_name.lower()}.{last_name.lower()}@outlook.com",
            f"{first_name.lower()}{last_name[0].lower()}.sales@outlook.com"
        ]
        
        print("  Email suggestions:")
        for i, email in enumerate(suggestions, 1):
            print(f"    {i}. {email}")
        
        choice = input("  Choose email (1-4) or press Enter for first option: ").strip()
        
        try:
            if choice:
                chosen_idx = int(choice) - 1
                if 0 <= chosen_idx < len(suggestions):
                    chosen_email = suggestions[chosen_idx]
                else:
                    chosen_email = suggestions[0]
            else:
                chosen_email = suggestions[0]
        except ValueError:
            chosen_email = suggestions[0]
        
        team_members.append({
            'first_name': first_name,
            'last_name': last_name,
            'email': chosen_email,
            'created_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        
        print(f"  ✓ Selected: {chosen_email}")
        print()
    
    if not team_members:
        print("No team members added. Exiting.")
        return
    
    # Save to CSV file
    filename = "sales_team_accounts.csv"
    with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['Name', 'Email', 'Status', 'Created Date', 'Notes']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for member in team_members:
            writer.writerow({
                'Name': f"{member['first_name']} {member['last_name']}",
                'Email': member['email'],
                'Status': 'pending',
                'Created Date': member['created_date'],
                'Notes': ''
            })
    
    # Display summary
    print("=" * 50)
    print("SETUP COMPLETE!")
    print("=" * 50)
    print(f"Created {len(team_members)} account suggestions")
    print(f"Saved to: {filename}")
    print()
    print("Your team members:")
    for i, member in enumerate(team_members, 1):
        print(f"  {i}. {member['first_name']} {member['last_name']}")
        print(f"     Email: {member['email']}")
        print()
    
    print("Next steps:")
    print("1. Open the CSV file to review all accounts")
    print("2. Go to https://outlook.live.com")
    print("3. Create accounts using the email addresses shown above")
    print("4. Update the 'Status' column in the CSV file as you create each account")
    print("5. Share the login credentials securely with your team")
    print()
    print("Account creation tips:")
    print("- Use strong, unique passwords for each account")
    print("- Enable two-factor authentication when possible")
    print("- Consider using a password manager to store credentials")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Please try again or contact support.")
    
    input("\nPress Enter to exit...")


