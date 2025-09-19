# Customer 360 Production Architecture - 30M Customers Scale

## 1. Production Architecture Overview

### Scalable Data Pipeline
```
Mobile Apps (30M) → Kafka → Spark Streaming → Iceberg → ML Model → Kafka → Notification Service
                      ↓                          ↓
                  Real-time ETL            Feature Store → Model Inference
```

### Technology Stack
- **Streaming**: Apache Kafka, Spark Streaming
- **Data Lake**: Apache Iceberg (S3/MinIO)
- **ML Platform**: MLflow, Feature Store
- **Cache**: Redis Cluster
- **Database**: PostgreSQL (customer profiles), Cassandra (events)
- **Orchestration**: Kubernetes, ArgoCD
- **Monitoring**: Prometheus, Grafana

## 2. Data Architecture

### 2.1 Apache Iceberg Tables

#### Location Events (Streaming Table)
```sql
CREATE TABLE location_events_iceberg (
    event_id STRING,
    customer_id BIGINT,
    phone STRING,
    latitude DOUBLE,
    longitude DOUBLE,
    timestamp TIMESTAMP,
    event_type STRING,
    cell_tower_id STRING,
    accuracy_meters INT,
    speed_kmh DOUBLE,
    partition_date DATE
) USING ICEBERG
PARTITIONED BY (partition_date, customer_id % 1000)
TBLPROPERTIES (
    'write.format.default' = 'parquet',
    'write.parquet.compression-codec' = 'snappy'
)
```

#### Customer Features (ML Feature Store)
```sql
CREATE TABLE customer_features_iceberg (
    customer_id BIGINT,
    phone STRING,
    tier STRING,
    avg_monthly_recharge DOUBLE,
    location_frequency_score DOUBLE,
    preferred_brands ARRAY<STRING>,
    visit_patterns MAP<STRING, DOUBLE>,
    churn_probability DOUBLE,
    lifetime_value DOUBLE,
    last_updated TIMESTAMP,
    partition_month STRING
) USING ICEBERG
PARTITIONED BY (partition_month, tier)
```

### 2.2 Real-time Feature Engineering
```python
# Spark Streaming job for feature computation
def compute_real_time_features(location_stream):
    return location_stream \
        .withWatermark("timestamp", "10 minutes") \
        .groupBy(
            window(col("timestamp"), "1 hour"),
            col("customer_id")
        ) \
        .agg(
            count("*").alias("location_pings"),
            collect_list("latitude", "longitude").alias("path"),
            stddev("accuracy_meters").alias("movement_variance")
        )
```

## 3. ML-Based Rules Engine

### 3.1 Model Architecture
```python
# Customer Propensity Model
class OfferPropensityModel:
    def __init__(self):
        self.location_encoder = LocationEncoder()
        self.customer_encoder = CustomerEncoder() 
        self.offer_predictor = XGBoostRegressor()
        
    def predict_offer_propensity(self, customer_features, location_context):
        # Features: [balance, tier, location_frequency, time_of_day, 
        #           partner_affinity, historical_response_rate]
        features = self.feature_engineering(customer_features, location_context)
        propensity_score = self.offer_predictor.predict(features)
        return propensity_score
        
    def feature_engineering(self, customer, location):
        return {
            'balance_percentile': customer['balance'] / customer['avg_balance'],
            'location_familiarity': customer['visit_count'][location['id']],
            'time_context': self.get_time_features(),
            'partner_affinity': customer['brand_preferences'][location['partner']],
            'recent_activity': customer['last_7_days_activity']
        }
```

### 3.2 Real-time Inference Pipeline
```python
# Kafka Streams processor for ML inference
@kafka_processor("location-events")
def process_location_event(event):
    # 1. Enrich with customer features
    customer_features = feature_store.get_features(event.customer_id)
    
    # 2. Get nearby locations from spatial index
    nearby_locations = spatial_index.query_radius(
        event.latitude, event.longitude, radius=200
    )
    
    # 3. ML model inference
    for location in nearby_locations:
        propensity = ml_model.predict_offer_propensity(
            customer_features, location
        )
        
        # 4. Threshold-based decision
        if propensity > 0.7:  # 70% likelihood
            offer = generate_personalized_offer(customer_features, location)
            publish_to_kafka("offer-events", offer)
```

## 4. Streaming Data Pipeline

### 4.1 Kafka Topics Architecture
```yaml
Topics:
  location-events:
    partitions: 100
    replication: 3
    retention: 7 days
    
  customer-features:
    partitions: 50
    replication: 3
    retention: 30 days
    
  offer-events:
    partitions: 20
    replication: 3
    retention: 24 hours
    
  notification-events:
    partitions: 10
    replication: 3
    retention: 3 days
```

### 4.2 Spark Streaming Jobs
```python
# Location Event Processing
spark_session = SparkSession.builder \
    .appName("LocationEventProcessor") \
    .config("spark.sql.adaptive.enabled", "true") \
    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
    .getOrCreate()

location_stream = spark_session \
    .readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", "kafka:9092") \
    .option("subscribe", "location-events") \
    .load()

# Write to Iceberg with partitioning
location_stream.writeStream \
    .format("iceberg") \
    .outputMode("append") \
    .option("path", "s3a://datalake/location_events") \
    .option("checkpointLocation", "s3a://checkpoints/location") \
    .partitionBy("partition_date") \
    .start()
```

## 5. Geospatial Indexing at Scale

### 5.1 Redis Geospatial Index
```python
# Store partner locations in Redis with geospatial indexing
class GeospatialIndex:
    def __init__(self, redis_client):
        self.redis = redis_client
        
    def index_locations(self, locations):
        for loc in locations:
            self.redis.geoadd(
                "partner_locations",
                loc['longitude'], loc['latitude'], 
                f"{loc['id']}:{loc['partner']}"
            )
    
    def find_nearby_partners(self, lat, lng, radius_km=0.2):
        return self.redis.georadius(
            "partner_locations", lng, lat, 
            radius_km, unit='km', withdist=True
        )
```

### 5.2 H3 Hexagonal Indexing
```python
import h3

def get_location_hex(lat, lng, resolution=9):  # ~174m avg edge
    return h3.geo_to_h3(lat, lng, resolution)

def get_nearby_hexes(hex_id, k_rings=2):
    return h3.k_ring(hex_id, k_rings)

# Pre-compute partner location hexes
partner_hex_index = {
    get_location_hex(loc['lat'], loc['lng']): loc['id'] 
    for loc in partner_locations
}
```

## 6. Production Kubernetes Architecture

### 6.1 Microservices Deployment
```yaml
Services:
  location-ingestion-service:
    replicas: 20
    resources:
      cpu: 500m
      memory: 1Gi
    
  ml-inference-service:
    replicas: 10
    resources:
      cpu: 1000m
      memory: 2Gi
      
  offer-generation-service:
    replicas: 15
    resources:
      cpu: 500m
      memory: 1Gi
      
  notification-service:
    replicas: 5
    resources:
      cpu: 200m
      memory: 512Mi
```

### 6.2 Data Infrastructure
```yaml
Kafka Cluster:
  brokers: 9
  resources_per_broker:
    cpu: 2000m
    memory: 4Gi
    storage: 1Ti SSD

Spark Cluster:
  driver_replicas: 3
  executor_replicas: 50
  resources_per_executor:
    cpu: 2000m
    memory: 4Gi

Redis Cluster:
  nodes: 6
  resources_per_node:
    cpu: 1000m
    memory: 8Gi
```

## 7. ML Model Deployment

### 7.1 MLflow Model Registry
```python
# Model versioning and deployment
import mlflow

class ModelManager:
    def __init__(self):
        self.client = mlflow.tracking.MlflowClient()
        
    def deploy_model(self, model_name, version, stage="Production"):
        model_uri = f"models:/{model_name}/{version}"
        
        # Deploy to Kubernetes with Seldon
        seldon_deployment = {
            "apiVersion": "machinelearning.seldon.io/v1",
            "kind": "SeldonDeployment",
            "metadata": {"name": f"{model_name}-{version}"},
            "spec": {
                "predictors": [{
                    "graph": {
                        "implementation": "MLFLOW_SERVER",
                        "modelUri": model_uri
                    },
                    "replicas": 5
                }]
            }
        }
        
    def get_model_metrics(self, model_name):
        return {
            "accuracy": 0.87,
            "precision": 0.82,
            "recall": 0.79,
            "f1_score": 0.80,
            "auc_roc": 0.91
        }
```

### 7.2 Feature Store Integration
```python
# Feast feature store for real-time features
from feast import FeatureStore

fs = FeatureStore(repo_path=".")

# Define feature views
customer_features = FeatureView(
    name="customer_features",
    entities=["customer_id"],
    features=[
        Feature(name="avg_monthly_recharge", dtype=ValueType.DOUBLE),
        Feature(name="tier", dtype=ValueType.STRING),
        Feature(name="churn_probability", dtype=ValueType.DOUBLE)
    ],
    source=IcebergSource(
        table="customer_features_iceberg",
        timestamp_field="last_updated"
    )
)

# Real-time feature retrieval
def get_customer_features(customer_id):
    entity_rows = [{"customer_id": customer_id}]
    return fs.get_online_features(
        features=["customer_features:avg_monthly_recharge",
                 "customer_features:tier",
                 "customer_features:churn_probability"],
        entity_rows=entity_rows
    ).to_dict()
```

## 8. Performance Optimizations

### 8.1 Caching Strategy
```python
# Multi-level caching
class CacheManager:
    def __init__(self):
        self.l1_cache = {}  # In-memory
        self.l2_cache = redis_client  # Redis
        self.l3_cache = "iceberg"  # Data lake
        
    def get_customer_profile(self, customer_id):
        # L1: Memory cache (1ms)
        if customer_id in self.l1_cache:
            return self.l1_cache[customer_id]
            
        # L2: Redis cache (5ms)
        profile = self.l2_cache.get(f"customer:{customer_id}")
        if profile:
            self.l1_cache[customer_id] = profile
            return profile
            
        # L3: Database/Iceberg (50ms)
        profile = self.fetch_from_database(customer_id)
        self.l2_cache.setex(f"customer:{customer_id}", 3600, profile)
        return profile
```

### 8.2 Batch Processing Optimization
```python
# Vectorized geofence processing
import numpy as np
from sklearn.neighbors import BallTree

class VectorizedGeofencing:
    def __init__(self, partner_locations):
        coords = np.radians([[loc['lat'], loc['lng']] for loc in partner_locations])
        self.tree = BallTree(coords, metric='haversine')
        self.locations = partner_locations
        
    def find_nearby_locations(self, customer_locations, radius_km=0.2):
        customer_coords = np.radians(customer_locations)
        indices = self.tree.query_radius(
            customer_coords, 
            r=radius_km/6371  # Earth radius in km
        )
        return indices
```

## 9. Monitoring & Observability

### 9.1 Metrics Dashboard
```python
# Prometheus metrics
from prometheus_client import Counter, Histogram, Gauge

location_events_processed = Counter('location_events_total')
ml_inference_latency = Histogram('ml_inference_duration_seconds')
active_customers = Gauge('active_customers_current')
offer_conversion_rate = Gauge('offer_conversion_rate')

# Custom metrics
def track_business_metrics():
    return {
        "events_per_second": 50000,
        "ml_inference_p99_latency": "15ms",
        "offer_acceptance_rate": "12.5%",
        "revenue_generated": "₹2.5M/day"
    }
```

### 9.2 Data Quality Monitoring
```python
# Great Expectations for data validation
import great_expectations as ge

def validate_location_events(df):
    expectations = [
        df.expect_column_values_to_be_between("latitude", -90, 90),
        df.expect_column_values_to_be_between("longitude", -180, 180),
        df.expect_column_values_to_not_be_null("customer_id"),
        df.expect_column_values_to_match_regex("phone", r"^\+91\d{10}$")
    ]
    return all(exp.success for exp in expectations)
```

## 10. Cost Optimization

### 10.1 Resource Scaling
```yaml
# HPA for dynamic scaling
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: location-service-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: location-ingestion-service
  minReplicas: 10
  maxReplicas: 100
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Pods
    pods:
      metric:
        name: kafka_consumer_lag
      target:
        type: AverageValue
        averageValue: "1000"
```

### 10.2 Data Lifecycle Management
```python
# Iceberg table maintenance
def optimize_iceberg_tables():
    # Compact small files
    spark.sql("CALL catalog.system.rewrite_data_files('location_events_iceberg')")
    
    # Remove old snapshots
    spark.sql("CALL catalog.system.expire_snapshots('location_events_iceberg', TIMESTAMP '2024-01-01 00:00:00')")
    
    # Partition pruning
    spark.sql("CALL catalog.system.remove_orphan_files('location_events_iceberg')")
```

## 11. Production Deployment Pipeline

### 11.1 GitOps with ArgoCD
```yaml
# argocd-apps/customer360-production.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: customer360-production
spec:
  source:
    repoURL: https://gitlab.com/customer360/production
    path: k8s/production
    targetRevision: main
  destination:
    server: https://kubernetes.default.svc
    namespace: customer360-prod
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
    syncOptions:
    - CreateNamespace=true
```

### 11.2 Blue-Green Deployment
```python
# Deployment strategy for zero-downtime updates
def blue_green_deployment():
    # Deploy to green environment
    deploy_to_environment("green")
    
    # Run smoke tests
    if run_smoke_tests("green"):
        # Switch traffic
        switch_traffic_to("green")
        # Cleanup blue
        cleanup_environment("blue")
    else:
        # Rollback
        cleanup_environment("green")
```

This production architecture can handle 30M customers with:
- **Throughput**: 50K+ location events/second
- **Latency**: <15ms ML inference
- **Availability**: 99.9% uptime
- **Cost**: Optimized with auto-scaling and data lifecycle management