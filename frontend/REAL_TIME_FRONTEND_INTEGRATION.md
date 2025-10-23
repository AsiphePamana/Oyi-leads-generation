# 🎨 FRONTEND REAL-TIME UPDATES - INTEGRATION GUIDE

## ✅ **COMPONENTS CREATED:**

### **1. Hooks** 📍

#### `hooks/useWebSocket.ts`
- WebSocket connection management
- Auto-reconnect on disconnect
- Notification handling
- Connection status tracking

```typescript
const { isConnected, lastNotification, sendMessage } = useWebSocket(
  userId,
  token,
  { onNotification: handleNotification }
);
```

#### `hooks/useToast.ts`
- Toast notification management
- Multiple toast types (success, error, info, warning)
- Auto-dismiss functionality

```typescript
const { showSuccess, showError, showInfo, showWarning } = useToast();
showSuccess('Campaign started!');
```

---

### **2. UI Components** 🎨

#### `components/ui/ProgressBar.tsx`
- Full-featured progress bar
- Real-time percentage updates
- Compact version for inline use
- Customizable colors and sizes

```tsx
<ProgressBar
  current={emailsSent}
  total={totalRecipients}
  label="Sending Progress"
  color="blue"
  animated={true}
/>
```

#### `components/ui/CampaignStatus.tsx`
- Status badges with icons
- Animated indicators for active campaigns
- Inline status dots for tables

```tsx
<CampaignStatusBadge 
  status="running" 
  animated={true}
/>
```

---

### **3. Feature Components** 🚀

#### `components/CampaignProgress.tsx`
- Full campaign progress display
- Real-time stat updates
- Compact version for lists

```tsx
<CampaignProgress
  campaignId={campaign.id}
  campaignName={campaign.name}
  status={campaign.status}
  totalRecipients={campaign.total_recipients}
  emailsSent={campaign.emails_sent}
  realTimeUpdate={progress}
/>
```

---

### **4. Context** 📦

#### `contexts/NotificationContext.tsx`
- Centralized notification management
- WebSocket connection provider
- Campaign update callbacks

```tsx
<NotificationProvider
  userId={user.id}
  token={token}
  onCampaignUpdate={handleCampaignUpdate}
>
  {children}
</NotificationProvider>
```

---

### **5. Enhanced Pages** 📄

#### `pages/CampaignsEnhanced.tsx`
- Complete implementation example
- Real-time campaign list
- Live progress updates
- WebSocket status indicator

---

## 🔧 **INTEGRATION STEPS:**

### **STEP 1: Wrap App with NotificationProvider**

Edit your `App.tsx`:

```typescript
import React, { useEffect, useState } from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { NotificationProvider } from './contexts/NotificationContext';
import { CampaignsEnhanced } from './pages/CampaignsEnhanced';
// ... other imports

function App() {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState('');

  useEffect(() => {
    // Get user and token from localStorage/auth context
    const storedToken = localStorage.getItem('access_token') || localStorage.getItem('token');
    const storedUser = localStorage.getItem('user');
    
    setToken(storedToken || '');
    if (storedUser) {
      setUser(JSON.parse(storedUser));
    }
  }, []);

  // Only render NotificationProvider if user is authenticated
  if (!user || !token) {
    return (
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          {/* ... other public routes */}
        </Routes>
      </BrowserRouter>
    );
  }

  return (
    <BrowserRouter>
      <NotificationProvider 
        userId={user.id} 
        token={token}
        onCampaignUpdate={(notification) => {
          console.log('Campaign update:', notification);
          // Handle global campaign updates if needed
        }}
      >
        <Routes>
          <Route path="/campaigns" element={<CampaignsEnhanced />} />
          {/* ... other routes */}
        </Routes>
      </NotificationProvider>
    </BrowserRouter>
  );
}

export default App;
```

---

### **STEP 2: Use in Your Components**

#### **Example: Campaign List with Real-time Updates**

```typescript
import React, { useState, useCallback } from 'react';
import { useNotifications } from '../contexts/NotificationContext';
import { CompactCampaignProgress } from '../components/CampaignProgress';

export const MyCampaignList = () => {
  const [campaigns, setCampaigns] = useState([]);
  const [campaignProgress, setCampaignProgress] = useState({});
  const { isConnected, showSuccess } = useNotifications();

  const handleCampaignUpdate = useCallback((notification) => {
    const campaignId = notification.campaign_id;
    
    if (notification.type === 'campaign_progress') {
      // Update progress
      setCampaignProgress(prev => ({
        ...prev,
        [campaignId]: {
          sent: notification.sent,
          total: notification.total,
          percentage: notification.percentage
        }
      }));

      // Update campaign in list
      setCampaigns(prev =>
        prev.map(c =>
          c.id === campaignId
            ? { ...c, emails_sent: notification.sent }
            : c
        )
      );
    }
  }, []);

  return (
    <div>
      {/* WebSocket Status */}
      <div className={isConnected ? 'online' : 'offline'}>
        {isConnected ? 'Live Updates Active' : 'Offline'}
      </div>

      {/* Campaign List */}
      {campaigns.map(campaign => (
        <div key={campaign.id}>
          <h3>{campaign.name}</h3>
          
          {/* Show progress for active campaigns */}
          {campaign.status === 'running' && (
            <CompactCampaignProgress
              emailsSent={campaign.emails_sent}
              totalRecipients={campaign.total_recipients}
              status={campaign.status}
              realTimeUpdate={campaignProgress[campaign.id]}
            />
          )}
        </div>
      ))}
    </div>
  );
};
```

---

### **STEP 3: Replace Old Campaigns Page**

**Option A: Direct Replacement**
```bash
# Backup old file
mv src/pages/Campaigns.tsx src/pages/Campaigns.tsx.backup

# Rename new file
mv src/pages/CampaignsEnhanced.tsx src/pages/Campaigns.tsx
```

**Option B: Update Routes**
```typescript
// In your routing configuration
<Route path="/campaigns" element={<CampaignsEnhanced />} />
```

---

## 🧪 **TESTING:**

### **1. Test WebSocket Connection**

Open browser console:
```javascript
// Check if connected
console.log('WebSocket:', window.ws);

// Should see connection logs
// [WebSocket] Connecting to: ws://localhost:8000/api/v1/ws/1?token=...
// [WebSocket] Connected
// [WebSocket] Notification received: {...}
```

### **2. Test Campaign Progress**

1. Create a campaign with 3-5 recipients
2. Start the campaign
3. Watch the UI update in real-time:
   - Progress bar advances
   - "Sent" count increases
   - Percentage updates
   - Status changes

### **3. Test Notifications**

1. Start a campaign
2. Should see toast: "Campaign started!"
3. Progress updates (at 25%, 50%, 75%)
4. Completion toast: "Campaign completed!"

---

## 📊 **NOTIFICATION TYPES:**

| Type | When | Data Includes |
|------|------|---------------|
| `campaign_started` | Campaign begins | campaign_id, campaign_name, total_recipients |
| `campaign_progress` | After each email | campaign_id, sent, total, percentage |
| `campaign_completed` | All emails sent | campaign_id, total_sent, open_rate, click_rate |
| `campaign_paused` | User pauses | campaign_id, emails_sent |
| `campaign_resumed` | User resumes | campaign_id, pending_emails |

---

## 🎨 **CUSTOMIZATION:**

### **Change Progress Bar Colors**

```typescript
<ProgressBar
  color="green"    // or "blue", "purple", "orange"
  size="lg"        // or "sm", "md"
  animated={true}
/>
```

### **Custom Toast Duration**

```typescript
// In NotificationContext.tsx
toast.showSuccess(message, { duration: 10000 }); // 10 seconds
```

### **Throttle Progress Updates**

```typescript
// Only update every 5 emails
if (notification.sent % 5 === 0) {
  handleCampaignUpdate(notification);
}
```

---

## 🔍 **TROUBLESHOOTING:**

### **WebSocket not connecting?**

1. Check backend is running: `http://localhost:8000/docs`
2. Check Redis is running: `redis-cli ping`
3. Check browser console for errors
4. Verify token is valid

### **No real-time updates?**

1. Check WebSocket status indicator (should be green)
2. Open browser console and look for notification logs
3. Check backend logs for `Sent WebSocket notification`
4. Try starting a new campaign

### **Progress bar not updating?**

1. Verify `campaignProgress` state is being set
2. Check `realTimeUpdate` prop is being passed
3. Console.log the notification data
4. Ensure campaign status is 'running' or 'sending'

---

## 🚀 **DEPLOYMENT NOTES:**

### **Production WebSocket URL**

Update `useWebSocket.ts` for production:

```typescript
const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const wsUrl = `${protocol}://${window.location.host}/api/v1/ws/${userId}?token=${token}`;
```

### **Environment Variables**

Add to `.env`:
```
VITE_WS_URL=wss://your-domain.com
VITE_API_URL=https://your-domain.com/api/v1
```

---

## 📚 **COMPONENT API REFERENCE:**

### **ProgressBar Props**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `current` | number | required | Current progress value |
| `total` | number | required | Total/max value |
| `percentage` | number | calculated | Override calculated % |
| `label` | string | undefined | Progress label |
| `showPercentage` | boolean | true | Show percentage text |
| `showCount` | boolean | true | Show current/total |
| `size` | 'sm'\|'md'\|'lg' | 'md' | Bar height |
| `color` | 'blue'\|'green'\|'purple'\|'orange' | 'blue' | Bar color |
| `animated` | boolean | true | Pulse animation |

### **CampaignStatusBadge Props**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `status` | CampaignStatusType | required | Campaign status |
| `size` | 'sm'\|'md'\|'lg' | 'md' | Badge size |
| `showIcon` | boolean | true | Show status icon |
| `animated` | boolean | true | Animate active statuses |

### **useWebSocket Options**

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `onNotification` | function | undefined | Notification callback |
| `reconnectInterval` | number | 3000 | Reconnect delay (ms) |
| `maxReconnectAttempts` | number | 5 | Max reconnect tries |

---

## ✅ **VERIFICATION CHECKLIST:**

- [ ] WebSocket connects on app load
- [ ] Connection status indicator shows online
- [ ] Toast notifications appear for campaign events
- [ ] Progress bar updates in real-time
- [ ] Campaign status changes automatically
- [ ] Sent count increases as emails send
- [ ] Completion notification appears
- [ ] No console errors
- [ ] Works across multiple browser tabs
- [ ] Reconnects after disconnect

---

## 🎉 **FEATURES SUMMARY:**

✅ **WebSocket Connection** - Auto-connect, reconnect, status indicator  
✅ **Real-time Progress** - Live progress bar, percentage updates  
✅ **Toast Notifications** - Campaign events, milestones  
✅ **Status Badges** - Animated indicators, color-coded  
✅ **Campaign Progress Component** - Full & compact versions  
✅ **Context Provider** - Centralized notification management  
✅ **Enhanced Campaigns Page** - Complete implementation example  

---

**🚀 All Frontend Components Complete and Ready to Use!**
