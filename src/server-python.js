import express from 'express';
import cors from 'cors';
import multer from 'multer';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import { spawn } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'web')));

// Storage
const dataDir = path.join(__dirname, '..', 'data');
if (!fs.existsSync(dataDir)) fs.mkdirSync(dataDir, { recursive: true });

// Multer for CSV upload
const upload = multer({ dest: path.join(dataDir, 'uploads') });

// In-memory job store (simple MVP)
const jobs = new Map();

// Enhanced CSV parsing for the specific format: username,password,country,dob,firstName,lastName
function parseCsv(text) {
  const lines = text.split(/\r?\n/).filter(Boolean);
  const header = lines.shift().split(',').map(h => h.trim().toLowerCase());
  
  return lines.map(line => {
    const cols = line.split(',').map(col => col.trim());
    const row = {};
    
    // Map columns to expected format
    header.forEach((h, i) => {
      const value = (cols[i] || '').trim();
      switch(h) {
        case 'username':
        case 'user':
          row.username = value.replace(/@.*/, ''); // Remove domain if present
          break;
        case 'password':
        case 'pass':
          row.password = value;
          break;
        case 'country':
          row.country = value;
          break;
        case 'dob':
        case 'birth':
        case 'birthday':
          row.dob = value;
          break;
        case 'firstname':
        case 'first_name':
        case 'first':
          row.firstName = value;
          break;
        case 'lastname':
        case 'last_name':
        case 'last':
          row.lastName = value;
          break;
        default:
          row[h] = value;
      }
    });
    
    return row;
  });
}

// Routes
app.post('/api/upload', upload.single('file'), async (req, res) => {
  try {
    const csv = fs.readFileSync(req.file.path, 'utf-8');
    const rows = parseCsv(csv);
    const created = [];
    
    // Clear existing jobs
    jobs.clear();
    
    for (const row of rows) {
      const id = uuidv4();
      const job = {
        id,
        username: row.username || '',
        password: row.password || '',
        country: row.country || 'United States',
        dob: row.dob || '',
        firstName: row.firstName || '',
        lastName: row.lastName || '',
        status: 'pending',
        notes: '',
        result: null,
        createdAt: new Date().toISOString()
      };
      
      // Validate required fields
      if (!job.username || !job.password || !job.firstName || !job.lastName) {
        job.status = 'failed';
        job.notes = 'Missing required fields (username, password, firstName, lastName)';
      }
      
      jobs.set(id, job);
      created.push(job);
    }
    
    // Clean up uploaded file
    fs.unlinkSync(req.file.path);
    
    res.json({ ok: true, count: created.length, jobs: created });
  } catch (e) {
    res.status(400).json({ ok: false, error: e.message });
  }
});

app.get('/api/jobs', (req, res) => {
  res.json({ ok: true, jobs: Array.from(jobs.values()) });
});

// Use Python undetected Chrome automation
async function runPythonAutomation(job) {
  return new Promise((resolve, reject) => {
    const pythonScript = path.join(__dirname, '..', 'outlook-automation-undetected.py');
    const args = [
      job.username,
      job.password,
      job.country,
      job.dob,
      job.firstName,
      job.lastName
    ];
    
    console.log(`Running Python automation for ${job.username}@outlook.com`);
    
    const pythonProcess = spawn('python', [pythonScript, ...args], {
      stdio: ['pipe', 'pipe', 'pipe']
    });
    
    let output = '';
    let errorOutput = '';
    
    pythonProcess.stdout.on('data', (data) => {
      const text = data.toString();
      output += text;
      console.log(text.trim());
    });
    
    pythonProcess.stderr.on('data', (data) => {
      const text = data.toString();
      errorOutput += text;
      console.error(text.trim());
    });
    
    pythonProcess.on('close', (code) => {
      if (code === 0) {
        resolve({ success: true, output });
      } else {
        reject(new Error(`Python script failed with code ${code}: ${errorOutput}`));
      }
    });
    
    pythonProcess.on('error', (err) => {
      reject(new Error(`Failed to start Python process: ${err.message}`));
    });
  });
}

// Enhanced automation with Python undetected Chrome
app.post('/api/jobs/:id/start', async (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ ok: false, error: 'Not found' });
  if (job.status !== 'pending' && job.status !== 'failed') {
    return res.json({ ok: false, error: 'Already started' });
  }
  
  job.status = 'filling';
  job.notes = 'Starting account creation with undetected Chrome...';
  res.json({ ok: true });

  try {
    const result = await runPythonAutomation(job);
    
    if (result.success) {
      job.status = 'completed';
      job.notes = 'Account created successfully!';
      job.result = { 
        email: `${job.username}@outlook.com`, 
        createdAt: new Date().toISOString() 
      };
      console.log(`Account creation completed for ${job.username}@outlook.com`);
    } else {
      job.status = 'failed';
      job.notes = 'Account creation failed';
    }
  } catch (e) {
    job.status = 'failed';
    job.notes = `Error: ${e.message}`;
    console.error(`Error creating account for ${job.username}:`, e);
  }
});

// Resume after CAPTCHA (for Python automation, this just marks as completed)
app.post('/api/jobs/:id/resume', async (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ ok: false, error: 'Not found' });
  if (job.status !== 'waiting_captcha') return res.json({ ok: false, error: 'Not waiting captcha' });
  res.json({ ok: true });

  job.status = 'completed';
  job.notes = 'CAPTCHA solved, account creation completed!';
  job.result = { 
    email: `${job.username}@outlook.com`, 
    createdAt: new Date().toISOString() 
  };
});

// Simple web UI
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'web', 'index.html'));
});

const port = process.env.PORT || 5178;
app.listen(port, () => {
  console.log(`Outlook Signup Assistant (Python) running on http://localhost:${port}`);
  console.log('Using undetected Chrome for better bot detection avoidance');
});








