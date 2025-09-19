"""
Streaming Data Simulator for Customer 360 POC
Simulates Apache Iceberg-like streaming data patterns
"""

import json
import time
import random
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

@dataclass
class LocationEvent:
    event_id: str
    customer_id: int
    phone: str
    latitude: float
    longitude: float
    timestamp: str
    event_type: str
    cell_tower_id: str
    accuracy_meters: int
    speed_kmh: float
    partition_date: str

@dataclass
class CustomerFeature:
    customer_id: int
    phone: str
    tier: str
    avg_monthly_recharge: float
    location_frequency_score: float
    preferred_brands: List[str]
    visit_patterns: Dict[str, float]
    churn_probability: float
    lifetime_value: float
    last_updated: str
    partition_month: str

class StreamingDataSimulator:
    def __init__(self):
        self.customers = self._load_mock_customers()
        self.locations = self._load_mock_locations()
        self.event_counter = 0
    
    def _load_mock_customers(self):
        """Load mock customer data"""
        return [
            {
                'id': 1, 'phone': '+919876543210', 'name': 'Rahul Sharma',
                'tier': 'premium', 'balance': 500.0
            },
            {
                'id': 2, 'phone': '+919876543211', 'name': 'Priya Singh',
                'tier': 'regular', 'balance': 200.0
            },
            {
                'id': 3, 'phone': '+919876543212', 'name': 'Amit Kumar',
                'tier': 'premium', 'balance': 800.0
            }
        ]
    
    def _load_mock_locations(self):
        """Load mock location data"""
        return [
            {'lat': 28.5355, 'lng': 77.3910, 'name': 'Phoenix Mall Subway'},
            {'lat': 28.4595, 'lng': 77.0266, 'name': 'DLF Mall Starbucks'},
            {'lat': 28.4983, 'lng': 77.0919, 'name': 'Select City Walk KFC'}
        ]
    
    def generate_location_event(self, customer=None) -> LocationEvent:
        """Generate a single location event (simulating Kafka message)"""
        if not customer:
            customer = random.choice(self.customers)
        
        location = random.choice(self.locations)
        
        # Add some GPS noise
        lat_noise = random.uniform(-0.001, 0.001)
        lng_noise = random.uniform(-0.001, 0.001)
        
        self.event_counter += 1
        
        event = LocationEvent(
            event_id=f"evt_{self.event_counter}_{int(time.time())}",
            customer_id=customer['id'],
            phone=customer['phone'],
            latitude=location['lat'] + lat_noise,
            longitude=location['lng'] + lng_noise,
            timestamp=datetime.now().isoformat(),
            event_type=random.choice(['entry', 'exit', 'dwell']),
            cell_tower_id=f"tower_{random.randint(1000, 9999)}",
            accuracy_meters=random.randint(5, 50),
            speed_kmh=random.uniform(0, 60),
            partition_date=datetime.now().strftime('%Y-%m-%d')
        )
        
        return event
    
    def generate_customer_features(self, customer) -> CustomerFeature:
        """Generate customer features (simulating Feature Store)"""
        brands = ['subway', 'starbucks', 'kfc', 'mcdonalds', 'dominos']
        
        features = CustomerFeature(
            customer_id=customer['id'],
            phone=customer['phone'],
            tier=customer['tier'],
            avg_monthly_recharge=random.uniform(100, 500),
            location_frequency_score=random.uniform(0.1, 0.9),
            preferred_brands=random.sample(brands, k=random.randint(1, 3)),
            visit_patterns={
                'morning': random.uniform(0.1, 0.4),
                'afternoon': random.uniform(0.2, 0.6),
                'evening': random.uniform(0.3, 0.8)
            },
            churn_probability=random.uniform(0.05, 0.25),
            lifetime_value=random.uniform(1000, 10000),
            last_updated=datetime.now().isoformat(),
            partition_month=datetime.now().strftime('%Y-%m')
        )
        
        return features
    
    def simulate_streaming_batch(self, batch_size=10) -> List[Dict]:
        """Simulate a batch of streaming events (like Spark micro-batch)"""
        events = []
        
        for _ in range(batch_size):
            customer = random.choice(self.customers)
            event = self.generate_location_event(customer)
            
            # Convert to dict for JSON serialization (simulating Kafka message)
            event_dict = asdict(event)
            events.append(event_dict)
        
        logger.info(f"Generated streaming batch of {batch_size} events")
        return events
    
    def simulate_iceberg_write(self, events: List[Dict]):
        """Simulate writing to Apache Iceberg table"""
        # In production, this would be Spark writing to Iceberg
        logger.info(f"📊 Writing {len(events)} events to Iceberg table 'location_events'")
        
        # Simulate partitioning by date and customer_id hash
        partitions = {}
        for event in events:
            partition_key = f"{event['partition_date']}/customer_hash_{event['customer_id'] % 10}"
            if partition_key not in partitions:
                partitions[partition_key] = []
            partitions[partition_key].append(event)
        
        for partition, partition_events in partitions.items():
            logger.info(f"  Partition {partition}: {len(partition_events)} events")
        
        # Simulate file format optimization
        logger.info("  Format: Parquet with Snappy compression")
        logger.info("  Schema evolution: Compatible")
        
        return True
    
    def run_streaming_simulation(self, duration_seconds=30, batch_interval=5):
        """Run continuous streaming simulation"""
        logger.info(f"🚀 Starting streaming simulation for {duration_seconds}s")
        
        start_time = time.time()
        batch_count = 0
        
        while time.time() - start_time < duration_seconds:
            # Generate batch
            events = self.simulate_streaming_batch(batch_size=random.randint(5, 15))
            
            # Simulate Iceberg write
            self.simulate_iceberg_write(events)
            
            # Simulate feature store updates
            for customer in self.customers:
                features = self.generate_customer_features(customer)
                logger.info(f"📈 Updated features for customer {customer['name']}")
            
            batch_count += 1
            logger.info(f"Completed batch {batch_count}")
            
            # Wait for next batch
            time.sleep(batch_interval)
        
        logger.info(f"✅ Streaming simulation completed. Processed {batch_count} batches")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    simulator = StreamingDataSimulator()
    simulator.run_streaming_simulation(duration_seconds=60)