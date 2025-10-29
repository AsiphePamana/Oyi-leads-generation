# 🎨 FRONTEND FIXES - Quick Reference

## 🔧 KEY CHANGES NEEDED

### 1. **Error Banner Component (Full-Width)**
Create `components/ErrorBanner.jsx`:
```jsx
const ErrorBanner = ({ message, onClose }) => {
  if (!message) return null;
  return (
    <div className="fixed top-0 left-0 right-0 bg-red-500 text-white p-4 z-50">
      <div className="container mx-auto flex justify-between">
        <span>{message}</span>
        <button onClick={onClose}>×</button>
      </div>
    </div>
  );
};
```

### 2. **Login Page - Add Full-Width Banner**
```jsx
// At TOP of return, OUTSIDE form card
<ErrorBanner message={loginError} onClose={() => setLoginError(null)} />
```

### 3. **Signup Page - Clear Errors on Mount**
```jsx
useEffect(() => {
  setSignupError(null); // Clear login errors
}, []);
```

### 4. **Fix API Base URL**
Update `services/api.js`:
```javascript
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

Then in `.env.production`:
```
REACT_APP_API_URL=https://oyi-backend-v2r6.onrender.com
```

### 5. **Fix Packages Endpoint**
Change from:
```javascript
api.get('/api/v1/packages')  // ← Admin only
```
To:
```javascript
api.get('/api/v1/packages/public/packages')  // ← Public
```

### 6. **Don't Auto-Login After Signup**
```jsx
// Signup success - DON'T do this:
localStorage.setItem('token', response.data.access_token); // ← NO TOKEN!
navigate('/dashboard'); // ← WRONG!

// DO this:
navigate('/verify-email-pending');
```

### 7. **Store Token ONLY After Verification**
In `/verify-email` page:
```jsx
const response = await api.post('/users/verify-email', { token });
// NOW store token:
localStorage.setItem('token', response.data.access_token);
navigate('/dashboard');
```

## 📋 SUMMARY
✅ Error banner: Full-width, fixed top, outside form  
✅ Login: Show error banner  
✅ Signup: Clear errors, show success, no auto-login  
✅ API URL: Use environment variable  
✅ Packages: Use public endpoint  
✅ Verification: Store token AFTER email verified
