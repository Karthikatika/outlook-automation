#!/usr/bin/env python3
"""
Simple Web Interface for Outlook Account Creation
Uses Playwright instead of Selenium for better reliability
"""

from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
import threading
import time
import json
from datetime import datetime
import subprocess
import sys

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'data/uploads'

# Global variables for automation
automation_status = {
    'running': False,
    'current_account': None,
    'progress': 0,
    'total_accounts': 0,
    'completed': 0,
    'failed': 0,
    'results': [],
    'captcha_required': False
}

def ensure_upload_folder():
    """Ensure upload folder exists"""
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

def run_outlook_automation(csv_file_path):
    """Run the existing outlook automation script"""
    try:
        # Use the existing automation script
        result = subprocess.run([
            sys.executable, 'outlook-automation-undetected.py',
            '--csv', csv_file_path
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            return "success", result.stdout
        else:
            return "error", result.stderr
    except subprocess.TimeoutExpired:
        return "timeout", "Process timed out"
        except Exception as e:
        return "error", str(e)

def process_accounts_thread(csv_file_path):
    """Process accounts in a separate thread"""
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
        
        # Process each account individually
        for index, row in df.iterrows():
            if not automation_status['running']:
                break
                
            automation_status['current_account'] = f"{row['id']}@outlook.com"
            automation_status['progress'] = (index + 1) / len(df) * 100
            
            # Create individual CSV for this account
            individual_csv = f"temp_account_{index}.csv"
            pd.DataFrame([row]).to_csv(individual_csv, index=False)
            
            # Run automation for this account
            status, output = run_outlook_automation(individual_csv)
            
            # Record result
            result_data = {
                'account': f"{row['id']}@outlook.com",
                'status': status,
                'timestamp': datetime.now().isoformat(),
                'output': output[:200] if output else ""
            }
            automation_status['results'].append(result_data)
            
            if status == "success":
                automation_status['completed'] += 1
            else:
                automation_status['failed'] += 1
            
            # Clean up temp file
            if os.path.exists(individual_csv):
                os.remove(individual_csv)
            
            # Small delay between accounts
            time.sleep(2)
            
        automation_status['running'] = False
            
        except Exception as e:
        automation_status['error'] = str(e)
        automation_status['running'] = False

@app.route('/')
def index():
    """Main page"""
    return render_template('simple_index.html')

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
    thread = threading.Thread(target=process_accounts_thread, args=(file_path,))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'File uploaded and processing started', 'filename': filename})

@app.route('/status')
def get_status():
    """Get automation status"""
    return jsonify(automation_status)

@app.route('/continue')
def continue_automation():
    """Continue after CAPTCHA is solved"""
    automation_status['captcha_required'] = False
    return jsonify({'message': 'Continuing automation...'})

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
    results_file = 'account_creation_results.csv'
    df.to_csv(results_file, index=False)
    
    return send_file(results_file, as_attachment=True)

if __name__ == '__main__':
    ensure_upload_folder()
    app.run(debug=True, host='0.0.0.0', port=5001)