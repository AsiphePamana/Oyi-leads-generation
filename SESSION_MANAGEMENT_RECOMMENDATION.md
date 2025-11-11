# 🔐 SESSION MANAGEMENT & TOKEN EXPIRATION - ANALYSIS & RECOMMENDATION

**Date:** November 11, 2025 - 1:58 PM  
**Status:** 📋 **AWAITING APPROVAL**

---

## 📋 **YOUR PROPOSED APPROACH - ANALYSIS**

### **✅ WHAT'S EXCELLENT:**

#### **1. Problem Identification** 🎯
- ✅ Clear understanding: tokens expire too quickly
- ✅ User frustration from frequent re-login
- ✅ Need for balance between security and UX

#### **2. Two-Pattern Strategy** 💡
- ✅ Option A: Long-lived tokens + refresh mechanism
- ✅ Option B: Session-based persistence
- ✅ Correctly identified industry-standard approaches

#### **3. Security Awareness** 🔒
- ✅ Acknowledges need for security balance
- ✅ Considers httpOnly cookies
- ✅ Activity-based session extension
- ✅ Proper logout endpoint

---

## 🎯 **MY RECOMMENDATION: HYBRID APPROACH**

### **Best Strategy for Your SaaS:**

```
Access Token (Short) + Refresh Token (Long) + Remember Me (Optional)
```

### **Why This Works:**

#### **For Your Use Case (Lead Generation SaaS):**
- ✅ Users work on campaigns for extended periods
- ✅ Losing session mid-campaign = lost work + frustration
- ✅ Business data (not financial/medical) = moderate security needs
- ✅ B2B application = trusted environment

---

## 📊 **RECOMMENDED CONFIGURATION**

### **Current Status:**
```python
# app/core/config.py (Line 17)
ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # ✅ Already good!
```

### **Recommended Settings:**

```python
# Backend Configuration (app/core/config.py)

# Access Token (for API requests)
ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  # ✅ Keep as-is

# Refresh Token (for token renewal)
REFRESH_TOKEN_EXPIRE_DAYS: int = 30    # NEW: 30 days default
REFRESH_TOKEN_EXPIRE_DAYS_REMEMBER: int = 90  # NEW: 90 days with "Remember Me"

# Session Settings
SLIDING_SESSION_EXPIRATION: bool = True  # NEW: Reset expiration on activity
ACTIVITY_EXTENSION_MINUTES: int = 30     # NEW: Extend session on each request
```

---

## 🏗️ **IMPLEMENTATION APPROACH**

### **Architecture:**

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LOGIN                               │
└────────────────────────────┬────────────────────────────────────┘
                             ▼
                    ┌────────────────────┐
                    │  Backend Creates:   │
                    │  1. Access Token    │  ← 30 min expiration
                    │  2. Refresh Token   │  ← 30 or 90 days
                    └────────┬───────────┘
                             ▼
              ┌──────────────────────────────┐
              │   Token Storage Strategy:     │
              │                               │
              │  Access Token → Memory/       │
              │                 sessionStorage│
              │                               │
              │  Refresh Token → httpOnly     │
              │                  cookie       │
              └──────────────┬───────────────┘
                             ▼
                    ┌────────────────────┐
                    │  Every API Request: │
                    │                     │
                    │  1. Send access     │
                    │     token           │
                    │  2. If expired,     │
                    │     auto-refresh    │
                    │  3. Get new access  │
                    │     token           │
                    └─────────────────────┘
```

---

## 🔧 **IMPLEMENTATION PHASES**

### **Phase 1: Backend - Add Refresh Token** 🔴 **REQUIRED**

#### **Step 1.1: Add Refresh Token Model**

**File:** `app/models/refresh_token.py` (NEW)

```python
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from app.core.database import Base
from datetime import datetime, timezone

class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    
    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(255), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Token metadata
    expires_at = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=datetime.now(timezone.utc))
    
    # Security
    is_revoked = Column(Boolean, default=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)
    
    # Device tracking (optional)
    user_agent = Column(String(512), nullable=True)
    ip_address = Column(String(45), nullable=True)
    
    # Relationships
    user = relationship("User", back_populates="refresh_tokens")
    
    def is_expired(self):
        """Check if token is expired"""
        return datetime.now(timezone.utc) > self.expires_at
    
    def is_valid(self):
        """Check if token is valid (not expired and not revoked)"""
        return not self.is_revoked and not self.is_expired()
```

---

#### **Step 1.2: Update User Model**

**File:** `app/models/user.py`

```python
# Add to User model
refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
```

---

#### **Step 1.3: Add Config Settings**

**File:** `app/core/config.py`

```python
class Settings(BaseSettings):
    # Existing settings...
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # NEW: Refresh token settings
    REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "30"))
    REFRESH_TOKEN_EXPIRE_DAYS_REMEMBER: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS_REMEMBER", "90"))
```

---

#### **Step 1.4: Create Refresh Token Functions**

**File:** `app/core/security.py`

```python
from app.models.refresh_token import RefreshToken
from datetime import timedelta
import secrets

def create_refresh_token(
    user_id: int, 
    remember_me: bool = False,
    user_agent: str = None,
    ip_address: str = None,
    db: Session = None
) -> str:
    """Create a new refresh token"""
    
    # Generate secure random token
    token_string = secrets.token_urlsafe(64)
    
    # Determine expiration based on remember_me
    if remember_me:
        expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS_REMEMBER
    else:
        expire_days = settings.REFRESH_TOKEN_EXPIRE_DAYS
    
    expires_at = datetime.now(timezone.utc) + timedelta(days=expire_days)
    
    # Create refresh token record
    refresh_token = RefreshToken(
        token=token_string,
        user_id=user_id,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address
    )
    
    db.add(refresh_token)
    db.commit()
    db.refresh(refresh_token)
    
    logger.info(f"✅ Created refresh token for user {user_id}")
    logger.info(f"   Expires: {expires_at}")
    logger.info(f"   Remember Me: {remember_me}")
    
    return token_string


def verify_refresh_token(token: str, db: Session) -> RefreshToken:
    """Verify refresh token and return token record"""
    
    refresh_token = db.query(RefreshToken).filter(
        RefreshToken.token == token
    ).first()
    
    if not refresh_token:
        logger.warning("❌ Refresh token not found")
        return None
    
    if not refresh_token.is_valid():
        logger.warning(f"❌ Refresh token invalid (expired or revoked)")
        return None
    
    logger.info(f"✅ Refresh token valid for user {refresh_token.user_id}")
    return refresh_token


def revoke_refresh_token(token: str, db: Session) -> bool:
    """Revoke a refresh token"""
    
    refresh_token = db.query(RefreshToken).filter(
        RefreshToken.token == token
    ).first()
    
    if refresh_token:
        refresh_token.is_revoked = True
        refresh_token.revoked_at = datetime.now(timezone.utc)
        db.commit()
        logger.info(f"✅ Revoked refresh token for user {refresh_token.user_id}")
        return True
    
    return False


def revoke_all_user_refresh_tokens(user_id: int, db: Session) -> int:
    """Revoke all refresh tokens for a user (logout from all devices)"""
    
    count = db.query(RefreshToken).filter(
        RefreshToken.user_id == user_id,
        RefreshToken.is_revoked == False
    ).update({
        "is_revoked": True,
        "revoked_at": datetime.now(timezone.utc)
    })
    
    db.commit()
    logger.info(f"✅ Revoked {count} refresh tokens for user {user_id}")
    return count
```

---

#### **Step 1.5: Update Login Endpoint**

**File:** `app/api/v1/auth.py`

```python
from fastapi import Response
from app.core.security import create_access_token, create_refresh_token

@router.post("/login")
def login(
    response: Response,  # NEW: Add response parameter
    credentials: OAuth2PasswordRequestForm = Depends(),
    remember_me: bool = False,  # NEW: Optional remember me
    user_agent: str = Header(None, alias="User-Agent"),  # NEW: Track device
    request: Request = None,  # NEW: Get IP address
    db: Session = Depends(get_db)
):
    """
    Login endpoint with refresh token support
    """
    
    # Existing authentication logic...
    user = authenticate_user(db, credentials.username, credentials.password)
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )
    
    # Create access token (30 min)
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    # NEW: Create refresh token (30 or 90 days)
    ip_address = request.client.host if request else None
    refresh_token = create_refresh_token(
        user_id=user.id,
        remember_me=remember_me,
        user_agent=user_agent,
        ip_address=ip_address,
        db=db
    )
    
    # NEW: Set refresh token as httpOnly cookie
    max_age = (
        settings.REFRESH_TOKEN_EXPIRE_DAYS_REMEMBER if remember_me 
        else settings.REFRESH_TOKEN_EXPIRE_DAYS
    ) * 24 * 60 * 60  # Convert days to seconds
    
    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,  # ← Security: Not accessible via JavaScript
        secure=True,    # ← Security: Only sent over HTTPS
        samesite="lax", # ← Security: CSRF protection
        max_age=max_age
    )
    
    logger.info(f"✅ User {user.id} logged in successfully")
    logger.info(f"   Access token expires in: {settings.ACCESS_TOKEN_EXPIRE_MINUTES} min")
    logger.info(f"   Refresh token expires in: {max_age // 86400} days")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,  # seconds
        "user": {
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name
        }
    }
```

---

#### **Step 1.6: Add Token Refresh Endpoint**

**File:** `app/api/v1/auth.py`

```python
@router.post("/refresh")
def refresh_access_token(
    response: Response,
    refresh_token: str = Cookie(None),  # Get from cookie
    db: Session = Depends(get_db)
):
    """
    Refresh access token using refresh token
    Frontend calls this automatically when access token expires
    """
    
    if not refresh_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token not found"
        )
    
    # Verify refresh token
    token_record = verify_refresh_token(refresh_token, db)
    
    if not token_record:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )
    
    # Get user
    user = db.query(User).filter(User.id == token_record.user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )
    
    # Create new access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "user_id": user.id},
        expires_delta=access_token_expires
    )
    
    logger.info(f"✅ Refreshed access token for user {user.id}")
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    }
```

---

#### **Step 1.7: Update Logout Endpoint**

**File:** `app/api/v1/auth.py`

```python
@router.post("/logout")
def logout(
    response: Response,
    refresh_token: str = Cookie(None),
    logout_all: bool = False,  # NEW: Logout from all devices
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Logout endpoint
    Revokes refresh token(s) and clears cookie
    """
    
    if logout_all:
        # Revoke all refresh tokens (logout from all devices)
        count = revoke_all_user_refresh_tokens(current_user.id, db)
        logger.info(f"✅ User {current_user.id} logged out from all devices ({count} tokens)")
    elif refresh_token:
        # Revoke only this refresh token
        revoke_refresh_token(refresh_token, db)
        logger.info(f"✅ User {current_user.id} logged out from this device")
    
    # Clear refresh token cookie
    response.delete_cookie(key="refresh_token")
    
    return {
        "message": "Logged out successfully",
        "logged_out_from_all_devices": logout_all
    }
```

---

### **Phase 2: Frontend - Auto-Refresh Logic** 🟡 **IMPORTANT**

#### **Step 2.1: API Interceptor**

**File:** `frontend/src/lib/api.ts`

```typescript
import axios from 'axios';

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000',
  withCredentials: true  // ← Important: Send cookies with requests
});

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    
    // If access token expired and we haven't retried yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        // Call refresh endpoint (refresh token sent automatically via cookie)
        const { data } = await axios.post(
          `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/refresh`,
          {},
          { withCredentials: true }
        );
        
        // Update access token in localStorage
        localStorage.setItem('token', data.access_token);
        
        // Retry original request with new token
        originalRequest.headers['Authorization'] = `Bearer ${data.access_token}`;
        return api(originalRequest);
      } catch (refreshError) {
        // Refresh failed - redirect to login
        localStorage.removeItem('token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

export default api;
```

---

#### **Step 2.2: Update Login Component**

**File:** `frontend/src/pages/Login.tsx`

```typescript
import { useState } from 'react';

const [rememberMe, setRememberMe] = useState(false);

const handleLogin = async (email: string, password: string) => {
  try {
    const response = await api.post('/api/v1/auth/login', {
      username: email,
      password: password,
      remember_me: rememberMe  // ← Send remember me preference
    });
    
    // Store access token
    localStorage.setItem('token', response.data.access_token);
    
    // Refresh token is automatically stored in httpOnly cookie by backend
    
    // Redirect to dashboard
    router.push('/dashboard');
  } catch (error) {
    // Handle error
  }
};

// In JSX:
<label>
  <input
    type="checkbox"
    checked={rememberMe}
    onChange={(e) => setRememberMe(e.target.checked)}
  />
  Remember me for 90 days
</label>
```

---

### **Phase 3: Database Migration** 🔵 **REQUIRED**

#### **Step 3.1: Create Migration**

```bash
# Create Alembic migration
alembic revision -m "Add refresh tokens table"
```

#### **Step 3.2: Migration Script**

```python
"""Add refresh tokens table

Revision ID: abc123
"""
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.create_table(
        'refresh_tokens',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('token', sa.String(255), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()')),
        sa.Column('is_revoked', sa.Boolean(), default=False),
        sa.Column('revoked_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('user_agent', sa.String(512), nullable=True),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    
    op.create_index('ix_refresh_tokens_token', 'refresh_tokens', ['token'], unique=True)
    op.create_index('ix_refresh_tokens_user_id', 'refresh_tokens', ['user_id'])

def downgrade():
    op.drop_table('refresh_tokens')
```

#### **Step 3.3: Run Migration**

```bash
alembic upgrade head
```

---

## 🆚 **COMPARISON: CURRENT vs RECOMMENDED**

### **Current System:**
```
User logs in → Access token (30 min)
   ↓
After 30 minutes → Token expires
   ↓
User forced to login again ❌
   ↓
Repeat every 30 minutes ❌
```

### **With Refresh Token:**
```
User logs in → Access token (30 min) + Refresh token (30-90 days)
   ↓
After 30 minutes → Access token expires
   ↓
Frontend auto-refreshes → New access token ✅
   ↓
User stays logged in seamlessly ✅
   ↓
Repeats automatically for 30-90 days ✅
```

---

## 📊 **TOKEN LIFECYCLE VISUALIZATION**

```
Day 0: User Login
├─ Access Token: Valid (expires in 30 min)
└─ Refresh Token: Valid (expires in 30 days)

After 29 minutes:
├─ Access Token: Valid (1 min left)
└─ Refresh Token: Valid (29 days, 23 hours left)

After 31 minutes:
├─ Access Token: EXPIRED ❌
│  ↓
│  Frontend detects 401 error
│  ↓
│  Calls /refresh endpoint automatically
│  ↓
├─ Access Token: NEW TOKEN ✅ (expires in 30 min)
└─ Refresh Token: Still valid (29 days, 23 hours left)

After 30 days:
├─ Access Token: May be expired
└─ Refresh Token: EXPIRED ❌
   ↓
   User must login again (security)
```

---

## 🔒 **SECURITY CONSIDERATIONS**

### **✅ Security Maintained:**

#### **1. Short Access Token (30 min)**
- ✅ Limited exposure if stolen
- ✅ Minimizes damage window
- ✅ Can't be revoked, but expires quickly

#### **2. Long Refresh Token (30-90 days)**
- ✅ Stored in httpOnly cookie (JavaScript can't access)
- ✅ Secure flag (only sent over HTTPS)
- ✅ SameSite flag (CSRF protection)
- ✅ Can be revoked server-side
- ✅ Tracked by device (user_agent, IP)

#### **3. Logout Functionality**
- ✅ Logout from current device (revoke 1 token)
- ✅ Logout from all devices (revoke all tokens)
- ✅ Clear refresh token cookie

#### **4. Token Rotation (Optional - Extra Security)**
```python
# When refreshing, create NEW refresh token and revoke old one
def refresh_access_token(...):
    # ... verify old refresh token ...
    
    # Revoke old token
    revoke_refresh_token(old_token, db)
    
    # Create new refresh token
    new_refresh_token = create_refresh_token(user_id, remember_me, db)
    
    # Set new cookie
    response.set_cookie("refresh_token", new_refresh_token, ...)
    
    # Return new access token
    return {"access_token": new_access_token}
```

---

## ⚖️ **SECURITY vs UX TRADEOFF**

### **For Your Lead Generation SaaS:**

| Factor | Consideration | Recommendation |
|--------|--------------|----------------|
| **Data Sensitivity** | Business leads, not financial | Medium security ✅ |
| **User Type** | B2B professionals | Trusted users ✅ |
| **Session Duration** | Long campaigns/workflows | Need persistence ✅ |
| **Device** | Usually same device | Remember Me useful ✅ |
| **Risk** | Lead data exposure | Acceptable with httpOnly cookies ✅ |

**Verdict:** 30-day refresh token with 90-day "Remember Me" option is **APPROPRIATE** for your use case.

---

## 🎯 **ALTERNATIVE: SIMPLE APPROACH (If You Want Minimal Changes)**

### **Option: Just Increase Access Token to 8 Hours**

If you want to avoid implementing refresh tokens right now:

```python
# app/core/config.py
ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8 hours instead of 30 min
```

**Pros:**
- ✅ Simple (no code changes needed)
- ✅ User stays logged in for work day
- ✅ No frontend changes required

**Cons:**
- ❌ Less secure (longer exposure if token stolen)
- ❌ Can't revoke tokens (must wait 8 hours)
- ❌ No "remember me" functionality
- ❌ Not industry best practice

**Recommendation:** ⚠️ **NOT RECOMMENDED** - Use refresh tokens instead

---

## 📋 **IMPLEMENTATION CHECKLIST**

### **Backend:**
- [ ] Create `RefreshToken` model
- [ ] Add config settings (REFRESH_TOKEN_EXPIRE_DAYS)
- [ ] Create refresh token functions (create, verify, revoke)
- [ ] Update login endpoint (create refresh token)
- [ ] Add `/refresh` endpoint
- [ ] Update logout endpoint (revoke tokens)
- [ ] Run database migration

### **Frontend:**
- [ ] Add API interceptor for auto-refresh
- [ ] Add "Remember Me" checkbox to login
- [ ] Update logout to call logout endpoint
- [ ] Test token refresh flow
- [ ] Test "Remember Me" flow

### **Testing:**
- [ ] Test login with Remember Me checked
- [ ] Test login with Remember Me unchecked
- [ ] Test access token expiration (auto-refresh)
- [ ] Test refresh token expiration (forced login)
- [ ] Test logout (single device)
- [ ] Test logout (all devices)
- [ ] Test security (httpOnly cookie)

---

## ⏱️ **IMPLEMENTATION TIME ESTIMATE**

| Phase | Time | Difficulty |
|-------|------|-----------|
| Backend (refresh token logic) | 4-6 hours | Medium |
| Frontend (auto-refresh) | 2-3 hours | Medium |
| Database migration | 30 min | Easy |
| Testing & debugging | 2-3 hours | Medium |
| **Total** | **8-12 hours** | **Medium** |

---

## 🎯 **MY FINAL RECOMMENDATION**

### **✅ APPROVE YOUR APPROACH WITH MODIFICATIONS:**

**Implement:**
1. ✅ **Access Token: 30 minutes** (keep current)
2. ✅ **Refresh Token: 30 days** (new)
3. ✅ **Remember Me: 90 days** (new, optional)
4. ✅ **Auto-refresh in frontend** (new)
5. ✅ **httpOnly cookies for refresh token** (security)

**Don't Implement:**
- ❌ Indefinite sessions (security risk)
- ❌ Tokens longer than 8 hours (not best practice)
- ❌ Session-only approach (less flexible)

---

## 🚀 **NEXT STEPS**

**Option 1: Full Implementation** (Recommended)
- Implement all phases above
- ~8-12 hours of work
- Best security + UX balance

**Option 2: Quick Fix** (Not Recommended)
- Just increase ACCESS_TOKEN_EXPIRE_MINUTES to 480 (8 hours)
- ~1 minute of work
- Less secure, no revocation

**Option 3: Hybrid** (Compromise)
- Increase access token to 2 hours (120 minutes)
- Implement refresh tokens later
- ~1 hour of work
- Temporary solution

---

## ❓ **QUESTIONS FOR YOU:**

1. **Timeline:** When do you need this implemented?
2. **Scope:** Full refresh token implementation or quick fix?
3. **Remember Me:** Do you want "Remember Me" checkbox?
4. **Logout All:** Do you want "Logout from all devices" feature?
5. **Token Rotation:** Do you want extra security with token rotation?

---

**Prepared by:** Cascade AI  
**Date:** November 11, 2025 - 1:58 PM  
**Status:** 📋 **AWAITING YOUR APPROVAL & PREFERENCES**

---

**What would you like me to do?**
1. ✅ Implement full refresh token system (recommended)
2. ⚠️ Quick fix: increase access token to 2-8 hours
3. 🤔 Discuss specific aspects first
4. ⏸️ Defer to later

**Your call!** 🎯
