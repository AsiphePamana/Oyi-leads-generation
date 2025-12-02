#!/usr/bin/env python3
"""
RENDER MEMORY USAGE TEST
Test script to verify that enhanced email finding will work within 1GB Render memory constraints
"""

import os
import sys
import time
import psutil
import asyncio
import logging
import resource
import tracemalloc
from typing import Dict, List, Any, Optional
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("memory_test")

# Add the app directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

# Memory thresholds (in MB)
RENDER_MEMORY_LIMIT = 1024  # 1GB
WARNING_THRESHOLD = 768     # 75% of limit
CRITICAL_THRESHOLD = 921    # 90% of limit

class MemoryUsageTracker:
    """Track memory usage during test execution"""
    
    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.peak_memory = 0
        self.memory_samples = []
        self.tracemalloc_started = False
        
    def start_tracking(self):
        """Start memory tracking"""
        tracemalloc.start()
        self.tracemalloc_started = True
        
    def take_memory_snapshot(self, label: str):
        """Take a snapshot of memory usage"""
        # Get current memory usage in MB
        memory_info = self.process.memory_info()
        memory_mb = memory_info.rss / (1024 * 1024)
        
        # Update peak memory
        self.peak_memory = max(self.peak_memory, memory_mb)
        
        # Record this sample
        self.memory_samples.append({
            'label': label,
            'memory_mb': memory_mb,
            'timestamp': datetime.now().strftime('%H:%M:%S'),
            'status': self._get_status(memory_mb)
        })
        
        logger.info(f"Memory usage - {label}: {memory_mb:.2f} MB")
        return memory_mb
    
    def _get_status(self, memory_mb: float) -> str:
        """Get memory status based on thresholds"""
        if memory_mb > CRITICAL_THRESHOLD:
            return 'CRITICAL'
        elif memory_mb > WARNING_THRESHOLD:
            return 'WARNING'
        else:
            return 'OK'
    
    def get_tracemalloc_snapshot(self):
        """Get tracemalloc snapshot showing top memory consumers"""
        if not self.tracemalloc_started:
            return []
            
        snapshot = tracemalloc.take_snapshot()
        top_stats = snapshot.statistics('lineno')
        
        return top_stats[:10]  # Return top 10 memory consumers
    
    def stop_tracking(self):
        """Stop memory tracking"""
        if self.tracemalloc_started:
            tracemalloc.stop()
            self.tracemalloc_started = False
    
    def print_report(self):
        """Print memory usage report"""
        print("\n" + "="*70)
        print("📊 MEMORY USAGE REPORT")
        print("="*70)
        
        print(f"\nPeak memory usage: {self.peak_memory:.2f} MB")
        
        if self.peak_memory > RENDER_MEMORY_LIMIT:
            print(f"❌ EXCEEDS RENDER 1GB LIMIT by {self.peak_memory - RENDER_MEMORY_LIMIT:.2f} MB")
        elif self.peak_memory > CRITICAL_THRESHOLD:
            print(f"⚠️  CRITICAL LEVEL: {(self.peak_memory / RENDER_MEMORY_LIMIT) * 100:.1f}% of Render limit")
        elif self.peak_memory > WARNING_THRESHOLD:
            print(f"⚠️  WARNING LEVEL: {(self.peak_memory / RENDER_MEMORY_LIMIT) * 100:.1f}% of Render limit")
        else:
            print(f"✅ SAFE LEVEL: {(self.peak_memory / RENDER_MEMORY_LIMIT) * 100:.1f}% of Render limit")
        
        print("\n📈 MEMORY USAGE SAMPLES:")
        print("-" * 70)
        print(f"{'STAGE':30} {'MEMORY (MB)':>12} {'% OF LIMIT':>12} {'STATUS':>10}")
        print("-" * 70)
        
        for sample in self.memory_samples:
            percentage = (sample['memory_mb'] / RENDER_MEMORY_LIMIT) * 100
            status_icon = "✅" if sample['status'] == 'OK' else "⚠️" if sample['status'] == 'WARNING' else "❌"
            print(f"{sample['label']:30} {sample['memory_mb']:>12.2f} {percentage:>11.1f}% {status_icon} {sample['status']}")
        
        # Show top memory consumers
        top_stats = self.get_tracemalloc_snapshot()
        if top_stats:
            print("\n🔍 TOP MEMORY CONSUMERS:")
            print("-" * 70)
            for stat in top_stats:
                print(f"{stat.size / 1024:.1f} KB: {stat.traceback.format()[0]}")

class RenderMemoryTest:
    """Test if enhanced email finding works within Render memory constraints"""
    
    def __init__(self):
        self.memory_tracker = MemoryUsageTracker()
        self.scraper = None
        self.browser = None
        self.page = None
        self.results = {
            "memory_tests": {
                "base_memory": 0,
                "with_imports": 0,
                "with_browser": 0,
                "with_scraping": 0,
                "with_email_methods": 0,
                "with_concurrent_methods": 0,
                "peak_memory": 0
            },
            "email_finding_tests": [],
            "verdict": "PENDING"
        }
    
    async def test_base_memory_usage(self):
        """Test memory usage without any imports or browser"""
        self.memory_tracker.take_memory_snapshot("Base memory usage")
        self.results["memory_tests"]["base_memory"] = self.memory_tracker.peak_memory
    
    async def test_memory_with_imports(self):
        """Test memory usage after importing required modules"""
        print("\n" + "="*70)
        print("🧪 TESTING MEMORY WITH IMPORTS")
        print("="*70)
        
        try:
            # Import core modules
            import app.services.scraping.google_maps_playwright as scraper_module
            import app.services.scraping.whois_dns_mining as whois_module
            from app.services.scraping.email_validator_service import validate_email
            
            # Import Playwright
            from playwright.async_api import async_playwright
            
            self.memory_tracker.take_memory_snapshot("After importing modules")
            self.results["memory_tests"]["with_imports"] = self.memory_tracker.peak_memory
            
            print("✅ All modules imported successfully")
            
        except ImportError as e:
            print(f"❌ Error importing modules: {e}")
            return False
            
        return True
    
    async def test_memory_with_browser(self):
        """Test memory usage with Playwright browser initialized"""
        print("\n" + "="*70)
        print("🧪 TESTING MEMORY WITH BROWSER")
        print("="*70)
        
        try:
            from playwright.async_api import async_playwright
            
            print("Starting Playwright...")
            self.playwright = await async_playwright().start()
            
            print("Launching browser...")
            self.browser = await self.playwright.chromium.launch(headless=True)
            
            print("Creating new page...")
            self.page = await self.browser.new_page()
            
            self.memory_tracker.take_memory_snapshot("After browser initialization")
            self.results["memory_tests"]["with_browser"] = self.memory_tracker.peak_memory
            
            print("✅ Browser initialized successfully")
            
        except Exception as e:
            print(f"❌ Error initializing browser: {e}")
            return False
            
        return True
    
    async def test_memory_with_scraping(self):
        """Test memory usage during scraping operation"""
        print("\n" + "="*70)
        print("🧪 TESTING MEMORY WITH SCRAPING")
        print("="*70)
        
        if not self.page:
            print("❌ Browser not initialized")
            return False
        
        try:
            print("Simulating scraping operation...")
            
            # Navigate to a test page
            await self.page.goto('https://example.com')
            await self.page.wait_for_load_state('networkidle')
            
            # Take memory snapshot
            self.memory_tracker.take_memory_snapshot("During page scraping")
            
            # Simulate some DOM operations
            content = await self.page.content()
            title = await self.page.title()
            elements = await self.page.query_selector_all('a, p, div')
            
            print(f"Page title: {title}")
            print(f"Found {len(elements)} elements")
            
            # Take another memory snapshot after DOM operations
            self.memory_tracker.take_memory_snapshot("After DOM operations")
            self.results["memory_tests"]["with_scraping"] = self.memory_tracker.peak_memory
            
            print("✅ Scraping test completed")
            
        except Exception as e:
            print(f"❌ Error during scraping: {e}")
            return False
            
        return True
    
    async def test_memory_with_email_methods(self):
        """Test memory usage with email finding methods"""
        print("\n" + "="*70)
        print("🧪 TESTING MEMORY WITH EMAIL FINDING METHODS")
        print("="*70)
        
        try:
            # Import the methods
            from app.services.scraping.google_maps_playwright import GoogleMapsPlaywrightScraper
            
            # Create scraper instance
            self.scraper = GoogleMapsPlaywrightScraper()
            
            # Define test data
            test_business = {
                "business_name": "Test Company",
                "address": "123 Test St, Test City, Test Country",
                "website": "example.com",
                "phone": "+27123456789"
            }
            
            print("Testing individual email finding methods...")
            
            # Test domain pattern generation
            print("1. Testing _generate_email_patterns...")
            email = await self.scraper._generate_email_patterns(
                test_business["business_name"], 
                test_business["website"]
            )
            self.memory_tracker.take_memory_snapshot("After domain pattern generation")
            print(f"   Result: {'Email found' if email else 'No email found'}")
            
            # Test directory mining
            print("2. Testing _mine_business_directories...")
            email = await self.scraper._mine_business_directories(
                test_business["business_name"],
                test_business["address"],
                test_business["phone"]
            )
            self.memory_tracker.take_memory_snapshot("After directory mining")
            print(f"   Result: {'Email found' if email else 'No email found'}")
            
            # Test WHOIS/DNS mining
            print("3. Testing _mine_whois_dns_records...")
            email = await self.scraper._mine_whois_dns_records(
                test_business["business_name"],
                test_business["website"]
            )
            self.memory_tracker.take_memory_snapshot("After WHOIS/DNS mining")
            print(f"   Result: {'Email found' if email else 'No email found'}")
            
            self.results["memory_tests"]["with_email_methods"] = self.memory_tracker.peak_memory
            
            print("✅ Email finding methods tested")
            
        except Exception as e:
            print(f"❌ Error testing email methods: {e}")
            traceback.print_exc()
            return False
            
        return True
    
    async def test_memory_with_concurrent_operations(self):
        """Test memory usage with concurrent email finding operations"""
        print("\n" + "="*70)
        print("🧪 TESTING MEMORY WITH CONCURRENT OPERATIONS")
        print("="*70)
        
        if not self.scraper:
            print("❌ Scraper not initialized")
            return False
        
        try:
            # Define test data for 5 businesses
            test_businesses = [
                {
                    "business_name": f"Test Company {i}",
                    "address": f"{i}23 Test St, Test City, Test Country",
                    "website": f"example{i}.com",
                    "phone": f"+271234{i}6789"
                }
                for i in range(1, 6)
            ]
            
            print(f"Testing concurrent operations with {len(test_businesses)} businesses...")
            
            # Create concurrent tasks
            tasks = []
            for business in test_businesses:
                task = self.scraper.enrich_with_email(business)
                tasks.append(task)
            
            # Run concurrently and measure memory
            print("Running concurrent email finding operations...")
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            duration = time.time() - start_time
            
            self.memory_tracker.take_memory_snapshot("During concurrent operations")
            
            # Count successful results
            emails_found = sum(1 for r in results if r and r.get('email'))
            
            print(f"Completed {len(tasks)} concurrent operations in {duration:.2f} seconds")
            print(f"Found {emails_found}/{len(tasks)} emails")
            
            self.memory_tracker.take_memory_snapshot("After concurrent operations")
            self.results["memory_tests"]["with_concurrent_methods"] = self.memory_tracker.peak_memory
            
            print("✅ Concurrent operations test completed")
            
        except Exception as e:
            print(f"❌ Error testing concurrent operations: {e}")
            return False
            
        return True
    
    async def cleanup(self):
        """Clean up resources"""
        print("\n" + "="*70)
        print("🧹 CLEANING UP RESOURCES")
        print("="*70)
        
        try:
            if self.page:
                await self.page.close()
                print("✅ Closed page")
            
            if self.browser:
                await self.browser.close()
                print("✅ Closed browser")
            
            if hasattr(self, 'playwright'):
                await self.playwright.stop()
                print("✅ Stopped Playwright")
                
        except Exception as e:
            print(f"❌ Error during cleanup: {e}")
    
    def determine_verdict(self):
        """Determine if enhanced email finding will work on Render 1GB plan"""
        peak_memory = self.memory_tracker.peak_memory
        self.results["memory_tests"]["peak_memory"] = peak_memory
        
        if peak_memory > RENDER_MEMORY_LIMIT:
            verdict = "FAIL - Exceeds 1GB Render limit"
        elif peak_memory > CRITICAL_THRESHOLD:
            verdict = f"WARNING - Using {peak_memory:.1f}MB ({(peak_memory/RENDER_MEMORY_LIMIT)*100:.1f}% of limit)"
        else:
            verdict = f"PASS - Using {peak_memory:.1f}MB ({(peak_memory/RENDER_MEMORY_LIMIT)*100:.1f}% of limit)"
        
        self.results["verdict"] = verdict
        return verdict
    
    def print_recommendations(self):
        """Print recommendations based on memory usage"""
        peak_memory = self.memory_tracker.peak_memory
        
        print("\n" + "="*70)
        print("💡 RECOMMENDATIONS")
        print("="*70)
        
        if peak_memory > RENDER_MEMORY_LIMIT:
            print("❌ CRITICAL: Email finding will NOT work on Render 1GB plan")
            print("\nRecommendations:")
            print("1. Upgrade to Render 2GB plan")
            print("2. Add memory monitoring to kill processes before OOM")
            print("3. Split email finding into separate microservice")
        
        elif peak_memory > CRITICAL_THRESHOLD:
            print("⚠️  WARNING: Email finding is using >90% of Render 1GB memory")
            print("\nRecommendations:")
            print("1. Add memory monitoring and cleanup")
            print("2. Disable concurrent operations")
            print("3. Consider Render 2GB plan as backup option")
        
        elif peak_memory > WARNING_THRESHOLD:
            print("⚠️  CAUTION: Email finding is using >75% of Render 1GB memory")
            print("\nRecommendations:")
            print("1. Limit concurrent operations to 3 at a time")
            print("2. Add memory monitoring for safety")
            print("3. Consider disabling heaviest methods when memory is high")
        
        else:
            print("✅ GOOD: Email finding works well within Render 1GB memory")
            print("\nRecommendations:")
            print("1. Monitor memory during production use")
            print("2. Limit concurrent operations to 5 at a time")
            print("3. Enable all email finding methods")
    
    async def run_all_tests(self):
        """Run all memory tests"""
        self.memory_tracker.start_tracking()
        
        print("="*70)
        print("🚀 RENDER MEMORY USAGE TEST FOR ENHANCED EMAIL FINDING")
        print("="*70)
        print("\nTesting if enhanced email finding works within 1GB Render memory limits")
        
        try:
            # Run tests sequentially
            await self.test_base_memory_usage()
            
            if not await self.test_memory_with_imports():
                print("❌ Import test failed, aborting")
                return False
                
            if not await self.test_memory_with_browser():
                print("❌ Browser test failed, aborting")
                return False
                
            if not await self.test_memory_with_scraping():
                print("❌ Scraping test failed, aborting")
                return False
                
            if not await self.test_memory_with_email_methods():
                print("❌ Email methods test failed, aborting")
                return False
                
            if not await self.test_memory_with_concurrent_operations():
                print("❌ Concurrent operations test failed, aborting")
                return False
                
            # Final verdict
            verdict = self.determine_verdict()
            
            # Clean up resources
            await self.cleanup()
            
            # Print report
            self.memory_tracker.print_report()
            
            # Print recommendations
            self.print_recommendations()
            
            return True
            
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            traceback.print_exc()
            return False
            
        finally:
            self.memory_tracker.stop_tracking()

# Main execution
async def main():
    tester = RenderMemoryTest()
    await tester.run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
