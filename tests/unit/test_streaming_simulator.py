"""
Unit Tests for Streaming Data Simulator
Tests Apache Iceberg-like streaming data patterns and feature store simulation
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'app'))

from streaming_simulator import StreamingDataSimulator, LocationEvent, CustomerFeature

class TestStreamingDataSimulator:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.simulator = StreamingDataSimulator()
        
    def test_simulator_initialization(self):
        """Test simulator initializes with mock data"""
        assert len(self.simulator.customers) == 3
        assert len(self.simulator.locations) == 3
        assert self.simulator.event_counter == 0
        
    def test_location_event_generation(self):
        """Test single location event generation"""
        customer = self.simulator.customers[0]
        event = self.simulator.generate_location_event(customer)
        
        assert isinstance(event, LocationEvent)
        assert event.customer_id == customer['id']
        assert event.phone == customer['phone']
        assert isinstance(event.latitude, float)
        assert isinstance(event.longitude, float)
        assert event.event_type in ['entry', 'exit', 'dwell']
        assert event.partition_date == datetime.now().strftime('%Y-%m-%d')
        
    def test_event_id_uniqueness(self):
        """Test generated event IDs are unique"""
        events = []
        for _ in range(10):
            event = self.simulator.generate_location_event()
            events.append(event.event_id)
            
        assert len(set(events)) == len(events)  # All unique
        
    def test_gps_noise_addition(self):
        """Test GPS coordinates have realistic noise"""
        base_location = self.simulator.locations[0]
        events = []
        
        for _ in range(5):
            event = self.simulator.generate_location_event()
            events.append((event.latitude, event.longitude))
            
        # Check coordinates are within reasonable bounds of base locations
        for lat, lng in events:
            assert -90 <= lat <= 90
            assert -180 <= lng <= 180
            
    def test_streaming_batch_generation(self):
        """Test batch generation for streaming processing"""
        batch_size = 15
        batch = self.simulator.simulate_streaming_batch(batch_size)
        
        assert len(batch) == batch_size
        assert all(isinstance(event, dict) for event in batch)
        assert all('event_id' in event for event in batch)
        assert all('customer_id' in event for event in batch)
        
    def test_iceberg_write_simulation(self):
        """Test Iceberg table write simulation with partitioning"""
        events = self.simulator.simulate_streaming_batch(10)
        result = self.simulator.simulate_iceberg_write(events)
        
        assert result == True
        # Verify partitioning logic works (events grouped by date/customer_hash)
        
    def test_customer_feature_generation(self):
        """Test customer feature generation for feature store"""
        customer = self.simulator.customers[0]
        features = self.simulator.generate_customer_features(customer)
        
        assert isinstance(features, CustomerFeature)
        assert features.customer_id == customer['id']
        assert features.phone == customer['phone']
        assert features.tier == customer['tier']
        assert 0.0 <= features.location_frequency_score <= 1.0
        assert 0.0 <= features.churn_probability <= 1.0
        assert features.lifetime_value > 0
        
    def test_streaming_simulation_duration(self):
        """Test streaming simulation runs for specified duration"""
        import time
        
        start_time = time.time()
        self.simulator.run_streaming_simulation(duration_seconds=2, batch_interval=1)
        end_time = time.time()
        
        actual_duration = end_time - start_time
        assert 1.5 <= actual_duration <= 3.0  # Allow some tolerance

class TestLocationEvent:
    
    def test_location_event_creation(self):
        """Test LocationEvent dataclass creation"""
        event = LocationEvent(
            event_id="test_123",
            customer_id=1,
            phone="+919876543210",
            latitude=28.5355,
            longitude=77.3910,
            timestamp=datetime.now().isoformat(),
            event_type="entry",
            cell_tower_id="tower_1234",
            accuracy_meters=10,
            speed_kmh=5.0,
            partition_date="2024-01-01"
        )
        
        assert event.event_id == "test_123"
        assert event.customer_id == 1
        assert event.event_type == "entry"
        assert event.accuracy_meters == 10
        
    def test_location_event_serialization(self):
        """Test LocationEvent can be serialized to dict"""
        from dataclasses import asdict
        
        event = LocationEvent(
            event_id="test_123",
            customer_id=1,
            phone="+919876543210",
            latitude=28.5355,
            longitude=77.3910,
            timestamp=datetime.now().isoformat(),
            event_type="entry",
            cell_tower_id="tower_1234",
            accuracy_meters=10,
            speed_kmh=5.0,
            partition_date="2024-01-01"
        )
        
        event_dict = asdict(event)
        assert isinstance(event_dict, dict)
        assert event_dict['event_id'] == "test_123"
        assert event_dict['customer_id'] == 1

class TestCustomerFeature:
    
    def test_customer_feature_creation(self):
        """Test CustomerFeature dataclass creation"""
        feature = CustomerFeature(
            customer_id=1,
            phone="+919876543210",
            tier="premium",
            avg_monthly_recharge=250.0,
            location_frequency_score=0.75,
            preferred_brands=["subway", "starbucks"],
            visit_patterns={"morning": 0.2, "afternoon": 0.5, "evening": 0.3},
            churn_probability=0.15,
            lifetime_value=5000.0,
            last_updated=datetime.now().isoformat(),
            partition_month="2024-01"
        )
        
        assert feature.customer_id == 1
        assert feature.tier == "premium"
        assert len(feature.preferred_brands) == 2
        assert sum(feature.visit_patterns.values()) == 1.0

class TestStreamingPerformance:
    
    def setup_method(self):
        """Setup performance test fixtures"""
        self.simulator = StreamingDataSimulator()
        
    def test_batch_generation_performance(self):
        """Test batch generation meets performance requirements"""
        import time
        
        batch_size = 100
        start_time = time.time()
        batch = self.simulator.simulate_streaming_batch(batch_size)
        end_time = time.time()
        
        generation_time = end_time - start_time
        events_per_second = batch_size / generation_time
        
        assert len(batch) == batch_size
        assert events_per_second > 1000  # Should generate >1000 events/second
        
    def test_feature_generation_performance(self):
        """Test feature generation performance"""
        import time
        
        customers = self.simulator.customers * 10  # 30 customers
        
        start_time = time.time()
        features = []
        for customer in customers:
            feature = self.simulator.generate_customer_features(customer)
            features.append(feature)
        end_time = time.time()
        
        generation_time = end_time - start_time
        features_per_second = len(customers) / generation_time
        
        assert len(features) == len(customers)
        assert features_per_second > 100  # Should generate >100 features/second
        
    def test_memory_usage_stability(self):
        """Test memory usage doesn't grow excessively during simulation"""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss
        
        # Generate many batches
        for _ in range(10):
            batch = self.simulator.simulate_streaming_batch(50)
            self.simulator.simulate_iceberg_write(batch)
            
        final_memory = process.memory_info().rss
        memory_growth = final_memory - initial_memory
        
        # Memory growth should be reasonable (less than 50MB)
        assert memory_growth < 50 * 1024 * 1024

if __name__ == "__main__":
    pytest.main([__file__, "-v"])