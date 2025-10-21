#!/usr/bin/env python3
"""
Demo of Outlook Account Setup
This shows you exactly what the setup process will look like
"""

import csv
from datetime import datetime

def demo():
    print("DEMO: Outlook Account Setup for Sales Team")
    print("=" * 45)
    print()
    print("This is what will happen when you run the setup:")
    print()
    
    # Demo team members
    demo_team = [
        {"first_name": "John", "last_name": "Smith"},
        {"first_name": "Jane", "last_name": "Doe"}, 
        {"first_name": "Mike", "last_name": "Wilson"}
    ]
    
    print("Example: Adding 3 team members")
    print()
    
    team_members = []
    
    for i, member in enumerate(demo_team, 1):
        first_name = member["first_name"]
        last_name = member["last_name"]
        
        print(f"Team member {i}:")
        print(f"  First name: {first_name}")
        print(f"  Last name: {last_name}")
        
        # Generate email suggestions
        suggestions = [
            f"{first_name.lower()}.{last_name.lower()}@outlook.com",
            f"{first_name.lower()}.{last_name.lower()}.sales@outlook.com", 
            f"sales.{first_name.lower()}.{last_name.lower()}@outlook.com",
            f"{first_name.lower()}{last_name[0].lower()}.sales@outlook.com"
        ]
        
        print("  Email suggestions:")
        for j, email in enumerate(suggestions, 1):
            print(f"    {j}. {email}")
        
        # Auto-select first option for demo
        chosen_email = suggestions[0]
        print(f"  ✓ Selected: {chosen_email}")
        print()
        
        team_members.append({
            'first_name': first_name,
            'last_name': last_name,
            'email': chosen_email,
            'created_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
    
    # Save demo CSV
    filename = "demo_sales_team_accounts.csv"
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
    
    print("=" * 50)
    print("DEMO COMPLETE!")
    print("=" * 50)
    print(f"Created {len(team_members)} account suggestions")
    print(f"Saved to: {filename}")
    print()
    print("Generated accounts:")
    for i, member in enumerate(team_members, 1):
        print(f"  {i}. {member['first_name']} {member['last_name']}")
        print(f"     Email: {member['email']}")
    print()
    print("Next steps when you run the real setup:")
    print("1. Go to https://outlook.live.com")
    print("2. Click 'Create free account'")
    print("3. Use the email addresses from your CSV file")
    print("4. Create strong passwords for each account")
    print("5. Update the CSV file as you create accounts")

if __name__ == "__main__":
    demo()
    input("\nPress Enter to continue...")


