#!/usr/bin/env python3
"""
Customer 360 POC - Demo Execution
Runs the complete Customer 360 demo with SMS integration
"""

import requests
import json
import time
import random
from datetime import datetime
from typing import Dict, List, Optional

class Customer360Demo:
    def __init__(self, api_base: str = "http://localhost:8000"):
        self.api_base = api_base
        self.user_phone = None
        self.sms_enabled = False
        
    def print_banner(self, title: str):
        print(f"\n{'='*80}")
        print(f"  {title}")
        print(f"{'='*80}")
    
    def print_step(self, step_num: int, title: str, details: str = ""):
        print(f"\n{'-'*60}")
        print(f"STEP {step_num}: {title}")
        print(f"{'-'*60}")
        if details:
            print(f"{details}")
    
    def make_api_call(self, method: str, endpoint: str, data: Dict = None) -> Optional[Dict]:
        url = f"{self.api_base}{endpoint}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=10)
            
            print(f"API: {method} {endpoint} -> {response.status_code}")
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Error: {response.text}")
                return None
        except Exception as e:
            print(f"Connection Error: {e}")
            return None
    
    def setup_sms(self):
        print("\n" + "="*60)
        print("SMS COUPON DELIVERY SETUP")
        print("="*60)
        
        use_sms = input("Send coupons to your phone? (y/n): ").lower() == 'y'
        
        if use_sms:
            self.user_phone = input("Enter your phone (+91XXXXXXXXXX): ")
            if not self.user_phone.startswith('+91'):
                self.user_phone = '+91' + self.user_phone.replace('+91', '').replace('+', '')
            
            print("SMS Options: 1=Demo mode, 2=Real SMS (API key required)")
            choice = input("Choose (1 or 2): ")
            
            if choice == "2":
                api_key = input("Fast2SMS API key (or Enter for demo): ")
                if api_key:
                    result = self.make_api_call("POST", "/sms/configure", {
                        "api_key": api_key, "enable_real_sms": True
                    })
                    if result:
                        self.sms_enabled = True
                        print("Real SMS enabled!")
            
            print(f"SMS target: {self.user_phone}")
    
    def load_scenarios(self) -> List[Dict]:
        try:
            with open('demo_scenarios.json', 'r') as f:
                data = json.load(f)
                return data['scenarios']
        except:
            return [{
                "customer": {"name": "Demo User", "phone": "+919876543999", 
                           "email": "demo@email.com", "tier": "premium", "balance": 750.0},
                "location": {"name": "Demo Mall", "partner": "subway", "city": "Demo City",
                           "latitude": 12.9698, "longitude": 77.7500, "geofence_radius": 75,
                           "min_recharge_amount": 200.0},
                "recharge_amount": 300.0
            }]
    
    def send_sms(self, customer: Dict, offers: Dict):
        if not self.user_phone or not offers or not offers.get('offers'):
            return None
        
        offer = offers['offers'][0]
        sms_data = {
            "phone": self.user_phone,
            "customer_name": customer['name'],
            "coupon_code": offer.get('coupon_code', 'DEMO123'),
            "partner": offer.get('offer_type', 'partner'),
            "amount": float(offer.get('amount', 100)),
            "location_name": offer.get('location_name', 'Store'),
            "min_spend": float(offer.get('min_spend', 400)),
            "expires": "24 hours"
        }
        
        print(f"Sending SMS to {self.user_phone}...")
        return self.make_api_call("POST", "/sms/send-coupon", sms_data)
    
    def run_scenario(self, scenario: Dict):
        customer = scenario["customer"]
        location = scenario["location"]
        recharge_amount = scenario["recharge_amount"]
        
        self.print_banner("CUSTOMER 360 POC - LIVE DEMO")
        print(f"Scenario: {customer['name']} visits {location['name']}, {location['city']}")
        print(f"Started: {datetime.now().strftime('%H:%M:%S')}")
        
        # Override with user's phone if provided
        if self.user_phone:
            customer["phone"] = self.user_phone
            customer["name"] = input("Enter your name: ") or customer["name"]
        
        # Execute demo steps
        self.print_step(1, "Health Check")
        health = self.make_api_call("GET", "/health")
        if not health:
            print("❌ API not running! Start with: python run_local.py")
            return
        
        self.print_step(2, "Customer Onboarding")
        self.make_api_call("POST", "/customers", customer)
        
        self.print_step(3, "Location Setup")
        location_data = {**location, "offer_template": f"Get ₹{{amount}} {location['partner'].title()} voucher!"}
        self.make_api_call("POST", "/locations", location_data)
        
        self.print_step(4, "Mobile Recharge")
        self.make_api_call("POST", "/recharge", {
            "phone": customer["phone"], "amount": recharge_amount, "payment_method": "UPI"
        })
        
        self.print_step(5, "Geofence Entry")
        time.sleep(1)
        self.make_api_call("POST", "/location-event", {
            "customer_phone": customer["phone"],
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "event_type": "entry",
            "timestamp": datetime.now().isoformat()
        })
        
        self.print_step(6, "ML Prediction")
        ml_result = self.make_api_call("POST", "/ml/predict-propensity", {
            "customer_phone": customer["phone"],
            "location_name": location["name"]
        })
        
        self.print_step(7, "Generated Offers")
        offers = self.make_api_call("GET", f"/customers/{customer['phone']}/offers")
        
        self.print_step(8, "SMS Delivery")
        sms_result = self.send_sms(customer, offers) if self.user_phone else None
        
        self.print_step(9, "Executive KPIs")
        kpis = self.make_api_call("GET", "/executive/kpis")
        
        # Summary
        self.print_banner("DEMO COMPLETE - SUCCESS!")
        print(f"Customer: {customer['name']} ({customer['phone']})")
        print(f"Location: {location['name']}, {location['city']}")
        print(f"ML Score: {ml_result.get('propensity_score', 'N/A') if ml_result else 'N/A'}")
        print(f"Offers: {len(offers.get('offers', [])) if offers else 0} generated")
        
        if sms_result:
            status = sms_result['sms_result']['status']
            if status == 'sent':
                print(f"SMS: ✅ Delivered to {self.user_phone}")
            else:
                print(f"SMS: {status}")
        
        print(f"\nAccess Points:")
        print(f"• API Docs: {self.api_base}/docs")
        print(f"• Your Offers: {self.api_base}/customers/{customer['phone']}/offers")
        print(f"• Grafana: http://localhost:3000")
        print(f"• Prometheus: http://localhost:9090")

def main():
    demo = Customer360Demo()
    
    print("CUSTOMER 360 POC - DEMO EXECUTION")
    print("Real-time location marketing with SMS delivery")
    
    # Setup SMS
    demo.setup_sms()
    
    # Load and select scenario
    scenarios = demo.load_scenarios()
    
    print(f"\nAvailable scenarios:")
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['customer']['name']} - {scenario['location']['city']}")
    
    try:
        choice = int(input(f"\nSelect scenario (1-{len(scenarios)}) or 0 for random: "))
        if choice == 0:
            selected = random.choice(scenarios)
        else:
            selected = scenarios[choice - 1]
    except:
        selected = random.choice(scenarios)
    
    # Run demo
    demo.run_scenario(selected)
    
    print(f"\n🎯 Demo completed! Run again for different scenarios.")
    if demo.user_phone and demo.sms_enabled:
        print(f"📱 Check your phone for the coupon SMS!")

if __name__ == "__main__":
    main()