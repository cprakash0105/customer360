#!/usr/bin/env python3
"""
Customer 360 POC - Log Viewer
Real-time log monitoring and analysis
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, List
import argparse

class LogViewer:
    def __init__(self):
        self.log_dir = "logs"
        self.log_files = {
            "business": "business_events.log",
            "performance": "performance.log", 
            "security": "security_compliance.log",
            "executive": "executive_kpis.log"
        }
    
    def tail_logs(self, log_type: str = "all", lines: int = 50):
        """Tail logs in real-time"""
        print(f"CUSTOMER 360 POC - LOG VIEWER")
        print(f"Monitoring: {log_type} logs")
        print(f"{'='*80}")
        
        if log_type == "all":
            for log_name in self.log_files.keys():
                self.show_recent_logs(log_name, lines // 4)
        else:
            self.show_recent_logs(log_type, lines)
    
    def show_recent_logs(self, log_type: str, lines: int):
        """Show recent log entries"""
        log_file = os.path.join(self.log_dir, self.log_files.get(log_type, "business_events.log"))
        
        if not os.path.exists(log_file):
            print(f"Log file not found: {log_file}")
            return
        
        print(f"\n{'-'*60}")
        print(f"{log_type.upper()} LOGS (Last {lines} entries)")
        print(f"{'-'*60}")
        
        try:
            with open(log_file, 'r') as f:
                all_lines = f.readlines()
                recent_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines
                
                for line in recent_lines:
                    try:
                        log_entry = json.loads(line.strip())
                        self.format_log_entry(log_entry, log_type)
                    except json.JSONDecodeError:
                        print(f"Raw: {line.strip()}")
        
        except Exception as e:
            print(f"Error reading log file: {e}")
    
    def format_log_entry(self, entry: Dict, log_type: str):
        """Format log entry for display"""
        timestamp = entry.get('timestamp', 'Unknown')
        event_type = entry.get('event_type', entry.get('event', 'unknown'))
        
        if log_type == "business":
            self.format_business_log(entry, timestamp, event_type)
        elif log_type == "performance":
            self.format_performance_log(entry, timestamp, event_type)
        elif log_type == "security":
            self.format_security_log(entry, timestamp, event_type)
        elif log_type == "executive":
            self.format_executive_log(entry, timestamp, event_type)
    
    def format_business_log(self, entry: Dict, timestamp: str, event_type: str):
        """Format business event logs"""
        time_str = timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp
        
        if event_type == "customer_event":
            customer_phone = entry.get('customer_phone', 'Unknown')
            tier = entry.get('customer_tier', 'Unknown')
            print(f"[{time_str}] CUSTOMER: {customer_phone} ({tier}) - {entry.get('event_type', 'event')}")
        
        elif event_type == "geofence_entry":
            customer_phone = entry.get('customer_phone', 'Unknown')
            location = entry.get('location_name', 'Unknown')
            distance = entry.get('distance_meters', 0)
            print(f"[{time_str}] GEOFENCE: {customer_phone} entered {location} (distance: {distance}m)")
        
        elif event_type == "personalized_offer":
            customer_phone = entry.get('customer_phone', 'Unknown')
            amount = entry.get('offer_amount', 0)
            partner = entry.get('offer_type', 'Unknown')
            ml_score = entry.get('ml_propensity_score', 0)
            print(f"[{time_str}] OFFER: {customer_phone} -> Rs.{amount} {partner} coupon (ML: {ml_score:.2f})")
        
        elif event_type == "coupon_delivery":
            phone = entry.get('recipient_phone', 'Unknown')
            status = entry.get('delivery_status', 'Unknown')
            code = entry.get('coupon_code', 'Unknown')
            print(f"[{time_str}] SMS: {phone} -> {code} ({status})")
        
        elif event_type == "payment_transaction":
            customer_phone = entry.get('customer_phone', 'Unknown')
            amount = entry.get('recharge_amount', 0)
            balance = entry.get('new_balance', 0)
            print(f"[{time_str}] RECHARGE: {customer_phone} +Rs.{amount} (Balance: Rs.{balance})")
        
        else:
            print(f"[{time_str}] {event_type.upper()}: {entry}")
    
    def format_performance_log(self, entry: Dict, timestamp: str, event_type: str):
        """Format performance logs"""
        time_str = timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp
        
        if "api_performance" in str(entry):
            endpoint = entry.get('endpoint', 'Unknown')
            duration = entry.get('duration_ms', 0)
            status = entry.get('status_code', 0)
            tier = entry.get('performance_tier', 'unknown')
            print(f"[{time_str}] API: {endpoint} -> {duration}ms ({status}) [{tier}]")
        
        elif "ml_performance" in str(entry):
            model = entry.get('model_name', 'Unknown')
            duration = entry.get('inference_time_ms', 0)
            sla_met = entry.get('performance_sla_met', False)
            print(f"[{time_str}] ML: {model} -> {duration}ms (SLA: {'✓' if sla_met else '✗'})")
        
        else:
            print(f"[{time_str}] PERF: {entry}")
    
    def format_security_log(self, entry: Dict, timestamp: str, event_type: str):
        """Format security/compliance logs"""
        time_str = timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp
        
        if event_type == "data_access":
            user = entry.get('accessing_user', 'Unknown')
            table = entry.get('table_name', 'Unknown')
            columns = entry.get('pii_columns', [])
            purpose = entry.get('access_purpose', 'Unknown')
            print(f"[{time_str}] PII ACCESS: {user} -> {table}.{columns} ({purpose})")
        
        elif event_type == "quality_validation":
            table = entry.get('table_name', 'Unknown')
            score = entry.get('quality_score_percent', 0)
            status = entry.get('compliance_status', 'Unknown')
            print(f"[{time_str}] QUALITY: {table} -> {score}% ({status})")
        
        else:
            print(f"[{time_str}] SECURITY: {entry}")
    
    def format_executive_log(self, entry: Dict, timestamp: str, event_type: str):
        """Format executive KPI logs"""
        time_str = timestamp.split('T')[1][:8] if 'T' in timestamp else timestamp
        
        if event_type == "business_kpi":
            kpi_name = entry.get('kpi_name', 'Unknown')
            value = entry.get('kpi_value', 0)
            target = entry.get('kpi_target')
            met = entry.get('target_met')
            target_str = f" (Target: {target}, {'✓' if met else '✗'})" if target else ""
            print(f"[{time_str}] KPI: {kpi_name} = {value}{target_str}")
        
        elif event_type == "revenue_impact":
            event = entry.get('event_type', 'Unknown')
            amount = entry.get('revenue_amount', 0)
            segment = entry.get('customer_segment', 'Unknown')
            print(f"[{time_str}] REVENUE: {event} -> Rs.{amount} ({segment})")
        
        else:
            print(f"[{time_str}] EXECUTIVE: {entry}")
    
    def analyze_logs(self):
        """Analyze logs and show summary"""
        print(f"CUSTOMER 360 POC - LOG ANALYSIS")
        print(f"{'='*80}")
        
        stats = {
            "total_events": 0,
            "customers_active": set(),
            "offers_generated": 0,
            "sms_sent": 0,
            "revenue_total": 0,
            "avg_api_response": 0,
            "ml_predictions": 0
        }
        
        # Analyze business events
        business_file = os.path.join(self.log_dir, "business_events.log")
        if os.path.exists(business_file):
            with open(business_file, 'r') as f:
                for line in f:
                    try:
                        entry = json.loads(line.strip())
                        stats["total_events"] += 1
                        
                        if entry.get('customer_phone'):
                            stats["customers_active"].add(entry.get('customer_phone'))
                        
                        if entry.get('event_type') == 'personalized_offer':
                            stats["offers_generated"] += 1
                        
                        if entry.get('event_type') == 'coupon_delivery':
                            stats["sms_sent"] += 1
                        
                        if entry.get('event_type') == 'payment_transaction':
                            stats["revenue_total"] += entry.get('recharge_amount', 0)
                        
                        if 'ml_prediction' in str(entry):
                            stats["ml_predictions"] += 1
                    
                    except json.JSONDecodeError:
                        continue
        
        # Display summary
        print(f"Business Summary:")
        print(f"  • Total Events: {stats['total_events']}")
        print(f"  • Active Customers: {len(stats['customers_active'])}")
        print(f"  • Offers Generated: {stats['offers_generated']}")
        print(f"  • SMS Sent: {stats['sms_sent']}")
        print(f"  • Total Revenue: Rs.{stats['revenue_total']}")
        print(f"  • ML Predictions: {stats['ml_predictions']}")
        
        if stats['customers_active']:
            print(f"\nActive Customer Phones:")
            for phone in sorted(stats['customers_active']):
                print(f"  • {phone}")

def main():
    parser = argparse.ArgumentParser(description='Customer 360 Log Viewer')
    parser.add_argument('--type', choices=['business', 'performance', 'security', 'executive', 'all'], 
                       default='all', help='Log type to view')
    parser.add_argument('--lines', type=int, default=50, help='Number of lines to show')
    parser.add_argument('--analyze', action='store_true', help='Analyze logs and show summary')
    
    args = parser.parse_args()
    
    viewer = LogViewer()
    
    if args.analyze:
        viewer.analyze_logs()
    else:
        viewer.tail_logs(args.type, args.lines)

if __name__ == "__main__":
    main()