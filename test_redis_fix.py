#!/usr/bin/env python3
"""
Redis Connection Fix Testing Script
Tests the implemented solution according to your specifications
"""
import asyncio
import time
import logging
import json
from typing import Dict, List
from datetime import datetime

from app.core.redis_client import get_redis_client, is_redis_available
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RedisFixTester:
    """Test suite for Redis connection fix validation"""
    
    def __init__(self):
        self.results = {}
        self.start_time = None
        self.initial_connections = 0
        
    def log_test_result(self, test_name: str, success: bool, details: str = ""):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        logger.info(f"{status} {test_name}: {details}")
        self.results[test_name] = {"success": success, "details": details}
    
    def get_redis_connection_count(self) -> int:
        """Get current Redis connection count"""
        try:
            if not is_redis_available():
                return 0
                
            redis_client = get_redis_client()
            info = redis_client.info()
            return info.get('connected_clients', 0)
        except Exception as e:
            logger.error(f"Error getting connection count: {e}")
            return 0
    
    def test_connection_pool_configuration(self):
        """Test 1: Verify connection pool is properly configured"""
        logger.info("🧪 Testing connection pool configuration...")
        
        try:
            # Check if Redis is available
            if not is_redis_available():
                self.log_test_result("Connection Pool Config", False, "Redis not available")
                return
            
            redis_client = get_redis_client()
            pool = redis_client.connection_pool
            
            # Verify pool settings
            max_connections = pool.max_connections
            expected_max = settings.REDIS_MAX_CONNECTIONS
            
            if max_connections == expected_max:
                self.log_test_result("Connection Pool Config", True, 
                                   f"Pool configured with {max_connections} max connections")
            else:
                self.log_test_result("Connection Pool Config", False, 
                                   f"Expected {expected_max}, got {max_connections}")
                
        except Exception as e:
            self.log_test_result("Connection Pool Config", False, f"Error: {e}")
    
    def test_connection_reuse(self):
        """Test 2: Verify connections are being reused"""
        logger.info("🧪 Testing connection reuse...")
        
        try:
            # Get multiple clients and verify they share the same pool
            clients = []
            for i in range(5):
                client = get_redis_client()
                if client:
                    clients.append(client)
            
            if len(clients) < 2:
                self.log_test_result("Connection Reuse", False, "Could not get multiple clients")
                return
            
            # Check if they share the same connection pool
            pool1 = clients[0].connection_pool
            pool2 = clients[1].connection_pool
            
            if pool1 is pool2:
                self.log_test_result("Connection Reuse", True, "Clients share the same connection pool")
            else:
                self.log_test_result("Connection Reuse", False, "Clients have different connection pools")
                
        except Exception as e:
            self.log_test_result("Connection Reuse", False, f"Error: {e}")
    
    def test_connection_leak_prevention(self):
        """Test 3: Verify no connection leaks during operations"""
        logger.info("🧪 Testing connection leak prevention...")
        
        try:
            initial_count = self.get_redis_connection_count()
            
            # Simulate multiple Redis operations
            for i in range(10):
                redis_client = get_redis_client()
                if redis_client:
                    # Simulate WebSocket notification
                    redis_client.publish(f"test:channel:{i}", json.dumps({"test": i}))
                    # Simulate progress update
                    redis_client.set(f"test:key:{i}", f"value_{i}", ex=60)
                    # Simulate rate limiting check
                    redis_client.get(f"rate_limit:test:{i}")
            
            time.sleep(2)  # Allow connections to settle
            final_count = self.get_redis_connection_count()
            
            # Connection count should not increase significantly
            connection_increase = final_count - initial_count
            
            if connection_increase <= 2:  # Allow for minimal increase
                self.log_test_result("Connection Leak Prevention", True, 
                                   f"Connection count stable: {initial_count} -> {final_count}")
            else:
                self.log_test_result("Connection Leak Prevention", False, 
                                   f"Potential leak: {initial_count} -> {final_count} (+{connection_increase})")
                
        except Exception as e:
            self.log_test_result("Connection Leak Prevention", False, f"Error: {e}")
    
    def test_celery_configuration(self):
        """Test 4: Verify Celery configuration"""
        logger.info("🧪 Testing Celery configuration...")
        
        try:
            from app.core.celery_app import celery_app
            
            # Check broker pool limit
            broker_pool_limit = celery_app.conf.get('broker_pool_limit')
            expected_pool_limit = settings.CELERY_BROKER_POOL_LIMIT
            
            if broker_pool_limit == expected_pool_limit:
                self.log_test_result("Celery Broker Pool", True, 
                                   f"Broker pool limit: {broker_pool_limit}")
            else:
                self.log_test_result("Celery Broker Pool", False, 
                                   f"Expected {expected_pool_limit}, got {broker_pool_limit}")
            
            # Check task acknowledgement
            task_acks_late = celery_app.conf.get('task_acks_late')
            if task_acks_late:
                self.log_test_result("Celery Late Acks", True, "Late acknowledgement enabled")
            else:
                self.log_test_result("Celery Late Acks", False, "Late acknowledgement not enabled")
            
            # Check prefetch multiplier
            prefetch = celery_app.conf.get('worker_prefetch_multiplier')
            if prefetch == 1:
                self.log_test_result("Celery Prefetch", True, f"Prefetch multiplier: {prefetch}")
            else:
                self.log_test_result("Celery Prefetch", False, f"Expected 1, got {prefetch}")
                
        except Exception as e:
            self.log_test_result("Celery Configuration", False, f"Error: {e}")
    
    def test_environment_variables(self):
        """Test 5: Verify environment variables are properly set"""
        logger.info("🧪 Testing environment variable configuration...")
        
        # Check Redis max connections
        redis_max = settings.REDIS_MAX_CONNECTIONS
        if 10 <= redis_max <= 100:  # Reasonable range
            self.log_test_result("Redis Max Connections", True, f"Set to {redis_max}")
        else:
            self.log_test_result("Redis Max Connections", False, f"Value {redis_max} outside recommended range")
        
        # Check Celery broker pool limit
        broker_limit = settings.CELERY_BROKER_POOL_LIMIT
        if 5 <= broker_limit <= 30:  # Reasonable range
            self.log_test_result("Celery Broker Pool Limit", True, f"Set to {broker_limit}")
        else:
            self.log_test_result("Celery Broker Pool Limit", False, f"Value {broker_limit} outside recommended range")
        
        # Check worker concurrency
        concurrency = settings.CELERY_WORKER_CONCURRENCY
        if 2 <= concurrency <= 8:  # Your recommended range
            self.log_test_result("Celery Worker Concurrency", True, f"Set to {concurrency}")
        else:
            self.log_test_result("Celery Worker Concurrency", False, f"Value {concurrency} outside recommended range")
    
    def simulate_lead_generation_load(self):
        """Test 6: Simulate lead generation under load"""
        logger.info("🧪 Testing under simulated lead generation load...")
        
        try:
            initial_count = self.get_redis_connection_count()
            
            # Simulate 15-20 leads being generated (as per your test plan)
            for batch in range(3):  # 3 batches
                for lead in range(7):  # 7 leads per batch = 21 total
                    lead_id = batch * 7 + lead
                    
                    # Simulate progress updates
                    redis_client = get_redis_client()
                    if redis_client:
                        # Progress notification
                        redis_client.publish(f"scraping:progress:task_{batch}", 
                                           json.dumps({
                                               "type": "progress",
                                               "lead_id": lead_id,
                                               "progress": (lead + 1) / 7 * 100
                                           }))
                        
                        # Rate limiting check
                        redis_client.incr(f"rate_limit:user:1:minute", 1)
                        redis_client.expire(f"rate_limit:user:1:minute", 60)
                        
                        # WebSocket notification
                        redis_client.publish(f"notifications:user:1", 
                                           json.dumps({
                                               "type": "lead_generated",
                                               "lead_id": lead_id
                                           }))
                
                time.sleep(0.1)  # Small delay between batches
            
            time.sleep(2)  # Allow connections to settle
            final_count = self.get_redis_connection_count()
            
            connection_increase = final_count - initial_count
            
            if connection_increase <= 5:  # Allow for reasonable increase under load
                self.log_test_result("Load Test", True, 
                                   f"Handled 21 leads, connections: {initial_count} -> {final_count}")
            else:
                self.log_test_result("Load Test", False, 
                                   f"High connection increase under load: +{connection_increase}")
                
        except Exception as e:
            self.log_test_result("Load Test", False, f"Error: {e}")
    
    def run_all_tests(self):
        """Run all tests according to your testing plan"""
        logger.info("=" * 60)
        logger.info("🚀 Starting Redis Connection Fix Test Suite")
        logger.info("=" * 60)
        
        self.start_time = datetime.now()
        self.initial_connections = self.get_redis_connection_count()
        
        logger.info(f"📊 Initial Redis connections: {self.initial_connections}")
        logger.info("")
        
        # Run tests in order
        self.test_connection_pool_configuration()
        self.test_connection_reuse()
        self.test_connection_leak_prevention()
        self.test_celery_configuration()
        self.test_environment_variables()
        self.simulate_lead_generation_load()
        
        # Summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        logger.info("")
        logger.info("=" * 60)
        logger.info("📋 TEST SUMMARY")
        logger.info("=" * 60)
        
        passed = sum(1 for result in self.results.values() if result["success"])
        total = len(self.results)
        
        logger.info(f"Tests Passed: {passed}/{total}")
        logger.info(f"Success Rate: {(passed/total)*100:.1f}%")
        logger.info("")
        
        # Show failed tests
        failed_tests = [name for name, result in self.results.items() if not result["success"]]
        if failed_tests:
            logger.info("❌ Failed Tests:")
            for test in failed_tests:
                logger.info(f"  - {test}: {self.results[test]['details']}")
        else:
            logger.info("✅ All tests passed!")
        
        final_connections = self.get_redis_connection_count()
        logger.info(f"📊 Final Redis connections: {final_connections}")
        
        if self.start_time:
            duration = datetime.now() - self.start_time
            logger.info(f"⏱️  Test duration: {duration.total_seconds():.1f} seconds")
        
        logger.info("=" * 60)

if __name__ == "__main__":
    tester = RedisFixTester()
    try:
        tester.run_all_tests()
    except KeyboardInterrupt:
        logger.info("\n🛑 Testing interrupted by user")
    except Exception as e:
        logger.error(f"❌ Testing failed: {e}")
