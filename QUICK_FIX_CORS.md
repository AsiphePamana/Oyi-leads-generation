# 🚨 CORS FIX - DO THIS NOW

## The Issue:
Your frontend shows: **"Failed to load leads"**  
Console shows: **"Same Origin Policy Disallow"**

This is a **CORS error** - backend is blocking frontend requests!

---

## ✅ THE FIX (Already Applied)

I updated `/app/main.py` to properly allow your frontend origin:

```python
# Before (missing):
app.add_middleware(
    CORSMiddleware,
    # allow_origins=allowed_origins,  ← MISSING!
    allow_origin_regex=r"...",
)

# After (fixed):
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,  ← ADDED!
    allow_origin_regex=r"...",
)
```

---

## 🎯 WHAT YOU NEED TO DO NOW:

### **RESTART THE BACKEND:**

1. **In your terminal where `./start-all.sh` is running:**
   - Press `Ctrl+C` (stops all services)

2. **Wait 2 seconds**

3. **Restart:**
   ```bash
   ./start-all.sh
   ```

4. **Wait for this message:**
   ```
   🔧 [CORS] Allowed origins configured: [...]
   INFO: Uvicorn running on http://0.0.0.0:8000
   ```

---

## 🧪 VERIFY IT WORKED:

1. **Go to frontend:** `http://192.168.0.145:3000/leads`

2. **Open Browser Console (F12)**
   - Look for CORS errors
   - Should be GONE now!

3. **Click "Retry" button**
   - Leads should load!
   - If you see "No leads", that's OK - you need to generate some

4. **Test lead generation:**
   - Go to: `http://192.168.0.145:3000/leads/generate`
   - Generate 3 plumbers in East London
   - Should work and save!

---

## 🔍 IF IT STILL DOESN'T WORK:

**Check browser console for different error:**
- ❌ CORS error → Backend didn't restart properly
- ❌ 401 Unauthorized → You need to log in
- ❌ 404 Not Found → Wrong URL
- ❌ Network Error → Backend not running

**Then:**
1. Stop start-all.sh (Ctrl+C)
2. Run: `./start-all.sh`
3. Hard refresh browser (Ctrl+Shift+R)
4. Clear browser cache if needed

---

## 📋 WHAT'S CONFIGURED NOW:

**Allowed Origins:**
```
✅ http://localhost:3000
✅ http://localhost:5173
✅ http://127.0.0.1:3000
✅ http://127.0.0.1:5173
✅ http://192.168.0.145:3000  ← YOUR FRONTEND!
✅ http://192.168.0.145:5173
✅ https://oyi-frontend-v2r6.onrender.com
```

**Plus Regex:** Any IP on 192.168.0.x network

---

## ⚡ QUICK TEST COMMAND:

After restart, run this to verify CORS:
```bash
curl -i http://192.168.0.145:8000/api/v1/leads/ \
  -H "Origin: http://192.168.0.145:3000"
```

**Should see:**
```
HTTP/1.1 401 Unauthorized
access-control-allow-origin: http://192.168.0.145:3000  ← THIS LINE!
```

(401 is OK - means auth is working, CORS is allowing the request through)

---

**RESTART BACKEND NOW!** (Ctrl+C then ./start-all.sh)
