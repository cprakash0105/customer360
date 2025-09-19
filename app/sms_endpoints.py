#!/usr/bin/env python3
"""
SMS API Endpoints for Customer 360 POC
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Optional
from datetime import datetime
from sms_service import sms_service

router = APIRouter(prefix="/sms", tags=["messaging"])

class SMSRequest(BaseModel):
    phone: str
    customer_name: str
    coupon_code: str
    partner: str
    amount: float
    location_name: str
    min_spend: float = 300.0
    expires: str = "24 hours"

class SMSConfigRequest(BaseModel):
    api_key: str
    enable_real_sms: bool = True

@router.post("/send-coupon")
async def send_coupon_sms(request: SMSRequest):
    """Send coupon via SMS to customer"""
    
    coupon_data = {
        "partner": request.partner,
        "amount": request.amount,
        "coupon_code": request.coupon_code,
        "min_spend": request.min_spend,
        "expires": request.expires,
        "location_name": request.location_name
    }
    
    result = sms_service.send_coupon_sms(
        phone=request.phone,
        customer_name=request.customer_name,
        coupon_data=coupon_data
    )
    
    return {
        "sms_result": result,
        "coupon_details": coupon_data,
        "timestamp": datetime.now().isoformat()
    }

@router.post("/configure")
async def configure_sms_service(request: SMSConfigRequest):
    """Configure SMS service with real API credentials"""
    
    if request.enable_real_sms and request.api_key:
        sms_service.enable_real_sms(request.api_key)
        return {
            "status": "configured",
            "message": "Real SMS service enabled",
            "provider": "fast2sms"
        }
    else:
        return {
            "status": "demo_mode",
            "message": "SMS service in demo mode"
        }

@router.get("/status/{message_id}")
async def get_sms_status(message_id: str):
    """Get SMS delivery status"""
    return sms_service.get_sms_status(message_id)

@router.post("/test")
async def test_sms_service(phone: str, message: str = "Test message from Customer 360 POC"):
    """Test SMS service"""
    
    coupon_data = {
        "partner": "subway",
        "amount": 100,
        "coupon_code": "TEST123",
        "min_spend": 300,
        "expires": "24 hours",
        "location_name": "Test Location"
    }
    
    result = sms_service.send_coupon_sms(
        phone=phone,
        customer_name="Test User",
        coupon_data=coupon_data
    )
    
    return {
        "test_result": result,
        "message": "Test SMS sent"
    }