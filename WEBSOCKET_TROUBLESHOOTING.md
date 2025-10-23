# 🔧 WebSocket Troubleshooting Guide

## Complete Guide for Debugging WebSocket Connection Issues

---

## 🚨 **Common Symptoms:**

When WebSocket connections fail, you'll typically see:

- ❌ Continuous reconnection attempts (1/5, 2/5, 3/5...)
- ❌ "Firefox/Chrome can't establish connection" errors
- ❌ `403 Forbidden` or `Connection Refused` errors
- ❌ "Connection interrupted while page was loading"
- ❌ Endless connect/disconnect loops
- ❌ "Offline" indicator stuck in UI
- ❌ Real-time features not working

---

## 📋 **Systematic Troubleshooting Steps:**

### **Step 1: Determine if WebSocket is Actually Needed**

**Ask yourself:** "What features need real-time updates?"

**Common real-time features that need WebSocket:**
- ✅ Live chat or messaging
- ✅ Real-time notifications
- ✅ Live dashboard updates (stats changing without refresh)
- ✅ Collaborative editing
- ✅ Live campaign status updates
- ✅ Real-time lead updates when other users make changes
- ✅ Progress bars for long-running tasks

**If you DON'T need real-time features:**
1. Find where WebSocket connection is initialized in frontend
2. Comment out or remove the WebSocket connection code
3. Use regular HTTP polling instead for periodic updates
4. Implement "Refresh" buttons for manual updates

**If you DO need real-time features:** Continue to next steps.

---

### **Step 2: Fix the Token URL Format**

**Problem:** Double question marks in URL: `ws://localhost:8000/api/v1/ws/??token=...`

**Fix:** Ensure proper URL query parameter format

**Correct format:**
```typescript
// Single question mark for first parameter
const wsUrl = `ws://localhost:8000/api/v1/ws/${userId}?token=${token}`;

// If base URL already has query params, use ampersand
const wsUrl = `ws://localhost:8000/api/v1/ws/${userId}?existing=param&token=${token}`;
```

**Common mistakes:**
- ❌ `??token=` (double question mark)
- ❌ `?token=&token=` (duplicate parameter)
- ❌ Missing `?` entirely
- ❌ Using `&` for first parameter

---

### **Step 3: Verify Authentication Token is Available**

**Problem:** WebSocket tries to connect before authentication completes

**Fix:**
```typescript
// ❌ BAD: Connect immediately
useEffect(() => {
  connectWebSocket();
}, []);

// ✅ GOOD: Connect only after authentication
useEffect(() => {
  const token = localStorage.getItem('token');
  const user = getCurrentUser();
  
  if (token && user) {
    connectWebSocket(user.id, token);
  }
}, [isAuthenticated]); // Only when auth state changes
```

**Best practices:**
1. Check if token exists before connecting
2. Retrieve token from localStorage, sessionStorage, or auth context
3. Only initialize WebSocket AFTER successful login
4. Don't connect if user is not authenticated
5. Close WebSocket on logout

---

### **Step 4: Set Up WebSocket Server on Backend**

**Problem:** WebSocket endpoint doesn't exist or isn't registered

#### **A. Check if WebSocket Endpoint Exists**

```bash
# Search for WebSocket routes in backend
grep -r "websocket\|WebSocket" app/api/
```

#### **B. Verify Route is Registered**

For **FastAPI**:
```python
# app/api/v1/__init__.py
from .websocket import router as websocket_router

api_router = APIRouter()
api_router.include_router(websocket_router, tags=["websocket"])
```

For **Express.js**:
```javascript
const io = require('socket.io')(server);
app.use('/api/v1/ws', websocketRouter);
```

#### **C. Create WebSocket Endpoint (if missing)**

**FastAPI Example:**
```python
# app/api/v1/websocket.py
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter()

@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, token: str):
    # Validate token
    if not validate_token(token):
        await websocket.close(code=1008, reason="Invalid token")
        return
    
    # Accept connection
    await websocket.accept()
    
    try:
        while True:
            data = await websocket.receive_text()
            await websocket.send_text(f"Message received: {data}")
    except WebSocketDisconnect:
        print(f"Client {user_id} disconnected")
```

#### **D. Handle CORS for WebSocket**

**FastAPI CORS Setup:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

**Note:** Some CORS middleware doesn't handle WebSocket by default. WebSocket has different requirements than HTTP.

---

### **Step 5: Fix Connection Timing Issues**

**Problem:** WebSocket connects before page/auth is ready

**Solution: Implement proper connection lifecycle**

```typescript
// NotificationContext.tsx
export const NotificationProvider = ({ children, userId, token }) => {
  const [isReady, setIsReady] = useState(false);

  useEffect(() => {
    // Only connect when we have both userId and token
    if (userId && token) {
      setIsReady(true);
    }
  }, [userId, token]);

  useEffect(() => {
    if (!isReady) return;

    const ws = connectWebSocket(userId, token);

    return () => {
      ws.close();
    };
  }, [isReady, userId, token]);

  return <>{children}</>;
};
```

**Connection lifecycle checklist:**
- ✅ Initialize WebSocket only AFTER user is authenticated
- ✅ Close WebSocket when user logs out
- ✅ Reconnect if token is refreshed
- ✅ Don't reconnect if user navigated away
- ✅ Show connection status to user

---

### **Step 6: Implement Proper Reconnection Logic**

**Problem:** Reconnection attempts happen too fast and too often

**Solution: Exponential backoff with limits**

```typescript
export const useWebSocket = (userId, token) => {
  const reconnectAttemptsRef = useRef(0);
  const maxAttempts = 5;

  const connect = useCallback(() => {
    const ws = new WebSocket(`ws://localhost:8000/api/v1/ws/${userId}?token=${token}`);

    ws.onclose = () => {
      if (reconnectAttemptsRef.current < maxAttempts) {
        // Exponential backoff: 1s, 2s, 4s, 8s, 16s
        const delay = Math.pow(2, reconnectAttemptsRef.current) * 1000;
        reconnectAttemptsRef.current += 1;

        console.log(`Reconnecting in ${delay}ms (attempt ${reconnectAttemptsRef.current}/${maxAttempts})`);

        setTimeout(() => {
          connect();
        }, delay);
      } else {
        console.error('Max reconnection attempts reached');
      }
    };

    ws.onopen = () => {
      reconnectAttemptsRef.current = 0; // Reset on successful connection
    };
  }, [userId, token]);

  return { connect };
};
```

**Reconnection strategy:**
- ✅ First retry: wait 1 second
- ✅ Second retry: wait 2 seconds
- ✅ Third retry: wait 4 seconds
- ✅ Fourth retry: wait 8 seconds
- ✅ Fifth retry: wait 16 seconds
- ✅ After 5 attempts: stop trying

**When NOT to reconnect:**
- ❌ Token is invalid (401/403 errors)
- ❌ Server explicitly closes with auth failure code
- ❌ User logged out
- ❌ Page is unloading/navigating away

---

### **Step 7: Handle Connection Errors Gracefully**

**Problem:** Errors crash the app or confuse users

**Solution: Comprehensive error handling**

```typescript
ws.onerror = (error) => {
  console.error('[WebSocket] Error:', error);
  
  // Determine error type
  if (error.code === 'ECONNREFUSED') {
    showError('Cannot connect to server. Please check if backend is running.');
  } else if (error.code === 401 || error.code === 403) {
    showError('Authentication failed. Please log in again.');
    redirectToLogin();
  } else {
    showError('Connection error. Retrying...');
  }
};
```

**Different error scenarios:**

| Error | Meaning | Action |
|-------|---------|--------|
| Connection refused | Backend not running or endpoint doesn't exist | Show "Offline", check backend |
| 401/403 | Token invalid or expired | Redirect to login |
| Timeout | Network issues | Retry with backoff |
| Connection closed | Server intentionally closed | Check close code, maybe don't retry |

**User feedback:**
```typescript
// Show connection status
{isConnected && <Badge color="green">🟢 Live Updates</Badge>}
{isConnecting && <Badge color="yellow">🟡 Connecting...</Badge>}
{isOffline && <Badge color="red">🔴 Offline</Badge>}
```

---

### **Step 8: Test WebSocket Separately**

**Before integrating with your app:**

#### **A. Test with Command Line Tools**

**Using `wscat`:**
```bash
# Install wscat
npm install -g wscat

# Test connection
wscat -c ws://localhost:8000/api/v1/ws/1?token=your_token_here
```

**Using `curl` (for HTTP upgrade):**
```bash
curl -i -N \
  -H "Connection: Upgrade" \
  -H "Upgrade: websocket" \
  -H "Sec-WebSocket-Version: 13" \
  -H "Sec-WebSocket-Key: test" \
  http://localhost:8000/api/v1/ws/1?token=your_token
```

#### **B. Check Backend Logs**

Look for:
```
INFO: WebSocket connection WITH token: user_id=1
INFO: Client connected: user_id=1
INFO: Client disconnected: user_id=1
```

#### **C. Verify Port and Protocol**

```typescript
// Development (HTTP)
const wsUrl = `ws://localhost:8000/api/v1/ws/${userId}?token=${token}`;

// Production (HTTPS - must use WSS)
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}://${window.location.host}/api/v1/ws/${userId}?token=${token}`;
```

---

## 🔍 **Debugging Checklist:**

When WebSocket fails, check in this order:

### **Backend:**
- [ ] Backend server is running on correct port
- [ ] WebSocket endpoint exists in code
- [ ] WebSocket router is registered in main API router
- [ ] Token validation is implemented (but not too strict)
- [ ] CORS allows WebSocket connections
- [ ] Backend logs show connection attempts

### **Frontend:**
- [ ] WebSocket URL format is correct (single `?`)
- [ ] Token exists before connection attempt
- [ ] Connection happens AFTER authentication
- [ ] Reconnection logic has exponential backoff
- [ ] Error handling doesn't crash app
- [ ] Connection status shown to user

### **Network:**
- [ ] No firewall blocking WebSocket
- [ ] Correct protocol (ws:// vs wss://)
- [ ] Port is open and accessible
- [ ] No proxy interfering with WebSocket upgrade

---

## 🎯 **Common Root Causes (In Order of Frequency):**

1. **WebSocket route not registered** (most common!)
   - Fix: Add router to main API router
   
2. **Token format issues**
   - Fix: Check URL query parameter format
   
3. **Authentication timing**
   - Fix: Connect only after login
   
4. **Backend not running**
   - Fix: Start backend server
   
5. **CORS blocking WebSocket**
   - Fix: Configure CORS for WebSocket
   
6. **Port mismatch**
   - Fix: Verify frontend connects to correct port

---

## 📚 **Alternative to WebSocket:**

If WebSocket is too complex for your needs:

### **Option 1: HTTP Polling**
```typescript
// Poll every 5 seconds
useEffect(() => {
  const interval = setInterval(() => {
    fetchCampaignStatus();
  }, 5000);

  return () => clearInterval(interval);
}, []);
```

**Pros:** Simple, works everywhere  
**Cons:** Not truly real-time, more server load

### **Option 2: Server-Sent Events (SSE)**
```typescript
const eventSource = new EventSource('/api/v1/events');
eventSource.onmessage = (event) => {
  console.log('Update:', event.data);
};
```

**Pros:** One-way updates, simpler than WebSocket  
**Cons:** Server-to-client only, browser support

### **Option 3: Long Polling**
```typescript
const longPoll = async () => {
  const response = await fetch('/api/v1/updates');
  const data = await response.json();
  handleUpdate(data);
  longPoll(); // Start next poll
};
```

**Pros:** Works everywhere, no special server needed  
**Cons:** Latency, connection overhead

---

## 🚀 **Production Considerations:**

### **Security:**
- ✅ Always validate tokens on backend
- ✅ Use WSS (secure WebSocket) in production
- ✅ Rate limit connection attempts
- ✅ Authenticate on every message, not just connection

### **Scalability:**
- ✅ Use Redis Pub/Sub for multi-server deployments
- ✅ Implement connection pooling
- ✅ Monitor active connections
- ✅ Set maximum connection limits

### **Reliability:**
- ✅ Implement heartbeat/ping-pong
- ✅ Graceful degradation if WebSocket fails
- ✅ Clear error messages to users
- ✅ Automatic reconnection with backoff

---

## 📖 **Additional Resources:**

- [MDN WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSocket)
- [FastAPI WebSocket Documentation](https://fastapi.tiangolo.com/advanced/websockets/)
- [Socket.io Documentation](https://socket.io/docs/)
- [WebSocket Best Practices](https://www.ably.io/topic/websockets)

---

**Last Updated:** October 23, 2025  
**Author:** System Integration Team  
**Status:** Production-Ready Guide
