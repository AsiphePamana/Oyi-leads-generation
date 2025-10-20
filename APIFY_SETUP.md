# Apify Setup for Google Maps Scraping

## Overview

The lead generation system uses **Apify** for Google Maps scraping instead of the Google Places API. Apify is more reliable, doesn't require managing API quotas, and provides better data quality.

---

## Why Apify?

✅ **No API Key Management** - Single Apify key for all scrapers
✅ **Better Data Quality** - More complete business information
✅ **Includes Emails** - Apify can extract emails from websites
✅ **No Rate Limits** - Pay per scrape, not per API call
✅ **Production Ready** - Used by thousands of companies

---

## Setup Instructions

### 1. Create Apify Account

1. Go to [https://apify.com](https://apify.com)
2. Sign up for a free account
3. Free tier includes **$5 credit** (enough for ~500 leads)

### 2. Get API Key

1. Go to **Settings** → **Integrations**
2. Copy your **API Token**
3. Keep it secure!

### 3. Find Google Maps Actor

1. Go to **Apify Store**
2. Search for **"Google Maps Scraper"**
3. Recommended: `compass/crawler-google-places`
4. Copy the **Actor ID** (e.g., `compass/crawler-google-places`)

### 4. Configure Environment Variables

Add to your `.env` file:

```bash
# Apify Configuration
APIFY_API_KEY=your_apify_api_token_here
APIFY_GOOGLE_MAPS_ACTOR_ID=compass/crawler-google-places
```

### 5. Restart Services

```bash
# Stop all services
pkill -f "celery"
pkill -f "uvicorn"

# Start all services
bash start_all.sh
```

---

## Testing

### Test with Mock Data (No API Key Required)

If Apify is not configured, the system automatically generates **mock leads** for testing:

```
Business Name: Plumber Express #1
Phone: +44 20 1234 5678
Address: 123 High Street, East London
Website: https://www.plumber1.com
```

### Test with Real Apify

Once configured, leads will include:
- ✅ Real business names
- ✅ Verified phone numbers
- ✅ Actual addresses
- ✅ Working websites
- ✅ Extracted emails (when available)
- ✅ Google ratings and reviews

---

## Cost Estimation

### Apify Pricing

- **Free Tier**: $5 credit (~500 leads)
- **Starter**: $49/month (~5,000 leads)
- **Team**: $149/month (~15,000 leads)

### Cost Per Lead

- **Google Maps Scraping**: ~$0.01 per lead
- **With Email Enrichment**: ~$0.02 per lead

### Example

Scraping 100 leads:
- Google Maps data: $1.00
- Hunter.io email enrichment: $1.00
- **Total**: ~$2.00 for 100 leads

---

## Configuration Options

### config.py Settings

```python
# Apify Settings
APIFY_API_KEY: str = os.getenv("APIFY_API_KEY", "")
APIFY_GOOGLE_MAPS_ACTOR_ID: str = os.getenv(
    "APIFY_GOOGLE_MAPS_ACTOR_ID", 
    "compass/crawler-google-places"
)
```

### Scraper Selection

The system automatically chooses the best scraper:

```python
def get_scraper(use_apify: bool = True):
    if use_apify and settings.APIFY_API_KEY:
        return ApifyGooglePlacesScraper()  # Production
    else:
        return GooglePlacesScraper()  # Fallback (requires Google API)
```

---

## Fallback Behavior

### Priority Order:

1. **Apify** (if API key configured) ← **RECOMMENDED**
2. **Google Places API** (if Google API key configured)
3. **Mock Data Generator** (for testing without any API keys)

---

## Troubleshooting

### Issue: "Scraping failed: REQUEST_DENIED"

**Cause**: No API keys configured

**Solution**: 
- Add Apify API key to `.env`
- OR system will use mock data for testing

### Issue: "Apify actor run failed"

**Cause**: Invalid API key or insufficient credits

**Solution**:
- Check API key is correct
- Verify Apify account has credits
- Check actor ID is correct

### Issue: Leads not appearing

**Cause**: Celery workers not restarted after config change

**Solution**:
```bash
pkill -f "celery"
bash start_all.sh
```

---

## Production Checklist

Before going live:

- [ ] Apify account created
- [ ] API key added to `.env`
- [ ] Actor ID configured
- [ ] Sufficient credits purchased
- [ ] Hunter.io configured (for email enrichment)
- [ ] Services restarted
- [ ] Test scraping completed successfully

---

## Support

### Apify Documentation
- [Getting Started](https://docs.apify.com/academy/getting-started)
- [Google Maps Scraper](https://apify.com/compass/crawler-google-places)
- [API Reference](https://docs.apify.com/api/v2)

### Contact
- Apify Support: support@apify.com
- Apify Discord: [Join Community](https://discord.gg/jyEM2PRvMU)

---

## Summary

✅ **Apify is now the default** scraping method
✅ **Mock data** generated if no API key (for testing)
✅ **Easy setup** - just add API key to `.env`
✅ **Production ready** - reliable and scalable
✅ **Cost effective** - ~$0.01 per lead

**Next Steps**: Add your Apify API key to `.env` and restart services!
