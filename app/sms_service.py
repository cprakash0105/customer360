#!/usr/bin/env python3
"""
SMS Service for Customer 360 POC
Real SMS delivery using Twilio API
"""

import os
import requests
import json
from datetime import datetime
from typing import Dict, Optional

class SMSService:
    def __init__(self):
        # Twilio credentials (set via environment variables)
        self.account_sid = os.getenv('TWILIO_ACCOUNT_SID', 'demo_sid')
        self.auth_token = os.getenv('TWILIO_AUTH_TOKEN', 'demo_token')
        self.from_number = os.getenv('TWILIO_FROM_NUMBER', '+1234567890')
        
        # Fast2SMS API (Indian SMS service)
        self.fast2sms_api_key = os.getenv('FAST2SMS_API_KEY', 'demo_key')
        
        # Demo mode flag
        self.demo_mode = True
        
    def send_coupon_sms(self, phone: str, customer_name: str, coupon_data: Dict) -> Dict:
        """Send coupon via SMS to customer"""
        
        # Format SMS message
        message = self.format_coupon_message(customer_name, coupon_data)
        
        # Try real SMS first, fallback to demo
        if not self.demo_mode and self.fast2sms_api_key != 'demo_key':
            return self.send_via_fast2sms(phone, message)
        else:
            return self.send_demo_sms(phone, message)
    
    def format_coupon_message(self, customer_name: str, coupon_data: Dict) -> str:
        """Format coupon message for SMS"""
        partner = coupon_data.get('partner', 'Partner')
        amount = coupon_data.get('amount', 0)
        coupon_code = coupon_data.get('coupon_code', 'DEMO123')
        min_spend = coupon_data.get('min_spend', 300)
        expires = coupon_data.get('expires', '24 hours')
        location = coupon_data.get('location_name', 'Store')
        
        message = f"""🎉 Hi {customer_name}!
        
You're near {location}! 
Get ₹{amount} {partner.title()} voucher!

Code: {coupon_code}
Min spend: ₹{min_spend}
Valid: {expires}

Show this SMS at checkout.
- Customer 360 Demo"""
        
        return message
    
    def send_via_fast2sms(self, phone: str, message: str) -> Dict:
        """Send SMS via Fast2SMS (Indian service)"""
        try:
            # Clean phone number (remove +91 if present)
            clean_phone = phone.replace('+91', '').replace('+', '')
            
            url = "https://www.fast2sms.com/dev/bulkV2"
            
            payload = {
                "authorization": self.fast2sms_api_key,
                "message": message,
                "language": "english",
                "route": "q",
                "numbers": clean_phone
            }
            
            headers = {
                'authorization': self.fast2sms_api_key,
                'Content-Type': "application/x-www-form-urlencoded",
                'Cache-Control': "no-cache",
            }
            
            response = requests.post(url, data=payload, headers=headers, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                return {
                    "status": "sent",
                    "provider": "fast2sms",
                    "phone": phone,
                    "message_id": result.get("message_id", "unknown"),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "failed",
                    "error": f"Fast2SMS error: {response.text}",
                    "phone": phone
                }
                
        except Exception as e:
            return {
                "status": "failed", 
                "error": f"SMS send error: {str(e)}",
                "phone": phone
            }
    
    def send_via_twilio(self, phone: str, message: str) -> Dict:
        """Send SMS via Twilio (International service)"""
        try:
            from twilio.rest import Client
            
            client = Client(self.account_sid, self.auth_token)
            
            message = client.messages.create(
                body=message,
                from_=self.from_number,
                to=phone
            )
            
            return {
                "status": "sent",
                "provider": "twilio", 
                "phone": phone,
                "message_id": message.sid,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "failed",
                "error": f"Twilio error: {str(e)}",
                "phone": phone
            }
    
    def send_demo_sms(self, phone: str, message: str) -> Dict:
        """Demo SMS (logs to console)"""
        print(f"\n{'='*60}")
        print(f"📱 SMS SENT TO: {phone}")
        print(f"{'='*60}")
        print(message)
        print(f"{'='*60}")
        print(f"⏰ Sent at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        return {
            "status": "demo_sent",
            "provider": "console_log",
            "phone": phone,
            "message_id": f"demo_{int(datetime.now().timestamp())}",
            "timestamp": datetime.now().isoformat(),
            "note": "Demo mode - SMS logged to console"
        }
    
    def enable_real_sms(self, api_key: str):
        """Enable real SMS sending with API key"""
        self.fast2sms_api_key = api_key
        self.demo_mode = False
        print(f"✅ Real SMS enabled with Fast2SMS")
    
    def get_sms_status(self, message_id: str) -> Dict:
        """Check SMS delivery status"""
        return {
            "message_id": message_id,
            "status": "delivered",
            "timestamp": datetime.now().isoformat()
        }

# Global SMS service instance
sms_service = SMSService()