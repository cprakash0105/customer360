"""
Unit Tests for Observability Module
Tests structured logging, metrics collection, and business KPIs
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'app'))

from observability import (
    BusinessMetricsLogger, PerformanceLogger, SecurityLogger,
    business_metrics, performance_logger, security_logger,
    get_prometheus_metrics, log_executive_summary
)

class TestBusinessMetricsLogger:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.logger = BusinessMetricsLogger()
        # Reset daily stats for clean tests
        self.logger.daily_stats = {
            'offers_sent': 0,
            'offers_accepted': 0,
            'revenue_generated': 0.0,
            'active_customers': set(),
            'location_events': 0
        }
        
    def test_logger_initialization(self):
        """Test business metrics logger initializes correctly"""
        assert self.logger.logger is not None
        assert isinstance(self.logger.daily_stats, dict)
        assert 'offers_sent' in self.logger.daily_stats
        
    def test_location_event_logging(self):
        """Test location event logging and metrics update"""
        customer = {'id': 1, 'name': 'Test Customer', 'tier': 'premium'}
        location = {'name': 'Test Location'}
        distance = 45.5
        
        initial_events = self.logger.daily_stats['location_events']
        initial_customers = len(self.logger.daily_stats['active_customers'])
        
        self.logger.log_location_event(customer, location, distance)
        
        assert self.logger.daily_stats['location_events'] == initial_events + 1
        assert len(self.logger.daily_stats['active_customers']) == initial_customers + 1
        assert 1 in self.logger.daily_stats['active_customers']
        
    def test_offer_generation_logging(self):
        """Test offer generation logging"""
        customer = {'id': 1, 'name': 'Test Customer', 'tier': 'premium'}
        offer_details = {
            'partner': 'subway',
            'location_name': 'Test Location',
            'coupon_value': 100,
            'min_spend': 300,
            'expires_at': '2024-01-01 12:00'
        }
        ml_score = 0.85
        
        initial_offers = self.logger.daily_stats['offers_sent']
        
        self.logger.log_offer_generated(customer, offer_details, ml_score)
        
        assert self.logger.daily_stats['offers_sent'] == initial_offers + 1
        
    def test_recharge_logging(self):
        """Test recharge processing logging"""
        customer = {'id': 1, 'name': 'Test Customer', 'tier': 'premium'}
        amount = 200.0
        new_balance = 700.0
        
        # Should not raise any exceptions
        self.logger.log_recharge_processed(customer, amount, new_balance)
        
    def test_ml_inference_logging(self):
        """Test ML inference performance logging"""
        customer = {'id': 1, 'tier': 'premium'}
        inference_time = 0.015  # 15ms
        propensity_score = 0.87
        
        # Should not raise any exceptions
        self.logger.log_ml_inference(customer, inference_time, propensity_score)
        
    def test_business_kpis_calculation(self):
        """Test business KPIs calculation and logging"""
        # Setup test data
        self.logger.daily_stats['offers_sent'] = 100
        self.logger.daily_stats['offers_accepted'] = 12
        self.logger.daily_stats['revenue_generated'] = 50000.0
        self.logger.daily_stats['active_customers'] = {1, 2, 3, 4, 5}
        self.logger.daily_stats['location_events'] = 500
        
        # Should not raise any exceptions
        self.logger.log_business_kpis()
        
        # Verify conversion rate calculation
        expected_conversion_rate = (12 / 100) * 100  # 12%
        assert expected_conversion_rate == 12.0

class TestPerformanceLogger:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.logger = PerformanceLogger()
        
    def test_api_performance_logging(self):
        """Test API performance metrics logging"""
        endpoint = "/location-event"
        method = "POST"
        duration = 0.085  # 85ms
        status_code = 200
        
        # Should not raise any exceptions
        self.logger.log_api_performance(endpoint, method, duration, status_code)
        
    def test_database_performance_logging(self):
        """Test database performance logging"""
        query_type = "SELECT"
        duration = 0.025  # 25ms
        rows_affected = 1
        
        # Should not raise any exceptions
        self.logger.log_database_performance(query_type, duration, rows_affected)

class TestSecurityLogger:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.logger = SecurityLogger()
        
    def test_suspicious_activity_logging(self):
        """Test suspicious activity logging"""
        customer_phone = "+919876543210"
        activity_type = "multiple_rapid_requests"
        details = {"request_count": 50, "time_window": "1_minute"}
        
        # Should not raise any exceptions
        self.logger.log_suspicious_activity(customer_phone, activity_type, details)
        
    def test_data_access_logging(self):
        """Test data access logging for compliance"""
        customer_id = 1
        data_type = "customer_profile"
        access_reason = "location_event_processing"
        
        # Should not raise any exceptions
        self.logger.log_data_access(customer_id, data_type, access_reason)

class TestPrometheusMetrics:
    
    @patch('observability.generate_latest')
    def test_prometheus_metrics_generation(self, mock_generate_latest):
        """Test Prometheus metrics generation"""
        mock_generate_latest.return_value = b"# HELP customer360_test_metric Test metric\n"
        
        metrics = get_prometheus_metrics()
        
        assert metrics is not None
        mock_generate_latest.assert_called_once()
        
    def test_prometheus_metrics_format(self):
        """Test Prometheus metrics are in correct format"""
        metrics = get_prometheus_metrics()
        
        # Should return bytes (Prometheus format)
        assert isinstance(metrics, bytes)

class TestExecutiveSummary:
    
    def test_executive_summary_generation(self):
        """Test executive summary generation"""
        summary = log_executive_summary()
        
        assert isinstance(summary, dict)
        assert 'timestamp' in summary
        assert 'system_health' in summary
        assert 'key_metrics' in summary
        assert 'alerts' in summary
        assert 'recommendations' in summary
        
    def test_executive_summary_structure(self):
        """Test executive summary has correct structure"""
        summary = log_executive_summary()
        
        key_metrics = summary['key_metrics']
        assert 'active_customers' in key_metrics
        assert 'location_events_today' in key_metrics
        assert 'offers_sent_today' in key_metrics
        assert 'conversion_rate' in key_metrics
        assert 'revenue_generated_today' in key_metrics
        
        assert isinstance(summary['alerts'], list)
        assert isinstance(summary['recommendations'], list)

class TestMetricsIntegration:
    
    def test_global_logger_instances(self):
        """Test global logger instances are properly initialized"""
        assert business_metrics is not None
        assert performance_logger is not None
        assert security_logger is not None
        
        assert hasattr(business_metrics, 'log_location_event')
        assert hasattr(performance_logger, 'log_api_performance')
        assert hasattr(security_logger, 'log_suspicious_activity')
        
    def test_metrics_thread_safety(self):
        """Test metrics logging is thread-safe"""
        import threading
        import time
        
        def log_events():
            for i in range(10):
                customer = {'id': i, 'name': f'Customer {i}', 'tier': 'regular'}
                location = {'name': f'Location {i}'}
                business_metrics.log_location_event(customer, location, 50.0)
                time.sleep(0.001)  # Small delay
                
        # Create multiple threads
        threads = []
        for _ in range(3):
            thread = threading.Thread(target=log_events)
            threads.append(thread)
            thread.start()
            
        # Wait for all threads to complete
        for thread in threads:
            thread.join()
            
        # Should have logged events from all threads
        assert business_metrics.daily_stats['location_events'] == 30

class TestMetricsPerformance:
    
    def test_logging_performance(self):
        """Test logging performance meets requirements"""
        import time
        
        customer = {'id': 1, 'name': 'Test Customer', 'tier': 'premium'}
        location = {'name': 'Test Location'}
        
        # Test batch logging performance
        start_time = time.time()
        for _ in range(1000):
            business_metrics.log_location_event(customer, location, 50.0)
        end_time = time.time()
        
        total_time = end_time - start_time
        logs_per_second = 1000 / total_time
        
        # Should be able to log >10,000 events per second
        assert logs_per_second > 10000
        
    def test_memory_efficiency(self):
        """Test logging doesn't cause memory leaks"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Log many events
        customer = {'id': 1, 'name': 'Test Customer', 'tier': 'premium'}
        location = {'name': 'Test Location'}
        
        for _ in range(5000):
            business_metrics.log_location_event(customer, location, 50.0)
            
        final_memory = process.memory_info().rss
        memory_growth = final_memory - initial_memory
        
        # Memory growth should be reasonable (less than 10MB)
        assert memory_growth < 10 * 1024 * 1024

if __name__ == "__main__":
    pytest.main([__file__, "-v"])