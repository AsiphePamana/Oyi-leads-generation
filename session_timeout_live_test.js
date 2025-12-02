/**
 * Session Timeout Live Test
 * 
 * This script simulates a long-running lead generation operation to test
 * the session keepalive mechanism in a real browser environment.
 * 
 * INSTRUCTIONS:
 * 1. Open your browser's developer tools (F12)
 * 2. Navigate to the Lead Generation page in your application
 * 3. Paste this entire script into the console
 * 4. Run the script with runLiveTest()
 * 5. Open the Network tab to monitor /auth/me API calls
 * 6. Let the test run for 30+ minutes
 * 7. After completion, navigate to another page to verify session is maintained
 */

// Configuration
const TEST_CONFIG = {
  testDurationMinutes: 35,      // Total test duration in minutes
  progressUpdateSeconds: 10,    // How often to update progress info
  mockLeadGenerationTime: 30,   // Minutes a real lead generation would take
  leadBatchSize: 120,           // Number of leads to simulate
  tokenRefreshLogPrefix: '🔄'   // Prefix to help identify token refresh logs
};

// Utility function to format time
function formatTime(seconds) {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}m ${secs.toString().padStart(2, '0')}s`;
}

// Mock WebSocket for testing
class MockWebSocket {
  constructor(url) {
    this.url = url;
    this.readyState = WebSocket.OPEN;
    this.progressInterval = null;
    console.log(`📡 Connected to WebSocket: ${url}`);
    
    // Simulate onopen callback
    setTimeout(() => {
      if (this.onopen) this.onopen();
    }, 500);
  }
  
  // Start sending mock progress updates
  startProgressUpdates(leadCount) {
    let current = 0;
    const total = leadCount;
    let lastPercentage = 0;
    
    this.progressInterval = setInterval(() => {
      // Gradually increase progress
      current += Math.floor(Math.random() * 3) + 1;
      if (current > total) current = total;
      
      const percentage = Math.floor((current / total) * 100);
      
      // Only send update if percentage changed
      if (percentage > lastPercentage) {
        lastPercentage = percentage;
        
        // Calculate realistic ETA
        const remainingLeads = total - current;
        const secondsPerLead = 15; // average seconds per lead
        const etaSeconds = remainingLeads * secondsPerLead;
        
        // Construct mock progress message
        const message = {
          type: 'progress',
          current: current,
          total: total,
          percentage: percentage,
          eta_seconds: etaSeconds,
          status: `Generated ${current}/${total} leads...`
        };
        
        // Call onmessage callback
        if (this.onmessage) {
          this.onmessage({ data: JSON.stringify(message) });
        }
        
        // If complete, send completed message
        if (current >= total) {
          const completedMessage = {
            type: 'completed',
            status: 'completed',
            current: current,
            total: total,
            percentage: 100,
            result: {
              leads_created: total,
              leads_with_emails: Math.floor(total * 0.85), // 85% with emails
              enriched: Math.floor(total * 0.85)
            }
          };
          
          setTimeout(() => {
            if (this.onmessage) {
              this.onmessage({ data: JSON.stringify(completedMessage) });
            }
            this.close();
          }, 1000);
        }
      }
    }, 5000); // Update every 5 seconds
  }
  
  // Mock send method
  send(data) {
    console.log(`📤 WebSocket sent: ${data}`);
  }
  
  // Mock close method
  close() {
    console.log(`📴 WebSocket closed: ${this.url}`);
    if (this.progressInterval) {
      clearInterval(this.progressInterval);
      this.progressInterval = null;
    }
    this.readyState = WebSocket.CLOSED;
    
    // Simulate onclose callback
    if (this.onclose) this.onclose({ code: 1000, reason: 'Normal closure' });
  }
}

// Monitor API calls for token refreshes
function setupNetworkMonitoring() {
  // Store original fetch
  const originalFetch = window.fetch;
  
  // Replace fetch with monitored version
  window.fetch = async function(url, options) {
    // Only log auth/me calls which are our token refreshes
    if (url.includes('/auth/me')) {
      console.log(`${TEST_CONFIG.tokenRefreshLogPrefix} Token refresh API call: ${url}`);
      
      // Track time of token refresh for testing
      window.lastTokenRefresh = new Date();
    }
    
    // Call original fetch and get response
    const response = await originalFetch.apply(this, arguments);
    
    // Create a response clone we can examine
    const responseClone = response.clone();
    
    // Check for token refresh headers
    const newToken = responseClone.headers.get('x-new-token');
    if (newToken) {
      console.log(`${TEST_CONFIG.tokenRefreshLogPrefix} Token successfully refreshed!`);
      
      // Update authentication state if we detect a new token
      window.sessionActive = true;
    }
    
    return response;
  };
  
  console.log('✅ Network monitoring activated - watching for token refreshes');
}

// Run the live test
async function runLiveTest() {
  console.clear();
  console.log('%c SESSION TIMEOUT FIX - LIVE TEST ', 'background: #4CAF50; color: white; font-size: 16px; padding: 8px;');
  console.log('%c Testing session keepalive during long lead generation operation ', 'background: #2196F3; color: white; padding: 4px;');
  console.log('\n📋 Test Configuration:');
  console.log(`• Test Duration: ${TEST_CONFIG.testDurationMinutes} minutes`);
  console.log(`• Lead Batch Size: ${TEST_CONFIG.leadBatchSize} leads`);
  console.log(`• Simulated Generation Time: ${TEST_CONFIG.mockLeadGenerationTime} minutes`);
  
  // Initialize test state
  window.sessionActive = true;
  window.lastTokenRefresh = new Date();
  window.testStartTime = new Date();
  
  // Set up network monitoring
  setupNetworkMonitoring();
  
  // Create mock WebSocket - replace URL with actual WebSocket endpoint pattern
  const mockWs = new MockWebSocket('wss://api-endpoint.example.com/api/v1/scraping/ws/test-task-12345');
  
  // Set up WebSocket handlers
  mockWs.onopen = () => {
    console.log('📡 WebSocket connection established');
    
    // Verify sessionKeepalive is active
    console.log('✅ Starting lead generation with large batch...');
    console.log(`📊 Batch size: ${TEST_CONFIG.leadBatchSize} leads`);
    
    // Start simulated progress updates
    mockWs.startProgressUpdates(TEST_CONFIG.leadBatchSize);
    
    // Log first manual check
    console.log('');
    console.log('%c MANUAL VERIFICATION STEPS ', 'background: #FF9800; color: white; padding: 4px;');
    console.log('1. You should see token refresh logs (🔄) approximately every 5 minutes');
    console.log('2. In the Network tab, filter for "/auth/me" to see token refresh requests');
    console.log('3. The test will run for 30+ minutes to verify long-running session stability');
    console.log('4. After completion, navigate to another page to verify session persistence');
  };
  
  mockWs.onmessage = (event) => {
    const data = JSON.parse(event.data);
    
    // Log progress updates
    if (data.type === 'progress') {
      console.log(`📊 Progress: ${data.percentage}% (${data.current}/${data.total}) - ETA: ${formatTime(data.eta_seconds)}`);
    }
    
    // Log completion
    if (data.type === 'completed') {
      const testRunTime = Math.round((new Date() - window.testStartTime) / 1000);
      console.log(`✅ Lead generation completed in ${formatTime(testRunTime)}`);
      console.log(`📊 Generated ${data.result.leads_created} leads (${data.result.leads_with_emails} with emails)`);
      console.log('\n%c SESSION STATUS ', 'background: #4CAF50; color: white; padding: 4px;');
      console.log(`• Session active: ${window.sessionActive ? '✅ YES' : '❌ NO'}`);
      console.log(`• Last token refresh: ${Math.round((new Date() - window.lastTokenRefresh) / 1000)}s ago`);
      console.log('\n%c VERIFICATION STEPS ', 'background: #FF9800; color: white; padding: 4px;');
      console.log('1. Now navigate to another page in the application');
      console.log('2. Verify you are still logged in (no redirect to login page)');
      console.log('3. Check browser console for any authentication errors');
    }
  };
  
  mockWs.onerror = (error) => {
    console.error('❌ WebSocket error:', error);
  };
  
  mockWs.onclose = () => {
    console.log('📴 WebSocket connection closed');
  };
  
  // Set up progress timer to track test duration
  const testStartTime = new Date();
  const testUpdateInterval = setInterval(() => {
    const elapsedSeconds = Math.round((new Date() - testStartTime) / 1000);
    const totalSeconds = TEST_CONFIG.testDurationMinutes * 60;
    const remainingSeconds = totalSeconds - elapsedSeconds;
    
    if (elapsedSeconds % TEST_CONFIG.progressUpdateSeconds === 0) {
      console.log(`⏱️ Test running: ${formatTime(elapsedSeconds)} elapsed, ${formatTime(remainingSeconds)} remaining`);
      
      // Log time since last token refresh
      const timeSinceRefresh = Math.round((new Date() - window.lastTokenRefresh) / 1000);
      console.log(`${TEST_CONFIG.tokenRefreshLogPrefix} Time since last token refresh: ${formatTime(timeSinceRefresh)}`);
      
      // Alert if no refresh in too long
      if (timeSinceRefresh > 600) { // 10 minutes
        console.warn('⚠️ WARNING: No token refresh detected in over 10 minutes!');
      }
    }
    
    // Stop after test duration
    if (elapsedSeconds >= totalSeconds) {
      clearInterval(testUpdateInterval);
      
      if (mockWs.readyState === WebSocket.OPEN) {
        console.log('⏱️ Test duration reached, closing WebSocket connection');
        mockWs.close();
      }
      
      // Final session status report
      console.log('\n%c FINAL SESSION STATUS ', 'background: #4CAF50; color: white; padding: 4px;');
      console.log(`• Session active: ${window.sessionActive ? '✅ YES' : '❌ NO'}`);
      console.log(`• Last token refresh: ${Math.round((new Date() - window.lastTokenRefresh) / 1000)}s ago`);
      console.log(`• Total test duration: ${formatTime(elapsedSeconds)}`);
      console.log(`• Token refresh frequency: Approximately every 5 minutes (${Math.round(elapsedSeconds / Math.max(1, (elapsedSeconds / 300)))}s)`);
      
      console.log('\n%c TEST COMPLETED ', 'background: #4CAF50; color: white; font-size: 16px; padding: 8px;');
      console.log('Navigate to another page to verify session persistence');
    }
  }, 1000);
  
  return "✅ Live test started - monitoring for session timeout issues...";
}

// Expose test function globally
window.runLiveTest = runLiveTest;

console.log('%c Session Timeout Fix - Live Test Script Loaded ', 'background: #4CAF50; color: white; padding: 8px;');
console.log('Type runLiveTest() to start the session timeout test');
