# Outlook Account Setup for Sales Team

This toolkit helps you create Outlook accounts for your sales team without requiring a custom domain.

## Quick Start

### Option 1: Windows Batch File (Easiest)
1. Double-click `setup-outlook-accounts.bat`
2. Follow the prompts to enter your team details
3. Review the generated account suggestions
4. Create accounts at https://outlook.live.com

### Option 2: Python Script
1. Run `python quick-start.py`
2. Follow the interactive prompts
3. Choose your team size and enter member details
4. Generate email suggestions and save to files

### Option 3: Full Control
1. Run `python outlook-account-generator.py`
2. Use all available features for detailed management
3. Track account creation progress
4. Export data in multiple formats

## Files Created

- `sales_team_accounts.csv` - Easy-to-read tracking file
- `sales_team_accounts.json` - Detailed account data
- `outlook-account-setup-guide.md` - Complete setup guide

## Account Types

### Free Personal Accounts
- **Domain**: @outlook.com, @hotmail.com, @live.com
- **Cost**: Free
- **Best for**: Small teams, testing, basic email needs

### Microsoft 365 Business Basic
- **Domain**: @yourcompany.onmicrosoft.com (can add custom domain later)
- **Cost**: $6/user/month (free trial available)
- **Best for**: Professional teams, centralized management

## Naming Conventions

The script generates multiple suggestions:
- `firstname.lastname@outlook.com`
- `firstname.lastname.sales@outlook.com`
- `sales.firstname.lastname@outlook.com`
- `firstname.lastname.initial.sales@outlook.com`

## Next Steps

1. **Run the setup script** to generate account suggestions
2. **Review the CSV file** with your team
3. **Create accounts** at https://outlook.live.com
4. **Update the CSV** as you create each account
5. **Share credentials securely** with your team

## Security Tips

- Use strong, unique passwords
- Enable two-factor authentication
- Store passwords in a secure password manager
- Regular security audits

## Requirements

- Python 3.6+ (for script functionality)
- Web browser (for account creation)
- Internet connection

## Support

For questions about:
- **Account creation**: Visit https://support.microsoft.com
- **Script issues**: Check the generated guide files
- **Business accounts**: Consider Microsoft 365 Business Basic

