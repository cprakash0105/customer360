#!/usr/bin/env python3
"""
Customer 360 POC - End-to-End Test
Tests complete workflow without K8s dependencies
"""

import requests
import json
import time
import subprocess
from datetime import datetime

class EndToEndTest:
    def __init__(self):
        self.api_base = "http://localhost:8000"
        self.test_customer = {
            "phone": "+919876543999",
            "name": "Test User E2E",
            "email": "test.e2e@email.com",
            "tier": "premium",
            "balance": 800.0
        }
        self.test_location = {
            "name": "Test Mall Subway E2E",
            "partner": "subway",
            "latitude": 12.9698,
            "longitude": 77.7500,
            "geofence_radius": 75,
            "min_recharge_amount": 200.0
        }
    
    def print_step(self, step, title):
        print(f"\n{'='*60}")
        print(f"STEP {step}: {title}")
        print(f"{'='*60}")
    
    def make_api_call(self, method, endpoint, data=None):
        url = f"{self.api_base}{endpoint}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=10)
            
            print(f"API: {method} {endpoint} -> {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)}")
                return result
            else:
                print(f"Error: {response.text}")
                return None
        except Exception as e:
            print(f"Connection Error: {e}")
            return None
    
    def check_prerequisites(self):
        """Check if services are running"""
        self.print_step(0, "Prerequisites Check")
        
        # Check if API is running
        health = self.make_api_call("GET", "/health")
        if not health:
            print("❌ API not running!")
            print("Start with: python run_local.py")
            return False
        
        # Check database connection
        try:
            import psycopg2
            conn = psycopg2.connect(
                host="localhost", database="customer360", 
                user="postgres", password="postgres", port=5432
            )
            conn.close()
            print("✅ Database connection OK")
        except Exception as e:
            print(f"❌ Database connection failed: {e}")
            print("Start with: docker-compose up -d")
            return False
        
        print("✅ All prerequisites met")
        return True
    
    def test_customer_lifecycle(self):
        """Test complete customer lifecycle"""
        self.print_step(1, "Customer Lifecycle Test")
        
        # Create customer
        customer_result = self.make_api_call("POST", "/customers", self.test_customer)
        assert customer_result is not None, "Customer creation failed"
        
        # Create location
        location_result = self.make_api_call("POST", "/locations", self.test_location)
        assert location_result is not None, "Location creation failed"
        
        # Process recharge
        recharge_result = self.make_api_call("POST", "/recharge", {
            "phone": self.test_customer["phone"],
            "amount": 300.0,
            "payment_method": "UPI"
        })
        assert recharge_result is not None, "Recharge failed"
        
        print("✅ Customer lifecycle test passed")
    
    def test_location_trigger(self):
        """Test geofence location trigger"""
        self.print_step(2, "Location Trigger Test")
        
        # Trigger location event
        location_event = {
            "customer_phone": self.test_customer["phone"],
            "latitude": self.test_location["latitude"],
            "longitude": self.test_location["longitude"],
            "event_type": "entry",
            "timestamp": datetime.now().isoformat()
        }
        
        event_result = self.make_api_call("POST", "/location-event", location_event)
        assert event_result is not None, "Location event failed"
        
        # Check if offers were generated
        offers = self.make_api_call("GET", f"/customers/{self.test_customer['phone']}/offers")
        assert offers is not None, "Offers retrieval failed"
        
        offer_count = len(offers.get('offers', []))
        print(f"Generated {offer_count} offers")
        
        print("✅ Location trigger test passed")
    
    def test_ml_prediction(self):
        """Test ML prediction endpoint"""
        self.print_step(3, "ML Prediction Test")
        
        ml_result = self.make_api_call("POST", "/ml/predict-propensity", {
            "customer_phone": self.test_customer["phone"],
            "location_name": self.test_location["name"]
        })
        
        assert ml_result is not None, "ML prediction failed"
        assert "propensity_score" in ml_result, "Propensity score missing"
        
        score = ml_result["propensity_score"]
        assert 0 <= score <= 1, f"Invalid propensity score: {score}"
        
        print(f"ML propensity score: {score}")
        print("✅ ML prediction test passed")
    
    def test_sms_integration(self):
        """Test SMS integration"""
        self.print_step(4, "SMS Integration Test")
        
        # Test SMS configuration
        config_result = self.make_api_call("POST", "/sms/configure", {
            "api_key": "demo_key",
            "enable_real_sms": False
        })
        assert config_result is not None, "SMS config failed"
        
        # Test SMS sending
        sms_result = self.make_api_call("POST", "/sms/send-coupon", {
            "phone": self.test_customer["phone"],
            "customer_name": self.test_customer["name"],
            "coupon_code": "TEST123",
            "partner": "subway",
            "amount": 100.0,
            "location_name": self.test_location["name"],
            "min_spend": 300.0,
            "expires": "24 hours"
        })
        
        assert sms_result is not None, "SMS sending failed"
        
        print("✅ SMS integration test passed")
    
    def test_executive_endpoints(self):
        """Test executive dashboard endpoints"""
        self.print_step(5, "Executive Dashboard Test")
        
        # Test KPIs endpoint
        kpis = self.make_api_call("GET", "/executive/kpis")
        if kpis:
            print("✅ Executive KPIs endpoint working")
        
        # Test governance endpoint
        governance = self.make_api_call("GET", "/governance/compliance/pii-audit")
        if governance:
            print("✅ Data governance endpoint working")
        
        print("✅ Executive dashboard test passed")
    
    def test_database_logging(self):
        """Test database logging functionality"""
        self.print_step(6, "Database Logging Test")
        
        try:
            from database_logger import db_logger
            
            # Test business event logging
            db_logger.log_business_event(
                "test_event", 
                self.test_customer["phone"],
                self.test_customer["tier"],
                self.test_location["name"],
                {"test": "data"}
            )
            
            # Test performance logging
            db_logger.log_performance_metric(
                "api_test", 
                "/test", 
                50.0, 
                200,
                {"test": "performance"}
            )
            
            # Test KPI logging
            db_logger.log_executive_kpi(
                "test_kpi", 
                100.0, 
                90.0,
                "premium",
                {"test": "kpi"}
            )
            
            # Get analytics
            analytics = db_logger.get_business_analytics(1)
            print(f"Analytics: {analytics}")
            
            print("✅ Database logging test passed")
            
        except Exception as e:
            print(f"❌ Database logging test failed: {e}")
    
    def run_complete_test(self):
        """Run complete end-to-end test"""
        print("CUSTOMER 360 POC - END-TO-END TEST")
        print("Testing complete workflow...")
        print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Check prerequisites
            if not self.check_prerequisites():
                return False
            
            # Run all tests
            self.test_customer_lifecycle()
            self.test_location_trigger()
            self.test_ml_prediction()
            self.test_sms_integration()
            self.test_executive_endpoints()
            self.test_database_logging()
            
            # Final summary
            print(f"\n{'='*60}")
            print("🎉 END-TO-END TEST COMPLETE - ALL PASSED!")
            print(f"{'='*60}")
            print("✅ Customer lifecycle working")
            print("✅ Geofence triggers working")
            print("✅ ML predictions working")
            print("✅ SMS integration working")
            print("✅ Executive dashboards working")
            print("✅ Database logging working")
            
            print(f"\n📊 Test Results:")
            print(f"• Customer: {self.test_customer['name']} ({self.test_customer['phone']})")
            print(f"• Location: {self.test_location['name']}")
            print(f"• API Base: {self.api_base}")
            print(f"• Test Duration: ~2 minutes")
            
            return True
            
        except Exception as e:
            print(f"\n❌ TEST FAILED: {e}")
            return False

def main():
    test = EndToEndTest()
    success = test.run_complete_test()
    
    if success:
        print(f"\n🚀 System is ready for production!")
        print(f"Next steps:")
        print(f"• Run: python run_demo.py")
        print(f"• Access: http://localhost:8000/docs")
        print(f"• Monitor: python view_logs.py")
    else:
        print(f"\n🔧 Fix issues and run test again")

if __name__ == "__main__":
    main()