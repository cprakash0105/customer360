# Customer 360 Location-Based Marketing - Step-by-Step Process Guide

## 🔄 **Complete Process Flow - Step by Step**

This guide walks you through exactly what happens when a customer walks near a partner store in our Customer 360 system.

### **Step 1: Customer Movement** ⏱️ *0ms*
```
Rahul walks near Phoenix Mall Subway
📱 Mobile App detects GPS: (28.5355, 77.3910)
```

### **Step 2: Location Event Trigger** ⏱️ *10ms*
```
Mobile App → HTTP POST /location-event
{
  "customer_phone": "+919876543210",
  "latitude": 28.5355,
  "longitude": 77.3910,
  "event_type": "entry"
}
```

### **Step 3: API Gateway & Load Balancer** ⏱️ *15ms*
```
Request hits Kubernetes LoadBalancer
→ Routes to FastAPI pod (1 of 2 replicas)
→ Middleware logs request start time
```

### **Step 4: Input Validation** ⏱️ *18ms*
```
FastAPI validates:
✅ Phone format: +919876543210 (matches regex)
✅ GPS coordinates: within valid range
✅ Request structure: all required fields present
```

### **Step 5: Customer Lookup (Cache First)** ⏱️ *20ms*
```
Cache Manager checks:
L1 (Memory): customer:+919876543210 → MISS
L2 (Redis): customer:+919876543210 → HIT! (1ms)
Returns: {id: 1, name: "Rahul", tier: "premium", balance: 500}
```

### **Step 6: Geofence Detection** ⏱️ *25ms*
```
Redis Geospatial Query:
GEORADIUS partner_locations 77.3910 28.5355 200 m
Returns: ["1:subway:Phoenix Mall Subway", distance: 45m]

✅ Distance 45m < Radius 50m → GEOFENCE HIT!
```

### **Step 7: Streaming Data Processing** ⏱️ *30ms*
```
Event → Streaming Simulator
├── Generate event_id: evt_1_1704123456
├── Add to batch buffer (current batch: 7/10 events)
├── Simulate Iceberg partitioning: 2024-01-01/customer_hash_1
└── Update real-time metrics
```

### **Step 8: Feature Store Lookup** ⏱️ *35ms*
```
ML Feature Engineering:
├── Customer tier: premium (multiplier: 1.5x)
├── Current hour: 14 (afternoon context)
├── Location frequency: 0.75 (frequent visitor)
├── Partner affinity: 0.8 (likes Subway)
└── Recent activity: high
```

### **Step 9: ML Model Inference** ⏱️ *45ms*
```
RandomForest Model Prediction:
Input features: [500, 1.0, 14, 0.75, 0.8]
ML Propensity Score: 0.87 (87% likelihood)
Threshold: 0.6 → ✅ PASS (0.87 > 0.6)
```

### **Step 10: Business Rules Validation** ⏱️ *48ms*
```
Enhanced Rules Engine:
✅ Balance check: ₹500 ≥ ₹150 (subway min_recharge)
✅ Daily limit: 0 offers today < 3 max offers
✅ Cooldown: No recent offers in last 2 hours
✅ ML approval: 87% propensity > 60% threshold
```

### **Step 11: Offer Personalization** ⏱️ *52ms*
```
Personalization Engine:
Base offer: ₹100 Subway coupon
├── Premium multiplier: 1.5x
├── High balance bonus: +20% (balance > ₹500)
└── Final amount: ₹100 × 1.5 × 1.2 = ₹180
```

### **Step 12: Coupon Generation** ⏱️ *55ms*
```
Generate unique coupon:
├── Code: ABC12XY9 (8-char alphanumeric)
├── Expires: 2024-01-02 14:30 (24 hours)
└── Min spend: ₹300
```

### **Step 13: Data Quality Validation** ⏱️ *58ms*
```
Quality Rules Check:
✅ Coupon uniqueness: ABC12XY9 not in database
✅ Amount range: ₹180 within ₹1-₹10,000 range
✅ Expiry validation: Future date
✅ Customer reference: Valid customer_id
```

### **Step 14: Database Transaction** ⏱️ *65ms*
```
PostgreSQL Transaction:
BEGIN;
├── INSERT INTO offers (customer_id, location_id, coupon_code, amount...)
├── INSERT INTO location_events (customer_id, latitude, longitude...)
└── COMMIT; (2 tables updated)
```

### **Step 15: Governance & Lineage Tracking** ⏱️ *68ms*
```
Data Governance:
├── Log PII access: customer phone/location accessed
├── Update lineage: location_events → offers
├── Quality metrics: +1 successful offer generation
└── Compliance audit: GDPR consent verified
```

### **Step 16: Marketing Message Generation** ⏱️ *72ms*
```
Notification Service:
🎉 Hi Rahul! You're near Phoenix Mall Subway! 
Recharge ₹150 now and get a ₹180 coupon!
Coupon Code: ABC12XY9
Valid on minimum spend of ₹300
Expires: 2024-01-02 14:30
- Delta Telecom
```

### **Step 17: Observability & Metrics** ⏱️ *75ms*
```
Comprehensive Logging:
├── Business metrics: +1 location event, +1 offer generated
├── Prometheus metrics: customer360_offers_generated_total++
├── Performance log: API response time 75ms
├── Executive KPIs: Update conversion funnel
└── Alert check: All thresholds within normal range
```

### **Step 18: Cache Updates** ⏱️ *78ms*
```
Cache Management:
├── Update customer cache with new offer count
├── Cache ML prediction for 1 hour
├── Update location frequency score
└── Invalidate stale customer aggregates
```

### **Step 19: Response Generation** ⏱️ *80ms*
```
FastAPI Response:
{
  "status": "success",
  "customer": "Rahul Sharma",
  "triggered_offers": [{
    "location_name": "Phoenix Mall Subway",
    "partner": "subway",
    "coupon_value": 180,
    "ml_reason": "ML model approved offer"
  }]
}
```

### **Step 20: Executive Dashboard Update** ⏱️ *85ms*
```
Real-time Dashboard:
├── Active customers: 1,251 (+1)
├── Offers sent today: 1,847 (+1)
├── Revenue potential: +₹180
├── ML accuracy: 87.3% (running average)
└── System health: All green ✅
```

## 📊 **Final Performance Metrics**
- **Total Processing Time**: 85ms
- **Cache Hit Rate**: 95% (customer lookup)
- **ML Inference**: 10ms (within 15ms SLA)
- **Database Queries**: 2 (optimized)
- **Business Rules**: 4/4 passed
- **Data Quality**: 100% compliance

## 🎯 **Business Outcome**
Rahul receives a personalized ₹180 Subway coupon (instead of generic ₹100) because the ML model detected his premium status, high balance, and strong location affinity - all processed in under 100ms!

## 🗄️ **What is Cache? (Quick Reference)**

Cache is a **high-speed storage layer** that temporarily stores frequently accessed data to reduce latency and improve performance.

### **Cache in Our System**
```
Without Cache: Customer Location → Database Query (50ms) → Response
With Cache:    Customer Location → Cache Lookup (1ms) → Response
```

### **Multi-Level Caching Strategy**
```python
class CacheManager:
    def get_customer_profile(self, customer_id):
        # L1: Memory cache (1ms)
        if customer_id in self.l1_cache:
            return self.l1_cache[customer_id]
            
        # L2: Redis cache (5ms)  
        profile = self.redis.get(f"customer:{customer_id}")
        if profile:
            self.l1_cache[customer_id] = profile
            return profile
            
        # L3: Database (50ms)
        profile = self.database.get_customer(customer_id)
        self.redis.setex(f"customer:{customer_id}", 3600, profile)
        return profile
```

### **Cache Performance Benefits**

| **Operation** | **Without Cache** | **With Cache** | **Improvement** |
|---------------|-------------------|----------------|-----------------|
| Customer Lookup | 50ms | 1ms | 50x faster |
| Location Search | 100ms | 2ms | 50x faster |
| ML Predictions | 200ms | 5ms | 40x faster |
| Offer Generation | 300ms | 10ms | 30x faster |

## 🏗️ **System Architecture Overview**

### **Enhanced Solution Architecture**
```
Mobile Apps → Kafka → Spark Streaming → Iceberg → ML Model → Personalized Offers
     ↓           ↓         ↓              ↓         ↓            ↓
Location API → FastAPI → PostgreSQL → Feature Store → Notifications
     ↓           ↓         ↓              ↓         ↓            ↓
Prometheus ← Observability ← Data Quality ← OpenMetadata ← Governance
```

### **Key Components**
- **API Layer**: FastAPI with ML integration
- **Cache**: Redis for sub-millisecond lookups
- **Database**: PostgreSQL for operational data
- **ML Platform**: RandomForest for propensity scoring
- **Streaming**: Kafka + Spark simulation
- **Observability**: Prometheus, Grafana, ELK stack
- **Governance**: OpenMetadata with data quality

## 🚀 **Quick Start Commands**

```bash
# Start complete stack
scripts/start-observability.bat      # Observability stack
scripts/start-data-governance.bat    # Data governance
docker-compose up -d                 # Main application
python scripts/simulate_events.py    # Run demo

# Access points
API Docs: http://localhost:8000/docs
Executive KPIs: http://localhost:8000/executive/kpis
Grafana: http://localhost:3000 (admin/admin123)
OpenMetadata: http://localhost:8585 (admin/admin)
```

---

**This step-by-step guide demonstrates how enterprise-grade location-based marketing processes customer events in real-time with ML-driven personalization, comprehensive governance, and executive visibility.**