#!/usr/bin/env python3
"""
Outlook Account Generator for Sales Team
Helps generate account names and track setup progress
"""

import csv
import json
from datetime import datetime
from typing import List, Dict

class OutlookAccountGenerator:
    def __init__(self):
        self.accounts = []
        self.domain_options = ["@outlook.com", "@hotmail.com", "@live.com"]
    
    def generate_account_suggestions(self, first_name: str, last_name: str, role: str = "sales") -> List[str]:
        """Generate multiple account name suggestions for a team member"""
        suggestions = []
        
        # Option 1: FirstName.LastName
        suggestions.append(f"{first_name.lower()}.{last_name.lower()}@outlook.com")
        
        # Option 2: FirstName.LastName.Role
        suggestions.append(f"{first_name.lower()}.{last_name.lower()}.{role}@outlook.com")
        
        # Option 3: Role.FirstName.LastName
        suggestions.append(f"{role}.{first_name.lower()}.{last_name.lower()}@outlook.com")
        
        # Option 4: FirstName + LastName initial + Role
        suggestions.append(f"{first_name.lower()}{last_name[0].lower()}.{role}@outlook.com")
        
        # Option 5: FirstName + Role
        suggestions.append(f"{first_name.lower()}.{role}@outlook.com")
        
        return suggestions
    
    def add_team_member(self, first_name: str, last_name: str, role: str = "sales", 
                       chosen_email: str = "", status: str = "pending"):
        """Add a team member to the tracking list"""
        suggestions = self.generate_account_suggestions(first_name, last_name, role)
        
        member_data = {
            "first_name": first_name,
            "last_name": last_name,
            "role": role,
            "suggested_emails": suggestions,
            "chosen_email": chosen_email,
            "status": status,  # pending, created, verified, active
            "created_date": datetime.now().isoformat(),
            "notes": ""
        }
        
        self.accounts.append(member_data)
        return member_data
    
    def update_account_status(self, first_name: str, last_name: str, status: str, notes: str = ""):
        """Update the status of an account"""
        for account in self.accounts:
            if (account["first_name"].lower() == first_name.lower() and 
                account["last_name"].lower() == last_name.lower()):
                account["status"] = status
                account["notes"] = notes
                account["updated_date"] = datetime.now().isoformat()
                return True
        return False
    
    def save_to_csv(self, filename: str = "outlook_accounts.csv"):
        """Save accounts to CSV file for easy tracking"""
        if not self.accounts:
            print("No accounts to save.")
            return
        
        fieldnames = ["first_name", "last_name", "role", "chosen_email", "status", 
                     "created_date", "updated_date", "notes"]
        
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for account in self.accounts:
                row = {field: account.get(field, "") for field in fieldnames}
                writer.writerow(row)
        
        print(f"Accounts saved to {filename}")
    
    def save_to_json(self, filename: str = "outlook_accounts.json"):
        """Save accounts to JSON file with full details"""
        with open(filename, 'w', encoding='utf-8') as jsonfile:
            json.dump(self.accounts, jsonfile, indent=2, ensure_ascii=False)
        
        print(f"Full account details saved to {filename}")
    
    def print_accounts_summary(self):
        """Print a summary of all accounts"""
        if not self.accounts:
            print("No accounts created yet.")
            return
        
        print("\n" + "="*60)
        print("OUTLOOK ACCOUNTS SUMMARY")
        print("="*60)
        
        status_counts = {}
        for account in self.accounts:
            status = account["status"]
            status_counts[status] = status_counts.get(status, 0) + 1
        
        print(f"Total accounts: {len(self.accounts)}")
        for status, count in status_counts.items():
            print(f"  {status.title()}: {count}")
        
        print("\nDetailed List:")
        print("-" * 60)
        
        for i, account in enumerate(self.accounts, 1):
            print(f"{i}. {account['first_name']} {account['last_name']} ({account['role']})")
            print(f"   Email: {account['chosen_email'] or 'Not chosen'}")
            print(f"   Status: {account['status']}")
            if account['notes']:
                print(f"   Notes: {account['notes']}")
            print()

def main():
    """Interactive script to help create Outlook accounts"""
    generator = OutlookAccountGenerator()
    
    print("Outlook Account Generator for Sales Team")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. Add team member")
        print("2. Update account status")
        print("3. View accounts summary")
        print("4. Save accounts to files")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            first_name = input("Enter first name: ").strip()
            last_name = input("Enter last name: ").strip()
            role = input("Enter role (default: sales): ").strip() or "sales"
            
            account_data = generator.add_team_member(first_name, last_name, role)
            
            print(f"\nEmail suggestions for {first_name} {last_name}:")
            for i, email in enumerate(account_data["suggested_emails"], 1):
                print(f"  {i}. {email}")
            
            chosen = input(f"\nChoose an email (1-{len(account_data['suggested_emails'])}): ").strip()
            try:
                chosen_idx = int(chosen) - 1
                if 0 <= chosen_idx < len(account_data["suggested_emails"]):
                    account_data["chosen_email"] = account_data["suggested_emails"][chosen_idx]
                    print(f"Chosen email: {account_data['chosen_email']}")
                else:
                    print("Invalid choice. Email not set.")
            except ValueError:
                print("Invalid input. Email not set.")
        
        elif choice == "2":
            if not generator.accounts:
                print("No accounts to update.")
                continue
            
            print("\nCurrent accounts:")
            for i, account in enumerate(generator.accounts, 1):
                print(f"{i}. {account['first_name']} {account['last_name']}")
            
            try:
                idx = int(input("Enter account number: ")) - 1
                if 0 <= idx < len(generator.accounts):
                    account = generator.accounts[idx]
                    print(f"\nUpdating: {account['first_name']} {account['last_name']}")
                    
                    status = input("Enter new status (pending/created/verified/active): ").strip()
                    notes = input("Enter notes (optional): ").strip()
                    
                    generator.update_account_status(account["first_name"], account["last_name"], status, notes)
                    print("Status updated successfully!")
                else:
                    print("Invalid account number.")
            except ValueError:
                print("Invalid input.")
        
        elif choice == "3":
            generator.print_accounts_summary()
        
        elif choice == "4":
            generator.save_to_csv()
            generator.save_to_json()
            print("Files saved successfully!")
        
        elif choice == "5":
            print("Goodbye!")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
