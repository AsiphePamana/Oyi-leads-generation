# 🎯 Hunter.io Email Enrichment Setup

## 📊 **CURRENT FLOW:**

Your system already has Hunter.io integration built-in! Here's how it works:

```
1. Apify scrapes leads from Google Maps
   ↓ (name, phone, website, address)
   
2. Hunter.io enriches each lead
   ↓ (finds and verifies emails)
   
3. Leads saved to database
   ↓ (with verified emails!)
```

---

## ✅ **WHAT'S ALREADY WORKING:**

### **The enrichment service automatically:**

1. **Extracts domain from website**
   - Input: `https://eastendplumbers.co.uk/`
   - Output: `eastendplumbers.co.uk`

2. **Searches for company emails**
   - Finds all emails at that domain
   - Picks the best one (usually contact@, info@, or CEO)

3. **Verifies email deliverability**
   - Checks if email is valid
   - Checks if mailbox exists
   - Checks MX records and SMTP

4. **Calculates lead score (0-100)**
   - Email found + verified: **+40 points**
   - Phone number: **+20 points**
   - Website: **+15 points**
   - Rating 4+: **+10 points**
   - 100+ reviews: **+10 points**

---

## 🚀 **SETUP INSTRUCTIONS:**

### **Step 1: Get Hunter.io API Key**

1. **Go to:** https://hunter.io/
2. **Sign up** or **Log in**
3. **Choose a plan:**
   - **Free:** 50 searches/month
   - **Starter ($49/mo):** 500 searches/month
   - **Growth ($99/mo):** 2,500 searches/month
   - **Business ($199/mo):** 10,000 searches/month

4. **Get your API key:**
   - Click your profile → API
   - Copy your API key

---

### **Step 2: Add to Render Environment**

**Add to ALL these services:**
- `oyi-backend-v2r6`
- `oyi-celery-worker-v2r6` ← **CRITICAL!**

**Environment Variable:**
```bash
HUNTER_IO_API_KEY=your_hunter_api_key_here
```

**How to add:**
1. Render Dashboard → Select service
2. Environment tab
3. Add Environment Variable
4. Key: `HUNTER_IO_API_KEY`
5. Value: Your API key
6. Save Changes (will redeploy)

---

### **Step 3: Fix Email Nullable (If Not Done)**

```bash
# On Render Shell (oyi-backend-v2r6):
python fix_email_nullable.py
```

---

### **Step 4: Test Lead Generation**

1. **Go to:** https://oyi-frontend-v2r6.onrender.com/lead-generation

2. **Generate leads:**
   - Business Type: `Plumbers`
   - Location: `East London`
   - Number: `5`

3. **Expected results:**
   ```
   ✅ 5 leads scraped from Apify
   ✅ 3-4 leads enriched with emails (60-80% success rate)
   ✅ All emails verified by Hunter.io
   ✅ High-quality leads with complete data
   ```

---

## 📊 **HOW IT WORKS (TECHNICAL):**

### **Enrichment Process:**

```python
# 1. Apify scrapes lead
lead = {
    "business_name": "East End Plumbers",
    "phone": "+44 20 8611 2591",
    "website": "https://eastendplumbers.co.uk/",
    "address": "8 Bodney Rd, London",
    "rating": 4.9,
    "reviews": 331
}

# 2. Extract domain
domain = "eastendplumbers.co.uk"

# 3. Hunter.io domain search
hunter.domain_search(domain)
# Returns: [{
#     "email": "contact@eastendplumbers.co.uk",
#     "confidence": 95,
#     "first_name": "John",
#     "last_name": "Smith",
#     "position": "Owner"
# }]

# 4. Verify email
hunter.verify_email("contact@eastendplumbers.co.uk")
# Returns: {
#     "valid": True,
#     "score": 95,
#     "result": "deliverable",
#     "mx_records": True,
#     "smtp_check": True
# }

# 5. Enriched lead saved
enriched_lead = {
    "business_name": "East End Plumbers",
    "email": "contact@eastendplumbers.co.uk",  # ← Hunter.io found this!
    "email_verified": True,  # ← Hunter.io verified it!
    "email_confidence": 95,
    "phone": "+44 20 8611 2591",
    "website": "https://eastendplumbers.co.uk/",
    "lead_score": 85,  # High score due to verified email!
    "enrichment_source": "hunter_io"
}
```

---

## 💰 **COST ANALYSIS:**

### **API Usage:**

- **1 lead without website:** 0 API calls (skip enrichment)
- **1 lead with website:** 1 API call (domain search)
- **1 lead with email to verify:** 1 API call (verification)

**Average:** ~1-2 API calls per lead

### **Monthly Costs:**

| Plan | Cost/Month | Searches | Leads/Month |
|------|-----------|----------|-------------|
| Free | $0 | 50 | ~25-50 leads |
| Starter | $49 | 500 | ~250-500 leads |
| Growth | $99 | 2,500 | ~1,250-2,500 leads |
| Business | $199 | 10,000 | ~5,000-10,000 leads |

---

## 🎯 **EXPECTED EMAIL FIND RATE:**

Based on industry averages:

- **B2B companies with websites:** 70-80% email find rate
- **Small businesses:** 50-60% email find rate
- **Local businesses (plumbers, etc.):** 40-50% email find rate

**Why some don't have emails:**
- Use contact forms instead
- Privacy concerns
- Personal email (not company domain)
- New business without professional email

---

## ✅ **BENEFITS OF HUNTER.IO:**

### **1. Higher Quality Leads:**
- Verified emails = less bounces
- Professional emails = serious prospects
- Multiple contact options = better reach

### **2. Time Savings:**
- Automatic email discovery
- No manual research needed
- Instant verification

### **3. Better Lead Scoring:**
- Leads with verified emails score higher
- Prioritize high-quality prospects
- Focus on best opportunities

### **4. Compliance:**
- Hunter.io is GDPR compliant
- Only finds publicly available emails
- Follows data protection laws

---

## 🔍 **VERIFICATION WITHOUT HUNTER.IO:**

If you don't add Hunter.io API key:

✅ **Still works!**
- Apify scrapes leads
- Saves name, phone, website, address
- NO email enrichment
- Lead score lower (no email bonus)

**Leads saved without enrichment:**
```json
{
  "business_name": "East End Plumbers",
  "phone": "+44 20 8611 2591",
  "website": "https://eastendplumbers.co.uk/",
  "email": null,  ← No email found
  "lead_score": 45,  ← Lower score
  "enrichment_source": "basic"
}
```

---

## 📋 **POST-SETUP CHECKLIST:**

After adding Hunter.io API key:

- [ ] Added `HUNTER_IO_API_KEY` to backend
- [ ] Added `HUNTER_IO_API_KEY` to celery worker
- [ ] Services redeployed successfully
- [ ] Generated test leads (5 leads)
- [ ] Checked: 3-4 leads have emails
- [ ] Verified: Emails are professional (@company.com)
- [ ] Confirmed: Lead scores are higher (70-90 range)
- [ ] Checked Hunter.io dashboard for API usage

---

## 🚀 **TESTING ENRICHMENT:**

### **Test 1: Lead with Website**

**Input:**
```
Business: "Eco Plumbers"
Website: "https://ecoplumbing.co.za/"
Phone: "+27 78 168 3498"
```

**Expected Output:**
```
✅ Email found: "info@ecoplumbing.co.za"
✅ Email verified: True
✅ Confidence: 85
✅ Lead score: 75
```

### **Test 2: Lead without Website**

**Input:**
```
Business: "Local Plumber"
Phone: "+44 20 1234 5678"
Website: null
```

**Expected Output:**
```
⚠️  No email found (no website to search)
✅ Phone saved
✅ Lead score: 25
```

---

## 💡 **PRO TIPS:**

### **1. Optimize API Usage:**
```python
# Only enrich leads with websites
if lead.website:
    enrich_lead(lead)  # Uses Hunter.io API
else:
    save_lead(lead)  # Saves without enrichment (free!)
```

### **2. Batch Enrichment:**
```python
# Enrich later for better control
1. Scrape 100 leads (no API calls)
2. Filter leads with websites (60 leads)
3. Enrich only those 60 (60 API calls)
```

### **3. Monitor API Usage:**
- Check Hunter.io dashboard daily
- Set up usage alerts
- Upgrade plan if needed

---

## 🎯 **SUMMARY:**

### **What You Need to Do:**

1. ✅ Get Hunter.io API key (5 minutes)
2. ✅ Add to Render environment (2 minutes)
3. ✅ Fix email nullable constraint (1 minute)
4. ✅ Test lead generation (2 minutes)

**Total time: 10 minutes**

### **What You'll Get:**

- ✅ Verified business emails (70%+ success rate)
- ✅ Professional contact information
- ✅ Higher quality leads
- ✅ Better lead scoring
- ✅ Automatic enrichment
- ✅ Time savings

---

**Add Hunter.io API key now for automatic email enrichment!** 🚀
