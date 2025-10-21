# 🚀 Outlook Account Creator Website

A modern web interface for automatically creating Outlook accounts from CSV files. This tool automates the account creation process while handling CAPTCHAs manually when needed.

## ✨ Features

- **Modern Web Interface**: Beautiful, responsive design with real-time progress tracking
- **CSV Upload**: Upload CSV files with account details
- **Automated Form Filling**: Automatically fills Outlook signup forms
- **CAPTCHA Handling**: Pauses for manual CAPTCHA completion
- **Real-time Status**: Live updates on account creation progress
- **Error Handling**: Robust error handling and validation
- **Human-like Behavior**: Random delays and realistic typing patterns

## 📋 CSV Format

Your CSV file should have these columns (in any order):

```
username,password,country,dob,firstName,lastName
cannie.essa,$Champion99,United States,09-11-2000,Cannie,Essa
jessica.marrie,$Champion100,United States,20-03-1999,Jessica,Marrie
```

### Column Descriptions:
- **username**: The email username (without @outlook.com)
- **password**: Account password
- **country**: Country name (e.g., "United States")
- **dob**: Date of birth in format DD-MM-YYYY or DD/MM/YYYY
- **firstName**: First name
- **lastName**: Last name

## 🚀 Quick Start

### Option 1: Windows Batch File (Easiest)
1. Double-click `start-website.bat`
2. Wait for the server to start
3. Open your browser to `http://localhost:5178`
4. Upload your CSV file and start creating accounts

### Option 2: Manual Start
1. Install Node.js from https://nodejs.org
2. Open terminal/command prompt in this folder
3. Run: `npm install`
4. Run: `npm start`
5. Open browser to `http://localhost:5178`

## 🔧 How It Works

1. **Upload CSV**: Upload your CSV file with account details
2. **Review Accounts**: The website parses and validates your data
3. **Start Creation**: Click "Start Creation" for each account
4. **Automated Filling**: The tool automatically fills the Outlook signup form
5. **CAPTCHA Handling**: When CAPTCHA appears, solve it manually and click "Resume"
6. **Completion**: Account is created and status is updated

## 📊 Account Status

- **PENDING**: Account ready to be created
- **FILLING**: Currently filling the signup form
- **WAITING CAPTCHA**: Waiting for manual CAPTCHA completion
- **COMPLETED**: Account successfully created
- **FAILED**: Account creation failed (check notes for details)

## ⚠️ Important Notes

- **CAPTCHA Required**: You'll need to solve CAPTCHAs manually
- **Rate Limiting**: Wait between account creations to avoid detection
- **Browser Window**: Keep the browser window visible during automation
- **Internet Required**: Stable internet connection needed
- **Chrome Browser**: Uses Chrome/Chromium for automation

## 🛠️ Technical Details

- **Backend**: Node.js with Express
- **Frontend**: Vanilla HTML/CSS/JavaScript
- **Automation**: Playwright for browser automation
- **File Upload**: Multer for CSV processing
- **Browser**: Chrome/Chromium with stealth settings

## 🔒 Security & Privacy

- CSV files are processed locally and deleted after upload
- No data is sent to external servers
- Passwords are handled securely in memory only
- Browser automation runs locally on your machine

## 📁 File Structure

```
src/
├── server.js          # Main server file
├── web/
│   └── index.html     # Web interface
├── data/
│   └── uploads/       # Temporary CSV storage
sample_accounts.csv    # Example CSV file
start-website.bat      # Windows startup script
package.json           # Node.js dependencies
```

## 🐛 Troubleshooting

### Common Issues:

1. **"Node.js not found"**
   - Install Node.js from https://nodejs.org
   - Make sure to check "Add to PATH" during installation

2. **"Port already in use"**
   - Close other applications using port 5178
   - Or change the port in server.js

3. **"CSV upload failed"**
   - Check CSV format matches the required columns
   - Ensure file is saved as .csv format

4. **"Account creation failed"**
   - Check internet connection
   - Verify account details are correct
   - Try solving CAPTCHA manually

### Getting Help:

- Check the browser console for error messages
- Verify your CSV format matches the example
- Ensure all required fields are filled
- Check that passwords meet Outlook requirements

## 📝 License

This tool is for educational and personal use only. Please respect Microsoft's terms of service when creating accounts.

## 🤝 Contributing

Feel free to submit issues and enhancement requests!

---

**Happy Account Creating! 🎉**
















