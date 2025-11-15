# 🎨 FRONTEND SLIDING SESSION INTEGRATION GUIDE

**For:** React/TypeScript Frontend  
**Backend:** FastAPI with Sliding Session  
**Date:** November 15, 2025

---

## 📋 QUICK START

### **Step 1: Update Axios Configuration**

**File:** `frontend/src/services/api.ts`

```typescript
import axios, { AxiosInstance } from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Create axios instance
const api: AxiosInstance = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - add token to all requests
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle sliding session
api.interceptors.response.use(
  (response) => {
    // Check for new token in response headers
    const newToken = response.headers['x-new-token'];
    
    if (newToken) {
      // Replace old token with new token (sliding session)
      const oldToken = localStorage.getItem('token');
      localStorage.setItem('token', newToken);
      
      console.log('✅ Session extended - token refreshed');
      
      // Optional: Dispatch event for token update
      window.dispatchEvent(new CustomEvent('tokenRefreshed', { 
        detail: { newToken, oldToken } 
      }));
    }
    
    return response;
  },
  (error) => {
    // Handle 401 Unauthorized - token expired
    if (error.response?.status === 401) {
      console.log('❌ Session expired - redirecting to login');
      
      // Clear token
      localStorage.removeItem('token');
      
      // Redirect to login
      window.location.href = '/login';
    }
    
    return Promise.reject(error);
  }
);

export default api;
```

---

## 🔐 AUTH CONTEXT UPDATE

**File:** `frontend/src/contexts/AuthContext.tsx`

```typescript
import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

interface AuthContextType {
  user: User | null;
  token: string | null;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  isAuthenticated: boolean;
  sessionExpiresAt: Date | null;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(
    localStorage.getItem('token')
  );
  const [sessionExpiresAt, setSessionExpiresAt] = useState<Date | null>(null);

  // Listen for token refresh events
  useEffect(() => {
    const handleTokenRefresh = (event: CustomEvent) => {
      const { newToken } = event.detail;
      setToken(newToken);
      
      // Update session expiration (24 hours from now)
      const expiresAt = new Date();
      expiresAt.setHours(expiresAt.getHours() + 24);
      setSessionExpiresAt(expiresAt);
      
      console.log(`✅ Session extended until ${expiresAt.toLocaleString()}`);
    };

    window.addEventListener('tokenRefreshed', handleTokenRefresh as EventListener);
    
    return () => {
      window.removeEventListener('tokenRefreshed', handleTokenRefresh as EventListener);
    };
  }, []);

  // Calculate initial session expiration
  useEffect(() => {
    if (token) {
      const expiresAt = new Date();
      expiresAt.setHours(expiresAt.getHours() + 24);
      setSessionExpiresAt(expiresAt);
    }
  }, [token]);

  const login = async (email: string, password: string) => {
    try {
      const response = await api.post('/auth/login', { email, password });
      const { access_token, user: userData } = response.data;
      
      // Store token
      localStorage.setItem('token', access_token);
      setToken(access_token);
      setUser(userData);
      
      // Set initial session expiration
      const expiresAt = new Date();
      expiresAt.setHours(expiresAt.getHours() + 24);
      setSessionExpiresAt(expiresAt);
      
      console.log(`✅ Logged in - session expires at ${expiresAt.toLocaleString()}`);
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem('token');
    setToken(null);
    setUser(null);
    setSessionExpiresAt(null);
    console.log('✅ Logged out');
  };

  const value = {
    user,
    token,
    login,
    logout,
    isAuthenticated: !!token,
    sessionExpiresAt,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
```

---

## 📊 SESSION INDICATOR COMPONENT

**File:** `frontend/src/components/SessionIndicator.tsx`

```typescript
import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';

export const SessionIndicator: React.FC = () => {
  const { sessionExpiresAt, isAuthenticated } = useAuth();
  const [timeRemaining, setTimeRemaining] = useState<string>('');

  useEffect(() => {
    if (!isAuthenticated || !sessionExpiresAt) return;

    const interval = setInterval(() => {
      const now = new Date();
      const diff = sessionExpiresAt.getTime() - now.getTime();

      if (diff <= 0) {
        setTimeRemaining('Session expired');
        return;
      }

      const hours = Math.floor(diff / (1000 * 60 * 60));
      const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
      
      setTimeRemaining(`${hours}h ${minutes}m`);
    }, 60000); // Update every minute

    return () => clearInterval(interval);
  }, [sessionExpiresAt, isAuthenticated]);

  if (!isAuthenticated) return null;

  return (
    <div className="flex items-center gap-2 text-sm text-gray-600">
      <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
      <span>Session: {timeRemaining}</span>
    </div>
  );
};
```

---

## 🧪 TESTING THE IMPLEMENTATION

### **Test 1: Token Refresh on API Call**

```typescript
// Make any API call
const testTokenRefresh = async () => {
  console.log('Old token:', localStorage.getItem('token')?.substring(0, 20) + '...');
  
  const response = await api.get('/leads/');
  
  console.log('New token:', localStorage.getItem('token')?.substring(0, 20) + '...');
  console.log('✅ Token should be different');
};
```

### **Test 2: Session Expiration**

```typescript
// Simulate expired token (for testing only)
const testExpiredToken = async () => {
  // Set an expired token
  localStorage.setItem('token', 'expired.token.here');
  
  try {
    await api.get('/leads/');
  } catch (error) {
    console.log('✅ Should redirect to login');
  }
};
```

### **Test 3: Multiple API Calls**

```typescript
// Make multiple API calls and verify token updates
const testMultipleCalls = async () => {
  const tokens = new Set();
  
  for (let i = 0; i < 5; i++) {
    await api.get('/leads/');
    tokens.add(localStorage.getItem('token'));
    await new Promise(resolve => setTimeout(resolve, 1000));
  }
  
  console.log(`✅ Received ${tokens.size} unique tokens`);
};
```

---

## 🎨 UI COMPONENTS

### **Session Timeout Warning**

```typescript
import React, { useState, useEffect } from 'react';
import { useAuth } from '../contexts/AuthContext';

export const SessionTimeoutWarning: React.FC = () => {
  const { sessionExpiresAt, isAuthenticated } = useAuth();
  const [showWarning, setShowWarning] = useState(false);

  useEffect(() => {
    if (!isAuthenticated || !sessionExpiresAt) return;

    const checkTimeout = setInterval(() => {
      const now = new Date();
      const diff = sessionExpiresAt.getTime() - now.getTime();
      const minutesRemaining = Math.floor(diff / (1000 * 60));

      // Show warning if less than 5 minutes remaining
      setShowWarning(minutesRemaining < 5 && minutesRemaining > 0);
    }, 30000); // Check every 30 seconds

    return () => clearInterval(checkTimeout);
  }, [sessionExpiresAt, isAuthenticated]);

  if (!showWarning) return null;

  return (
    <div className="fixed bottom-4 right-4 bg-yellow-100 border-l-4 border-yellow-500 p-4 rounded shadow-lg">
      <div className="flex items-center gap-2">
        <svg className="w-5 h-5 text-yellow-500" fill="currentColor" viewBox="0 0 20 20">
          <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
        </svg>
        <div>
          <p className="font-medium text-yellow-800">Session expiring soon</p>
          <p className="text-sm text-yellow-700">Make an action to extend your session</p>
        </div>
      </div>
    </div>
  );
};
```

---

## 📱 MOBILE APP CONSIDERATIONS

### **React Native / Expo**

```typescript
import AsyncStorage from '@react-native-async-storage/async-storage';
import axios from 'axios';

const api = axios.create({
  baseURL: 'https://api.yourapp.com',
});

// Request interceptor
api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor
api.interceptors.response.use(
  async (response) => {
    const newToken = response.headers['x-new-token'];
    if (newToken) {
      await AsyncStorage.setItem('token', newToken);
      console.log('✅ Session extended');
    }
    return response;
  },
  async (error) => {
    if (error.response?.status === 401) {
      await AsyncStorage.removeItem('token');
      // Navigate to login screen
      navigation.navigate('Login');
    }
    return Promise.reject(error);
  }
);
```

---

## 🔍 DEBUGGING

### **Check Token Updates**

```typescript
// Add to browser console
localStorage.setItem('DEBUG_TOKENS', 'true');

// In api.ts interceptor
if (localStorage.getItem('DEBUG_TOKENS') === 'true') {
  console.log('Token update:', {
    old: oldToken?.substring(0, 20) + '...',
    new: newToken?.substring(0, 20) + '...',
    timestamp: new Date().toISOString()
  });
}
```

### **Monitor Session State**

```typescript
// Add to AuthContext
useEffect(() => {
  if (process.env.NODE_ENV === 'development') {
    console.log('Auth State:', {
      isAuthenticated,
      hasToken: !!token,
      sessionExpiresAt: sessionExpiresAt?.toISOString(),
      user: user?.email
    });
  }
}, [isAuthenticated, token, sessionExpiresAt, user]);
```

---

## ✅ IMPLEMENTATION CHECKLIST

### **Backend (Already Done)**
- [x] Set `ACCESS_TOKEN_EXPIRE_MINUTES` to 1440
- [x] Update `get_current_user()` to issue new tokens
- [x] Add `X-New-Token` to response headers
- [x] Configure CORS to expose headers

### **Frontend (To Do)**
- [ ] Update `api.ts` with interceptors
- [ ] Update `AuthContext.tsx` with token refresh logic
- [ ] Add `SessionIndicator` component (optional)
- [ ] Add `SessionTimeoutWarning` component (optional)
- [ ] Test token refresh
- [ ] Test session expiration
- [ ] Deploy to production

---

## 🎉 EXPECTED BEHAVIOR

### **User Experience:**

1. **User logs in** → Token expires in 24 hours
2. **User browses leads** → Token automatically refreshed
3. **User creates campaign** → Token automatically refreshed
4. **User sends emails** → Token automatically refreshed
5. **User closes browser** → Token saved in localStorage
6. **User returns next day (within 24h)** → Still logged in ✅
7. **User inactive for 24h** → Must log in again

### **Developer Experience:**

- No manual token refresh needed
- Automatic and transparent
- Works with all API calls
- Easy to debug
- Simple to implement

---

## 📞 SUPPORT

**Questions?** Check the backend implementation:
- `app/core/security.py` - Token logic
- `app/core/config.py` - Configuration
- `SLIDING_SESSION_IMPLEMENTATION.md` - Full documentation

**Issues?** Common problems:
- CORS not configured → Check `expose_headers`
- Token not updating → Check interceptor
- Session expiring too fast → Check `ACCESS_TOKEN_EXPIRE_MINUTES`

---

**Status:** ✅ **READY FOR FRONTEND INTEGRATION**  
**Estimated Time:** 30-60 minutes  
**Difficulty:** Easy  
**Breaking Changes:** None (backward compatible)

---

**Created by:** Cascade AI  
**Date:** November 15, 2025  
**Version:** 1.0.0
