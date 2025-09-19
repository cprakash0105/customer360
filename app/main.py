from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import psycopg2
from psycopg2.extras import RealDictCursor
import json
import logging
from geopy.distance import geodesic
import random
import string
from datetime import datetime, timedelta
from ml_rules_engine import EnhancedRulesEngine
from streaming_simulator import StreamingDataSimulator
from streaming_endpoints import router as streaming_router
from executive_endpoints import router as executive_router
from data_governance_endpoints import router as governance_router
from sms_endpoints import router as sms_router
from observability import business_metrics, performance_logger, security_logger, get_prometheus_metrics
from enhanced_logging import business_logger, performance_logger as perf_logger, security_logger as sec_logger, executive_logger, log_function_execution
from fastapi import Request
from fastapi.responses import Response
import time

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import enhanced logging
try:
    from enhanced_logging import setup_file_logging
    setup_file_logging()
    print("Enhanced logging initialized - logs will be written to logs/ directory")
except ImportError:
    print("Enhanced logging not available - using basic logging")

app = FastAPI(title="Customer 360 Location Marketing", version="1.0.0")

# Initialize ML-based rules engine
rules_engine = EnhancedRulesEngine()
streaming_simulator = StreamingDataSimulator()

# Include streaming endpoints
app.include_router(streaming_router)
app.include_router(executive_router)
app.include_router(governance_router)
app.include_router(sms_router)

# Prometheus metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(get_prometheus_metrics(), media_type="text/plain")

# Middleware for performance logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    
    performance_logger.log_api_performance(
        endpoint=request.url.path,
        method=request.method,
        duration=process_time,
        status_code=response.status_code
    )
    
    # Enhanced performance logging
    perf_logger.log_api_performance(
        endpoint=request.url.path,
        method=request.method,
        duration=process_time,
        status_code=response.status_code
    )
    
    return response

import os

# Database connection
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "database": os.getenv("DB_NAME", "customer360"),
    "user": os.getenv("DB_USER", "postgres"), 
    "password": os.getenv("DB_PASSWORD", "postgres"),
    "port": int(os.getenv("DB_PORT", "5432"))
}

class LocationEvent(BaseModel):
    customer_phone: str
    latitude: float
    longitude: float
    event_type: str = "entry"

class RechargeEvent(BaseModel):
    customer_phone: str
    amount: float

def get_db_connection():
    return psycopg2.connect(**DB_CONFIG, cursor_factory=RealDictCursor)

def generate_coupon_code():
    return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))

def send_marketing_message(customer, offer_details, coupon_code):
    """Simulate SMS/Email sending"""
    message = f"""
    🎉 Hi {customer['name']}! 
    
    You're near {offer_details['location_name']}! 
    Recharge ₹{offer_details['min_recharge']} now and get a ₹{offer_details['coupon_value']} coupon!
    
    Coupon Code: {coupon_code}
    Valid on minimum spend of ₹{offer_details['min_spend']}
    Expires: {offer_details['expires_at']}
    
    - Delta Telecom
    """
    
    logger.info(f"📱 SMS sent to {customer['phone']}: {message}")
    logger.info(f"📧 Email sent to {customer['email']}: {message}")

@app.post("/location-event")
@log_function_execution("business")
async def process_location_event(event: LocationEvent):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get customer
        cur.execute("SELECT * FROM customers WHERE phone = %s", (event.customer_phone,))
        customer = cur.fetchone()
        if not customer:
            business_logger.log_customer_event("customer_not_found", {"phone": event.customer_phone})
            raise HTTPException(status_code=404, detail="Customer not found")
        
        business_logger.log_customer_event("location_event_received", dict(customer), 
                                         latitude=event.latitude, longitude=event.longitude)
        
        # Check nearby locations
        cur.execute("SELECT * FROM locations")
        locations = cur.fetchall()
        
        triggered_offers = []
        
        for location in locations:
            distance = geodesic(
                (event.latitude, event.longitude),
                (location['latitude'], location['longitude'])
            ).meters
            
            if distance <= location['radius_meters']:
                # Customer is within geofence - comprehensive logging
                business_metrics.log_location_event(customer, location, distance)
                business_logger.log_location_event(dict(customer), dict(location), distance)
                
                # Log location event
                cur.execute("""
                    INSERT INTO location_events (customer_id, location_id, latitude, longitude, event_type)
                    VALUES (%s, %s, %s, %s, %s)
                """, (customer['id'], location['id'], event.latitude, event.longitude, event.event_type))
                
                # Enhanced ML-based eligibility check
                is_eligible, reason = rules_engine.evaluate_offer_eligibility(
                    customer, location
                )
                
                if is_eligible:
                    business_logger.log_customer_event("offer_eligibility_check", dict(customer), 
                                                      eligible=True, reason=reason, location=location['name'])
                    partner_offers = location['partner_offers']
                    for partner, offer_config in partner_offers.items():
                        # Generate personalized offer using ML
                        coupon_code = generate_coupon_code()
                        expires_at = datetime.now() + timedelta(hours=24)
                        
                        # Personalize offer amount
                        personalized_amount = rules_engine.get_personalized_offer_amount(
                            customer, offer_config['coupon_value']
                        )
                        
                        cur.execute("""
                            INSERT INTO offers (customer_id, location_id, offer_type, coupon_code, 
                                              amount, min_spend, expires_at)
                            VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """, (customer['id'], location['id'], partner, coupon_code, 
                              personalized_amount, offer_config['min_spend'], expires_at))
                        
                        offer_details = {
                            'location_name': location['name'],
                            'partner': partner,
                            'min_recharge': offer_config['min_recharge'],
                            'coupon_value': personalized_amount,
                            'min_spend': offer_config['min_spend'],
                            'expires_at': expires_at.strftime('%Y-%m-%d %H:%M'),
                            'ml_reason': reason
                        }
                        
                        # Log offer generation with ML insights
                        ml_score = rules_engine.ml_model.predict_offer_propensity(customer, {})
                        business_metrics.log_offer_generated(customer, offer_details, ml_score)
                        business_logger.log_offer_generated(dict(customer), offer_details, ml_score)
                        
                        # Log executive KPI
                        executive_logger.log_revenue_impact("offer_generated", personalized_amount, 
                                                           customer['tier'])
                        
                        send_marketing_message(customer, offer_details, coupon_code)
                        triggered_offers.append(offer_details)
        
        conn.commit()
        cur.close()
        conn.close()
        
        return {
            "status": "success",
            "customer": customer['name'],
            "triggered_offers": triggered_offers
        }
        
    except Exception as e:
        logger.error(f"Error processing location event: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/recharge")
@log_function_execution("business")
async def process_recharge(recharge: RechargeEvent):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Update customer balance
        cur.execute("""
            UPDATE customers SET balance = balance + %s 
            WHERE phone = %s RETURNING *
        """, (recharge.amount, recharge.customer_phone))
        
        customer = cur.fetchone()
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        conn.commit()
        cur.close()
        conn.close()
        
        # Comprehensive recharge logging
        business_metrics.log_recharge_processed(customer, recharge.amount, float(customer['balance']))
        business_logger.log_recharge_processed(dict(customer), recharge.amount, float(customer['balance']), 
                                             payment_method="UPI")
        executive_logger.log_business_kpi("daily_recharge_volume", recharge.amount)
        logger.info(f"💰 Recharge processed: {customer['name']} recharged ₹{recharge.amount}")
        
        return {
            "status": "success",
            "customer": customer['name'],
            "new_balance": float(customer['balance'])
        }
        
    except Exception as e:
        logger.error(f"Error processing recharge: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/customers/{phone}/offers")
async def get_customer_offers(phone: str):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            SELECT o.*, l.name as location_name, c.name as customer_name
            FROM offers o
            JOIN locations l ON o.location_id = l.id
            JOIN customers c ON o.customer_id = c.id
            WHERE c.phone = %s AND o.status = 'active'
            ORDER BY o.created_at DESC
        """, (phone,))
        
        offers = cur.fetchall()
        cur.close()
        conn.close()
        
        return {"offers": offers}
        
    except Exception as e:
        logger.error(f"Error fetching offers: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Customer management endpoints
class Customer(BaseModel):
    phone: str
    name: str
    email: str
    tier: str = "regular"
    balance: float = 0.0

class Location(BaseModel):
    name: str
    partner: str
    latitude: float
    longitude: float
    geofence_radius: int = 100
    min_recharge_amount: float = 150.0
    offer_template: str = "Get ₹{amount} voucher!"

@app.post("/customers")
async def create_customer(customer: Customer):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO customers (phone, name, email, tier, balance)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (phone) DO UPDATE SET
                name = EXCLUDED.name,
                email = EXCLUDED.email,
                tier = EXCLUDED.tier,
                balance = EXCLUDED.balance
            RETURNING *
        """, (customer.phone, customer.name, customer.email, customer.tier, customer.balance))
        
        result = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return {"status": "success", "customer": dict(result)}
        
    except Exception as e:
        logger.error(f"Error creating customer: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/locations")
async def create_location(location: Location):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        partner_offers = {
            location.partner: {
                "min_recharge": location.min_recharge_amount,
                "coupon_value": 100,
                "min_spend": 300
            }
        }
        
        cur.execute("""
            INSERT INTO locations (name, type, latitude, longitude, radius_meters, partner_offers)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (location.name, location.partner, location.latitude, location.longitude, 
              location.geofence_radius, json.dumps(partner_offers)))
        
        result = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        
        return {"status": "success", "location": dict(result)}
        
    except Exception as e:
        logger.error(f"Error creating location: {e}")
        raise HTTPException(status_code=500, detail=str(e))

class MLPredictionRequest(BaseModel):
    customer_phone: str
    location_name: str

@app.post("/ml/predict-propensity")
@log_function_execution("performance")
async def predict_propensity(request: MLPredictionRequest):
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # Get customer
        cur.execute("SELECT * FROM customers WHERE phone = %s", (request.customer_phone,))
        customer = cur.fetchone()
        
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        
        # Get location
        cur.execute("SELECT * FROM locations WHERE name = %s", (request.location_name,))
        location = cur.fetchone()
        
        cur.close()
        conn.close()
        
        # ML prediction using rules engine
        start_time = time.time()
        propensity_score = rules_engine.ml_model.predict_offer_propensity(customer, location or {})
        inference_time = time.time() - start_time
        
        # Log ML performance
        perf_logger.log_ml_performance("RandomForestPropensity", inference_time, 5)
        business_logger.log_ml_prediction(dict(customer), dict(location) if location else {}, 
                                        {"propensity_score": propensity_score, "inference_time_ms": inference_time * 1000})
        
        return {
            "customer_phone": request.customer_phone,
            "location_name": request.location_name,
            "propensity_score": float(propensity_score),
            "prediction_timestamp": datetime.now().isoformat(),
            "model_version": "1.0.0"
        }
        
    except Exception as e:
        logger.error(f"Error in ML prediction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "customer360-location-marketing"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)