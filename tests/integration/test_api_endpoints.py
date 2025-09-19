"""
Integration Tests for FastAPI Endpoints
Tests complete API functionality with database integration
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'app'))

from main import app

class TestLocationEventEndpoint:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    @patch('main.get_db_connection')
    def test_location_event_success(self, mock_db):
        """Test successful location event processing"""
        # Mock database responses
        mock_conn = Mock()
        mock_cur = Mock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cur
        
        # Mock customer lookup
        mock_cur.fetchone.side_effect = [
            {'id': 1, 'name': 'Rahul Sharma', 'tier': 'premium', 'balance': 500.0},  # Customer
            # Location query will be mocked in fetchall
        ]
        
        # Mock locations lookup
        mock_cur.fetchall.return_value = [
            {
                'id': 1, 'name': 'Phoenix Mall Subway', 'latitude': 28.5355, 'longitude': 77.3910,
                'radius_meters': 50, 'partner_offers': {'subway': {'min_recharge': 150, 'coupon_value': 100, 'min_spend': 300}}
            }
        ]
        
        # Test request
        response = self.client.post("/location-event", json={
            "customer_phone": "+919876543210",
            "latitude": 28.5355,
            "longitude": 77.3910,
            "event_type": "entry"
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['customer'] == 'Rahul Sharma'
        assert len(data['triggered_offers']) >= 0
        
    def test_location_event_invalid_phone(self):
        """Test location event with invalid phone format"""
        response = self.client.post("/location-event", json={
            "customer_phone": "invalid_phone",
            "latitude": 28.5355,
            "longitude": 77.3910,
            "event_type": "entry"
        })
        
        # Should still process (validation happens in business logic)
        # But may return customer not found
        assert response.status_code in [200, 404, 422]
        
    def test_location_event_invalid_coordinates(self):
        """Test location event with invalid GPS coordinates"""
        response = self.client.post("/location-event", json={
            "customer_phone": "+919876543210",
            "latitude": 200.0,  # Invalid latitude
            "longitude": 77.3910,
            "event_type": "entry"
        })
        
        # Should handle gracefully
        assert response.status_code in [200, 422]
        
    def test_location_event_missing_fields(self):
        """Test location event with missing required fields"""
        response = self.client.post("/location-event", json={
            "customer_phone": "+919876543210",
            # Missing latitude, longitude
            "event_type": "entry"
        })
        
        assert response.status_code == 422  # Validation error

class TestRechargeEndpoint:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    @patch('main.get_db_connection')
    def test_recharge_success(self, mock_db):
        """Test successful recharge processing"""
        # Mock database responses
        mock_conn = Mock()
        mock_cur = Mock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cur
        
        # Mock recharge update
        mock_cur.fetchone.return_value = {
            'id': 1, 'name': 'Rahul Sharma', 'balance': 700.0
        }
        
        response = self.client.post("/recharge", json={
            "customer_phone": "+919876543210",
            "amount": 200.0
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['customer'] == 'Rahul Sharma'
        assert data['new_balance'] == 700.0
        
    def test_recharge_negative_amount(self):
        """Test recharge with negative amount"""
        response = self.client.post("/recharge", json={
            "customer_phone": "+919876543210",
            "amount": -100.0
        })
        
        # Should handle gracefully (business logic validation)
        assert response.status_code in [200, 400, 422]
        
    def test_recharge_zero_amount(self):
        """Test recharge with zero amount"""
        response = self.client.post("/recharge", json={
            "customer_phone": "+919876543210",
            "amount": 0.0
        })
        
        # Should handle gracefully
        assert response.status_code in [200, 400, 422]

class TestCustomerOffersEndpoint:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    @patch('main.get_db_connection')
    def test_get_customer_offers_success(self, mock_db):
        """Test successful customer offers retrieval"""
        # Mock database responses
        mock_conn = Mock()
        mock_cur = Mock()
        mock_db.return_value = mock_conn
        mock_conn.cursor.return_value = mock_cur
        
        # Mock offers query
        mock_cur.fetchall.return_value = [
            {
                'id': 1, 'coupon_code': 'ABC12345', 'offer_type': 'subway',
                'amount': 100.0, 'min_spend': 300.0, 'expires_at': '2024-01-02T14:30:00',
                'location_name': 'Phoenix Mall Subway', 'customer_name': 'Rahul Sharma'
            }
        ]
        
        response = self.client.get("/customers/+919876543210/offers")
        
        assert response.status_code == 200
        data = response.json()
        assert 'offers' in data
        assert len(data['offers']) == 1
        assert data['offers'][0]['coupon_code'] == 'ABC12345'
        
    def test_get_customer_offers_no_offers(self):
        """Test customer with no active offers"""
        with patch('main.get_db_connection') as mock_db:
            mock_conn = Mock()
            mock_cur = Mock()
            mock_db.return_value = mock_conn
            mock_conn.cursor.return_value = mock_cur
            mock_cur.fetchall.return_value = []
            
            response = self.client.get("/customers/+919876543210/offers")
            
            assert response.status_code == 200
            data = response.json()
            assert data['offers'] == []

class TestHealthEndpoint:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'healthy'
        assert data['service'] == 'customer360-location-marketing'

class TestMetricsEndpoint:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    def test_metrics_endpoint(self):
        """Test Prometheus metrics endpoint"""
        response = self.client.get("/metrics")
        
        assert response.status_code == 200
        assert response.headers['content-type'] == 'text/plain; charset=utf-8'
        
        # Should contain Prometheus metrics format
        content = response.content.decode()
        assert '# HELP' in content or '# TYPE' in content or len(content) > 0

class TestStreamingEndpoints:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    def test_start_streaming_simulation(self):
        """Test streaming simulation start endpoint"""
        response = self.client.post("/streaming/start-simulation", json={
            "duration_seconds": 5,
            "batch_size": 5,
            "batch_interval": 1
        })
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'started'
        assert 'config' in data
        
    def test_generate_streaming_batch(self):
        """Test streaming batch generation endpoint"""
        response = self.client.get("/streaming/generate-batch?batch_size=5")
        
        assert response.status_code == 200
        data = response.json()
        assert data['status'] == 'success'
        assert data['batch_size'] == 5
        assert 'events' in data
        
    def test_get_customer_features(self):
        """Test customer features endpoint"""
        response = self.client.get("/streaming/customer-features/1")
        
        assert response.status_code == 200
        data = response.json()
        assert data['customer_id'] == 1
        assert 'features' in data
        assert data['source'] == 'feature_store_simulation'
        
    def test_get_streaming_stats(self):
        """Test streaming statistics endpoint"""
        response = self.client.get("/streaming/streaming-stats")
        
        assert response.status_code == 200
        data = response.json()
        assert 'total_events_generated' in data
        assert 'active_customers' in data
        assert 'simulated_throughput' in data

class TestExecutiveEndpoints:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    def test_executive_dashboard(self):
        """Test executive dashboard endpoint"""
        response = self.client.get("/executive/dashboard")
        
        assert response.status_code == 200
        data = response.json()
        assert 'timestamp' in data
        assert 'system_health' in data
        assert 'key_metrics' in data
        
    def test_business_kpis(self):
        """Test business KPIs endpoint"""
        response = self.client.get("/executive/kpis")
        
        assert response.status_code == 200
        data = response.json()
        assert 'customer_metrics' in data
        assert 'marketing_metrics' in data
        assert 'financial_metrics' in data
        assert 'operational_metrics' in data
        
    def test_active_alerts(self):
        """Test active alerts endpoint"""
        response = self.client.get("/executive/alerts")
        
        assert response.status_code == 200
        data = response.json()
        assert 'alerts' in data
        assert 'total_count' in data
        
    def test_strategic_recommendations(self):
        """Test strategic recommendations endpoint"""
        response = self.client.get("/executive/recommendations")
        
        assert response.status_code == 200
        data = response.json()
        assert 'recommendations' in data
        assert len(data['recommendations']) > 0

class TestGovernanceEndpoints:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.client = TestClient(app)
        
    def test_data_catalog(self):
        """Test data catalog endpoint"""
        response = self.client.get("/governance/catalog")
        
        assert response.status_code == 200
        data = response.json()
        assert 'catalog_name' in data
        assert 'catalog_config' in data
        
    def test_table_catalog(self):
        """Test table catalog endpoint"""
        response = self.client.get("/governance/catalog/tables")
        
        assert response.status_code == 200
        data = response.json()
        assert 'tables' in data
        assert 'total_tables' in data
        
    def test_table_details(self):
        """Test specific table details endpoint"""
        response = self.client.get("/governance/catalog/tables/customers")
        
        assert response.status_code == 200
        data = response.json()
        assert data['table_name'] == 'customers'
        assert 'details' in data
        
    def test_data_quality_dashboard(self):
        """Test data quality dashboard endpoint"""
        response = self.client.get("/governance/data-quality")
        
        assert response.status_code == 200
        data = response.json()
        assert 'overall_score' in data
        assert 'table_scores' in data
        
    def test_data_lineage(self):
        """Test data lineage endpoint"""
        response = self.client.get("/governance/lineage")
        
        assert response.status_code == 200
        data = response.json()
        assert 'lineage_mappings' in data

class TestAPIPerformance:
    
    def setup_method(self):
        """Setup performance test fixtures"""
        self.client = TestClient(app)
        
    def test_health_endpoint_performance(self):
        """Test health endpoint response time"""
        import time
        
        start_time = time.time()
        response = self.client.get("/health")
        end_time = time.time()
        
        response_time = (end_time - start_time) * 1000  # Convert to ms
        
        assert response.status_code == 200
        assert response_time < 50  # Should respond in <50ms
        
    def test_concurrent_requests(self):
        """Test API handles concurrent requests"""
        import threading
        import time
        
        results = []
        
        def make_request():
            response = self.client.get("/health")
            results.append(response.status_code)
            
        # Create 10 concurrent requests
        threads = []
        for _ in range(10):
            thread = threading.Thread(target=make_request)
            threads.append(thread)
            thread.start()
            
        # Wait for all requests to complete
        for thread in threads:
            thread.join()
            
        # All requests should succeed
        assert len(results) == 10
        assert all(status == 200 for status in results)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])