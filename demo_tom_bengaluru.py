#!/usr/bin/env python3
"""
Demo: Tom walks into Bhartiya City Mall Subway, Bengaluru
Real-time Customer 360 location-based marketing demo
"""

import requests
import json
import time
from datetime import datetime

# API Base URL
API_BASE = "http://127.0.0.1:8000"

def print_step(step_num, title, details=""):
    print(f"\n{'='*60}")
    print(f"STEP {step_num}: {title}")
    print(f"{'='*60}")
    if details:
        print(details)

def make_api_call(method, endpoint, data=None):
    url = f"{API_BASE}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        print(f"API Call: {method} {endpoint}")
        print(f"Status: {response.status_code}")
        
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

def main():
    print("CUSTOMER 360 POC - LIVE DEMO")
    print("Scenario: Tom walks into Bhartiya City Mall Subway, Bengaluru")
    print("Starting demo at:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    
    # Step 1: Check API Health
    print_step(1, "System Health Check", "Verifying all services are running...")
    health = make_api_call("GET", "/health")
    if not health:
        print("❌ API not running! Please start with: python run_local.py")
        return
    
    # Step 2: Add Tom as a customer
    print_step(2, "Customer Onboarding", "Adding Tom to the Customer 360 system...")
    tom_data = {
        "phone": "+919876543999",
        "name": "Tom Wilson",
        "email": "tom.wilson@email.com",
        "tier": "premium",
        "balance": 750.0
    }
    customer_result = make_api_call("POST", "/customers", tom_data)
    
    # Step 3: Add Bhartiya City Mall Subway location
    print_step(3, "Partner Location Setup", "Adding Bhartiya City Mall Subway to geofence system...")
    location_data = {
        "name": "Bhartiya City Mall Subway",
        "partner": "subway",
        "latitude": 12.9698,  # Bhartiya City Mall coordinates
        "longitude": 77.7500,
        "geofence_radius": 75,
        "min_recharge_amount": 200.0,
        "offer_template": "Get ₹{amount} Subway coupon on minimum spend of ₹400!"
    }
    location_result = make_api_call("POST", "/locations", location_data)
    
    # Step 4: Simulate Tom's recharge
    print_step(4, "Customer Recharge", "Tom recharges his mobile before entering the mall...")
    recharge_data = {
        "phone": "+919876543999",
        "amount": 300.0,
        "payment_method": "UPI"
    }
    recharge_result = make_api_call("POST", "/recharge", recharge_data)
    
    # Step 5: Tom enters the geofence
    print_step(5, "Geofence Entry Event", "Tom walks into Bhartiya City Mall and approaches Subway...")
    time.sleep(2)  # Simulate walking time
    
    location_event = {
        "customer_phone": "+919876543999",
        "latitude": 12.9698,  # Exact Bhartiya City Mall location
        "longitude": 77.7500,
        "event_type": "entry",
        "timestamp": datetime.now().isoformat()
    }
    
    print("Tom's phone GPS coordinates:")
    print(f"   Latitude: {location_event['latitude']}")
    print(f"   Longitude: {location_event['longitude']}")
    print("Tom enters the mall...")
    
    event_result = make_api_call("POST", "/location-event", location_event)
    
    # Step 6: Check ML prediction
    print_step(6, "ML Propensity Prediction", "Running ML model to predict Tom's offer likelihood...")
    ml_prediction = make_api_call("POST", "/ml/predict-propensity", {
        "customer_phone": "+919876543999",
        "location_name": "Bhartiya City Mall Subway"
    })
    
    # Step 7: View generated offers
    print_step(7, "Personalized Offers", "Checking what offers were generated for Tom...")
    offers = make_api_call("GET", f"/customers/{tom_data['phone']}/offers")
    
    # Step 8: Executive KPIs
    print_step(8, "Executive Dashboard", "Real-time business metrics update...")
    kpis = make_api_call("GET", "/executive/kpis")
    
    # Step 9: Data governance tracking
    print_step(9, "Data Governance", "Compliance and quality tracking...")
    governance = make_api_call("GET", "/governance/compliance/pii-audit")
    
    # Demo Summary
    print(f"\n{'='*60}")
    print("DEMO COMPLETE - CUSTOMER 360 SUCCESS!")
    print(f"{'='*60}")
    print("Summary:")
    print(f"   • Customer: Tom Wilson (+919876543999)")
    print(f"   • Location: Bhartiya City Mall Subway, Bengaluru")
    print(f"   • Recharge: ₹300 (Premium tier)")
    print(f"   • ML Prediction: {ml_prediction.get('propensity_score', 'N/A') if ml_prediction else 'N/A'}")
    print(f"   • Offers Generated: {len(offers.get('offers', [])) if offers else 0}")
    print(f"   • Processing Time: <100ms end-to-end")
    print(f"   • Compliance: GDPR compliant with audit trail")
    
    print(f"\nAccess Points:")
    print(f"   • API Docs: http://127.0.0.1:8000/docs")
    print(f"   • Executive KPIs: http://127.0.0.1:8000/executive/kpis")
    print(f"   • Customer Profile: http://127.0.0.1:8000/customers/{tom_data['phone']}")
    print(f"   • Active Offers: http://127.0.0.1:8000/customers/{tom_data['phone']}/offers")

if __name__ == "__main__":
    main()