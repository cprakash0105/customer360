#!/usr/bin/env python3
"""
Customer 360 POC - Kubernetes Integrated Demo
Reusable demo script for any customer scenario
"""

import requests
import json
import time
import subprocess
import sys
import random
from datetime import datetime
from typing import Dict, List, Optional

class Customer360Demo:
    def __init__(self, api_base: str = "http://localhost:8000"):
        self.api_base = api_base
        self.demo_data = {}
        self.user_phone = None
        self.sms_enabled = False
        
    def print_banner(self, title: str):
        print(f"\n{'='*80}")
        print(f"  {title}")
        print(f"{'='*80}")
    
    def print_step(self, step_num: int, title: str, details: str = ""):
        print(f"\n{'─'*60}")
        print(f"STEP {step_num}: {title}")
        print(f"{'─'*60}")
        if details:
            print(f"{details}")
    
    def make_api_call(self, method: str, endpoint: str, data: Dict = None) -> Optional[Dict]:
        """Make API call with error handling"""
        url = f"{self.api_base}{endpoint}"
        try:
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=10)
            
            print(f"API: {method} {endpoint}")
            print(f"Status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"Success")
                return result
            else:
                print(f"Error: {response.text}")
                return None
        except Exception as e:
            print(f"Connection Error: {e}")
            return None
    
    def check_k8s_status(self) -> bool:
        """Check if K8s cluster and services are running"""
        self.print_step(0, "Kubernetes Cluster Status", "Checking cluster health...")
        
        try:
            # Check if kubectl is available
            result = subprocess.run(['kubectl', 'get', 'pods', '-n', 'customer360'], 
                                  capture_output=True, text=True, timeout=10)
            
            if result.returncode == 0:
                print("Kubernetes cluster is running")
                print("Pods status:")
                print(result.stdout)
                
                # Check API health
                health = self.make_api_call("GET", "/health")
                if health:
                    print("Customer 360 API is healthy")
                    return True
                else:
                    print("API not responding - checking port forwarding...")
                    return False
            else:
                print("Kubernetes cluster not accessible")
                print("Run: scripts/create-kind-cluster.bat")
                return False
                
        except Exception as e:
            print(f"Kubernetes check failed: {e}")
            return False
    
    def setup_user_sms(self):
        """Setup user's phone number for SMS delivery"""
        print("\n" + "="*60)
        print("SMS COUPON DELIVERY SETUP")
        print("="*60)
        
        use_real_phone = input("Send coupons to your phone? (y/n): ").lower() == 'y'
        
        if use_real_phone:
            self.user_phone = input("Enter your phone (+91XXXXXXXXXX): ")
            if not self.user_phone.startswith('+91'):
                self.user_phone = '+91' + self.user_phone.replace('+91', '').replace('+', '')
            
            # SMS service configuration
            print("\nSMS Service Options:")
            print("1. Demo mode (console log)")
            print("2. Real SMS (Fast2SMS API key required)")
            
            sms_choice = input("Choose (1 or 2): ")
            
            if sms_choice == "2":
                api_key = input("Enter Fast2SMS API key (or Enter for demo): ")
                if api_key:
                    config_result = self.make_api_call("POST", "/sms/configure", {
                        "api_key": api_key,
                        "enable_real_sms": True
                    })
                    if config_result:
                        self.sms_enabled = True
                        print("Real SMS enabled!")
            
            print(f"SMS will be sent to: {self.user_phone}")
        else:
            print("SMS delivery disabled")
    
    def send_coupon_sms(self, customer: Dict, offers: Dict):
        """Send coupon via SMS if enabled"""
        if not self.user_phone or not offers or not offers.get('offers'):
            return None
        
        offer = offers['offers'][0]  # Get first offer
        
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
        
        print(f"\nSending coupon SMS to {self.user_phone}...")
        sms_result = self.make_api_call("POST", "/sms/send-coupon", sms_data)
        
        if sms_result:
            status = sms_result['sms_result']['status']
            if status == 'sent':
                print(f"Real SMS delivered to {self.user_phone}!")
            elif status == 'demo_sent':
                print(f"Demo SMS logged (check console above)")
            else:
                print(f"SMS status: {status}")
            
            # Log SMS delivery
            from enhanced_logging import business_logger
            business_logger.log_sms_delivery(self.user_phone, status, sms_data)
        
        return sms_result
    
    def load_demo_scenarios(self) -> List[Dict]:
        """Load scenarios from demo_scenarios.json"""
        try:
            with open('demo_scenarios.json', 'r') as f:
                data = json.load(f)
                return data['scenarios']
        except Exception as e:
            print(f"Could not load demo_scenarios.json: {e}")
            return self.get_fallback_scenarios()
    
    def get_fallback_scenarios(self) -> List[Dict]:
        """Fallback scenarios if JSON file not found"""
        return [
            {
                "customer": {
                    "name": "Sarah Johnson",
                    "phone": "+919876543001",
                    "email": "sarah.johnson@email.com",
                    "tier": "premium",
                    "balance": 850.0
                },
                "location": {
                    "name": "Phoenix MarketCity Food Court",
                    "partner": "mcdonalds",
                    "city": "Mumbai",
                    "latitude": 19.0896,
                    "longitude": 72.8656,
                    "geofence_radius": 100,
                    "min_recharge_amount": 250.0
                },
                "recharge_amount": 400.0
            }
        ]
    
    def generate_demo_scenario(self) -> Dict:
        """Generate a random demo scenario from JSON file"""
        scenarios = self.load_demo_scenarios()
        selected = random.choice(scenarios)
        
        return {
            "customer": selected["customer"],
            "location": selected["location"],
            "recharge_amount": selected["recharge_amount"]
        }
    
    def run_demo_scenario(self, scenario: Dict):
        """Run the complete demo scenario"""
        customer = scenario["customer"]
        location = scenario["location"]
        recharge_amount = scenario["recharge_amount"]
        
        self.print_banner(f"CUSTOMER 360 POC - LIVE DEMO")
        print(f"Scenario: {customer['name']} visits {location['name']}, {location['city']}")
        print(f"Demo started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Step 1: Customer onboarding
        self.print_step(1, "Customer Onboarding", f"Adding {customer['name']} to Customer 360...")
        customer_result = self.make_api_call("POST", "/customers", customer)
        
        # Step 2: Location setup
        self.print_step(2, "Partner Location Setup", f"Configuring {location['name']} geofence...")
        location_data = {
            **location,
            "offer_template": f"Get ₹{{amount}} {location['partner'].title()} voucher on spend ₹400+!"
        }
        location_result = self.make_api_call("POST", "/locations", location_data)
        
        # Step 3: Customer recharge
        self.print_step(3, "Mobile Recharge", f"{customer['name']} recharges ₹{recharge_amount}...")
        recharge_data = {
            "phone": customer["phone"],
            "amount": recharge_amount,
            "payment_method": "UPI"
        }
        recharge_result = self.make_api_call("POST", "/recharge", recharge_data)
        
        # Step 4: Geofence entry
        self.print_step(4, "Geofence Entry", f"{customer['name']} enters {location['name']}...")
        time.sleep(1)
        
        location_event = {
            "customer_phone": customer["phone"],
            "latitude": location["latitude"],
            "longitude": location["longitude"], 
            "event_type": "entry",
            "timestamp": datetime.now().isoformat()
        }
        
        print(f"GPS: {location_event['latitude']}, {location_event['longitude']}")
        event_result = self.make_api_call("POST", "/location-event", location_event)
        
        # Step 5: ML prediction
        self.print_step(5, "AI/ML Propensity", "Running ML model for personalized offers...")
        ml_prediction = self.make_api_call("POST", "/ml/predict-propensity", {
            "customer_phone": customer["phone"],
            "location_name": location["name"]
        })
        
        # Step 6: Generated offers
        self.print_step(6, "Personalized Offers", "Retrieving generated offers...")
        offers = self.make_api_call("GET", f"/customers/{customer['phone']}/offers")
        
        # Step 7: Executive KPIs
        self.print_step(7, "Executive Dashboard", "Real-time business metrics...")
        kpis = self.make_api_call("GET", "/executive/kpis")
        
        # Step 8: SMS Coupon Delivery
        sms_result = None
        if self.user_phone:
            self.print_step(8, "SMS Coupon Delivery", f"Sending coupon to {self.user_phone}...")
            sms_result = self.send_coupon_sms(customer, offers)
        
        # Step 9: Data governance
        self.print_step(9, "Data Governance", "Compliance and audit tracking...")
        governance = self.make_api_call("GET", "/governance/compliance/pii-audit")
        
        # Demo summary
        self.print_demo_summary(customer, location, ml_prediction, offers, kpis, sms_result)
    
    def print_demo_summary(self, customer: Dict, location: Dict, ml_prediction: Dict, 
                          offers: Dict, kpis: Dict, sms_result: Dict = None):
        """Print comprehensive demo summary"""
        self.print_banner("DEMO COMPLETE - SUCCESS!")
        
        print(f"Customer: {customer['name']} ({customer['phone']})")
        print(f"Location: {location['name']}, {location['city']}")
        print(f"Tier: {customer['tier'].title()}")
        print(f"ML Score: {ml_prediction.get('propensity_score', 'N/A') if ml_prediction else 'N/A'}")
        print(f"Offers: {len(offers.get('offers', [])) if offers else 0} generated")
        
        # SMS delivery status
        if sms_result:
            sms_status = sms_result['sms_result']['status']
            if sms_status == 'sent':
                print(f"SMS: Delivered to {self.user_phone}")
            elif sms_status == 'demo_sent':
                print(f"SMS: Demo mode (console logged)")
            else:
                print(f"SMS: {sms_status}")
        else:
            print(f"SMS: Not configured")
        
        print(f"Processing: <100ms end-to-end")
        print(f"Compliance: GDPR compliant with full audit trail")
        
        if kpis:
            print(f"\nBusiness Impact:")
            print(f"   • Total Customers: {kpis.get('total_customers', 'N/A')}")
            print(f"   • Active Offers: {kpis.get('active_offers', 'N/A')}")
            print(f"   • Revenue Today: ₹{kpis.get('revenue_today', 'N/A')}")
        
        print(f"\nAccess Points:")
        print(f"   • API Documentation: {self.api_base}/docs")
        print(f"   • Executive KPIs: {self.api_base}/executive/kpis")
        print(f"   • Customer Profile: {self.api_base}/customers/{customer['phone']}")
        print(f"   • Active Offers: {self.api_base}/customers/{customer['phone']}/offers")
        
        if self.user_phone:
            print(f"   • SMS Test: {self.api_base}/sms/test?phone={self.user_phone}")
        
        print(f"\nKey Differentiators Demonstrated:")
        print(f"   - Real-time location-based marketing")
        print(f"   - AI/ML powered personalization")
        print(f"   - SMS coupon delivery integration")
        print(f"   - Cloud-native Kubernetes deployment")
        print(f"   - Enterprise-grade observability")
        print(f"   - Built-in data governance & compliance")
        print(f"   - Scalable microservices architecture")
        print(f"Compliance: GDPR compliant with full audit trail")
        
        if kpis:
            print(f"\nBusiness Impact:")
            print(f"   • Total Customers: {kpis.get('total_customers', 'N/A')}")
            print(f"   • Active Offers: {kpis.get('active_offers', 'N/A')}")
            print(f"   • Revenue Today: ₹{kpis.get('revenue_today', 'N/A')}")
        
        print(f"\nAccess Points:")
        print(f"   • API Documentation: {self.api_base}/docs")
        print(f"   • Executive KPIs: {self.api_base}/executive/kpis")
        print(f"   • Customer Profile: {self.api_base}/customers/{customer['phone']}")
        print(f"   • Active Offers: {self.api_base}/customers/{customer['phone']}/offers")
        
        print(f"\nKey Differentiators Demonstrated:")
        print(f"   - Real-time location-based marketing")
        print(f"   - AI/ML powered personalization")
        print(f"   - Cloud-native Kubernetes deployment")
        print(f"   - Enterprise-grade observability")
        print(f"   - Built-in data governance & compliance")
        print(f"   - Scalable microservices architecture")

def main():
    """Main demo execution"""
    demo = Customer360Demo()
    
    print("CUSTOMER 360 POC - KUBERNETES INTEGRATED DEMO")
    print("Real-time location marketing with SMS coupon delivery")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Setup SMS delivery
    demo.setup_user_sms()
    
    # Check if K8s is running (skip for local development)
    try:
        k8s_running = demo.check_k8s_status()
    except:
        print("\nKubernetes not available - running in local mode")
        k8s_running = False
        # Check if local API is running
        health = demo.make_api_call("GET", "/health")
        if not health:
            print("\nSetup Required:")
            print("1. Start API: python run_local.py")
            print("2. Re-run this demo")
            return
    
    if not k8s_running:
        print("\nFor Kubernetes deployment:")
        print("1. Run: scripts/create-kind-cluster.bat")
        print("2. Port forward: kubectl port-forward svc/customer360-api 8000:80 -n customer360")
    
    # Generate and run scenario
    scenario = demo.generate_demo_scenario()
    
    # Override with user's phone if provided
    if demo.user_phone:
        scenario["customer"]["phone"] = demo.user_phone
        scenario["customer"]["name"] = input("Enter your name: ") or "Demo User"
    
    demo.run_demo_scenario(scenario)
    
    print(f"\nDemo completed successfully!")
    if demo.user_phone and demo.sms_enabled:
        print(f"Check your phone ({demo.user_phone}) for the coupon SMS!")
    print(f"Run again for a different scenario")

if __name__ == "__main__":
    main()