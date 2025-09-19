#!/usr/bin/env python3
"""
Customer 360 Demo with Real SMS Integration
Send actual coupons to your phone number
"""

import requests
import json
import time
from datetime import datetime

# Configuration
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
            response = requests.get(url, timeout=10)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=10)
        
        print(f"API: {method} {endpoint}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Success: {json.dumps(result, indent=2)}")
            return result
        else:
            print(f"Error: {response.text}")
            return None
    except Exception as e:
        print(f"Connection Error: {e}")
        return None

def main():
    print("CUSTOMER 360 POC - REAL SMS DEMO")
    print("Send actual coupons to your phone!")
    print(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Get user's phone number
    print("\n" + "="*60)
    print("PHONE NUMBER SETUP")
    print("="*60)
    
    user_phone = input("Enter your Indian phone number (with +91): ")
    if not user_phone.startswith('+91'):
        user_phone = '+91' + user_phone.replace('+91', '').replace('+', '')
    
    user_name = input("Enter your name: ")
    
    print(f"Phone: {user_phone}")
    print(f"Name: {user_name}")
    
    # Optional: Configure real SMS service
    print("\n" + "="*60)
    print("SMS SERVICE CONFIGURATION")
    print("="*60)
    print("1. Demo mode (SMS logged to console)")
    print("2. Real SMS (requires Fast2SMS API key)")
    
    sms_choice = input("Choose option (1 or 2): ")
    
    if sms_choice == "2":
        api_key = input("Enter Fast2SMS API key (or press Enter for demo): ")
        if api_key:
            config_result = make_api_call("POST", "/sms/configure", {
                "api_key": api_key,
                "enable_real_sms": True
            })
            print("Real SMS configured!" if config_result else "Using demo mode")
    
    # Step 1: Health check
    print_step(1, "System Health Check")
    health = make_api_call("GET", "/health")
    if not health:
        print("API not running! Start with: python run_local.py")
        return
    
    # Step 2: Add user as customer
    print_step(2, "Customer Registration", f"Adding {user_name} to Customer 360...")
    customer_data = {
        "phone": user_phone,
        "name": user_name,
        "email": f"{user_name.lower().replace(' ', '.')}@email.com",
        "tier": "premium",
        "balance": 800.0
    }
    customer_result = make_api_call("POST", "/customers", customer_data)
    
    # Step 3: Add location (Bhartiya City Mall Subway)
    print_step(3, "Location Setup", "Adding Bhartiya City Mall Subway...")
    location_data = {
        "name": "Bhartiya City Mall Subway",
        "partner": "subway",
        "latitude": 12.9698,
        "longitude": 77.7500,
        "geofence_radius": 75,
        "min_recharge_amount": 200.0,
        "offer_template": "Get ₹{amount} Subway coupon on spend ₹400+!"
    }
    location_result = make_api_call("POST", "/locations", location_data)
    
    # Step 4: Process recharge
    print_step(4, "Mobile Recharge", f"{user_name} recharges mobile...")
    recharge_data = {
        "phone": user_phone,
        "amount": 350.0,
        "payment_method": "UPI"
    }
    recharge_result = make_api_call("POST", "/recharge", recharge_data)
    
    # Step 5: Location event (user enters mall)
    print_step(5, "Geofence Entry", f"{user_name} enters Bhartiya City Mall...")
    time.sleep(2)
    
    location_event = {
        "customer_phone": user_phone,
        "latitude": 12.9698,
        "longitude": 77.7500,
        "event_type": "entry",
        "timestamp": datetime.now().isoformat()
    }
    event_result = make_api_call("POST", "/location-event", location_event)
    
    # Step 6: Get generated offers
    print_step(6, "Generated Offers", "Checking personalized offers...")
    offers = make_api_call("GET", f"/customers/{user_phone}/offers")
    
    # Step 7: Send SMS with coupon
    if offers and offers.get('offers'):
        print_step(7, "SMS Delivery", "Sending coupon via SMS...")
        
        offer = offers['offers'][0]  # Get first offer
        
        sms_data = {
            "phone": user_phone,
            "customer_name": user_name,
            "coupon_code": offer.get('coupon_code', 'DEMO123'),
            "partner": offer.get('offer_type', 'subway'),
            "amount": float(offer.get('amount', 100)),
            "location_name": offer.get('location_name', 'Bhartiya City Mall Subway'),
            "min_spend": float(offer.get('min_spend', 400)),
            "expires": "24 hours"
        }
        
        sms_result = make_api_call("POST", "/sms/send-coupon", sms_data)
        
        if sms_result:
            print(f"SMS Status: {sms_result['sms_result']['status']}")
            if sms_result['sms_result']['status'] == 'sent':
                print(f"✅ Real SMS sent to {user_phone}!")
            else:
                print(f"📱 Demo SMS logged (check console above)")
    
    # Step 8: Test SMS service
    print_step(8, "SMS Test", "Testing SMS service...")
    test_result = make_api_call("POST", f"/sms/test?phone={user_phone}")
    
    # Demo summary
    print(f"\n{'='*60}")
    print("DEMO COMPLETE - SMS INTEGRATION SUCCESS!")
    print(f"{'='*60}")
    print(f"Customer: {user_name} ({user_phone})")
    print(f"Location: Bhartiya City Mall Subway, Bengaluru")
    print(f"Offers Generated: {len(offers.get('offers', [])) if offers else 0}")
    print(f"SMS Status: {'Sent to your phone!' if sms_choice == '2' else 'Demo mode (console log)'}")
    
    print(f"\n🔗 API Endpoints:")
    print(f"   • SMS Test: {API_BASE}/sms/test?phone={user_phone}")
    print(f"   • Your Offers: {API_BASE}/customers/{user_phone}/offers")
    print(f"   • API Docs: {API_BASE}/docs")
    
    if sms_choice == "2":
        print(f"\n📱 Check your phone for the coupon SMS!")
    else:
        print(f"\n💡 To enable real SMS:")
        print(f"   1. Get Fast2SMS API key from https://www.fast2sms.com/")
        print(f"   2. Run demo again and choose option 2")

if __name__ == "__main__":
    main()