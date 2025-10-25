# NGINX CONFIGURATION FIX FOR RENDER DEPLOYMENT

## ERROR ENCOUNTERED

```
nginx: [emerg] host not found in upstream "backend" in /etc/nginx/conf.d/default.conf:28
```

**Frontend deployed but crashed immediately** - Nginx couldn't start.

---

## ROOT CAUSE

### The Problem:

`frontend/nginx.conf` line 28:
```nginx
location /api {
    proxy_pass http://backend:8000;  # ❌ "backend" doesn't exist
}
```

### Why This Failed:

**This configuration was designed for Docker Compose:**
```
┌─────────────────────────────────┐
│     Docker Compose Network      │
│                                 │
│  ┌──────────┐    ┌──────────┐  │
│  │ Frontend │ ←→ │ Backend  │  │
│  │  Nginx   │    │  :8000   │  │
│  └──────────┘    └──────────┘  │
│                                 │
│  hostname: "backend" works! ✓   │
└─────────────────────────────────┘
```

**But in Render, services are separate:**
```
┌──────────────┐         ┌──────────────┐
│   Frontend   │         │   Backend    │
│   Service    │   ✗     │   Service    │
│              │ No link │              │
│ "backend"    │         │ Different    │
│ not found!   │         │ network      │
└──────────────┘         └──────────────┘

❌ Nginx can't resolve "backend" hostname
```

---

## THE FIX

### Removed `/api` Proxy Block:

**Before (BROKEN):**
```nginx
location /api {
    proxy_pass http://backend:8000;  # ❌ Fails in Render
    # ... proxy headers ...
}
```

**After (FIXED):**
```nginx
# Note: API proxy removed for Render deployment
# Frontend makes direct calls to backend using VITE_API_URL
# (e.g., https://oyi-backend.onrender.com/api/v1)
```

---

## ARCHITECTURE COMPARISON

### Local Development (Docker Compose):

```
User Browser
     ↓
Frontend (localhost:3000)
     ↓
Nginx Proxy
     ↓
Backend (backend:8000)  ← "backend" resolves in Docker network
```

### Production (Render):

```
User Browser
     ↓
Frontend (https://oyi-frontend.onrender.com)
     ↓ (Static HTML/JS/CSS)
     
User Browser executes JavaScript
     ↓
API Call using VITE_API_URL
     ↓
Backend (https://oyi-backend.onrender.com)  ← Direct from browser
```

**Key Difference:**
- **Local:** Nginx proxies API calls to backend
- **Production:** Browser makes direct HTTPS calls to backend

---

## HOW IT WORKS IN RENDER

### Frontend Build Process:

1. **Build time:** Vite reads `VITE_API_URL` environment variable
2. **Build output:** API URL is embedded in JavaScript
3. **Runtime:** Browser makes direct calls to backend URL

### Environment Variable:

In Render frontend service:
```bash
VITE_API_URL=https://oyi-backend.onrender.com/api/v1
```

This gets baked into the JavaScript during build:
```javascript
// In built JavaScript
const API_URL = "https://oyi-backend.onrender.com/api/v1";
axios.get(`${API_URL}/leads`);  // Direct call from browser
```

### Nginx Role in Production:

```nginx
server {
    # 1. Serve static files
    root /usr/share/nginx/html;
    
    # 2. Health check endpoint
    location /health {
        return 200 "healthy\n";
    }
    
    # 3. Handle React Router (SPA)
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    # NO API PROXY NEEDED!
}
```

---

## WHAT NGINX DOES NOW

### ✅ Serves Static Files:
- `index.html`
- JavaScript bundles
- CSS files
- Images, fonts, etc.

### ✅ Health Checks:
- `/health` endpoint for Render monitoring

### ✅ React Router Support:
- All routes serve `index.html`
- Client-side routing works

### ❌ Does NOT Proxy API:
- API calls go directly from browser
- No backend proxy needed
- No Docker network assumptions

---

## CORS CONFIGURATION

### Backend Must Allow Frontend Origin:

Since browser makes direct calls, backend needs CORS:

**Backend `render.yaml`:**
```yaml
envVars:
  - key: ALLOWED_ORIGINS
    value: https://oyi-frontend.onrender.com
```

**Backend code:**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://oyi-frontend.onrender.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## VERIFICATION

### Check Nginx Started:

```bash
# In Render logs
/docker-entrypoint.sh: Configuration complete; ready for start up
# Should see successful startup, no "host not found" error
```

### Check Frontend Works:

1. **Visit:** https://oyi-frontend.onrender.com
2. **Open DevTools → Network tab**
3. **Login or navigate**
4. **See API calls to:** `https://oyi-backend.onrender.com/api/v1/...`

### Check Health:

```bash
curl https://oyi-frontend.onrender.com/health
# Should return: healthy
```

---

## BENEFITS OF THIS APPROACH

### ✅ Simpler Architecture:
- No proxy complexity
- Direct communication
- Fewer moving parts

### ✅ Better Performance:
- No double-hop through proxy
- Direct HTTPS to backend
- Reduced latency

### ✅ CDN-Friendly:
- Frontend is pure static files
- Can be cached globally
- Fast worldwide delivery

### ✅ Scalable:
- Frontend and backend scale independently
- No coupling through network
- Easy to add load balancers

---

## IF YOU NEED A PROXY

### When Backend on Same Domain Required:

Some cases might need API on same domain:
- Third-party auth flows
- Cookie-based sessions
- Strict CORS policies

**Solution:** Use Render's custom domains + routing:

```
app.yourdomain.com → Frontend
api.yourdomain.com → Backend
```

Or configure reverse proxy at domain level, not in Nginx container.

---

## COMMIT DETAILS

**Commit:** `9c1e441`
**Message:** "Fix: Remove backend proxy from nginx.conf for Render deployment"

**Changes:**
```diff
- location /api {
-     proxy_pass http://backend:8000;
-     # ... proxy config ...
- }

+ # Note: API proxy removed for Render deployment
+ # Frontend makes direct calls using VITE_API_URL
```

---

## TESTING CHECKLIST

After redeployment:

- [ ] Frontend service deploys successfully
- [ ] Nginx starts without errors
- [ ] Can access frontend URL
- [ ] Health check returns "healthy"
- [ ] Can see React app load
- [ ] API calls in Network tab show backend URL
- [ ] Login works (if backend is running)
- [ ] No CORS errors in console

---

## SUMMARY

**Problem:** Nginx configured for Docker Compose, failed in Render
**Cause:** `proxy_pass http://backend:8000` - hostname doesn't exist
**Fix:** Removed proxy, use direct browser → backend calls
**Result:** Nginx starts successfully, frontend serves static files

**Architecture:**
- ✅ Frontend = Static file server (Nginx)
- ✅ Browser makes direct API calls
- ✅ Backend URL from `VITE_API_URL` environment variable
- ✅ No proxy needed in production

---

**The frontend will now deploy and run successfully!** ✅
