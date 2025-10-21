import express from 'express';
import cors from 'cors';
import multer from 'multer';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { v4 as uuidv4 } from 'uuid';
import { chromium } from 'playwright';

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

// Browser/context management: prefer existing Chrome (CDP) and fall back gracefully
let browser; // CDP browser or regular browser holder
let persistentContext; // launchPersistentContext holder
// Default to using an existing Chrome unless explicitly disabled with USE_EXISTING_CHROME=0
const preferExistingChrome = process.env.USE_EXISTING_CHROME !== '0';

async function getBrowserAndContext() {
  // 1) Try to connect to existing Chrome via CDP if preferred
  if (preferExistingChrome) {
    try {
      // Start Chrome with --remote-debugging-port=9222 and keep it open
      browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
      const contexts = browser.contexts();
      const ctx = contexts.length ? contexts[0] : await browser.newContext();
      return { browser, context: ctx, via: 'cdp' };
    } catch (error) {
      console.warn('Could not connect to existing Chrome on 9222, falling back:', error.message);
    }
  }

  // 2) Fall back to launching a persistent context (keeps a profile on disk)
  try {
    if (!persistentContext) {
      const userDataDir = process.env.CHROME_USER_DATA_DIR || 'C\\chrome-debug';
      persistentContext = await chromium.launchPersistentContext(userDataDir, {
        headless: false,
        args: [
          '--disable-blink-features=AutomationControlled',
          '--disable-web-security',
          '--disable-features=VizDisplayCompositor',
          '--no-sandbox',
          '--disable-dev-shm-usage'
        ],
        timeout: 30000
      });
    }
    return { browser: persistentContext.browser(), context: persistentContext, via: 'persistent' };
  } catch (error) {
    console.error('Error launching persistent context, using ephemeral fallback:', error);
  }

  // 3) Final fallback: launch a fresh, ephemeral context
  const fallbackBrowser = await chromium.launch({
    headless: false,
    args: ['--disable-blink-features=AutomationControlled']
  });
  const fallbackContext = await fallbackBrowser.newContext();
  return { browser: fallbackBrowser, context: fallbackContext, via: 'fallback' };
}

// Enhanced automation with better error handling and human-like behavior
app.post('/api/jobs/:id/start', async (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ ok: false, error: 'Not found' });
  if (job.status !== 'pending' && job.status !== 'failed') {
    return res.json({ ok: false, error: 'Already started' });
  }
  
  job.status = 'filling';
  job.notes = 'Starting account creation...';
  res.json({ ok: true });

  try {
    let { context, via } = await getBrowserAndContext();
    let page;
    try {
      page = await context.newPage();
    } catch (e) {
      // If the context/browser was closed (e.g., Chrome window closed), reconnect once
      console.warn('newPage failed on current context, attempting reconnect:', e.message);
      // Reset the global context holders to force fresh connection
      browser = null;
      persistentContext = null;
      ({ context, via } = await getBrowserAndContext());
      page = await context.newPage();
    }

    // Set realistic viewport and user agent
    await page.setViewportSize({ width: 1366, height: 768 });
    await page.setExtraHTTPHeaders({
      'Accept-Language': 'en-US,en;q=0.9'
    });

    console.log(`Creating account for ${job.username}@outlook.com`);

    // Navigate to signup page with better error handling
    try {
      await page.goto('https://signup.live.com/', { 
        waitUntil: 'domcontentloaded',
        timeout: 30000 
      });
      await page.waitForTimeout(2000 + Math.random() * 1000);
    } catch (navError) {
      console.log('Navigation error, trying alternative approach:', navError.message);
      await page.goto('https://signup.live.com/', { 
        waitUntil: 'load',
        timeout: 30000 
      });
      await page.waitForTimeout(3000);
    }

    // Step 1: Email
    const email = `${job.username}@outlook.com`;
    job.notes = 'Filling email address...';
    
    const emailInput = await page.waitForSelector('input[name="Email"], input[type="email"]', { timeout: 15000 });
    await emailInput.click();
    await page.waitForTimeout(500);
    
    // Type email with human-like delays
    for (const char of email) {
      await emailInput.type(char);
      await page.waitForTimeout(50 + Math.random() * 100);
    }
    
    await page.waitForTimeout(1000);
    await page.click('button[data-testid="primaryButton"]');
    await page.waitForTimeout(3000);

    // Step 2: Password
    job.notes = 'Filling password...';
    
    const passwordInput = await page.waitForSelector('input[type="password"], #floatingLabelInput13', { timeout: 15000 });
    await passwordInput.click();
    await page.waitForTimeout(500);
    
    // Type password with human-like delays
    for (const char of job.password) {
      await passwordInput.type(char);
      await page.waitForTimeout(80 + Math.random() * 120);
    }
    
    await page.waitForTimeout(1000);
    await page.click('button[data-testid="primaryButton"]');
    await page.waitForTimeout(3000);

    // Step 3: Country Selection
    job.notes = 'Setting country...';
    
    try {
      const countryDropdown = await page.waitForSelector('#countryDropdownId', { timeout: 10000 });
      await countryDropdown.click();
      await page.waitForTimeout(1000);
      
      // Try to find and click United States
      const usOption = await page.waitForSelector('text="United States"', { timeout: 5000 });
      await usOption.click();
      await page.waitForTimeout(1000);
    } catch (e) {
      console.log('Country selection failed, continuing...');
    }

    // Step 4: Date of Birth - Enhanced handling
    job.notes = 'Filling date of birth...';
    
    if (job.dob) {
      const dobParts = job.dob.split(/[-\/]/);
      if (dobParts.length >= 3) {
        let [day, month, year] = dobParts;
        
        // Convert month number to month name if needed
        const monthNames = {
          '01': 'January', '02': 'February', '03': 'March', '04': 'April',
          '05': 'May', '06': 'June', '07': 'July', '08': 'August',
          '09': 'September', '10': 'October', '11': 'November', '12': 'December'
        };
        
        if (monthNames[month]) {
          month = monthNames[month];
        }
        
        // Use the working Selenium approach adapted for Playwright
        console.log(`Filling DOB: Day=${day}, Month=${month}, Year=${year}`);
        
        // Helper functions adapted from your working Selenium code
    const openDropdown = async (dropdownId) => {
          try {
            const dropdown = await page.waitForSelector(`#${dropdownId}`, { timeout: 10000 });
            await page.evaluate((element) => {
              element.scrollIntoView({ block: 'center' });
            }, dropdown);
      await page.waitForTimeout(300);
            
      try {
        await dropdown.click();
      } catch {
              await page.evaluate((element) => element.click(), dropdown);
      }
            
      // Wait for dropdown to expand
            await page.waitForSelector(`#${dropdownId}[aria-expanded="true"]`, { timeout: 5000 });
            return true;
          } catch (e) {
            console.log(`Failed to open dropdown ${dropdownId}:`, e.message);
            return false;
      }
    };
    
    const findDropdownWithOption = async (optionText) => {
          try {
            const menus = await page.locator('div[role="listbox"]').all();
            for (const menu of menus) {
              try {
                const option = await menu.locator(`text="${optionText}"`).first();
                await option.waitFor({ state: 'visible', timeout: 2000 });
          return menu;
        } catch {
          continue;
        }
      }
      return null;
          } catch (e) {
            console.log('Error finding dropdown with option:', e.message);
            return null;
          }
        };
        
        const selectOptionText = async (container, optionText) => {
          try {
            const option = await container.locator(`text="${optionText}"`).first();
            await page.evaluate((element) => {
              element.scrollIntoView(true);
            }, await option.elementHandle());
            await page.waitForTimeout(200);
            
            try {
              await option.click();
            } catch {
              await page.evaluate((element) => element.click(), await option.elementHandle());
            }
            return true;
          } catch (e) {
            console.log(`Failed to select option "${optionText}":`, e.message);
            return false;
          }
        };
        
        // Day dropdown - using your working approach
        console.log('Opening day dropdown...');
        const dayOpened = await openDropdown('BirthDayDropdown');
        if (dayOpened) {
          await page.waitForTimeout(500);
          
          // Try different day formats
          const dayFormats = [day, day.padStart(2, '0'), parseInt(day).toString()];
          let daySelected = false;
          
          for (const dayFormat of dayFormats) {
            const dayContainer = await findDropdownWithOption(dayFormat);
      if (dayContainer) {
              const selected = await selectOptionText(dayContainer, dayFormat);
              if (selected) {
                console.log(`Day ${dayFormat} selected successfully`);
                daySelected = true;
                break;
              }
            }
          }
          
          if (!daySelected) {
            console.log(`Could not find day '${day}' in any dropdown menu`);
            // Try to select by scrolling and clicking
            try {
              const dayDropdown = await page.waitForSelector('#BirthDayDropdown', { timeout: 5000 });
              await dayDropdown.click();
              await page.waitForTimeout(500);
              
              // Try to find and click the day option
              const dayOption = await page.locator(`text="${day}"`).first();
              await dayOption.scrollIntoViewIfNeeded();
              await dayOption.click();
              console.log(`Day ${day} selected via scroll and click`);
            } catch (e) {
              console.log('Failed to select day via alternative method:', e.message);
            }
          }
        }
        
        await page.waitForTimeout(1000);
        
        // Month dropdown - using your working approach
        console.log('Opening month dropdown...');
        const monthOpened = await openDropdown('BirthMonthDropdown');
        if (monthOpened) {
          await page.waitForTimeout(500);
          const monthContainer = await findDropdownWithOption(month);
          if (monthContainer) {
            const monthSelected = await selectOptionText(monthContainer, month);
            if (monthSelected) {
              console.log(`Month ${month} selected successfully`);
            } else {
              console.log(`Could not select month ${month}`);
            }
      } else {
            console.log(`Could not find month '${month}' in any dropdown menu`);
          }
        }
        
        await page.waitForTimeout(1000);
        
        // Year input - Enhanced approach for Microsoft forms
        console.log('Filling year input...');
        let yearFilled = false;
        
        // Try multiple approaches to fill year
        for (let attempt = 1; attempt <= 5; attempt++) {
          try {
            console.log(`Year fill attempt ${attempt}...`);
            
            // Try different selectors for year input
            const yearSelectors = [
              '#floatingLabelInput23',
              'input[placeholder*="Year"]',
              'input[placeholder*="year"]',
              'input[type="text"]',
              'input[name*="year"]',
              'input[id*="year"]'
            ];
            
            let yearInput = null;
            for (const selector of yearSelectors) {
              try {
                yearInput = await page.waitForSelector(selector, { timeout: 2000 });
                if (yearInput) {
                  console.log(`Found year input with selector: ${selector}`);
                  break;
                }
              } catch (e) {
                continue;
              }
            }
            
            if (!yearInput) {
              console.log('No year input found with any selector');
              continue;
            }
            
            // Method 1: Click and type like a human
            await yearInput.click();
            await page.waitForTimeout(300);
            await yearInput.fill(''); // Clear first
            await page.waitForTimeout(200);
            
            // Type each character with delays
            for (const char of year) {
              await yearInput.type(char);
              await page.waitForTimeout(100 + Math.random() * 100);
            }
            
            await page.waitForTimeout(500);
            
            // Method 2: Direct JavaScript injection as backup
            await page.evaluate((yearValue) => {
              const yearInput = document.querySelector('#floatingLabelInput23') || 
                               document.querySelector('input[placeholder*="Year"]') ||
                               document.querySelector('input[placeholder*="year"]');
              if (yearInput) {
                yearInput.focus();
                yearInput.value = '';
                yearInput.value = yearValue;
                
                // Trigger all necessary events
                yearInput.dispatchEvent(new Event('focus', { bubbles: true }));
                yearInput.dispatchEvent(new Event('input', { bubbles: true }));
                yearInput.dispatchEvent(new Event('change', { bubbles: true }));
                yearInput.dispatchEvent(new Event('blur', { bubbles: true }));
                
                // Also try setting the value property directly
                Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(yearInput, yearValue);
                yearInput.dispatchEvent(new Event('input', { bubbles: true }));
              }
            }, year);
            
            await page.waitForTimeout(1000);
            
            // Verify the value was set
            const currentValue = await page.evaluate(() => {
              const yearInput = document.querySelector('#floatingLabelInput23') || 
                               document.querySelector('input[placeholder*="Year"]') ||
                               document.querySelector('input[placeholder*="year"]');
              return yearInput ? yearInput.value : '';
            });
            
            if (currentValue === year) {
              console.log(`Year ${year} filled successfully on attempt ${attempt}`);
              yearFilled = true;
              break;
            } else {
              console.log(`Year value verification failed. Expected: ${year}, Got: ${currentValue}`);
            }
            
          } catch (e) {
            console.log(`Year fill attempt ${attempt} failed:`, e.message);
          }
          
          await page.waitForTimeout(500);
        }
        
        if (!yearFilled) {
          console.log('All year fill attempts failed, trying final approach...');
          // Final attempt with different selector
          try {
            await page.evaluate((yearValue) => {
              // Try to find year input by different methods
              const selectors = [
                '#floatingLabelInput23',
                'input[placeholder*="Year"]',
                'input[placeholder*="year"]',
                'input[type="text"]'
              ];
              
              for (const selector of selectors) {
                const inputs = document.querySelectorAll(selector);
                for (const input of inputs) {
                  if (input.placeholder && input.placeholder.toLowerCase().includes('year')) {
                    input.focus();
                    input.value = yearValue;
                    input.dispatchEvent(new Event('input', { bubbles: true }));
                    input.dispatchEvent(new Event('change', { bubbles: true }));
                    input.dispatchEvent(new Event('blur', { bubbles: true }));
                    break;
                  }
                }
              }
            }, year);
            console.log(`Year ${year} filled via final approach`);
          } catch (finalError) {
            console.log('Final year fill approach failed:', finalError.message);
          }
        }
        
        await page.waitForTimeout(800);
        
        // Final verification of all fields (quick)
        console.log('Verifying all birthdate fields...');
        const fieldStatus = await page.evaluate(() => {
          const dayDropdown = document.querySelector('#BirthDayDropdown');
          const monthDropdown = document.querySelector('#BirthMonthDropdown');
          const yearInput = document.querySelector('#floatingLabelInput23');
          
          return {
            day: dayDropdown ? dayDropdown.textContent.trim() : 'not found',
            month: monthDropdown ? monthDropdown.textContent.trim() : 'not found',
            year: yearInput ? yearInput.value : 'not found'
          };
        });
        
        console.log('Field status:', fieldStatus);
        
        // DOB hardening: click Next immediately; if error, re-fill year once and click Next again
        const clickNext = async () => {
          try {
            const btn = await page.waitForSelector('button[data-testid="primaryButton"]', { timeout: 5000 });
            await btn.click();
          } catch {}
        };

        await clickNext();
        await page.waitForTimeout(1200);

        const stillHasError = (await page.locator('text="Enter your birthdate"').count()) > 0;
        if (stillHasError || (await page.url()).includes('lic=1')) {
          console.log('DOB hardening retry: re-filling year and clicking Next immediately');
          try {
            await page.evaluate((yearValue) => {
              const yi = document.querySelector('#floatingLabelInput23');
              if (yi) {
                yi.focus();
                yi.value = '';
                yi.dispatchEvent(new Event('input', { bubbles: true }));
                yi.value = yearValue;
                yi.dispatchEvent(new Event('input', { bubbles: true }));
                yi.dispatchEvent(new Event('change', { bubbles: true }));
                yi.blur();
              }
            }, year);
          } catch {}
          await page.waitForTimeout(200);
          await clickNext();
        }
      }
    }
    
    await page.waitForTimeout(1000);
    await page.click('button[data-testid="primaryButton"]');
    await page.waitForTimeout(3000);

    // Step 5: Names - Enhanced handling
    job.notes = 'Filling names...';
    
    // Wait for the page to load after birthdate submission
    await page.waitForTimeout(3000);
    
    // Check if we're still on the same page or moved to names
    const currentUrl = page.url();
    console.log('Current URL after birthdate:', currentUrl);
    
    // Enhanced name field detection and filling
    console.log('Looking for name input fields...');

    // Wait for page to load completely
    await page.waitForTimeout(3000);

    // Check current page content
    const pageContent = await page.content();
    const namesPageUrl = page.url();
    console.log('Current URL:', namesPageUrl);
    console.log('Page contains "first" or "name":', pageContent.toLowerCase().includes('first') || pageContent.toLowerCase().includes('name'));

    // Get all input fields and analyze them properly
    const allInputs = await page.$$('input[type="text"], input');
    let firstNameHandle = null;
    let lastNameHandle = null;
    
    for (const input of allInputs) {
      try {
        const placeholder = (await input.getAttribute('placeholder')) || '';
        const nameAttr = (await input.getAttribute('name')) || '';
        const ariaLabel = (await input.getAttribute('aria-label')) || '';
        const idAttr = (await input.getAttribute('id')) || '';
        const label = (await input.getAttribute('label')) || '';

        const text = `${placeholder} ${nameAttr} ${ariaLabel} ${idAttr} ${label}`.toLowerCase();
        
        // Check for first name indicators
        if (!firstNameHandle && (text.includes('first') || text.includes('given') || idAttr === 'firstNameInput')) {
          firstNameHandle = input;
          console.log(`Found first name field: ${idAttr || nameAttr || placeholder}`);
        }
        // Check for last name indicators  
        else if (!lastNameHandle && (text.includes('last') || text.includes('surname') || text.includes('family') || idAttr === 'lastNameInput')) {
          lastNameHandle = input;
          console.log(`Found last name field: ${idAttr || nameAttr || placeholder}`);
        }
      } catch (e) {
        console.log('Error analyzing input field:', e.message);
      }
    }

    // Fallback selectors list (kept for redundancy later)
    const nameSelectors = [
      // Common Microsoft selectors
      '#firstNameInput',
      '#lastNameInput',
      'input[name="firstName"]',
      'input[name="lastName"]',
      'input[placeholder*="first"]',
      'input[placeholder*="last"]',
      'input[placeholder*="First"]',
      'input[placeholder*="Last"]',
      'input[placeholder*="name"]',
      'input[placeholder*="Name"]',
      // Generic text inputs
      'input[type="text"]'
    ];
    
    let namesFilled = false;

    // Fill names using discovered handles
    if (firstNameHandle) {
      try {
        await firstNameHandle.click();
        await page.waitForTimeout(300);
        await firstNameHandle.fill(''); // Clear first
        await page.waitForTimeout(200);
        for (const ch of job.firstName) { 
          await firstNameHandle.type(ch); 
          await page.waitForTimeout(60 + Math.random() * 80); 
        }
        console.log('First name filled successfully');
        namesFilled = true;
      } catch (e) {
        console.log('First name filling failed:', e.message);
      }
    }

    if (lastNameHandle) {
      try {
        await lastNameHandle.click();
        await page.waitForTimeout(300);
        await lastNameHandle.fill(''); // Clear first
        await page.waitForTimeout(200);
        for (const ch of job.lastName) { 
          await lastNameHandle.type(ch); 
          await page.waitForTimeout(60 + Math.random() * 80); 
        }
        console.log('Last name filled successfully');
        namesFilled = true;
      } catch (e) {
        console.log('Last name filling failed:', e.message);
      }
    }

    // If direct handles failed, fall back to selector-driven search
    if (!namesFilled) {
      console.log('Searching for first name field...');
      for (let i = 0; i < nameSelectors.length; i++) {
        const selector = nameSelectors[i];
        try {
          console.log(`Trying selector ${i + 1}: ${selector}`);
          const firstNameInput = await page.waitForSelector(selector, { timeout: 5000 });
          if (firstNameInput) {
            const placeholder = (await firstNameInput.getAttribute('placeholder')) || '';
            const name = (await firstNameInput.getAttribute('name')) || '';
            if (placeholder.toLowerCase().includes('first') || name.toLowerCase().includes('first') || selector === '#firstNameInput' || selector.includes('firstName')) {
              await firstNameInput.click();
              await page.waitForTimeout(500);
              await page.evaluate((element) => { element.value = ''; element.dispatchEvent(new Event('input', { bubbles: true })); }, firstNameInput);
              for (const char of job.firstName) { await firstNameInput.type(char); await page.waitForTimeout(100 + Math.random() * 100); }
              namesFilled = true;
              firstNameHandle = firstNameInput;
              console.log('First name filled successfully');
              break;
            }
          }
        } catch (e) {
          console.log(`Selector ${selector} failed:`, e.message);
          continue;
        }
      }
    }
    
    if (namesFilled) {
      await page.waitForTimeout(1000);
      
      // Try to find last name field
      console.log('Searching for last name field...');
      // If we already discovered a distinct lastNameHandle above, use it directly
      let lastFilled = false;
      if (lastNameHandle) {
        try {
          // Ensure it is not the same as firstNameHandle
          let sameAsFirst = false;
          if (firstNameHandle) {
            const a = await firstNameHandle.elementHandle();
            const b = await lastNameHandle.elementHandle();
            if (a && b) sameAsFirst = await a.evaluate((n, m) => n === m, b);
          }
          if (!sameAsFirst) {
            await lastNameHandle.click();
            await page.waitForTimeout(300);
            await page.evaluate((el) => { el.value = ''; el.dispatchEvent(new Event('input', { bubbles: true })); }, await lastNameHandle.elementHandle());
            for (const ch of job.lastName) { await lastNameHandle.type(ch); await page.waitForTimeout(60 + Math.random() * 80); }
            console.log('Last name filled using discovered handle');
            lastFilled = true;
          }
        } catch (e) {
          console.log('Handle-based last name fill failed:', e.message);
        }
      }

      if (!lastFilled) {
        for (let i = 0; i < nameSelectors.length; i++) {
          const selector = nameSelectors[i];
          try {
            console.log(`Trying selector ${i + 1}: ${selector}`);
            const lastNameInput = await page.waitForSelector(selector, { timeout: 5000 });
            if (lastNameInput) {
              const placeholder = (await lastNameInput.getAttribute('placeholder')) || '';
              const name = (await lastNameInput.getAttribute('name')) || '';
              const isExplicitLast = placeholder.toLowerCase().includes('last') || name.toLowerCase().includes('last') || selector === '#lastNameInput' || selector.includes('lastName');

              // Also ensure this is not the same element chosen for first name
              let isSameAsFirst = false;
              if (firstNameHandle) {
                const firstEl = await firstNameHandle.elementHandle();
                const thisEl = await lastNameInput.elementHandle();
                if (firstEl && thisEl) {
                  isSameAsFirst = await firstEl.evaluate((n, m) => n === m, thisEl);
                }
              }

              if (isExplicitLast && !isSameAsFirst) {
                await lastNameInput.click();
                await page.waitForTimeout(500);
                await page.evaluate((element) => { element.value = ''; element.dispatchEvent(new Event('input', { bubbles: true })); }, lastNameInput);
                for (const char of job.lastName) { await lastNameInput.type(char); await page.waitForTimeout(100 + Math.random() * 100); }
                console.log('Last name filled successfully');
                break;
              }
            }
          } catch (e) {
            console.log(`Selector ${selector} failed:`, e.message);
            continue;
          }
        }
      }
      
      await page.waitForTimeout(1000);
      
      // Try to click Next button
      try {
        await page.click('button[data-testid="primaryButton"]');
        console.log('Next button clicked after names');
      } catch (e) {
        console.log('Could not click next button after names:', e.message);
      }
    } else {
      console.log('Could not find name input fields, checking page state...');
      // Check if we're already past the names section
      if (pageContent.toLowerCase().includes('captcha') || 
          pageContent.toLowerCase().includes('verify') ||
          currentUrl.includes('signin') || 
          currentUrl.includes('account')) {
        console.log('Already past names section or on CAPTCHA/success page');
      } else {
        job.notes = 'Could not find name fields, manual intervention may be needed';
      }
    }

    // Check for CAPTCHA - Enhanced detection
    await page.waitForTimeout(3000);
    const pageHtml = await page.content();
    const finalUrl = page.url();
    
    // More comprehensive CAPTCHA detection
    const captchaIndicators = [
      'captcha', 'verify', 'robot', 'challenge', 'security check',
      'prove you\'re human', 'press and hold', 'i\'m not a robot',
      'recaptcha', 'hcaptcha', 'cloudflare', 'security verification'
    ];
    
    const hasCaptcha = captchaIndicators.some(indicator => 
      pageHtml.toLowerCase().includes(indicator)
    );
    
    // Also check for common CAPTCHA elements
    const captchaElements = await page.locator('iframe[src*="recaptcha"], iframe[src*="hcaptcha"], .g-recaptcha, .h-captcha, [data-sitekey]').count();
    
    if (hasCaptcha || captchaElements > 0) {
      job.status = 'waiting_captcha';
      job.notes = 'CAPTCHA detected! Please solve it in the browser window, then click Resume.';
      job._page = page;
      job._ctxVia = via;
      console.log('CAPTCHA detected, waiting for manual completion...');
    } else {
      // Check if we're on a success page or need to continue
      if (finalUrl.includes('signin') || finalUrl.includes('account') || 
          finalUrl.includes('welcome') || finalUrl.includes('dashboard') ||
          pageHtml.toLowerCase().includes('account created') ||
          pageHtml.toLowerCase().includes('welcome to outlook')) {
        job.status = 'completed';
        job.notes = 'Account created successfully!';
        job.result = { email: email, createdAt: new Date().toISOString() };
        await page.close();
        console.log('Account creation completed successfully!');
      } else {
        // Check if we need to fill names or continue
        const nameFields = await page.locator('#firstNameInput, #lastNameInput, input[name="firstName"], input[name="lastName"]').count();
        if (nameFields > 0) {
          job.notes = 'Filling names...';
          // Continue to names section
        } else {
    job.status = 'waiting_captcha';
          job.notes = 'Please check the browser window and complete any remaining steps.';
          job._page = page;
          job._ctxVia = via;
        }
      }
    }

  } catch (e) {
    job.status = 'failed';
    job.notes = `Error: ${e.message}`;
    console.error(`Error creating account for ${job.username}:`, e);
  }
});

// Open signup page in a browser for manual completion (prefill email/name then wait for user to solve CAPTCHA)
app.post('/api/jobs/:id/open', async (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ ok: false, error: 'Not found' });
  if (job.status !== 'pending' && job.status !== 'failed') {
    return res.json({ ok: false, error: 'Already started' });
  }

  // support pause mode: ?pause=1 or ?pause=true
  const pause = req.query && (req.query.pause === '1' || req.query.pause === 'true');

  job.status = 'filling';
  job.notes = 'Opening signup page for manual completion...';
  res.json({ ok: true, pause });

  try {
    let { context, via } = await getBrowserAndContext();
    let page;
    try {
      page = await context.newPage();
    } catch (e) {
      // Reconnect once if the context was closed
      browser = null;
      persistentContext = null;
      ({ context, via } = await getBrowserAndContext());
      page = await context.newPage();
    }

    await page.setViewportSize({ width: 1366, height: 768 });
    await page.setExtraHTTPHeaders({ 'Accept-Language': 'en-US,en;q=0.9' });

    const email = `${job.username}@outlook.com`;
    try {
      await page.goto('https://signup.live.com/', { waitUntil: 'domcontentloaded', timeout: 30000 });
      await page.waitForTimeout(1500);
    } catch (e) {
      try { await page.goto('https://signup.live.com/'); } catch {}
    }

    // Try to prefill email (if present)
    try {
      const emailInput = await page.$('input[name="Email"], input[type="email"]');
      if (emailInput) {
        await emailInput.click();
        await emailInput.fill('');
        for (const ch of email) {
          await emailInput.type(ch);
          await page.waitForTimeout(20);
        }
        await page.waitForTimeout(300);
        // If not in pause mode, click next to advance; otherwise leave for manual submission
        if (!pause) {
          try { await page.click('button[data-testid="primaryButton"]'); } catch {}
          await page.waitForTimeout(1000);
        }
      }
    } catch (e) {
      console.log('Prefill email failed:', e.message);
    }

    // Try to prefill first/last name if fields exist on the current page
    try {
      await page.waitForTimeout(800);
      const first = await page.$('input[placeholder*="First"], input[name*="first"], #firstNameInput');
      if (first && job.firstName) {
        try { await first.click(); } catch {}
        try { await first.fill(''); } catch {}
        for (const ch of job.firstName) { try { await first.type(ch); } catch {} }
      }

      const last = await page.$('input[placeholder*="Last"], input[name*="last"], #lastNameInput');
      if (last && job.lastName) {
        try { await last.click(); } catch {}
        try { await last.fill(''); } catch {}
        for (const ch of job.lastName) { try { await last.type(ch); } catch {} }
      }
    } catch (e) {
      console.log('Prefill names failed:', e.message);
    }

    // If paused, set to waiting_manual so user can submit manually. Otherwise, use existing waiting_captcha flow
    if (pause) {
      job.status = 'waiting_manual';
      job.notes = 'Signup opened in browser and paused for manual completion. Please submit the form and solve CAPTCHA, then click Resume.';
      job._page = page;
      job._ctxVia = via;
    } else {
      job.status = 'waiting_captcha';
      job.notes = 'Signup opened in browser. Please complete CAPTCHA and click Resume.';
      job._page = page;
      job._ctxVia = via;
    }
  } catch (e) {
    job.status = 'failed';
    job.notes = `Error opening browser: ${e.message}`;
    console.error('Open signup error', e);
  }
});

// Resume after CAPTCHA and click Skip
app.post('/api/jobs/:id/resume', async (req, res) => {
  const job = jobs.get(req.params.id);
  if (!job) return res.status(404).json({ ok: false, error: 'Not found' });
  if (job.status !== 'waiting_captcha') return res.json({ ok: false, error: 'Not waiting captcha' });
  res.json({ ok: true });

  try {
    const page = job._page;
    // Try to click Next/Skip if present
    try { await page.getByTestId('primaryButton').click({ timeout: 5000 }); } catch {}
    // Common Skip button locators
    try { await page.getByRole('button', { name: /Skip/i }).click({ timeout: 5000 }); } catch {}
    try { await page.locator('text=Skip').first().click({ timeout: 5000 }); } catch {}

    job.status = 'completed';
    job.result = { email: `${job.username}@outlook.com`, createdAt: new Date().toISOString() };

    // Cleanup page (do not close shared contexts)
    try { await page.close(); } catch {}
    delete job._page; delete job._ctxVia;
  } catch (e) {
    job.status = 'failed';
    job.notes = e.message;
  }
});

// Simple web UI
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'web', 'index.html'));
});

const port = process.env.PORT || 5178;
app.listen(port, () => {
  console.log(`Signup assistant running on http://localhost:${port}`);
});


