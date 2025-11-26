#!/usr/bin/env python3
"""
QBT Premium Trading Bot Backend Test Suite
Tests auth endpoints, AI signal analysis, and signal history
"""

import asyncio
import aiohttp
import json
import logging
from datetime import datetime
from typing import Dict, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Backend URL from frontend .env
BACKEND_URL = "https://advanced-quotex-api.preview.emergentagent.com/api"

class QBTBackendTester:
    def __init__(self):
        self.session = None
        self.test_results = {
            "auth_register": {"status": "pending", "details": ""},
            "auth_login": {"status": "pending", "details": ""},
            "signal_analyze": {"status": "pending", "details": ""},
            "signal_history": {"status": "pending", "details": ""}
        }
        
    async def setup_session(self):
        """Initialize HTTP session"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            headers={"Content-Type": "application/json"}
        )
        
    async def cleanup_session(self):
        """Close HTTP session"""
        if self.session:
            await self.session.close()
    
    async def test_health_check(self):
        """Test basic API health"""
        try:
            async with self.session.get(f"{BACKEND_URL}/") as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"✅ Health check passed: {data}")
                    return True
                else:
                    logger.error(f"❌ Health check failed: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"❌ Health check error: {str(e)}")
            return False
    
    async def test_auth_register(self):
        """Test user registration endpoint"""
        test_user = {
            "username": "trader1",
            "password": "test123"
        }
        
        try:
            async with self.session.post(
                f"{BACKEND_URL}/auth/register",
                json=test_user
            ) as response:
                
                response_text = await response.text()
                logger.info(f"Register response status: {response.status}")
                logger.info(f"Register response body: {response_text}")
                
                if response.status == 200:
                    data = await response.json() if response_text else {}
                    if data.get("success"):
                        self.test_results["auth_register"]["status"] = "passed"
                        self.test_results["auth_register"]["details"] = "User registered successfully"
                        logger.info("✅ Registration test passed")
                        return True
                    else:
                        self.test_results["auth_register"]["status"] = "failed"
                        self.test_results["auth_register"]["details"] = f"Registration failed: {data}"
                        logger.error(f"❌ Registration failed: {data}")
                        return False
                elif response.status == 400:
                    # User might already exist, which is acceptable
                    data = await response.json() if response_text else {}
                    if "already exists" in str(data.get("detail", "")):
                        self.test_results["auth_register"]["status"] = "passed"
                        self.test_results["auth_register"]["details"] = "User already exists (acceptable)"
                        logger.info("✅ Registration test passed (user exists)")
                        return True
                    else:
                        self.test_results["auth_register"]["status"] = "failed"
                        self.test_results["auth_register"]["details"] = f"Registration error: {data}"
                        logger.error(f"❌ Registration error: {data}")
                        return False
                else:
                    self.test_results["auth_register"]["status"] = "failed"
                    self.test_results["auth_register"]["details"] = f"HTTP {response.status}: {response_text}"
                    logger.error(f"❌ Registration failed with status {response.status}: {response_text}")
                    return False
                    
        except Exception as e:
            self.test_results["auth_register"]["status"] = "failed"
            self.test_results["auth_register"]["details"] = f"Exception: {str(e)}"
            logger.error(f"❌ Registration test exception: {str(e)}")
            return False
    
    async def test_auth_login(self):
        """Test user login endpoint"""
        test_user = {
            "username": "trader1",
            "password": "test123"
        }
        
        try:
            async with self.session.post(
                f"{BACKEND_URL}/auth/login",
                json=test_user
            ) as response:
                
                response_text = await response.text()
                logger.info(f"Login response status: {response.status}")
                logger.info(f"Login response body: {response_text}")
                
                if response.status == 200:
                    data = await response.json() if response_text else {}
                    if data.get("success") and data.get("username") == "trader1":
                        self.test_results["auth_login"]["status"] = "passed"
                        self.test_results["auth_login"]["details"] = f"Login successful for user: {data.get('username')}"
                        logger.info("✅ Login test passed")
                        return True
                    else:
                        self.test_results["auth_login"]["status"] = "failed"
                        self.test_results["auth_login"]["details"] = f"Login response invalid: {data}"
                        logger.error(f"❌ Login response invalid: {data}")
                        return False
                else:
                    data = await response.json() if response_text else {}
                    self.test_results["auth_login"]["status"] = "failed"
                    self.test_results["auth_login"]["details"] = f"HTTP {response.status}: {data}"
                    logger.error(f"❌ Login failed with status {response.status}: {data}")
                    return False
                    
        except Exception as e:
            self.test_results["auth_login"]["status"] = "failed"
            self.test_results["auth_login"]["details"] = f"Exception: {str(e)}"
            logger.error(f"❌ Login test exception: {str(e)}")
            return False
    
    async def test_signal_analyze(self):
        """Test AI signal analysis endpoint - MOST IMPORTANT TEST"""
        signal_request = {
            "broker": "Quotex",
            "pair": "EUR/USD",
            "strategy": "AI-Advanced",
            "timeframe": 1
        }
        
        try:
            logger.info("🔍 Testing AI signal analysis (CRITICAL TEST)...")
            async with self.session.post(
                f"{BACKEND_URL}/signals/analyze",
                json=signal_request
            ) as response:
                
                response_text = await response.text()
                logger.info(f"Signal analyze response status: {response.status}")
                logger.info(f"Signal analyze response body: {response_text}")
                
                if response.status == 200:
                    data = await response.json() if response_text else {}
                    
                    # Validate required fields
                    required_fields = ["direction", "confidence", "analysis", "model", "broker", "pair"]
                    missing_fields = [field for field in required_fields if field not in data]
                    
                    if missing_fields:
                        self.test_results["signal_analyze"]["status"] = "failed"
                        self.test_results["signal_analyze"]["details"] = f"Missing fields: {missing_fields}"
                        logger.error(f"❌ Signal analysis missing fields: {missing_fields}")
                        return False
                    
                    # Validate field values
                    direction = data.get("direction")
                    confidence = data.get("confidence")
                    analysis = data.get("analysis")
                    model = data.get("model")
                    
                    if direction not in ["UP", "DOWN"]:
                        self.test_results["signal_analyze"]["status"] = "failed"
                        self.test_results["signal_analyze"]["details"] = f"Invalid direction: {direction}"
                        logger.error(f"❌ Invalid direction: {direction}")
                        return False
                    
                    if not isinstance(confidence, (int, float)) or not (60 <= confidence <= 95):
                        self.test_results["signal_analyze"]["status"] = "failed"
                        self.test_results["signal_analyze"]["details"] = f"Invalid confidence: {confidence}"
                        logger.error(f"❌ Invalid confidence: {confidence}")
                        return False
                    
                    if not analysis or len(analysis.strip()) < 10:
                        self.test_results["signal_analyze"]["status"] = "failed"
                        self.test_results["signal_analyze"]["details"] = f"Invalid analysis: {analysis}"
                        logger.error(f"❌ Invalid analysis: {analysis}")
                        return False
                    
                    # Check if AI model was used (not fallback)
                    is_ai_model = "openai" in model or "gemini" in model
                    is_fallback = "fallback" in model
                    
                    self.test_results["signal_analyze"]["status"] = "passed"
                    self.test_results["signal_analyze"]["details"] = (
                        f"AI Signal generated successfully - Direction: {direction}, "
                        f"Confidence: {confidence}%, Model: {model}, "
                        f"AI Integration: {'✅ Working' if is_ai_model else '⚠️ Fallback used'}"
                    )
                    
                    if is_ai_model:
                        logger.info(f"✅ AI Signal analysis test passed with real AI model: {model}")
                    else:
                        logger.warning(f"⚠️ AI Signal analysis using fallback model: {model}")
                    
                    logger.info(f"Signal Details: {direction} @ {confidence}% - {analysis[:100]}...")
                    return True
                    
                else:
                    data = await response.json() if response_text else {}
                    self.test_results["signal_analyze"]["status"] = "failed"
                    self.test_results["signal_analyze"]["details"] = f"HTTP {response.status}: {data}"
                    logger.error(f"❌ Signal analysis failed with status {response.status}: {data}")
                    return False
                    
        except Exception as e:
            self.test_results["signal_analyze"]["status"] = "failed"
            self.test_results["signal_analyze"]["details"] = f"Exception: {str(e)}"
            logger.error(f"❌ Signal analysis test exception: {str(e)}")
            return False
    
    async def test_signal_history(self):
        """Test signal history endpoint"""
        try:
            async with self.session.get(f"{BACKEND_URL}/signals/history") as response:
                
                response_text = await response.text()
                logger.info(f"Signal history response status: {response.status}")
                logger.info(f"Signal history response body: {response_text[:500]}...")
                
                if response.status == 200:
                    data = await response.json() if response_text else {}
                    
                    if "signals" in data and "count" in data:
                        signals = data.get("signals", [])
                        count = data.get("count", 0)
                        
                        self.test_results["signal_history"]["status"] = "passed"
                        self.test_results["signal_history"]["details"] = f"Retrieved {count} signals from history"
                        logger.info(f"✅ Signal history test passed - {count} signals retrieved")
                        
                        # Log sample signal if available
                        if signals:
                            sample = signals[0]
                            logger.info(f"Sample signal: {sample.get('direction')} @ {sample.get('confidence')}%")
                        
                        return True
                    else:
                        self.test_results["signal_history"]["status"] = "failed"
                        self.test_results["signal_history"]["details"] = f"Invalid response format: {data}"
                        logger.error(f"❌ Invalid signal history format: {data}")
                        return False
                else:
                    data = await response.json() if response_text else {}
                    self.test_results["signal_history"]["status"] = "failed"
                    self.test_results["signal_history"]["details"] = f"HTTP {response.status}: {data}"
                    logger.error(f"❌ Signal history failed with status {response.status}: {data}")
                    return False
                    
        except Exception as e:
            self.test_results["signal_history"]["status"] = "failed"
            self.test_results["signal_history"]["details"] = f"Exception: {str(e)}"
            logger.error(f"❌ Signal history test exception: {str(e)}")
            return False
    
    async def run_all_tests(self):
        """Run all backend tests"""
        logger.info("🚀 Starting QBT Premium Trading Bot Backend Tests")
        logger.info(f"Backend URL: {BACKEND_URL}")
        
        await self.setup_session()
        
        try:
            # Health check first
            health_ok = await self.test_health_check()
            if not health_ok:
                logger.error("❌ Health check failed - aborting tests")
                return self.test_results
            
            # Run tests in sequence
            await self.test_auth_register()
            await self.test_auth_login()
            await self.test_signal_analyze()  # Most important test
            await self.test_signal_history()
            
        finally:
            await self.cleanup_session()
        
        return self.test_results
    
    def print_summary(self):
        """Print test results summary"""
        logger.info("\n" + "="*60)
        logger.info("🎯 QBT BACKEND TEST RESULTS SUMMARY")
        logger.info("="*60)
        
        passed = 0
        failed = 0
        
        for test_name, result in self.test_results.items():
            status = result["status"]
            details = result["details"]
            
            if status == "passed":
                logger.info(f"✅ {test_name.upper()}: PASSED")
                passed += 1
            elif status == "failed":
                logger.error(f"❌ {test_name.upper()}: FAILED")
                failed += 1
            else:
                logger.warning(f"⏳ {test_name.upper()}: PENDING")
            
            if details:
                logger.info(f"   Details: {details}")
        
        logger.info(f"\n📊 SUMMARY: {passed} passed, {failed} failed")
        
        # Highlight critical AI test
        ai_status = self.test_results["signal_analyze"]["status"]
        if ai_status == "passed":
            logger.info("🎉 CRITICAL: AI Signal Analysis is working!")
        else:
            logger.error("🚨 CRITICAL: AI Signal Analysis failed!")
        
        return passed, failed

async def main():
    """Main test runner"""
    tester = QBTBackendTester()
    results = await tester.run_all_tests()
    passed, failed = tester.print_summary()
    
    # Return exit code
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)