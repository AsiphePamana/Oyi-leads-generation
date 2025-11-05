"""
Verify Celery Configuration
Check if all Redis/Celery URLs are consistent
"""

from app.core.config import settings

print("=" * 70)
print("🔍 CELERY CONFIGURATION VERIFICATION")
print("=" * 70)

print("\n📊 Redis & Celery URLs:")
print(f"  REDIS_URL:              {settings.REDIS_URL}")
print(f"  CELERY_BROKER_URL:      {settings.CELERY_BROKER_URL}")
print(f"  CELERY_RESULT_BACKEND:  {settings.CELERY_RESULT_BACKEND}")

print("\n🎯 Checking Consistency:")
all_same = (
    settings.REDIS_URL == settings.CELERY_BROKER_URL == settings.CELERY_RESULT_BACKEND
)

if all_same:
    print("  ✅ ALL URLs point to the same Redis instance")
    print(f"  ✅ Using: {settings.REDIS_URL}")
else:
    print("  ⚠️  WARNING: URLs are DIFFERENT!")
    print("  ⚠️  This will cause connection issues!")

print("\n🔧 Celery App Locations:")
print("  API Endpoint uses:      app.core.celery_app")
print("  Scraping Tasks use:     app.core.celery_app")
print("  Worker Command uses:    app.workers.celery_app (for beat schedule)")

print("\n📝 What app.core.celery_app uses:")
print(f"  Broker:  settings.REDIS_URL = {settings.REDIS_URL}")
print(f"  Backend: settings.REDIS_URL = {settings.REDIS_URL}")

print("\n📝 What app.workers.celery_app uses:")
print(f"  Broker:  settings.CELERY_BROKER_URL = {settings.CELERY_BROKER_URL}")
print(f"  Backend: settings.CELERY_RESULT_BACKEND = {settings.CELERY_RESULT_BACKEND}")

print("\n" + "=" * 70)
print("💡 RECOMMENDATION:")
print("=" * 70)

if all_same:
    print("✅ Configuration is consistent!")
    print("✅ All services will connect to the same Redis")
else:
    print("❌ CRITICAL: Set all three environment variables to the SAME value:")
    print("   REDIS_URL=redis://your-redis-url:6379")
    print("   CELERY_BROKER_URL=redis://your-redis-url:6379")
    print("   CELERY_RESULT_BACKEND=redis://your-redis-url:6379")

print("\n" + "=" * 70)
print("🔍 Checking Apify Configuration:")
print("=" * 70)
print(f"  APIFY_API_KEY: {'✅ SET' if settings.APIFY_API_KEY else '❌ NOT SET'}")
print(f"  APIFY_GOOGLE_MAPS_ACTOR_ID: {settings.APIFY_GOOGLE_MAPS_ACTOR_ID}")

if not settings.APIFY_API_KEY:
    print("\n⚠️  WARNING: APIFY_API_KEY is not set!")
    print("   Lead generation will fail without this key")

print("\n" + "=" * 70)
