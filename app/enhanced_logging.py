#!/usr/bin/env python3
"""
Enhanced Logging System for Customer 360 POC
Comprehensive structured logging with business context
"""

import logging
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
from functools import wraps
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

class BusinessLogger:
    def __init__(self):
        self.logger = structlog.get_logger("customer360.business")
        
    def log_customer_event(self, event_type: str, customer: Dict, **kwargs):
        """Log customer-related events"""
        self.logger.info(
            "customer_event",
            event_type=event_type,
            customer_id=customer.get('id'),
            customer_phone=customer.get('phone'),
            customer_tier=customer.get('tier'),
            customer_balance=customer.get('balance'),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_location_event(self, customer: Dict, location: Dict, distance: float, **kwargs):
        """Log geofence entry events"""
        self.logger.info(
            "geofence_entry",
            event_type="location_trigger",
            customer_id=customer.get('id'),
            customer_phone=customer.get('phone'),
            location_id=location.get('id'),
            location_name=location.get('name'),
            distance_meters=distance,
            geofence_radius=location.get('radius_meters'),
            triggered=distance <= location.get('radius_meters', 100),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_ml_prediction(self, customer: Dict, location: Dict, prediction: Dict, **kwargs):
        """Log ML model predictions"""
        self.logger.info(
            "ml_prediction",
            event_type="propensity_scoring",
            customer_id=customer.get('id'),
            customer_tier=customer.get('tier'),
            location_name=location.get('name') if location else 'unknown',
            propensity_score=prediction.get('propensity_score'),
            model_version=prediction.get('model_version', '1.0.0'),
            prediction_time_ms=prediction.get('inference_time_ms'),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_offer_generated(self, customer: Dict, offer: Dict, ml_score: float, **kwargs):
        """Log offer generation events"""
        self.logger.info(
            "offer_generated",
            event_type="personalized_offer",
            customer_id=customer.get('id'),
            customer_phone=customer.get('phone'),
            customer_tier=customer.get('tier'),
            offer_type=offer.get('partner'),
            offer_amount=offer.get('coupon_value'),
            min_spend=offer.get('min_spend'),
            ml_propensity_score=ml_score,
            location_name=offer.get('location_name'),
            coupon_code=offer.get('coupon_code'),
            expires_at=offer.get('expires_at'),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_sms_delivery(self, phone: str, status: str, coupon_data: Dict, **kwargs):
        """Log SMS delivery events"""
        self.logger.info(
            "sms_delivery",
            event_type="coupon_delivery",
            recipient_phone=phone,
            delivery_status=status,
            coupon_code=coupon_data.get('coupon_code'),
            coupon_amount=coupon_data.get('amount'),
            partner=coupon_data.get('partner'),
            delivery_method="sms",
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_recharge_processed(self, customer: Dict, amount: float, new_balance: float, **kwargs):
        """Log recharge events"""
        self.logger.info(
            "recharge_processed",
            event_type="payment_transaction",
            customer_id=customer.get('id'),
            customer_phone=customer.get('phone'),
            recharge_amount=amount,
            previous_balance=new_balance - amount,
            new_balance=new_balance,
            payment_method=kwargs.get('payment_method', 'unknown'),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )

class PerformanceLogger:
    def __init__(self):
        self.logger = structlog.get_logger("customer360.performance")
    
    def log_api_performance(self, endpoint: str, method: str, duration: float, 
                          status_code: int, **kwargs):
        """Log API performance metrics"""
        self.logger.info(
            "api_performance",
            endpoint=endpoint,
            http_method=method,
            duration_ms=round(duration * 1000, 2),
            status_code=status_code,
            performance_tier=self._get_performance_tier(duration),
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def _get_performance_tier(self, duration: float) -> str:
        """Categorize performance"""
        if duration < 0.1:
            return "excellent"
        elif duration < 0.5:
            return "good"
        elif duration < 1.0:
            return "acceptable"
        else:
            return "slow"
    
    def log_ml_performance(self, model_name: str, inference_time: float, 
                          input_features: int, **kwargs):
        """Log ML model performance"""
        self.logger.info(
            "ml_performance",
            model_name=model_name,
            inference_time_ms=round(inference_time * 1000, 2),
            input_features_count=input_features,
            performance_sla_met=inference_time < 0.02,  # 20ms SLA
            timestamp=datetime.now().isoformat(),
            **kwargs
        )

class SecurityLogger:
    def __init__(self):
        self.logger = structlog.get_logger("customer360.security")
    
    def log_pii_access(self, user: str, table: str, columns: list, purpose: str, **kwargs):
        """Log PII data access for compliance"""
        self.logger.info(
            "pii_access",
            event_type="data_access",
            accessing_user=user,
            table_name=table,
            pii_columns=columns,
            access_purpose=purpose,
            compliance_framework="GDPR",
            timestamp=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_data_quality_check(self, table: str, rules_passed: int, rules_failed: int, 
                              quality_score: float, **kwargs):
        """Log data quality validation"""
        self.logger.info(
            "data_quality",
            event_type="quality_validation",
            table_name=table,
            rules_passed=rules_passed,
            rules_failed=rules_failed,
            quality_score_percent=quality_score,
            compliance_status="PASS" if quality_score > 90 else "FAIL",
            timestamp=datetime.now().isoformat(),
            **kwargs
        )

class ExecutiveLogger:
    def __init__(self):
        self.logger = structlog.get_logger("customer360.executive")
    
    def log_business_kpi(self, kpi_name: str, value: Any, target: Any = None, **kwargs):
        """Log executive KPIs"""
        self.logger.info(
            "business_kpi",
            kpi_name=kpi_name,
            kpi_value=value,
            kpi_target=target,
            target_met=value >= target if target else None,
            measurement_time=datetime.now().isoformat(),
            **kwargs
        )
    
    def log_revenue_impact(self, event_type: str, revenue_amount: float, 
                          customer_segment: str, **kwargs):
        """Log revenue-generating events"""
        self.logger.info(
            "revenue_impact",
            event_type=event_type,
            revenue_amount=revenue_amount,
            customer_segment=customer_segment,
            currency="INR",
            timestamp=datetime.now().isoformat(),
            **kwargs
        )

def log_function_execution(logger_type: str = "business"):
    """Decorator to log function execution"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            logger = structlog.get_logger(f"customer360.{logger_type}")
            start_time = time.time()
            
            logger.info(
                "function_start",
                function_name=func.__name__,
                args_count=len(args),
                kwargs_keys=list(kwargs.keys()),
                timestamp=datetime.now().isoformat()
            )
            
            try:
                result = func(*args, **kwargs)
                execution_time = time.time() - start_time
                
                logger.info(
                    "function_success",
                    function_name=func.__name__,
                    execution_time_ms=round(execution_time * 1000, 2),
                    timestamp=datetime.now().isoformat()
                )
                
                return result
                
            except Exception as e:
                execution_time = time.time() - start_time
                
                logger.error(
                    "function_error",
                    function_name=func.__name__,
                    error_type=type(e).__name__,
                    error_message=str(e),
                    execution_time_ms=round(execution_time * 1000, 2),
                    timestamp=datetime.now().isoformat()
                )
                raise
        
        return wrapper
    return decorator

# Global logger instances
business_logger = BusinessLogger()
performance_logger = PerformanceLogger()
security_logger = SecurityLogger()
executive_logger = ExecutiveLogger()

# Configure file handlers for different log types
def setup_file_logging():
    """Setup file-based logging"""
    import os
    
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    # Business events log
    business_handler = logging.FileHandler(f"{log_dir}/business_events.log")
    business_handler.setFormatter(logging.Formatter('%(message)s'))
    
    # Performance log
    performance_handler = logging.FileHandler(f"{log_dir}/performance.log")
    performance_handler.setFormatter(logging.Formatter('%(message)s'))
    
    # Security/compliance log
    security_handler = logging.FileHandler(f"{log_dir}/security_compliance.log")
    security_handler.setFormatter(logging.Formatter('%(message)s'))
    
    # Executive KPIs log
    executive_handler = logging.FileHandler(f"{log_dir}/executive_kpis.log")
    executive_handler.setFormatter(logging.Formatter('%(message)s'))
    
    # Add handlers to respective loggers
    logging.getLogger("customer360.business").addHandler(business_handler)
    logging.getLogger("customer360.performance").addHandler(performance_handler)
    logging.getLogger("customer360.security").addHandler(security_handler)
    logging.getLogger("customer360.executive").addHandler(executive_handler)
    
    # Set log levels
    logging.getLogger("customer360.business").setLevel(logging.INFO)
    logging.getLogger("customer360.performance").setLevel(logging.INFO)
    logging.getLogger("customer360.security").setLevel(logging.INFO)
    logging.getLogger("customer360.executive").setLevel(logging.INFO)

# Initialize file logging
setup_file_logging()