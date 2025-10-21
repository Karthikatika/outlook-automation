#!/usr/bin/env python3
"""
Automatic Outlook Account Creator Web Interface
Uses the simple automation for reliable account creation
"""

from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
import subprocess
import time
from datetime import datetime
import threading

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'data/uploads'

# Global variables for tracking
automation_status = {
    'running': False,
    'current_account': None,
    'progress': 0,
    'total_accounts': 0,
    'completed': 0,
    'failed': 0,
    'results': [],
    'current_step': 0,
    'account_data': None,
    'error': None
}

def ensure_upload_folder():
    """Ensure upload folder exists"""
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

def process_accounts_automation(csv_file_path):
    """Process accounts with automatic filling"""
    global automation_status
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file_path)
        
        # Validate required columns
        required_columns = ['id', 'password', 'country', 'dob', 'firstname', 'lastname']
        missing_columns = [col for col in required_columns if col not in df.columns]
        
        if missing_columns:
            automation_status['error'] = f"Missing columns: {', '.join(missing_columns)}"
            return
        
        automation_status['total_accounts'] = len(df)
        automation_status['running'] = True
        automation_status['error'] = None
        
        # Process each account
        for index, row in df.iterrows():
            if not automation_status['running']:
                break
                
            automation_status['current_account'] = f"{row['id']}@outlook.com"
            automation_status['progress'] = (index + 1) / len(df) * 100
            automation_status['account_data'] = {
                'email': f"{row['id']}@outlook.com",
                'password': row['password'],
                'country': row['country'],
                'dob': row['dob'],
                'firstname': row['firstname'],
                'lastname': row['lastname']
            }
            
            print(f"\n🚀 Processing account {index + 1}/{len(df)}: {row['id']}@outlook.com")
            
            # Run the automation script
            try:
                result = subprocess.run([
                    'python', 'outlook_existing_chrome_automation.py',
                    str(row['id']),
                    str(row['password']),
                    str(row['country']),
                    str(row['dob']),
                    str(row['firstname']),
                    str(row['lastname'])
                ], capture_output=True, text=True, timeout=300)
                
                if result.returncode == 0:
                    status = "success"
                    print(f"✅ Account {row['id']}@outlook.com created successfully")
                else:
                    status = "failed"
                    print(f"❌ Account {row['id']}@outlook.com failed: {result.stderr}")
                
            except subprocess.TimeoutExpired:
                status = "timeout"
                print(f"⏰ Account {row['id']}@outlook.com timed out")
            except Exception as e:
                status = "error"
                print(f"❌ Account {row['id']}@outlook.com error: {e}")
            
            # Record result
            result_data = {
                'account': f"{row['id']}@outlook.com",
                'status': status,
                'timestamp': datetime.now().isoformat(),
                'password': row['password'],
                'name': f"{row['firstname']} {row['lastname']}"
            }
            automation_status['results'].append(result_data)
            
            if status == "success":
                automation_status['completed'] += 1
            else:
                automation_status['failed'] += 1
            
            # Wait between accounts
            if index < len(df) - 1:
                print("⏳ Waiting 10 seconds before next account...")
                time.sleep(10)
        
        automation_status['running'] = False
        print(f"\n🎉 Automation completed! {automation_status['completed']} successful, {automation_status['failed']} failed")
        
    except Exception as e:
        automation_status['error'] = str(e)
        automation_status['running'] = False
        print(f"❌ Automation error: {e}")

@app.route('/')
def index():
    """Main page"""
    return render_template('auto_index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle CSV file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Please upload a CSV file'}), 400
    
    ensure_upload_folder()
    
    # Save file
    filename = f"{int(time.time())}_{file.filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # Start processing in background
    thread = threading.Thread(target=process_accounts_automation, args=(file_path,))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'File uploaded and automation started', 'filename': filename})

@app.route('/status')
def get_status():
    """Get automation status"""
    return jsonify(automation_status)

@app.route('/stop')
def stop_automation():
    """Stop automation"""
    automation_status['running'] = False
    return jsonify({'message': 'Automation stopped'})

@app.route('/download_results')
def download_results():
    """Download results as CSV"""
    if not automation_status['results']:
        return jsonify({'error': 'No results available'}), 400
    
    # Create results DataFrame
    df = pd.DataFrame(automation_status['results'])
    
    # Save to CSV
    results_file = 'auto_account_results.csv'
    df.to_csv(results_file, index=False)
    
    return send_file(results_file, as_attachment=True)

if __name__ == '__main__':
    ensure_upload_folder()
    app.run(debug=True, host='0.0.0.0', port=5003)
