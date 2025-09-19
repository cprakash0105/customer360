"""
Streaming Data Endpoints for Customer 360 POC
Simulates production streaming data patterns
"""

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel
from typing import List, Dict
import asyncio
import logging
from streaming_simulator import StreamingDataSimulator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/streaming", tags=["streaming"])

simulator = StreamingDataSimulator()

class StreamingConfig(BaseModel):
    duration_seconds: int = 30
    batch_size: int = 10
    batch_interval: int = 5

@router.post("/start-simulation")
async def start_streaming_simulation(
    config: StreamingConfig,
    background_tasks: BackgroundTasks
):
    """Start streaming data simulation in background"""
    background_tasks.add_task(
        simulator.run_streaming_simulation,
        config.duration_seconds,
        config.batch_interval
    )
    
    return {
        "status": "started",
        "message": f"Streaming simulation started for {config.duration_seconds}s",
        "config": config.dict()
    }

@router.get("/generate-batch")
async def generate_streaming_batch(batch_size: int = 10):
    """Generate a single batch of streaming events"""
    events = simulator.simulate_streaming_batch(batch_size)
    
    # Simulate Iceberg write
    simulator.simulate_iceberg_write(events)
    
    return {
        "status": "success",
        "batch_size": len(events),
        "events": events[:3],  # Return first 3 events as sample
        "message": f"Generated and processed {len(events)} streaming events"
    }

@router.get("/customer-features/{customer_id}")
async def get_customer_features(customer_id: int):
    """Get customer features from simulated feature store"""
    customer = next(
        (c for c in simulator.customers if c['id'] == customer_id), 
        None
    )
    
    if not customer:
        return {"error": "Customer not found"}
    
    features = simulator.generate_customer_features(customer)
    
    return {
        "customer_id": customer_id,
        "features": features.__dict__,
        "source": "feature_store_simulation"
    }

@router.get("/streaming-stats")
async def get_streaming_stats():
    """Get streaming simulation statistics"""
    return {
        "total_events_generated": simulator.event_counter,
        "active_customers": len(simulator.customers),
        "monitored_locations": len(simulator.locations),
        "simulated_throughput": "~2 events/second",
        "data_format": "Parquet with Snappy compression",
        "partitioning": "By date and customer_id hash"
    }