# Lead Scraping Issue - Diagnosis & Fix

## 🔍 Problem Identified

The lead generation page is stuck on "Scraping Google Places with Apify..." because:

1. **Celery task is running** but stuck waiting for Apify API response
2. **Apify API call** takes up to 5 minutes to complete (line 236-252 in `google_places.py`)
3. **No timeout handling** on the frontend - it waits indefinitely
4. **No error feedback** if Apify API fails

## 📊 Current Flow

```
User clicks "Generate Leads"
         ↓
Frontend calls /api/v1/scraping/google-places
         ↓
Backend starts Celery task (scrape_google_places_task)
         ↓
Task calls ApifyGooglePlacesScraper.search_places()
         ↓
Apify API call is made (POST to https://api.apify.com/v2/acts/{actor_id}/runs)
         ↓
⏳ STUCK HERE - Waiting for Apify to finish (up to 5 minutes)
         ↓
Frontend polls /api/v1/scraping/status/{task_id}
         ↓
Task status shows "PROGRESS" but never completes
```

## 🛠️ Solutions

### Solution 1: Add Timeout & Error Handling (Quick Fix)

**File:** `app/services/scraping/google_places.py`

Add timeout to Apify API calls:

```python
# Line 221-226
response = requests.post(
    run_url,
    json=actor_input,
    headers=headers,
    params={"token": self.api_key},
    timeout=30  # Add 30 second timeout
)

# Line 241
status_response = requests.get(status_url, headers=headers, timeout=10)

# Line 257
results_response = requests.get(results_url, headers=headers, timeout=30)
```

### Solution 2: Use Google Places API Instead (Recommended)

The system has a fallback `GooglePlacesScraper` that uses Google Places API directly.

**File:** `app/workers/scraping_tasks.py` (Line 412)

Change:
```python
# Get scraper (always prefer Apify for production)
scraper = get_scraper(use_apify=True)
```

To:
```python
# Use Google Places API (faster, more reliable for development)
scraper = get_scraper(use_apify=False)
```

**Requires:** Google Maps API key in `.env`:
```
GOOGLE_MAPS_API_KEY=your_google_maps_api_key_here
```

### Solution 3: Fix Apify API Configuration

Check if Apify API key is valid and has credits:

1. **Verify API Key:** https://console.apify.com/account/integrations
2. **Check Credits:** https://console.apify.com/billing
3. **Verify Actor ID:** `nwua9Gu5YrADL7ZDj` (Google Maps Scraper)

### Solution 4: Add Frontend Timeout

**File:** `frontend/src/pages/LeadGeneration.tsx` (or similar)

Add timeout to status polling:

```typescript
const MAX_WAIT_TIME = 120000; // 2 minutes
const startTime = Date.now();

const pollStatus = async () => {
  if (Date.now() - startTime > MAX_WAIT_TIME) {
    setError('Scraping is taking longer than expected. Please try again.');
    setIsGenerating(false);
    return;
  }
  
  // ... existing polling logic
};
```

## ✅ Recommended Quick Fix

**Step 1:** Switch to Google Places API (faster for development)

```bash
# Edit app/workers/scraping_tasks.py line 412
scraper = get_scraper(use_apify=False)
```

**Step 2:** Ensure Google Maps API key is set

```bash
# Check .env file
grep GOOGLE_MAPS_API_KEY .env
```

**Step 3:** Restart Celery workers

```bash
# Kill existing workers
pkill -f "celery.*worker"

# Start new worker
celery -A app.core.celery_app worker --loglevel=info --queues=email,campaigns,scraping,celery --logfile=logs/celery_worker.log &
```

**Step 4:** Test scraping

```bash
# Login and try generating leads again
```

## 🔍 Debugging Commands

### Check Celery logs
```bash
tail -f logs/Celery\ Worker.log | grep -E "scrape_google|ERROR"
```

### Check if task is stuck
```bash
tail -100 logs/Celery\ Worker.log | grep "scrape_google_places_task"
```

### Test Apify API manually
```bash
curl -X POST "https://api.apify.com/v2/acts/nwua9Gu5YrADL7ZDj/runs?token=apify_api_hWnOmE4VOMbirPtBRVKRa1dDoViLJj28eSrV" \
  -H "Content-Type: application/json" \
  -d '{
    "searchStringsArray": ["restaurants in New York"],
    "maxCrawledPlacesPerSearch": 5
  }'
```

### Check Google Maps API
```bash
curl "https://maps.googleapis.com/maps/api/geocode/json?address=New+York&key=YOUR_GOOGLE_MAPS_API_KEY"
```

## 📋 Comparison: Apify vs Google Places API

| Feature | Apify | Google Places API |
|---------|-------|-------------------|
| **Speed** | 1-5 minutes | 5-30 seconds |
| **Cost** | $49/month (paid) | Free tier: 0-100k requests |
| **Reliability** | High (when working) | High |
| **Data Quality** | Excellent | Good |
| **Setup** | Requires API key + credits | Requires API key only |
| **Best For** | Production, large scale | Development, small scale |

## 🎯 Root Cause

The Apify API is either:
1. **Taking too long** to process the request (normal for Apify - can take 1-5 minutes)
2. **Failing silently** due to invalid API key or no credits
3. **Timing out** without proper error handling

The frontend has no timeout, so it waits indefinitely for the task to complete.

## ✅ Final Recommendation

**For Development:** Use Google Places API (faster, simpler)
**For Production:** Fix Apify with proper timeouts and error handling

---

**Last Updated:** October 20, 2025
