# Terminal-Based Session Timeout Test Instructions

This document explains how to run the automated terminal-based test for the session timeout fix. This test simulates a long-running lead generation operation and verifies that sessions remain active throughout.

## Overview

The terminal test uses Puppeteer (headless Chrome) to:

1. Log into the application
2. Navigate to the Lead Generation page
3. Start a simulated lead generation with 120+ leads
4. Monitor for token refreshes for 30+ minutes
5. Verify session persistence by navigating to multiple pages after completion

## Prerequisites

- Node.js (v14 or higher)
- npm (v6 or higher)
- Access to the application with valid credentials
- Account with sufficient lead generation permissions

## Installation

1. Install the required dependencies:

```bash
npm install
```

This installs Puppeteer and other required packages.

## Running the Test

### Option 1: Using the convenience script (recommended)

```bash
./run_session_test.sh
```

The script will prompt you for:
- Application URL
- Login email
- Password
- Test duration (defaults to 35 minutes)
- Whether to run in headless mode

### Option 2: Using node directly

```bash
node terminal_session_test.js --url=https://yourappdomain.com --email=user@example.com --password=yourpassword --duration=35 --headless=true
```

### Parameters

- `--url`: The base URL of your application (e.g., https://app.example.com)
- `--email`: Email address for login
- `--password`: Password for login
- `--duration`: Test duration in minutes (default: 35)
- `--headless`: Whether to run in headless mode ("true" or "false", default: "true")

Set `--headless=false` if you want to see the browser UI during testing.

## What the Test Does

1. **Login Phase**
   - Launches a browser (headless or visible)
   - Navigates to the login page
   - Submits login credentials
   - Verifies successful login

2. **Lead Generation Simulation**
   - Navigates to the Lead Generation page
   - Fills in form fields (location, business type, max results)
   - Simulates starting lead generation
   - Intercepts WebSocket connections and replaces with mock
   - Simulates progress updates over time

3. **Session Monitoring**
   - Tracks all requests to `/auth/me` endpoint (token refreshes)
   - Monitors response headers for new tokens
   - Periodically checks if still logged in by navigating to dashboard
   - Reports token refresh frequency

4. **Final Verification**
   - After the test duration completes, navigates to multiple pages
   - Verifies the user remains logged in throughout
   - Analyzes token refresh pattern
   - Reports overall success or failure

## Example Output

```
================================
  SESSION TIMEOUT TEST RUNNER
================================

Running session timeout test with:
• URL: http://localhost:3000
• Email: admin@example.com
• Duration: 35 minutes
• Headless: true

Starting test...

 📋 SESSION TIMEOUT TEST CONFIGURATION 
• Base URL: http://localhost:3000
• Login Email: admin@example.com
• Test Duration: 35 minutes
• Headless Mode: Yes

✓ Launching browser
✓ Navigating to login page
✓ Logging in
✅ Login successful
✓ Navigating to lead generation page
✓ Setting up lead generation simulation
✓ Starting lead generation simulation
✅ Lead generation simulation started

🧪 TEST RUNNING UNTIL: 7:11:23 PM
👀 Monitoring for token refreshes (every ~5 minutes)...
ℹ Test in progress: 0m 10s elapsed, 34m 50s remaining
[7:11:23 PM] 🔄 Token refresh request detected
✅ Token successfully refreshed
✓ Test in progress: 0m 20s elapsed, 34m 40s remaining
...
[7:16:25 PM] 🔄 Token refresh request detected
✅ Token successfully refreshed
✓ Session check at 5m 12s: Still logged in
...
[7:21:27 PM] 🔄 Token refresh request detected
✅ Token successfully refreshed
...
[7:26:28 PM] 🔄 Token refresh request detected
✅ Token successfully refreshed
✓ Session check at 15m 15s: Still logged in
...
✓ Test duration completed

 🔍 FINAL VERIFICATION 
• Token Refreshes: 7
• Expected Refreshes: ~7 (every 5 minutes)
✅ Token refresh frequency is good
✓ Successfully navigated to all pages after test completion

 📋 TEST RESULTS 
✅ SESSION TIMEOUT FIX IS WORKING CORRECTLY
✅ User remains logged in throughout long operations

Test completed.
```

## Troubleshooting

### If the test fails to launch the browser

- Ensure you have the latest version of Node.js and npm
- Try running with `--headless=false` to see the browser UI
- Check console for any errors related to Puppeteer

### If login fails

- Verify your credentials are correct
- Check if CAPTCHA or 2FA might be interfering
- Try logging in manually first, then running the test

### If the test reports insufficient token refreshes

- Review token refresh logs for any errors
- Check network connectivity
- Verify the session timeout fix implementation in code

## Understanding the Results

The test considers the session timeout fix successful if:

1. The token is refreshed regularly (approximately every 5 minutes)
2. The user remains logged in throughout the entire test duration
3. The user can navigate to different pages after the test completes
4. No authentication errors occur during the test

If any of these conditions fail, the test will provide details about what went wrong.
