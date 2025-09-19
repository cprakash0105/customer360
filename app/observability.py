"""
Comprehensive Observability Module for Customer 360 POC
Structured logging, metrics, and business KPIs for executive monitoring
"""

import logging
import json
import time
from datetime import datetime
from typing import Dict, Any
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import structlog

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer()
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)

# Prometheus Metrics
LOCATION_EVENTS_TOTAL = Counter('customer360_location_events_total', 'Total location events processed', ['customer_tier', 'event_type'])
OFFERS_GENERATED_TOTAL = Counter('customer360_offers_generated_total', 'Total offers generated', ['partner', 'customer_tier'])
OFFERS_ACCEPTED_TOTAL = Counter('customer360_offers_accepted_total', 'Total offers accepted', ['partner'])
ML_INFERENCE_DURATION = Histogram('customer360_ml_inference_seconds', 'ML model inference time')
RECHARGE_AMOUNT_TOTAL = Counter('customer360_recharge_amount_total', 'Total recharge amount processed')
ACTIVE_CUSTOMERS = Gauge('customer360_active_customers', 'Number of active customers')
REVENUE_GENERATED = Gauge('customer360_revenue_generated_rupees', 'Revenue generated in rupees')
GEOFENCE_HITS = Counter('customer360_geofence_hits_total', 'Geofence boundary crossings', ['location_name'])
API_REQUEST_DURATION = Histogram('customer360_api_request_seconds', 'API request duration', ['endpoint', 'method'])

class BusinessMetricsLogger:
    def __init__(self):
        self.logger = structlog.get_logger("business_metrics")
        self.daily_stats = {
            'offers_sent': 0,
            'offers_accepted': 0,
            'revenue_generated': 0.0,
            'active_customers': set(),
            'location_events': 0
        }
    
    def log_location_event(self, customer: Dict, location: Dict, distance: float):
        """Log location event with business context"""
        LOCATION_EVENTS_TOTAL.labels(
            customer_tier=customer.get('tier', 'unknown'),
            event_type='geofence_entry'
        ).inc()
        
        GEOFENCE_HITS.labels(location_name=location['name']).inc()
        
        self.logger.info(
            "location_event_processed",
            customer_id=customer['id'],
            customer_name=customer['name'],
            customer_tier=customer['tier'],
            location_name=location['name'],
            distance_meters=round(distance, 2),
            timestamp=datetime.now().isoformat(),
            event_type="geofence_entry"
        )
        
        self.daily_stats['location_events'] += 1
        self.daily_stats['active_customers'].add(customer['id'])
        ACTIVE_CUSTOMERS.set(len(self.daily_stats['active_customers']))
    
    def log_offer_generated(self, customer: Dict, offer_details: Dict, ml_score: float):
        """Log offer generation with ML insights"""
        partner = offer_details['partner']
        
        OFFERS_GENERATED_TOTAL.labels(
            partner=partner,
            customer_tier=customer.get('tier', 'unknown')
        ).inc()
        
        self.logger.info(
            "offer_generated",
            customer_id=customer['id'],
            customer_name=customer['name'],
            customer_tier=customer['tier'],
            partner=partner,
            location_name=offer_details['location_name'],
            coupon_value=offer_details['coupon_value'],
            min_spend=offer_details['min_spend'],
            ml_propensity_score=round(ml_score, 3),
            expires_at=offer_details['expires_at'],
            timestamp=datetime.now().isoformat(),
            event_type="offer_generated"
        )
        
        self.daily_stats['offers_sent'] += 1
    
    def log_recharge_processed(self, customer: Dict, amount: float, new_balance: float):
        """Log recharge with financial metrics"""
        RECHARGE_AMOUNT_TOTAL.inc(amount)
        
        self.logger.info(
            "recharge_processed",
            customer_id=customer['id'],
            customer_name=customer['name'],
            customer_tier=customer['tier'],
            recharge_amount=amount,
            new_balance=new_balance,
            timestamp=datetime.now().isoformat(),
            event_type="recharge"
        )
    
    def log_ml_inference(self, customer: Dict, inference_time: float, propensity_score: float):
        """Log ML model performance"""
        ML_INFERENCE_DURATION.observe(inference_time)
        
        self.logger.info(
            "ml_inference_completed",
            customer_id=customer['id'],
            customer_tier=customer['tier'],
            inference_time_ms=round(inference_time * 1000, 2),
            propensity_score=round(propensity_score, 3),
            model_version="v1.0",
            timestamp=datetime.now().isoformat(),
            event_type="ml_inference"
        )
    
    def log_business_kpis(self):
        """Log executive-level KPIs"""
        conversion_rate = (
            (self.daily_stats['offers_accepted'] / self.daily_stats['offers_sent'] * 100)
            if self.daily_stats['offers_sent'] > 0 else 0
        )
        
        avg_revenue_per_customer = (
            self.daily_stats['revenue_generated'] / len(self.daily_stats['active_customers'])
            if self.daily_stats['active_customers'] else 0
        )
        
        self.logger.info(
            "business_kpis_summary",
            active_customers=len(self.daily_stats['active_customers']),
            location_events_processed=self.daily_stats['location_events'],
            offers_sent=self.daily_stats['offers_sent'],
            offers_accepted=self.daily_stats['offers_accepted'],
            conversion_rate_percent=round(conversion_rate, 2),
            revenue_generated_rupees=self.daily_stats['revenue_generated'],
            avg_revenue_per_customer=round(avg_revenue_per_customer, 2),
            timestamp=datetime.now().isoformat(),
            event_type="business_kpis"
        )
        
        # Update Prometheus gauges
        REVENUE_GENERATED.set(self.daily_stats['revenue_generated'])

class PerformanceLogger:
    def __init__(self):
        self.logger = structlog.get_logger("performance")
    
    def log_api_performance(self, endpoint: str, method: str, duration: float, status_code: int):
        """Log API performance metrics"""
        API_REQUEST_DURATION.labels(endpoint=endpoint, method=method).observe(duration)
        
        self.logger.info(
            "api_request_completed",
            endpoint=endpoint,
            method=method,
            duration_ms=round(duration * 1000, 2),
            status_code=status_code,
            timestamp=datetime.now().isoformat(),
            event_type="api_performance"
        )
    
    def log_database_performance(self, query_type: str, duration: float, rows_affected: int = 0):
        """Log database performance"""
        self.logger.info(
            "database_query_completed",
            query_type=query_type,
            duration_ms=round(duration * 1000, 2),
            rows_affected=rows_affected,
            timestamp=datetime.now().isoformat(),
            event_type="database_performance"
        )

class SecurityLogger:
    def __init__(self):
        self.logger = structlog.get_logger("security")
    
    def log_suspicious_activity(self, customer_phone: str, activity_type: str, details: Dict):
        """Log security-related events"""
        self.logger.warning(
            "suspicious_activity_detected",
            customer_phone=customer_phone,
            activity_type=activity_type,
            details=details,
            timestamp=datetime.now().isoformat(),
            event_type="security_alert"
        )
    
    def log_data_access(self, customer_id: int, data_type: str, access_reason: str):
        """Log customer data access for compliance"""
        self.logger.info(
            "customer_data_accessed",
            customer_id=customer_id,
            data_type=data_type,
            access_reason=access_reason,
            timestamp=datetime.now().isoformat(),
            event_type="data_access"
        )

# Global logger instances
business_metrics = BusinessMetricsLogger()
performance_logger = PerformanceLogger()
security_logger = SecurityLogger()

def get_prometheus_metrics():
    """Return Prometheus metrics for scraping"""
    return generate_latest()

def log_executive_summary():
    """Generate executive summary for dashboard"""
    summary = {
        "timestamp": datetime.now().isoformat(),
        "system_health": "healthy",
        "key_metrics": {
            "active_customers": len(business_metrics.daily_stats['active_customers']),
            "location_events_today": business_metrics.daily_stats['location_events'],
            "offers_sent_today": business_metrics.daily_stats['offers_sent'],
            "conversion_rate": (
                business_metrics.daily_stats['offers_accepted'] / 
                business_metrics.daily_stats['offers_sent'] * 100
                if business_metrics.daily_stats['offers_sent'] > 0 else 0
            ),
            "revenue_generated_today": business_metrics.daily_stats['revenue_generated']
        },
        "alerts": [],
        "recommendations": [
            "Consider increasing offer amounts for premium customers",
            "Optimize geofence radius for better targeting",
            "Deploy ML model v2.0 for improved accuracy"
        ]
    }
    
    logger = structlog.get_logger("executive")
    logger.info("executive_summary", **summary)
    
    return summary