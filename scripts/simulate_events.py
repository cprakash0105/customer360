#!/usr/bin/env python3
"""
Customer 360 POC - Event Simulator
Simulates customer location events and recharges
"""

import requests
import time
import random
import json

API_BASE = "http://localhost:8000"

# Mock customer locations near stores
SCENARIOS = [
    {
        "customer_phone": "+919876543210",
        "name": "Rahul",
        "scenarios": [
            {"lat": 28.5355, "lng": 77.3910, "location": "Phoenix Mall Subway"},
            {"lat": 28.4595, "lng": 77.0266, "location": "DLF Mall Starbucks"}
        ]
    },
    {
        "customer_phone": "+919876543211", 
        "name": "Priya",
        "scenarios": [
            {"lat": 28.4983, "lng": 77.0919, "location": "Select City Walk KFC"}
        ]
    }
]

def simulate_location_event(customer_phone, lat, lng):
    """Simulate customer entering a location"""
    payload = {
        "customer_phone": customer_phone,
        "latitude": lat + random.uniform(-0.0001, 0.0001),  # Add small variance
        "longitude": lng + random.uniform(-0.0001, 0.0001),
        "event_type": "entry"
    }
    
    try:
        response = requests.post(f"{API_BASE}/location-event", json=payload)
        print(f"📍 Location Event: {response.json()}")
        return response.json()
    except Exception as e:
        print(f"❌ Error: {e}")

def simulate_recharge(customer_phone, amount):
    """Simulate customer recharge"""
    payload = {
        "customer_phone": customer_phone,
        "amount": amount
    }
    
    try:
        response = requests.post(f"{API_BASE}/recharge", json=payload)
        print(f"💰 Recharge: {response.json()}")
        return response.json()
    except Exception as e:
        print(f"❌ Error: {e}")

def get_customer_offers(customer_phone):
    """Get customer's active offers"""
    try:
        response = requests.get(f"{API_BASE}/customers/{customer_phone}/offers")
        print(f"🎁 Offers: {response.json()}")
        return response.json()
    except Exception as e:
        print(f"❌ Error: {e}")

def run_demo():
    """Run the complete demo scenario"""
    print("🚀 Starting Customer 360 POC Demo...")
    print("=" * 50)
    
    # Scenario 1: Rahul near Subway
    print("\n📱 Scenario 1: Rahul walks near Phoenix Mall Subway")
    customer = SCENARIOS[0]
    scenario = customer["scenarios"][0]
    
    # First, simulate location event (should not trigger offer - insufficient balance)
    simulate_location_event(customer["customer_phone"], scenario["lat"], scenario["lng"])
    time.sleep(2)
    
    # Recharge ₹200 (above ₹150 threshold)
    print(f"\n💳 {customer['name']} does a recharge of ₹200")
    simulate_recharge(customer["customer_phone"], 200)
    time.sleep(2)
    
    # Now location event should trigger offer
    print(f"\n📍 {customer['name']} enters {scenario['location']} again")
    simulate_location_event(customer["customer_phone"], scenario["lat"], scenario["lng"])
    time.sleep(2)
    
    # Check offers
    print(f"\n🎁 Checking {customer['name']}'s active offers")
    get_customer_offers(customer["customer_phone"])
    
    print("\n" + "=" * 50)
    
    # Scenario 2: Priya near KFC
    print("\n📱 Scenario 2: Priya walks near Select City Walk KFC")
    customer = SCENARIOS[1]
    scenario = customer["scenarios"][0]
    
    # Recharge first
    print(f"\n💳 {customer['name']} does a recharge of ₹150")
    simulate_recharge(customer["customer_phone"], 150)
    time.sleep(2)
    
    # Location event should trigger offer
    print(f"\n📍 {customer['name']} enters {scenario['location']}")
    simulate_location_event(customer["customer_phone"], scenario["lat"], scenario["lng"])
    time.sleep(2)
    
    # Check offers
    print(f"\n🎁 Checking {customer['name']}'s active offers")
    get_customer_offers(customer["customer_phone"])
    
    print("\n🎉 Demo completed! Check the API logs for marketing messages.")

if __name__ == "__main__":
    run_demo()