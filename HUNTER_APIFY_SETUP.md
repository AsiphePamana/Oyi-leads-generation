# 🔍 Hunter.io & Apify Setup Guide

**Complete guide to set up email verification and lead scraping**

---

## 📧 **Hunter.io Setup (Email Verification)**

### **What is Hunter.io?**
Hunter.io helps you:
- ✅ Verify email addresses (check if they're valid)
- ✅ Find email addresses for people at companies
- ✅ Search for all emails at a domain
- ✅ Get email patterns for companies

### **Step 1: Create Hunter.io Account**

1. Go to https://hunter.io
2. Click "Sign Up" (free plan available)
3. Verify your email

### **Step 2: Get API Key**

1. Log in to Hunter.io
2. Go to https://hunter.io/api-keys
3. Click "Create API Key"
4. Copy the API key

### **Step 3: Add to .env**

```bash
# Hunter.io (for email verification & finding)
HUNTER_IO_API_KEY=your_hunter_io_api_key_here
```

### **Hunter.io Pricing:**

| Plan | Price | Requests/Month |
|------|-------|----------------|
| Free | $0 | 25 requests |
| Starter | $49 | 500 requests |
| Growth | $99 | 2,500 requests |
| Business | $199 | 10,000 requests |

**Recommendation:** Start with free plan for testing, upgrade as needed.

---

## 🕷️ **Apify Setup (Web Scraping)**

### **What is Apify?**
Apify provides:
- ✅ Google Maps scraping (find businesses)
- ✅ LinkedIn profile scraping
- ✅ Pre-built actors (scraping tools)
- ✅ Reliable, scalable infrastructure

### **Step 1: Create Apify Account**

1. Go to https://apify.com
2. Click "Sign Up" (free plan available)
3. Verify your email

### **Step 2: Get API Token**

1. Log in to Apify
2. Go to https://console.apify.com/account/integrations
3. Find "Personal API tokens"
4. Copy your API token

### **Step 3: Add to .env**

```bash
# Apify (for Google Maps & LinkedIn scraping)
APIFY_API_KEY=your_apify_api_token_here
APIFY_GOOGLE_MAPS_ACTOR_ID=compass/crawler-google-places
APIFY_LINKEDIN_ACTOR_ID=apify/linkedin-profile-scraper
```

### **Apify Pricing:**

| Plan | Price | Compute Units/Month |
|------|-------|---------------------|
| Free | $0 | $5 worth |
| Starter | $49 | $49 worth |
| Team | $499 | $499 worth |

**Note:** Compute units are consumed based on scraping time and resources.

**Typical Costs:**
- Google Maps scraping: ~$0.10-0.30 per 100 results
- LinkedIn scraping: ~$0.05-0.15 per profile

---

## 🚀 **How to Use**

### **Email Verification (Hunter.io)**

#### **1. Verify Single Email:**
```python
from app.services.hunter_service import hunter_service

result = hunter_service.verify_email("john@example.com")

if result["success"]:
    print(f"Status: {result['status']}")  # valid, invalid, accept_all
    print(f"Score: {result['score']}")    # 0-100
    print(f"Result: {result['result']}")  # deliverable, undeliverable, risky
```

#### **2. Find Email for Person:**
```python
result = hunter_service.find_email(
    domain="google.com",
    first_name="Sundar",
    last_name="Pichai"
)

if result["success"]:
    print(f"Email: {result['email']}")
    print(f"Confidence: {result['score']}")
```

#### **3. Search Domain:**
```python
result = hunter_service.domain_search(
    domain="google.com",
    limit=10
)

if result["success"]:
    for email in result["emails"]:
        print(f"{email['value']} - {email['position']}")
```

---

### **Web Scraping (Apify)**

#### **1. Scrape Google Maps:**
```python
from app.services.apify_service import apify_service

result = apify_service.scrape_google_maps(
    search_query="restaurants",
    location="New York, NY",
    max_results=20
)

if result["success"]:
    for business in result["businesses"]:
        print(f"{business['name']} - {business['phone']}")
        print(f"Website: {business['website']}")
```

#### **2. Scrape LinkedIn Profile:**
```python
result = apify_service.scrape_linkedin_profile(
    profile_url="https://www.linkedin.com/in/example"
)

if result["success"]:
    profile = result["profile"]
    print(f"Name: {profile['name']}")
    print(f"Headline: {profile['headline']}")
    print(f"Company: {profile['company']}")
```

---

## 🔗 **Integration with Lead Generation**

### **Complete Workflow:**

```
1. Scrape Google Maps (Apify)
   ↓
2. Get business info (name, phone, website)
   ↓
3. Extract domain from website
   ↓
4. Find email using Hunter.io
   ↓
5. Verify email with Hunter.io
   ↓
6. Save lead to database
   ↓
7. Create email campaign
```

### **Example Integration:**

```python
# 1. Scrape businesses
businesses = apify_service.scrape_google_maps(
    search_query="software companies",
    location="San Francisco, CA",
    max_results=50
)

# 2. Process each business
for business in businesses["businesses"]:
    # Extract domain from website
    domain = extract_domain(business["website"])
    
    # Find email
    email_result = hunter_service.find_email(
        domain=domain,
        full_name=business["name"]
    )
    
    if email_result["success"]:
        # Verify email
        verify_result = hunter_service.verify_email(email_result["email"])
        
        if verify_result["score"] > 70:  # High confidence
            # Save lead
            lead = create_lead({
                "company": business["name"],
                "email": email_result["email"],
                "phone": business["phone"],
                "website": business["website"],
                "address": business["address"]
            })
```

---

## 💰 **Cost Optimization**

### **Hunter.io:**
- ✅ Cache verification results (don't verify same email twice)
- ✅ Use domain search instead of individual email finder
- ✅ Batch process emails
- ✅ Only verify high-priority leads

### **Apify:**
- ✅ Set reasonable `max_results` limits
- ✅ Use filters to get targeted results
- ✅ Cache scraping results
- ✅ Schedule scraping during off-peak hours
- ✅ Monitor compute unit usage

---

## 📊 **API Limits**

### **Hunter.io Free Plan:**
- 25 requests/month
- 1 request/second
- Email verification + finding count as separate requests

### **Apify Free Plan:**
- $5 compute units/month
- ~50-100 Google Maps searches
- ~100-200 LinkedIn profiles

**Recommendation:** Start with free plans, monitor usage, upgrade when needed.

---

## ✅ **Testing**

### **Test Hunter.io:**
```bash
curl "http://localhost:8000/api/v1/hunter/verify?email=test@gmail.com" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### **Test Apify:**
```bash
curl -X POST "http://localhost:8000/api/v1/scraping/google-maps" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "restaurants",
    "location": "New York",
    "max_results": 5
  }'
```

---

## 🔒 **Security Best Practices**

1. ✅ **Never commit API keys** to git
2. ✅ **Use environment variables** for keys
3. ✅ **Rotate keys regularly**
4. ✅ **Monitor usage** to detect abuse
5. ✅ **Set up rate limiting** in your app
6. ✅ **Use HTTPS** for all API calls

---

## 📚 **Resources**

### **Hunter.io:**
- Documentation: https://hunter.io/api-documentation
- Pricing: https://hunter.io/pricing
- API Keys: https://hunter.io/api-keys

### **Apify:**
- Documentation: https://docs.apify.com
- Actors: https://apify.com/store
- Console: https://console.apify.com
- Pricing: https://apify.com/pricing

---

## 🎉 **Summary**

**You now have:**
- ✅ Hunter.io for email verification & finding
- ✅ Apify for Google Maps & LinkedIn scraping
- ✅ Complete integration services
- ✅ Cost-effective lead generation

**Next steps:**
1. Get API keys
2. Add to `.env`
3. Test the services
4. Start generating leads!

---

**Happy scraping! 🚀**
