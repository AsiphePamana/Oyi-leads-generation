# 🧪 PRODUCTION-LIKE TESTING GUIDE

**Test email links on real devices before deployment**

---

## ✅ **SETUP COMPLETE!**

Your system is now configured for production-like testing:

- **Frontend URL:** `http://192.168.0.116:3000`
- **Backend URL:** `http://192.168.0.116:8000`
- **Email Links:** Will use network IP instead of localhost

---

## 📋 **QUICK START**

### **1. Open Firewall Ports**

```bash
sudo firewall-cmd --add-port=3000/tcp --permanent
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```

### **2. Restart Services**

```bash
./start-all.sh
```

### **3. Verify Network Access**

From another device on the same WiFi:
- Open browser
- Go to: `http://192.168.0.116:3000`
- ✅ Should see the app

---

## 🧪 **TEST SCENARIOS**

### **Test 1: User Registration & Email Verification**

#### **Steps:**
1. Go to `http://192.168.0.116:3000/register`
2. Register a new user with real email
3. Check email inbox
4. Click "Verify Email" link in email

#### **Expected Results:**
✅ Email received from: `admin@sics.co.za`  
✅ Link format: `http://192.168.0.116:3000/verify-email?token=...`  
✅ Link works when clicked from:
   - Desktop email client
   - Mobile email app
   - Webmail (Gmail, Outlook)
✅ Redirects to verification success page

#### **What to Check:**
- [ ] Email arrives within 30 seconds
- [ ] Link is clickable
- [ ] Link opens in browser
- [ ] Token is validated
- [ ] User account is verified
- [ ] Can login after verification

---

### **Test 2: Package Request (User Flow)**

#### **Steps:**
1. Login as regular user
2. Go to packages page
3. Request a package
4. Check user's email inbox

#### **Expected Results:**
✅ Email received: "We received your package request"  
✅ From: `admin@sics.co.za`  
✅ Contains request details

#### **What to Check:**
- [ ] Acknowledgment email arrives
- [ ] Email has professional formatting
- [ ] Request ID is shown
- [ ] Clear next steps mentioned

---

### **Test 3: Package Request (Admin Flow)**

#### **Prerequisites:**
- User has requested a package (from Test 2)

#### **Steps:**
1. Check admin email inbox (asiphe.pamana@sics.co.za)
2. Open "[ACTION] Package Request" email
3. Click **[Approve]** button in email

#### **Expected Results:**
✅ Email received from: `asiphe.pamana@sics.co.za`  
✅ Subject: "[ACTION] Package Request from..."  
✅ Contains approve/decline buttons  
✅ Link format: `http://192.168.0.116:3000/confirm-action/{id}/approve/{token}`  
✅ Link works from email client  
✅ Opens confirmation page  
✅ Request is approved  
✅ User receives approval email

#### **What to Check:**
- [ ] Admin email arrives within 30 seconds
- [ ] Both [Approve] and [Decline] buttons visible
- [ ] Buttons are clickable links
- [ ] Link opens on mobile device
- [ ] Confirmation page loads
- [ ] Shows success message
- [ ] User gets approval notification email

---

### **Test 4: Cross-Device Testing**

#### **Test from Multiple Devices:**

1. **Desktop Computer:**
   - Browser: `http://192.168.0.116:3000`
   - Register user
   - Check email on desktop client

2. **Mobile Phone (iOS/Android):**
   - Connect to same WiFi
   - Browser: `http://192.168.0.116:3000`
   - Or click link from email app
   - Verify link works

3. **Tablet:**
   - Same WiFi network
   - Test approve/decline links from email

4. **Another Computer:**
   - Same network
   - Access app via IP
   - Test full flow

#### **What to Check:**
- [ ] App loads on all devices
- [ ] Email links work on all devices
- [ ] Mobile responsive design works
- [ ] No CORS errors
- [ ] Authentication persists

---

## 📱 **MOBILE TESTING CHECKLIST**

### **iPhone/iPad:**
- [ ] Safari browser
- [ ] Gmail app
- [ ] Apple Mail app
- [ ] Outlook app
- [ ] Links open in-app browser
- [ ] Links open in Safari

### **Android:**
- [ ] Chrome browser
- [ ] Gmail app
- [ ] Samsung Email
- [ ] Outlook app
- [ ] Links open in Chrome

---

## 🔍 **DEBUGGING ISSUES**

### **Issue: Links still show localhost**

**Cause:** Environment variable not loaded

**Fix:**
```bash
# Restart services
./start-all.sh

# Verify .env has correct URL
grep FRONTEND_URL .env
# Should show: FRONTEND_URL=http://192.168.0.116:3000
```

---

### **Issue: Can't access from other devices**

**Cause:** Firewall blocking connections

**Fix:**
```bash
# Check firewall
sudo firewall-cmd --list-ports

# Should see:
# 3000/tcp
# 8000/tcp

# If not, open ports:
sudo firewall-cmd --add-port=3000/tcp --permanent
sudo firewall-cmd --add-port=8000/tcp --permanent
sudo firewall-cmd --reload
```

---

### **Issue: Email links not working**

**Possible Causes:**

1. **Backend not running:**
```bash
# Check if backend is running
curl http://192.168.0.116:8000/api/v1/health
```

2. **Token expired:**
   - Tokens expire after 24-72 hours
   - Request new email

3. **CORS error:**
   - Check browser console
   - Backend should allow network IP

---

## 📊 **VERIFICATION CHECKLIST**

Before considering production-ready:

### **Email Functionality:**
- [ ] Verification emails send
- [ ] Password reset emails send
- [ ] Package request emails send (user)
- [ ] Package request emails send (admin)
- [ ] Approval emails send
- [ ] Decline emails send

### **Link Functionality:**
- [ ] Verification links work
- [ ] Password reset links work
- [ ] Approve links work
- [ ] Decline links work
- [ ] All links use network IP, not localhost

### **Cross-Device:**
- [ ] Works on desktop browser
- [ ] Works on mobile browser
- [ ] Email links work on desktop
- [ ] Email links work on mobile
- [ ] Works on different WiFi devices

### **User Experience:**
- [ ] Emails arrive within 30 seconds
- [ ] Links open correctly
- [ ] Success messages display
- [ ] Error handling works
- [ ] Professional email formatting

---

## 🎯 **TEST COVERAGE**

| Test Case | Desktop | Mobile | Email Client | Status |
|-----------|---------|--------|--------------|--------|
| User Registration | ⬜ | ⬜ | ⬜ | Pending |
| Email Verification Link | ⬜ | ⬜ | ⬜ | Pending |
| Package Request (User) | ⬜ | ⬜ | ⬜ | Pending |
| Package Request (Admin) | ⬜ | ⬜ | ⬜ | Pending |
| Approve Link | ⬜ | ⬜ | ⬜ | Pending |
| Decline Link | ⬜ | ⬜ | ⬜ | Pending |
| Password Reset | ⬜ | ⬜ | ⬜ | Pending |

---

## 🔐 **SECURITY NOTES**

### **For Testing:**
- ✅ Local network only (WiFi)
- ✅ Not accessible from internet
- ✅ Safe for development testing

### **Before Production:**
- ⚠️ Change FRONTEND_URL to actual domain
- ⚠️ Enable HTTPS
- ⚠️ Update CORS settings
- ⚠️ Use production database
- ⚠️ Remove debug logging
- ⚠️ Enable rate limiting

---

## 📧 **EMAIL CONFIGURATION**

### **Current Setup:**

**System Emails** (admin@sics.co.za):
- User registration
- Password resets
- Package acknowledgments

**Admin Personal** (asiphe.pamana@sics.co.za):
- Approval notifications
- Decline notifications

### **Testing Emails:**

You can send test emails to:
- Your own email
- Test accounts (Gmail, Outlook)
- Mobile email apps

---

## 🚀 **READY FOR PRODUCTION?**

Once all tests pass:

1. **Update .env for production:**
```bash
FRONTEND_URL=https://yourdomain.com
ENVIRONMENT=production
DEBUG=false
```

2. **Update CORS settings:**
```python
ALLOWED_HOSTS = ["https://yourdomain.com"]
```

3. **Enable HTTPS**
4. **Deploy to server**
5. **Test again with production URLs**

---

## 📞 **SUPPORT**

If you encounter issues:

1. Check backend logs:
```bash
tail -f logs/app.log
```

2. Check Celery logs:
```bash
tail -f logs/celery.log
```

3. Run diagnostic:
```bash
./venv/bin/python diagnose_email_issue.py
```

---

## ✅ **TESTING COMPLETE WHEN:**

- ✅ All emails send successfully
- ✅ All links work from email clients
- ✅ Works on multiple devices
- ✅ Works on mobile phones
- ✅ No errors in browser console
- ✅ No errors in backend logs
- ✅ User experience is smooth
- ✅ Ready for production deployment

---

**Happy Testing!** 🎉

This setup allows you to test everything locally before deploying to production, ensuring all email links work correctly from real email clients on real devices.
