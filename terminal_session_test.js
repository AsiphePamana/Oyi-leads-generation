#!/usr/bin/env node

/**
 * Terminal-based Session Timeout Test
 * 
 * This script runs an automated test of the session timeout fix using
 * Puppeteer (headless Chrome) to simulate a long-running lead generation operation.
 * 
 * Usage:
 *   npm install
 *   node terminal_session_test.js --url=https://yourappdomain.com --email=user@example.com --password=yourpassword
 * 
 * Options:
 *   --url         Base URL of the application
 *   --email       User email for login
 *   --password    User password
 *   --duration    Test duration in minutes (default: 35)
 *   --headless    Run in headless mode (default: true)
 */

const puppeteer = require('puppeteer');
const chalk = require('chalk');
const ora = require('ora');
const { program } = require('commander');

// Configure command line options
program
  .option('--url <url>', 'Base URL of the application')
  .option('--email <email>', 'User email for login')
  .option('--password <password>', 'User password')
  .option('--duration <minutes>', 'Test duration in minutes', '35')
  .option('--headless <boolean>', 'Run in headless mode', 'true')
  .parse(process.argv);

const options = program.opts();

// Validate required options
if (!options.url || !options.email || !options.password) {
  console.log(chalk.red('Error: Missing required parameters'));
  console.log(chalk.yellow('Usage: node terminal_session_test.js --url=https://yourappdomain.com --email=user@example.com --password=yourpassword'));
  process.exit(1);
}

// Format time helper
function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}m ${secs.toString().padStart(2, '0')}s`;
}

// Main test function
async function runSessionTimeoutTest() {
  // Convert headless option to boolean
  const isHeadless = options.headless.toLowerCase() !== 'false';
  
  // Test configuration
  const config = {
    baseUrl: options.url,
    loginEmail: options.email,
    loginPassword: options.password,
    testDurationMinutes: parseInt(options.duration),
    requestInterval: 60, // seconds between page refreshes to check session
    tokenRefreshInterval: 300, // expected seconds between token refreshes
  };

  console.log(chalk.bgBlue.white('\n 📋 SESSION TIMEOUT TEST CONFIGURATION '));
  console.log(chalk.blue('• Base URL: ') + options.url);
  console.log(chalk.blue('• Login Email: ') + options.email);
  console.log(chalk.blue('• Test Duration: ') + `${config.testDurationMinutes} minutes`);
  console.log(chalk.blue('• Headless Mode: ') + (isHeadless ? 'Yes' : 'No'));
  console.log('');

  // Launch browser
  const spinner = ora('Launching browser').start();
  const browser = await puppeteer.launch({ 
    headless: isHeadless ? "new" : false,
    args: ['--no-sandbox', '--disable-setuid-sandbox'],
    defaultViewport: null
  });
  const page = await browser.newPage();
  spinner.succeed();

  // Enable request interception
  await page.setRequestInterception(true);
  
  // Track auth/me calls
  let tokenRefreshCalls = [];
  page.on('request', request => {
    if (request.url().includes('/auth/me')) {
      const timestamp = new Date();
      tokenRefreshCalls.push(timestamp);
      console.log(chalk.blue(`[${timestamp.toLocaleTimeString()}] 🔄 Token refresh request detected`));
    }
    request.continue();
  });

  // Track response headers for token refreshes
  page.on('response', response => {
    if (response.url().includes('/auth/me')) {
      // Check headers for token refresh
      const headers = response.headers();
      if (headers['x-new-token']) {
        console.log(chalk.green(`[${new Date().toLocaleTimeString()}] ✅ Token successfully refreshed`));
      }
    }
  });
  
  // Track console messages
  page.on('console', msg => {
    if (msg.text().includes('Session') || msg.text().includes('token') || msg.text().includes('Token')) {
      console.log(chalk.gray(`[Browser Console] ${msg.text()}`));
    }
  });

  try {
    // Login process
    spinner.text = 'Navigating to login page';
    spinner.start();
    await page.goto(`${config.baseUrl}/login`, { waitUntil: 'networkidle0' });
    spinner.succeed();

    spinner.text = 'Logging in';
    spinner.start();
    await page.type('input[type="email"]', config.loginEmail);
    await page.type('input[type="password"]', config.loginPassword);
    await Promise.all([
      page.click('button[type="submit"]'),
      page.waitForNavigation({ waitUntil: 'networkidle0' })
    ]);
    spinner.succeed();

    // Check if login successful
    const currentUrl = page.url();
    if (currentUrl.includes('login')) {
      spinner.fail();
      console.error(chalk.red('❌ Login failed! Check credentials.'));
      await browser.close();
      return;
    }

    console.log(chalk.green('✅ Login successful'));

    // Navigate to lead generation page
    spinner.text = 'Navigating to lead generation page';
    spinner.start();
    await page.goto(`${config.baseUrl}/lead-generation`, { waitUntil: 'networkidle0' });
    spinner.succeed();

    // Inject our test script to simulate lead generation
    spinner.text = 'Setting up lead generation simulation';
    spinner.start();
    
    // This code will be injected into the browser to simulate lead generation
    await page.evaluate((testDurationMinutes) => {
      // Create a mock WebSocket for testing
      window._testWebSocket = {
        instance: null,
        progressInterval: null,
        timeoutId: null,
        
        // Mock WebSocket methods
        create: function(url) {
          console.log(`[Test] Creating mock WebSocket to ${url}`);
          this.instance = {
            url: url,
            readyState: 1, // WebSocket.OPEN
            onopen: null,
            onmessage: null,
            onclose: null,
            onerror: null,
            send: function(data) {
              console.log(`[Test] WebSocket sent: ${data}`);
            },
            close: function() {
              console.log(`[Test] WebSocket closed`);
              window._testWebSocket.cleanup();
            }
          };
          
          // Trigger onopen
          setTimeout(() => {
            if (this.instance && this.instance.onopen) {
              this.instance.onopen();
            }
          }, 100);
          
          return this.instance;
        },
        
        // Start sending progress updates
        startProgressUpdates: function(leadCount = 120) {
          if (!this.instance) return;
          
          let current = 0;
          const total = leadCount;
          
          // Calculate how many progress updates to send based on test duration
          // Finish around 80% of the test duration
          const testDurationSeconds = testDurationMinutes * 60;
          const updateCount = 30; // ~30 updates during the test
          const intervalTime = Math.floor((testDurationSeconds * 0.8) / updateCount) * 1000;
          
          this.progressInterval = setInterval(() => {
            // Calculate progress
            current += Math.floor(Math.random() * 5) + 1;
            if (current > total) current = total;
            
            const percentage = Math.floor((current / total) * 100);
            
            if (percentage >= 100) {
              // Complete the progress
              const completeMsg = {
                type: 'completed',
                status: 'completed',
                current: total,
                total: total,
                percentage: 100,
                result: {
                  leads_created: total,
                  leads_with_emails: Math.floor(total * 0.85)
                }
              };
              
              if (this.instance && this.instance.onmessage) {
                this.instance.onmessage({ data: JSON.stringify(completeMsg) });
              }
              
              clearInterval(this.progressInterval);
              this.progressInterval = null;
              return;
            }
            
            // Send progress message
            const msg = {
              type: 'progress',
              status: `Generated ${current}/${total} leads...`,
              current: current,
              total: total,
              percentage: percentage,
              eta_seconds: (total - current) * 15 // 15 seconds per lead remaining
            };
            
            if (this.instance && this.instance.onmessage) {
              this.instance.onmessage({ data: JSON.stringify(msg) });
            }
          }, intervalTime);
        },
        
        // Clean up all resources
        cleanup: function() {
          if (this.progressInterval) {
            clearInterval(this.progressInterval);
            this.progressInterval = null;
          }
          
          if (this.timeoutId) {
            clearTimeout(this.timeoutId);
            this.timeoutId = null;
          }
          
          this.instance = null;
        }
      };
      
      // Override WebSocket constructor to use our mock
      const OriginalWebSocket = window.WebSocket;
      window.WebSocket = function(url, protocols) {
        console.log(`[Test] Intercepted WebSocket constructor: ${url}`);
        return window._testWebSocket.create(url);
      };
      
      // Store for restoration later
      window._originalWebSocket = OriginalWebSocket;
      
      // Add flag to indicate test is active
      window._sessionTimeoutTestActive = true;
      
      console.log('[Test] WebSocket mock successfully injected');
    }, config.testDurationMinutes);
    
    spinner.succeed();
    
    // Simulate starting lead generation
    spinner.text = 'Starting lead generation simulation';
    spinner.start();
    
    // Wait for form elements to be available and fill them
    await page.waitForSelector('input[placeholder="Enter location"]', { visible: true });
    await page.type('input[placeholder="Enter location"]', 'New York, NY');
    
    // Find and interact with the business type input field
    let businessTypeInput = await page.$('input[placeholder="Business type (e.g., restaurants, hotels)"]');
    if (!businessTypeInput) {
      businessTypeInput = await page.$('input[placeholder*="Business"]');
    }
    
    if (businessTypeInput) {
      await businessTypeInput.type('Restaurants');
    }
    
    // Set maximum results if input exists
    const maxResultsInput = await page.$('input[type="number"][placeholder*="Maximum"]');
    if (maxResultsInput) {
      await page.evaluate(() => {
        document.querySelector('input[type="number"]').value = '';
      });
      await maxResultsInput.type('120');
    }
    
    // Find and click the Generate button
    const generateButton = await page.$('button:not([disabled]):has-text("Generate"), button:not([disabled]):has-text("Start")');
    
    // Inject additional code to handle the lead generation simulation
    await page.evaluate(() => {
      // Create a handler for the generate button click
      window._handleGenerateClick = function() {
        console.log('[Test] Simulating lead generation start...');
        
        // Begin simulated progress updates in our mock WebSocket
        setTimeout(() => {
          if (window._testWebSocket && window._testWebSocket.instance) {
            window._testWebSocket.startProgressUpdates(120);
          }
        }, 1000);
        
        return true; // Allow the normal click to proceed
      };
      
      // Find the button and attach our handler
      const buttons = Array.from(document.querySelectorAll('button:not([disabled])'));
      const generateButton = buttons.find(b => 
        b.textContent.includes('Generate') || 
        b.textContent.includes('Start')
      );
      
      if (generateButton) {
        console.log('[Test] Found generate button, attaching handler');
        const originalClick = generateButton.onclick;
        
        generateButton.onclick = function(e) {
          // Call our handler first
          const result = window._handleGenerateClick();
          
          // If test mode is active, prevent the actual click
          if (window._sessionTimeoutTestActive) {
            e.preventDefault();
            e.stopPropagation();
            return false;
          }
          
          // Otherwise execute original handler if it exists
          if (originalClick) return originalClick.call(this, e);
        };
      }
    });
    
    // Click the generate button to start
    if (generateButton) {
      await generateButton.click();
      spinner.succeed();
      console.log(chalk.green('✅ Lead generation simulation started'));
    } else {
      spinner.fail();
      console.log(chalk.red('❌ Could not find generate button'));
      throw new Error('Generate button not found');
    }

    // Test duration tracking
    const testStartTime = new Date();
    const testEndTime = new Date(testStartTime.getTime() + config.testDurationMinutes * 60 * 1000);
    
    console.log(chalk.blue(`\n🧪 TEST RUNNING UNTIL: ${testEndTime.toLocaleTimeString()}`));
    console.log(chalk.yellow('👀 Monitoring for token refreshes (every ~5 minutes)...'));
    
    // Setup progress spinner for test duration
    const progressSpinner = ora('Test in progress').start();
    
    // Poll the page status during test duration to check session
    let lastRefreshCheck = new Date();
    const progressInterval = setInterval(async () => {
      const now = new Date();
      const elapsedSeconds = Math.round((now - testStartTime) / 1000);
      const remainingSeconds = Math.max(0, config.testDurationMinutes * 60 - elapsedSeconds);
      
      // Update progress message
      progressSpinner.text = `Test in progress: ${formatTime(elapsedSeconds)} elapsed, ${formatTime(remainingSeconds)} remaining`;
      
      // Calculate time since last token refresh
      const lastRefresh = tokenRefreshCalls.length > 0 ? 
        tokenRefreshCalls[tokenRefreshCalls.length - 1] : testStartTime;
      
      const secondsSinceRefresh = Math.round((now - lastRefresh) / 1000);
      
      // Check if we should warn about missed refreshes
      if (secondsSinceRefresh > config.tokenRefreshInterval * 1.5) {
        progressSpinner.warn();
        console.log(chalk.yellow(`⚠️ No token refresh detected in ${formatTime(secondsSinceRefresh)}`));
        progressSpinner.start();
      }
      
      // Periodically check if we're still logged in by refreshing a page
      if (now - lastRefreshCheck > config.requestInterval * 1000) {
        lastRefreshCheck = now;
        
        try {
          // Navigate to dashboard to check if still logged in
          await page.goto(`${config.baseUrl}/dashboard`, { waitUntil: 'networkidle0', timeout: 30000 });
          
          // Check if we're still logged in
          const isLoggedIn = !page.url().includes('login');
          if (isLoggedIn) {
            progressSpinner.succeed();
            console.log(chalk.green(`✅ Session check at ${formatTime(elapsedSeconds)}: Still logged in`));
            progressSpinner.start();
          } else {
            progressSpinner.fail();
            console.log(chalk.red(`❌ SESSION EXPIRED at ${formatTime(elapsedSeconds)}`));
            console.log(chalk.red('Test failed - user was logged out'));
            clearInterval(progressInterval);
            return;
          }
          
          // Go back to lead generation page
          await page.goto(`${config.baseUrl}/lead-generation`, { waitUntil: 'networkidle0' });
        } catch (error) {
          progressSpinner.warn();
          console.log(chalk.yellow(`⚠️ Error during session check: ${error.message}`));
          progressSpinner.start();
        }
      }
      
      // Check if test duration is complete
      if (remainingSeconds <= 0) {
        clearInterval(progressInterval);
        progressSpinner.succeed(chalk.green('Test duration completed'));
        
        // Final verification
        await runFinalVerification();
      }
    }, 10000); // Update every 10 seconds
    
    // Final verification function
    async function runFinalVerification() {
      console.log(chalk.bgBlue.white('\n 🔍 FINAL VERIFICATION '));
      
      // Analyze token refresh pattern
      const refreshCount = tokenRefreshCalls.length;
      const testDurationMinutes = config.testDurationMinutes;
      const expectedRefreshes = Math.floor(testDurationMinutes / (config.tokenRefreshInterval / 60));
      
      console.log(chalk.blue('• Token Refreshes: ') + refreshCount);
      console.log(chalk.blue('• Expected Refreshes: ') + `~${expectedRefreshes} (every ${config.tokenRefreshInterval / 60} minutes)`);
      
      if (refreshCount >= expectedRefreshes * 0.7) { // Allow for some variance
        console.log(chalk.green('✅ Token refresh frequency is good'));
      } else {
        console.log(chalk.yellow('⚠️ Token refresh count lower than expected'));
      }
      
      // Test navigation to other pages
      const pages = ['/dashboard', '/campaigns', '/leads', '/templates'];
      const spinner = ora('Testing navigation after completion').start();
      
      let allPagesAccessible = true;
      
      for (const route of pages) {
        try {
          spinner.text = `Navigating to ${route}`;
          await page.goto(`${config.baseUrl}${route}`, { waitUntil: 'networkidle0', timeout: 30000 });
          
          // Check if we're still logged in
          const isLoggedIn = !page.url().includes('login');
          if (!isLoggedIn) {
            spinner.fail();
            console.log(chalk.red(`❌ Session expired when navigating to ${route}`));
            allPagesAccessible = false;
            break;
          }
        } catch (error) {
          spinner.warn();
          console.log(chalk.yellow(`⚠️ Error navigating to ${route}: ${error.message}`));
        }
      }
      
      if (allPagesAccessible) {
        spinner.succeed(chalk.green('✅ Successfully navigated to all pages after test completion'));
      }
      
      // Final test result
      console.log(chalk.bgGreen.white('\n 📋 TEST RESULTS '));
      
      if (refreshCount >= expectedRefreshes * 0.7 && allPagesAccessible) {
        console.log(chalk.green('✅ SESSION TIMEOUT FIX IS WORKING CORRECTLY'));
        console.log(chalk.green('✅ User remains logged in throughout long operations'));
      } else {
        console.log(chalk.yellow('⚠️ SESSION TIMEOUT FIX NEEDS IMPROVEMENT'));
        if (refreshCount < expectedRefreshes * 0.7) {
          console.log(chalk.yellow('⚠️ Token refresh frequency is lower than expected'));
        }
        if (!allPagesAccessible) {
          console.log(chalk.red('❌ Navigation after test completion failed - session expired'));
        }
      }
      
      // Clean up browser
      await browser.close();
      console.log(chalk.blue('\nTest completed.'));
    }
    
  } catch (error) {
    console.error(chalk.red(`\n❌ Test error: ${error.message}`));
    if (browser) await browser.close();
  }
}

// Run the test
runSessionTimeoutTest().catch(err => {
  console.error(chalk.red(`Fatal error: ${err.message}`));
  process.exit(1);
});
