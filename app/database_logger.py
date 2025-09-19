#!/usr/bin/env python3
"""
Database Logger for Customer 360 POC
Persists logs to PostgreSQL for analytics
"""

import psycopg2
from psycopg2.extras import RealDictCursor
import json
import os
from datetime import datetime
from typing import Dict, Any

class DatabaseLogger:
    def __init__(self):
        self.db_config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "database": os.getenv("DB_NAME", "customer360"),
            "user": os.getenv("DB_USER", "postgres"), 
            "password": os.getenv("DB_PASSWORD", "postgres"),
            "port": int(os.getenv("DB_PORT", "5432"))
        }
        self.init_log_tables()
    
    def get_connection(self):
        return psycopg2.connect(**self.db_config, cursor_factory=RealDictCursor)
    
    def init_log_tables(self):
        """Initialize log tables in PostgreSQL"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            # Business events log table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS business_events_log (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    event_type VARCHAR(100),
                    customer_phone VARCHAR(20),
                    customer_tier VARCHAR(20),
                    location_name VARCHAR(200),
                    event_data JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Performance log table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS performance_log (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    metric_type VARCHAR(100),
                    endpoint VARCHAR(200),
                    duration_ms DECIMAL(10,2),
                    status_code INTEGER,
                    performance_data JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Executive KPIs table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS executive_kpis (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    kpi_name VARCHAR(100),
                    kpi_value DECIMAL(15,2),
                    kpi_target DECIMAL(15,2),
                    customer_segment VARCHAR(50),
                    kpi_data JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Security/compliance log table
            cur.execute("""
                CREATE TABLE IF NOT EXISTS security_log (
                    id SERIAL PRIMARY KEY,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    event_type VARCHAR(100),
                    user_id VARCHAR(100),
                    table_name VARCHAR(100),
                    pii_columns TEXT[],
                    access_purpose VARCHAR(200),
                    compliance_data JSONB,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            conn.commit()
            cur.close()
            conn.close()
            print("Database log tables initialized")
            
        except Exception as e:
            print(f"Error initializing log tables: {e}")
    
    def log_business_event(self, event_type: str, customer_phone: str = None, 
                          customer_tier: str = None, location_name: str = None, 
                          event_data: Dict = None):
        """Log business event to database"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO business_events_log 
                (event_type, customer_phone, customer_tier, location_name, event_data)
                VALUES (%s, %s, %s, %s, %s)
            """, (event_type, customer_phone, customer_tier, location_name, 
                  json.dumps(event_data) if event_data else None))
            
            conn.commit()
            cur.close()
            conn.close()
            
        except Exception as e:
            print(f"Error logging business event: {e}")
    
    def log_performance_metric(self, metric_type: str, endpoint: str = None, 
                              duration_ms: float = None, status_code: int = None,
                              performance_data: Dict = None):
        """Log performance metric to database"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO performance_log 
                (metric_type, endpoint, duration_ms, status_code, performance_data)
                VALUES (%s, %s, %s, %s, %s)
            """, (metric_type, endpoint, duration_ms, status_code,
                  json.dumps(performance_data) if performance_data else None))
            
            conn.commit()
            cur.close()
            conn.close()
            
        except Exception as e:
            print(f"Error logging performance metric: {e}")
    
    def log_executive_kpi(self, kpi_name: str, kpi_value: float, kpi_target: float = None,
                         customer_segment: str = None, kpi_data: Dict = None):
        """Log executive KPI to database"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            cur.execute("""
                INSERT INTO executive_kpis 
                (kpi_name, kpi_value, kpi_target, customer_segment, kpi_data)
                VALUES (%s, %s, %s, %s, %s)
            """, (kpi_name, kpi_value, kpi_target, customer_segment,
                  json.dumps(kpi_data) if kpi_data else None))
            
            conn.commit()
            cur.close()
            conn.close()
            
        except Exception as e:
            print(f"Error logging executive KPI: {e}")
    
    def get_business_analytics(self, hours: int = 24) -> Dict:
        """Get business analytics from logs"""
        try:
            conn = self.get_connection()
            cur = conn.cursor()
            
            # Get event counts by type
            cur.execute("""
                SELECT event_type, COUNT(*) as count
                FROM business_events_log 
                WHERE timestamp >= NOW() - INTERVAL '%s hours'
                GROUP BY event_type
                ORDER BY count DESC
            """, (hours,))
            
            event_counts = dict(cur.fetchall())
            
            # Get customer activity
            cur.execute("""
                SELECT COUNT(DISTINCT customer_phone) as active_customers
                FROM business_events_log 
                WHERE timestamp >= NOW() - INTERVAL '%s hours'
                AND customer_phone IS NOT NULL
            """, (hours,))
            
            active_customers = cur.fetchone()['active_customers']
            
            # Get performance summary
            cur.execute("""
                SELECT AVG(duration_ms) as avg_response_time,
                       MAX(duration_ms) as max_response_time,
                       COUNT(*) as total_requests
                FROM performance_log 
                WHERE timestamp >= NOW() - INTERVAL '%s hours'
            """, (hours,))
            
            performance = cur.fetchone()
            
            cur.close()
            conn.close()
            
            return {
                "event_counts": event_counts,
                "active_customers": active_customers,
                "avg_response_time_ms": float(performance['avg_response_time'] or 0),
                "max_response_time_ms": float(performance['max_response_time'] or 0),
                "total_requests": performance['total_requests'],
                "analysis_period_hours": hours
            }
            
        except Exception as e:
            print(f"Error getting analytics: {e}")
            return {}

# Global database logger instance
db_logger = DatabaseLogger()