# Customer 360 Location-Based Marketing POC - Design Document

## 1. System Overview

### Business Problem
Telecom customers walking near partner stores should receive personalized offers based on:
- Current location (geofencing)
- Account balance/recharge history
- Customer tier (premium/regular)
- Partner store proximity
- ML-driven propensity scoring

### Enhanced Solution Architecture
```
Mobile Apps → Kafka → Spark Streaming → Iceberg → ML Model → Personalized Offers
     ↓           ↓         ↓              ↓         ↓            ↓
Location API → FastAPI → PostgreSQL → Feature Store → Notifications
     ↓           ↓         ↓              ↓         ↓            ↓
Prometheus ← Observability ← Data Quality ← OpenMetadata ← Governance
```

## 2. Technical Architecture

### 2.1 Enhanced Components Stack
- **API Layer**: FastAPI (Python 3.11) with ML integration
- **Database**: PostgreSQL (latest) for operational data
- **Streaming**: Apache Kafka + Spark Streaming simulation
- **Data Lake**: Apache Iceberg patterns (simulated)
- **ML Platform**: Scikit-learn with RandomForest models
- **Observability**: Prometheus, Grafana, Loki, Jaeger, ELK
- **Data Governance**: OpenMetadata, Airflow, Data Quality
- **Container Runtime**: Docker/Podman
- **Orchestration**: Kubernetes (Kind cluster)

### 2.2 Enhanced Data Flow
1. **Location Event** → Customer enters geofence radius
2. **Streaming Ingestion** → Real-time event processing (Kafka simulation)
3. **Feature Engineering** → ML feature extraction and enrichment
4. **ML Inference** → Propensity scoring with RandomForest model
5. **Personalization** → Dynamic offer amount calculation
6. **Quality Validation** → Data quality rules enforcement
7. **Governance Logging** → Metadata and lineage tracking
8. **Observability** → Comprehensive metrics and monitoring
9. **Message Dispatch** → Personalized marketing notifications

## 3. Database Schema

### 3.1 Tables Structure

```sql
customers (Customer Profile)
├── id (SERIAL PRIMARY KEY)
├── phone (VARCHAR(15) UNIQUE) -- Customer identifier
├── name (VARCHAR(100))
├── email (VARCHAR(100))
├── tier (VARCHAR(20)) -- 'premium'/'regular'
├── balance (DECIMAL(10,2)) -- Current account balance
└── created_at (TIMESTAMP)

locations (Partner Store Geofences)
├── id (SERIAL PRIMARY KEY)
├── name (VARCHAR(100)) -- 'Phoenix Mall Subway'
├── type (VARCHAR(50)) -- 'restaurant'/'cafe'
├── latitude (DECIMAL(10,8)) -- GPS coordinates
├── longitude (DECIMAL(11,8))
├── radius_meters (INTEGER) -- Geofence radius (50-75m)
└── partner_offers (JSONB) -- Offer rules per partner

location_events (Customer Movement History)
├── id (SERIAL PRIMARY KEY)
├── customer_id (FK → customers.id)
├── location_id (FK → locations.id)
├── latitude/longitude (DECIMAL) -- Actual customer position
├── event_time (TIMESTAMP)
└── event_type (VARCHAR) -- 'entry'/'exit'

offers (Generated Coupons)
├── id (SERIAL PRIMARY KEY)
├── customer_id (FK → customers.id)
├── location_id (FK → locations.id)
├── offer_type (VARCHAR) -- 'subway'/'starbucks'/'kfc'
├── coupon_code (VARCHAR(20) UNIQUE) -- 8-char alphanumeric
├── amount (DECIMAL) -- Coupon value (₹100)
├── min_spend (DECIMAL) -- Minimum purchase (₹300)
├── expires_at (TIMESTAMP) -- 24-hour validity
├── status (VARCHAR) -- 'active'/'used'/'expired'
└── created_at (TIMESTAMP)
```

### 3.2 Sample Data
```sql
-- Customers
Rahul Sharma (+919876543210) - Premium, ₹500 balance
Priya Singh (+919876543211) - Regular, ₹200 balance
Amit Kumar (+919876543212) - Premium, ₹800 balance

-- Locations with Geofences
Phoenix Mall Subway (28.5355, 77.3910) - 50m radius
DLF Mall Starbucks (28.4595, 77.0266) - 75m radius
Select City Walk KFC (28.4983, 77.0919) - 60m radius

-- Partner Offer Rules (JSON)
{
  "subway": {"min_recharge": 150, "coupon_value": 100, "min_spend": 300},
  "starbucks": {"min_recharge": 200, "coupon_value": 150, "min_spend": 400},
  "kfc": {"min_recharge": 100, "coupon_value": 75, "min_spend": 250}
}
```

## 4. API Endpoints

### 4.1 Core Business Endpoints

#### POST /location-event
**Purpose**: Process customer location updates
```json
Request:
{
  "customer_phone": "+919876543210",
  "latitude": 28.5355,
  "longitude": 77.3910,
  "event_type": "entry"
}

Response:
{
  "status": "success",
  "customer": "Rahul Sharma",
  "triggered_offers": [
    {
      "location_name": "Phoenix Mall Subway",
      "partner": "subway",
      "coupon_value": 100,
      "min_spend": 300,
      "expires_at": "2024-01-15 18:30"
    }
  ]
}
```

#### POST /recharge
**Purpose**: Update customer balance
```json
Request:
{
  "customer_phone": "+919876543210",
  "amount": 200.00
}

Response:
{
  "status": "success",
  "customer": "Rahul Sharma",
  "new_balance": 700.00
}
```

#### GET /customers/{phone}/offers
**Purpose**: Retrieve active offers
```json
Response:
{
  "offers": [
    {
      "coupon_code": "ABC12345",
      "offer_type": "subway",
      "amount": 100.00,
      "min_spend": 300.00,
      "expires_at": "2024-01-15T18:30:00",
      "location_name": "Phoenix Mall Subway"
    }
  ]
}
```

### 4.2 ML & Streaming Endpoints

#### POST /streaming/start-simulation
**Purpose**: Start streaming data simulation
```json
Request:
{
  "duration_seconds": 60,
  "batch_size": 10,
  "batch_interval": 5
}

Response:
{
  "status": "started",
  "message": "Streaming simulation started for 60s"
}
```

#### GET /streaming/customer-features/{customer_id}
**Purpose**: Get ML features from feature store
```json
Response:
{
  "customer_id": 1,
  "features": {
    "avg_monthly_recharge": 250.0,
    "location_frequency_score": 0.75,
    "churn_probability": 0.15
  }
}
```

### 4.3 Executive Dashboard Endpoints

#### GET /executive/kpis
**Purpose**: Real-time business KPIs
```json
Response:
{
  "customer_metrics": {
    "active_customers_today": 1250,
    "conversion_rate_percent": 12.5
  },
  "financial_metrics": {
    "revenue_generated_today": 125000,
    "roi_percent": 250.0
  }
}
```

### 4.4 Data Governance Endpoints

#### GET /governance/catalog
**Purpose**: Data catalog and metadata
```json
Response:
{
  "catalog_name": "Customer 360 Data Catalog",
  "tables": {
    "customers": {
      "classification": "PII - Restricted",
      "retention_period": "7 years"
    }
  }
}
```

#### GET /governance/data-quality
**Purpose**: Data quality dashboard
```json
Response:
{
  "overall_score": 92.5,
  "table_scores": {
    "customers": {
      "completeness": 98.5,
      "validity": 95.2
    }
  }
}
```

### 4.5 Observability Endpoints

#### GET /metrics
**Purpose**: Prometheus metrics
```
# HELP customer360_location_events_total Total location events
customer360_location_events_total{customer_tier="premium"} 1250
```

## 5. Enhanced Business Logic

### 5.1 ML-Enhanced Offer Engine
```python
class OfferPropensityModel:
    def predict_offer_propensity(self, customer_features, location_context):
        # Features: balance, tier, location_frequency, time_of_day, partner_affinity
        features = self.feature_engineering(customer_features, location_context)
        propensity_score = self.model.predict_proba(features)[0][1]
        return propensity_score
        
    def should_send_offer(self, customer, location_context, threshold=0.6):
        propensity = self.predict_offer_propensity(customer, location_context)
        return propensity > threshold
```

### 5.2 Enhanced Rules Engine
```python
class EnhancedRulesEngine:
    def evaluate_offer_eligibility(self, customer, location, recent_offers=None):
        # Business rule checks first
        if not self._check_business_rules(customer, recent_offers):
            return False, "Business rules not met"
        
        # ML model evaluation
        ml_decision = self.ml_model.should_send_offer(customer, location)
        return ml_decision, "ML model approved offer" if ml_decision else "Low propensity"
```

### 5.3 Streaming Data Processing
```python
class StreamingDataSimulator:
    def simulate_streaming_batch(self, batch_size=10):
        events = []
        for _ in range(batch_size):
            event = LocationEvent(
                customer_id=random.choice(self.customers)['id'],
                latitude=location['lat'] + random.uniform(-0.001, 0.001),
                longitude=location['lng'] + random.uniform(-0.001, 0.001),
                timestamp=datetime.now().isoformat()
            )
            events.append(event)
        return events
```

### 5.4 Data Quality Validation
```python
quality_rules = {
    "phone_format_validation": {
        "rule_type": "regex",
        "pattern": r"^\+91\d{10}$",
        "severity": "ERROR"
    },
    "coordinate_range_validation": {
        "rule_type": "range",
        "min_lat": -90, "max_lat": 90,
        "severity": "ERROR"
    }
}
```

## 6. Kubernetes Deployment

### 6.1 Cluster Architecture
```
Kind Cluster: customer360
├── Namespace: customer360
├── PostgreSQL Pod (1 replica)
│   ├── PVC: 1Gi storage
│   ├── ConfigMap: DB credentials
│   └── Service: postgres:5432
└── FastAPI Pods (2 replicas)
    ├── ConfigMap: DB connection
    ├── Service: LoadBalancer :80→8000
    └── Health checks: /health endpoint
```

### 6.2 Resource Specifications
```yaml
PostgreSQL:
  - Image: postgres:latest (your local image)
  - Memory: ~200MB
  - Storage: 1Gi PVC
  - Port: 5432

FastAPI:
  - Image: customer360-api:latest (built locally)
  - Replicas: 2
  - Memory: ~100MB per pod
  - Port: 8000
  - Health checks: 30s initial, 10s interval
```

### 6.3 Service Discovery
- PostgreSQL accessible via DNS: `postgres.customer360.svc.cluster.local:5432`
- API accessible via: `customer360-api.customer360.svc.cluster.local:80`
- External access: `localhost:8000` (port-forward)

## 7. Demo Scenarios

### 7.1 Scenario 1: Rahul at Subway
```
1. Initial state: Rahul has ₹500 balance
2. Location event: Enters Phoenix Mall Subway geofence
3. Eligibility check: ₹500 ≥ ₹150 (subway min_recharge) ✓
4. Offer generated: ₹100 coupon, min spend ₹300
5. Message sent: SMS/Email with coupon code
6. Database updated: New record in offers table
```

### 7.2 Scenario 2: Priya at KFC
```
1. Initial state: Priya has ₹200 balance
2. Recharge event: Adds ₹150 → New balance ₹350
3. Location event: Enters KFC geofence
4. Eligibility check: ₹350 ≥ ₹100 (kfc min_recharge) ✓
5. Offer generated: ₹75 coupon, min spend ₹250
6. Message sent: Marketing SMS/Email
```

## 8. Comprehensive Observability Stack

### 8.1 Structured Logging with Business Metrics
```python
# Business metrics logging
business_metrics.log_location_event(customer, location, distance)
business_metrics.log_offer_generated(customer, offer_details, ml_score)
business_metrics.log_recharge_processed(customer, amount, new_balance)

# Performance logging
performance_logger.log_api_performance(endpoint, method, duration, status_code)
performance_logger.log_database_performance(query_type, duration, rows_affected)

# Security logging
security_logger.log_suspicious_activity(customer_phone, activity_type, details)
security_logger.log_data_access(customer_id, data_type, access_reason)
```

### 8.2 Prometheus Metrics
```python
# Business KPIs
customer360_location_events_total{customer_tier="premium"} 1250
customer360_offers_generated_total{partner="subway"} 45
customer360_revenue_generated_rupees 125000
customer360_ml_inference_seconds_bucket{le="0.015"} 892
customer360_active_customers 1250
```

### 8.3 Observability Infrastructure
- **Prometheus**: Metrics collection and alerting (port 9090)
- **Grafana**: Executive dashboards with real-time KPIs (port 3000)
- **Loki**: Centralized log aggregation (port 3100)
- **Jaeger**: Distributed tracing (port 16686)
- **ELK Stack**: Advanced log analytics (Kibana port 5601)
- **Alertmanager**: Executive notifications (port 9093)

### 8.4 Executive Dashboard Metrics
- **Customer Engagement**: Active customers, events per customer
- **Marketing Performance**: Conversion rates, cost per acquisition
- **Financial KPIs**: Revenue generated, ROI, ARPU
- **Operational Health**: System uptime, response times, ML accuracy
- **Data Quality**: Overall score, rule compliance, failed validations

## 9. Data Governance & Compliance

### 9.1 OpenMetadata Integration
- **Data Catalog**: Complete metadata for all tables and columns
- **Data Lineage**: End-to-end data flow visualization
- **Data Quality**: 130+ validation rules with automated monitoring
- **Business Glossary**: Standardized definitions and classifications

### 9.2 Data Classification & Privacy
```python
data_classifications = {
    "PII - Sensitive": ["phone", "name", "email"],
    "Financial - Restricted": ["balance", "amount"],
    "PII - Location Data": ["latitude", "longitude"],
    "Internal": ["tier", "offer_type"]
}
```

### 9.3 Governance Policies
- **Retention Policies**: 7 years (customers), 90 days (location events)
- **Access Controls**: Role-based access with audit logging
- **Data Masking**: Non-production environment protection
- **GDPR Compliance**: Data subject rights, consent tracking

### 9.4 Data Quality Framework
```json
{
  "phone_format_validation": {
    "rule_type": "regex",
    "pattern": "^\\+91\\d{10}$",
    "severity": "ERROR",
    "threshold": 95.0
  },
  "coordinate_range_validation": {
    "rule_type": "range",
    "min_lat": -90, "max_lat": 90,
    "severity": "CRITICAL"
  }
}
```

### 9.5 Automated Workflows
- **Daily Ingestion**: Metadata discovery via Airflow
- **Quality Monitoring**: 6-hour validation cycles
- **Lineage Updates**: Real-time dependency tracking
- **Compliance Reporting**: Executive governance dashboards

## 10. Security Considerations

### 10.1 Data Protection
- Customer phone numbers as primary identifiers
- No sensitive financial data stored
- Database credentials via Kubernetes ConfigMaps
- Local cluster deployment (no external exposure)

### 10.2 Input Validation
- Phone number format validation
- GPS coordinate bounds checking
- Amount validation for recharges
- SQL injection prevention via parameterized queries

## 11. Scalability & Performance

### 11.1 Current Limitations
- Single PostgreSQL instance (no HA)
- In-memory geofence calculations
- Synchronous API processing
- Console-based messaging simulation

### 11.2 Production Architecture (30M Customers)
- **Apache Iceberg**: Streaming location data with partitioning
- **Kafka Streaming**: 50K+ events/second processing
- **ML Platform**: Feature store with real-time inference
- **Redis Cluster**: Geospatial indexing with H3 hexagonal
- **Auto-scaling**: HPA with 10-100 pod scaling
- **Data Governance**: OpenMetadata with automated lineage
- **Observability**: Full stack monitoring with executive dashboards

## 12. Enhanced File Structure
```
customer360-poc/
├── app/
│   ├── main.py                    # FastAPI application with ML integration
│   ├── ml_rules_engine.py         # ML-based offer propensity model
│   ├── streaming_simulator.py     # Apache Iceberg simulation
│   ├── streaming_endpoints.py     # Streaming data APIs
│   ├── executive_endpoints.py     # Executive dashboard APIs
│   ├── data_governance_endpoints.py # Data catalog APIs
│   └── observability.py           # Comprehensive logging & metrics
├── database/
│   └── init.sql                   # PostgreSQL schema + data
├── data-governance/
│   ├── openmetadata-docker-compose.yml # OpenMetadata stack
│   ├── data-catalog-config.py     # Catalog configuration
│   ├── data-quality-rules.json    # Quality validation rules
│   ├── openmetadata.yaml          # Ingestion config
│   └── dags/
│       └── data_catalog_ingestion.py # Airflow DAG
├── observability/
│   ├── docker-compose.observability.yml # Full observability stack
│   ├── prometheus.yml             # Metrics collection
│   ├── alertmanager.yml           # Executive alerts
│   └── grafana/
│       ├── datasources/
│       └── dashboards/
│           └── executive-dashboard.json
├── k8s/
│   ├── namespace.yaml             # Kubernetes namespace
│   ├── postgres.yaml              # PostgreSQL deployment
│   ├── postgres-init.yaml         # DB initialization
│   └── app.yaml                  # FastAPI deployment
├── scripts/
│   ├── create-kind-cluster.bat     # Cluster setup
│   ├── start-observability.bat    # Observability stack
│   ├── start-data-governance.bat  # Data governance stack
│   ├── simulate_events.py         # Demo scenarios
│   └── start_demo.bat             # Local development
├── docker-compose.yml             # Local development
├── Dockerfile                     # FastAPI container
├── requirements.txt               # Python dependencies
├── DESIGN.md                      # This design document
├── PRODUCTION-DESIGN.md           # Production architecture (30M scale)
├── .gitlab-ci.yml                # CI/CD pipeline
└── README.md                     # Setup instructions
```

## 13. Enhanced Execution Flow

### 13.1 Complete Stack Deployment
```bash
# Start observability stack
scripts/start-observability.bat

# Start data governance stack  
scripts/start-data-governance.bat

# Start main application
docker-compose up -d

# Run demo scenarios
python scripts/simulate_events.py
```

### 13.2 Access Points
```bash
# Core Application
API Documentation: http://localhost:8000/docs
Executive KPIs: http://localhost:8000/executive/kpis
Data Catalog: http://localhost:8000/governance/catalog

# Observability Stack
Grafana Dashboards: http://localhost:3000 (admin/admin123)
Prometheus Metrics: http://localhost:9090
Jaeger Tracing: http://localhost:16686
Kibana Logs: http://localhost:5601

# Data Governance
OpenMetadata: http://localhost:8585 (admin/admin)
Airflow: http://localhost:8080 (admin/admin)
```

### 13.3 Kubernetes Production Deployment
```bash
scripts/create-kind-cluster.bat    # Create cluster + deploy
kubectl port-forward svc/customer360-api 8000:80 -n customer360
```

---

**Architecture designed for enterprise scale with executive visibility and comprehensive governance.**

## 14. Executive Summary

This Customer 360 POC demonstrates enterprise-grade location-based marketing with:

### 🎯 **Business Value**
- **Personalized Marketing**: ML-driven offer propensity scoring
- **Real-time Engagement**: Location-based triggers with geofencing
- **Revenue Optimization**: Dynamic offer personalization
- **Executive Visibility**: Real-time KPIs and business metrics

### 🏗️ **Technical Excellence**
- **Scalable Architecture**: Production-ready for 30M customers
- **ML Integration**: RandomForest models for customer propensity
- **Streaming Data**: Apache Iceberg patterns for high-volume processing
- **Comprehensive Observability**: Prometheus, Grafana, ELK stack
- **Data Governance**: OpenMetadata with automated quality monitoring

### 📊 **Enterprise Features**
- **Data Catalog**: Complete metadata with lineage visualization
- **Quality Monitoring**: 130+ validation rules with automated alerts
- **Compliance**: GDPR-ready with PII classification and audit trails
- **Executive Dashboards**: Real-time business KPIs and recommendations
- **Crisis Simulation**: Load testing and capacity planning tools

### 🚀 **Deployment Options**
- **Local Development**: Docker Compose with full stack
- **Kubernetes**: Kind cluster with GitOps deployment
- **Production**: Scalable architecture supporting millions of customers

This comprehensive design provides executives with the technical foundation and business insights needed for data-driven location marketing at enterprise scale.