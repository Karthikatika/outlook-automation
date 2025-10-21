#!/usr/bin/env python3
"""
Manual Outlook Account Creation Web Interface
Provides step-by-step guidance for creating accounts manually
"""

from flask import Flask, render_template, request, jsonify, send_file
import pandas as pd
import os
import webbrowser
import time
from datetime import datetime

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
    'account_data': None
}

def ensure_upload_folder():
    """Ensure upload folder exists"""
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

def process_accounts_manual(csv_file_path):
    """Process accounts with manual guidance"""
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
        
        # Process each account
        for index, row in df.iterrows():
            if not automation_status['running']:
                break
                
            automation_status['current_account'] = f"{row['id']}@outlook.com"
            automation_status['progress'] = (index + 1) / len(df) * 100
            automation_status['current_step'] = 0
            automation_status['account_data'] = {
                'email': f"{row['id']}@outlook.com",
                'password': row['password'],
                'country': row['country'],
                'dob': row['dob'],
                'firstname': row['firstname'],
                'lastname': row['lastname']
            }
            
            # Wait for user to complete the account
            while automation_status['running'] and automation_status['current_step'] < 8:
                time.sleep(1)
            
            # Record result
            result_data = {
                'account': f"{row['id']}@outlook.com",
                'status': automation_status.get('last_result', 'pending'),
                'timestamp': datetime.now().isoformat(),
                'password': row['password'],
                'name': f"{row['firstname']} {row['lastname']}"
            }
            automation_status['results'].append(result_data)
            
            if automation_status.get('last_result') == "success":
                automation_status['completed'] += 1
            else:
                automation_status['failed'] += 1
            
            # Reset for next account
            automation_status['current_step'] = 0
            automation_status['last_result'] = None
        
        automation_status['running'] = False
        
    except Exception as e:
        automation_status['error'] = str(e)
        automation_status['running'] = False

@app.route('/')
def index():
    """Main page"""
    return render_template('manual_index.html')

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
    import threading
    thread = threading.Thread(target=process_accounts_manual, args=(file_path,))
    thread.daemon = True
    thread.start()
    
    return jsonify({'message': 'File uploaded and processing started', 'filename': filename})

@app.route('/status')
def get_status():
    """Get automation status"""
    return jsonify(automation_status)

@app.route('/next_step')
def next_step():
    """Move to next step"""
    automation_status['current_step'] += 1
    return jsonify({'message': 'Moved to next step'})

@app.route('/complete_account', methods=['POST'])
def complete_account():
    """Mark account as completed"""
    data = request.json
    result = data.get('result', 'failed')
    automation_status['last_result'] = result
    automation_status['current_step'] = 8  # Mark as complete
    return jsonify({'message': 'Account marked as completed'})

@app.route('/open_outlook')
def open_outlook():
    """Open Outlook signup page"""
    webbrowser.open("https://signup.live.com/")
    return jsonify({'message': 'Opening Outlook signup page'})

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
    results_file = 'manual_account_results.csv'
    df.to_csv(results_file, index=False)
    
    return send_file(results_file, as_attachment=True)

if __name__ == '__main__':
    ensure_upload_folder()
    app.run(debug=True, host='0.0.0.0', port=5002)
