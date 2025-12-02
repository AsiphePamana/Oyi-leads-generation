# Session Timeout Fix - Live Test Instructions

## Overview
This document provides detailed instructions for testing our session timeout fix during long-running lead generation operations. The test will verify that users remain logged in even when lead generation runs for 30+ minutes.

## Prerequisites
- Chrome or Firefox browser with Developer Tools
- Admin access to the application
- Account with sufficient lead generation quota (120+ leads)

## Test Environment Setup
1. Log into the application
2. Navigate to the Lead Generation page
3. Open Developer Tools (F12 or right-click → Inspect)
4. Select the "Console" tab in Developer Tools
5. Select the "Network" tab in Developer Tools (for monitoring API calls)
6. Apply a filter in Network tab: `/auth/me` (to focus on token refresh calls)

## Test Procedure

### Step 1: Prepare for Lead Generation
1. Configure lead generation settings:
   - Platform: Google Maps
   - Business Type: "Restaurants" (or any business with many results)
   - Location: "New York, NY" (or any major city)
   - Max Results: 120 (or higher for longer test)

### Step 2: Load Test Script
1. Open the `session_timeout_live_test.js` file
2. Copy the entire contents
3. Paste into the browser console
4. Press Enter to load the script
5. You should see a confirmation message: "Session Timeout Fix - Live Test Script Loaded"

### Step 3: Start the Test
1. In the console, type `runLiveTest()` and press Enter
2. You'll see the test configuration and initial setup messages
3. A mock WebSocket connection will simulate a long-running lead generation operation

### Step 4: Monitor During Test
While the test is running (30+ minutes), observe:

1. **In Console Tab:**
   - Progress updates every few seconds
   - Token refresh logs (🔄) approximately every 5 minutes
   - Session status information
   - Test duration countdown

2. **In Network Tab:**
   - `/auth/me` API calls occurring approximately every 5 minutes
   - Successful responses (Status 200)
   - Response headers containing `x-new-token` values

### Step 5: Verify After Completion
After the test completes (approximately 35 minutes):

1. Note the final session status in the console
2. Navigate to another page in the application (e.g., Dashboard, Campaigns)
3. Verify you remain logged in (not redirected to login page)
4. Check browser console for any authentication errors

## Expected Results
- ✅ Token refresh API calls occur approximately every 5 minutes
- ✅ Session remains active throughout the entire 30+ minute operation
- ✅ User can navigate to other pages after completion without being logged out
- ✅ No authentication errors appear in console

## Troubleshooting

### If Token Refreshes Stop
- Check for console errors related to API calls
- Verify network connectivity
- Check if backend API is responding correctly

### If User Gets Logged Out
- Check time of last token refresh
- Verify all intervals were properly set up
- Check if `SessionKeepalive` hook was correctly integrated

## Real Test vs. Mock Test
The mock test simulates WebSocket communication but makes real API calls to `/auth/me`. For a completely authentic test, you can:

1. Skip running the script
2. Start an actual lead generation job with 120+ leads
3. Monitor the network tab for `/auth/me` calls
4. Verify session persistence after completion

## Reporting Results
After completing the test, document:
1. Duration of test
2. Frequency of token refreshes
3. Any errors or warnings observed
4. Whether session remained active after completion

## Related Files
- `LeadGeneration.tsx` - Component with SessionKeepalive integration
- `useSessionKeepalive.ts` - Hook managing token refresh logic
- `session_timeout_live_test.js` - This test script
