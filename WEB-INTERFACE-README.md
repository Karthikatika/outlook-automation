# 🌐 Web Interface for Outlook Account Creation

This project provides multiple ways to create Outlook accounts from CSV files, with different levels of automation.

## 🚀 Quick Start Options

### Option 1: Simple Web Interface (Recommended)
**Best for: Easy setup, reliable operation**

```bash
# Start the simple web interface
start-simple-web.bat
```

Then open: `http://localhost:5001`

Windows helper script
---------------------
If you're on Windows, there's a helper PowerShell script to install dependencies and start the server after Node is installed:

```powershell
.\.\start-local.ps1
```
Run it from the project root in PowerShell. It will check for Node/npm, run `npm install`, run `npx playwright install`, and then start the server.

### Option 2: Full Web Interface (Advanced)
**Best for: Maximum automation with CAPTCHA handling**

```bash
# Start the full web interface
start-web-interface.bat
```

Then open: `http://localhost:5000`

### Option 3: Manual Process (Most Reliable)
**Best for: When automation fails, you want full control**

```bash
# Run manual account creator
python manual_account_creator.py
```

## 📋 CSV Format Required

Your CSV file must have these exact columns:

```csv
id,password,country,dob,firstname,lastname
john123,MyPass123,US,01/15/1990,John,Doe
jane456,SecurePass456,US,05/20/1985,Jane,Smith
mike789,StrongPass789,US,12/10/1988,Mike,Johnson
```

### Column Descriptions:
- **id**: Username part of email (will become username@outlook.com)
- **password**: Account password
- **country**: Country code (e.g., US, UK, CA)
- **dob**: Date of birth in MM/DD/YYYY format
- **firstname**: First name
- **lastname**: Last name

## 🎯 How Each Option Works

### 1. Simple Web Interface
- ✅ **Pros**: Easy to use, reliable, no Chrome conflicts
- ❌ **Cons**: Less automation, requires more manual steps
- 🔧 **Best for**: When you want a web interface but don't need full automation

### 2. Full Web Interface
- ✅ **Pros**: Maximum automation, handles CAPTCHAs, real-time updates
- ❌ **Cons**: May have Chrome conflicts, more complex setup
- 🔧 **Best for**: When you want full automation with minimal manual work

### 3. Manual Process
- ✅ **Pros**: 100% reliable, no technical issues, full control
- ❌ **Cons**: Requires manual work for each account
- 🔧 **Best for**: When automation fails or you prefer manual control

## 🛠️ Troubleshooting

### Chrome Driver Issues
If you get Chrome connection errors:

1. **Close all Chrome windows** before running automation
2. **Use the Simple Web Interface** instead
3. **Try the Manual Process** for guaranteed results

### CSV Format Issues
Make sure your CSV has:
- ✅ Exact column names (case-sensitive)
- ✅ No extra spaces in column names
- ✅ All required columns present
- ✅ Valid date format (MM/DD/YYYY)

### Web Interface Not Loading
1. Check if port 5000 or 5001 is already in use
2. Try a different port by editing the Python files
3. Make sure Python and Flask are installed

## 📊 Results and Tracking

All methods save results to CSV files:
- **Automated**: `account_creation_results.csv`
- **Manual**: `manual_account_results_[timestamp].csv`

Results include:
- Account email
- Creation status (success/failed)
- Timestamp
- Additional details

## 🔒 Security Notes

- **Passwords**: Use strong, unique passwords for each account
- **Data**: CSV files are stored locally, delete them after use
- **Privacy**: Account creation is done through official Microsoft signup

## 🆘 Getting Help

### If Simple Web Interface doesn't work:
Try the Manual Process - it's 100% reliable.

### If you get Chrome errors:
1. Close all Chrome windows
2. Restart your computer
3. Use the Manual Process instead

### If CSV upload fails:
1. Check your CSV format matches exactly
2. Make sure file is saved as .csv (not .xlsx)
3. Try the sample CSV file first

## 📁 File Structure

```
outlook-1/
├── web_account_creator.py          # Full web interface
├── simple_web_creator.py           # Simple web interface  
├── manual_account_creator.py       # Manual process
├── templates/
│   ├── index.html                  # Full web interface UI
│   └── simple_index.html           # Simple web interface UI
├── sample_accounts.csv             # Example CSV file
├── start-web-interface.bat         # Start full interface
├── start-simple-web.bat            # Start simple interface
└── WEB-INTERFACE-README.md         # This file
```

## 🎉 Success Tips

1. **Start with the sample CSV** to test the system
2. **Use the Simple Web Interface** for best reliability
3. **Keep CSV files small** (5-10 accounts at a time)
4. **Use the Manual Process** if automation fails
5. **Save your results** for tracking progress

---

**Need help?** Try the Manual Process - it always works! 🚀
