# Data Pipeline Observability Solution
## Open Source Implementation on Kubernetes

### 🏗️ **Architecture Overview**

```
Data Pipelines → Structured Logs → ELK Stack → Grafana Dashboards
     ↓              ↓                ↓            ↓
Reject Records → GCS/BigQuery ← Prometheus ← AlertManager
     ↓              ↓                ↓            ↓
Audit Trail → PostgreSQL ← Jaeger Tracing ← Slack/Email
```

---

## 📊 **1. Logging and Audit in Pipelines**

### **Solution: ELK Stack + Structured Logging**

#### **Components:**
- **Elasticsearch**: Log storage and indexing
- **Logstash/Fluentd**: Log processing and enrichment
- **Kibana**: Log visualization and dashboards
- **Filebeat**: Log shipping from pods

#### **Implementation:**

```yaml
# logging-stack.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: logging
---
# Elasticsearch Cluster
apiVersion: elasticsearch.k8s.elastic.co/v1
kind: Elasticsearch
metadata:
  name: pipeline-logs
  namespace: logging
spec:
  version: 8.11.0
  nodeSets:
  - name: default
    count: 3
    config:
      node.store.allow_mmap: false
    volumeClaimTemplates:
    - metadata:
        name: elasticsearch-data
      spec:
        accessModes:
        - ReadWriteOnce
        resources:
          requests:
            storage: 100Gi
---
# Kibana Instance
apiVersion: kibana.k8s.elastic.co/v1
kind: Kibana
metadata:
  name: pipeline-kibana
  namespace: logging
spec:
  version: 8.11.0
  count: 1
  elasticsearchRef:
    name: pipeline-logs
```

#### **Structured Logging Format:**

```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "pipeline_id": "customer-etl-001",
  "pipeline_name": "Customer Data ETL",
  "job_id": "job-20240115-103000",
  "status": "SUCCESS|FAILURE|RUNNING",
  "source": {
    "type": "oracle|bigquery|gcs",
    "connection": "prod-oracle-01",
    "table": "customers",
    "record_count": 1000000
  },
  "target": {
    "type": "bigquery|gcs",
    "dataset": "analytics",
    "table": "dim_customers",
    "record_count": 999950
  },
  "processing": {
    "start_time": "2024-01-15T10:30:00Z",
    "end_time": "2024-01-15T10:45:30Z",
    "duration_seconds": 930,
    "records_processed": 1000000,
    "records_rejected": 50,
    "reject_percentage": 0.005
  },
  "metadata": {
    "environment": "prod",
    "region": "us-central1",
    "kubernetes_pod": "etl-worker-abc123",
    "user": "system",
    "sensitive_data": false
  },
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid phone number format",
    "stack_trace": "..."
  }
}
```

---

## 🚫 **2. Reject Record Handling**

### **Solution: Configurable Reject Framework**

#### **Components:**
- **Apache Kafka**: Stream rejected records
- **Apache Beam/Dataflow**: Process and route rejects
- **Google Cloud Storage**: Store reject files
- **BigQuery**: Reject record analytics

#### **Implementation:**

```python
# reject_handler.py
import json
import logging
from google.cloud import storage, bigquery
from kafka import KafkaProducer

class RejectHandler:
    def __init__(self, config):
        self.config = config
        self.gcs_client = storage.Client()
        self.bq_client = bigquery.Client()
        self.kafka_producer = KafkaProducer(
            bootstrap_servers=config['kafka_servers'],
            value_serializer=lambda v: json.dumps(v).encode('utf-8')
        )
    
    def handle_reject(self, record, reason, pipeline_id):
        """Handle rejected record with configurable routing"""
        reject_record = {
            "pipeline_id": pipeline_id,
            "timestamp": datetime.utcnow().isoformat(),
            "original_record": record,
            "reject_reason": reason,
            "reject_code": self._get_reject_code(reason),
            "severity": self._get_severity(reason)
        }
        
        # Store in GCS
        if self.config['store_in_gcs']:
            self._store_in_gcs(reject_record, pipeline_id)
        
        # Store in BigQuery
        if self.config['store_in_bigquery']:
            self._store_in_bigquery(reject_record)
        
        # Send to Kafka for real-time processing
        self.kafka_producer.send('pipeline-rejects', reject_record)
        
        # Log for monitoring
        logging.error(f"Record rejected: {reject_record}")
    
    def _store_in_gcs(self, record, pipeline_id):
        """Store reject record in GCS"""
        bucket_name = f"pipeline-rejects-{self.config['environment']}"
        blob_name = f"{pipeline_id}/{datetime.utcnow().strftime('%Y/%m/%d')}/rejects.jsonl"
        
        bucket = self.gcs_client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        
        # Append to existing file or create new
        existing_content = ""
        try:
            existing_content = blob.download_as_text()
        except:
            pass
        
        new_content = existing_content + json.dumps(record) + "\n"
        blob.upload_from_string(new_content)
    
    def _store_in_bigquery(self, record):
        """Store reject record in BigQuery"""
        table_id = f"{self.config['project']}.pipeline_audit.reject_records"
        
        errors = self.bq_client.insert_rows_json(
            self.bq_client.get_table(table_id), [record]
        )
        
        if errors:
            logging.error(f"BigQuery insert failed: {errors}")
```

#### **Configuration Framework:**

```yaml
# reject-config.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: reject-config
  namespace: data-pipelines
data:
  config.yaml: |
    pipelines:
      customer-etl:
        reject_threshold: 0.01  # 1%
        stop_on_threshold: true
        storage:
          gcs: true
          bigquery: true
        routing:
          - condition: "severity == 'CRITICAL'"
            action: "immediate_alert"
          - condition: "reject_code == 'DATA_QUALITY'"
            action: "store_and_retry"
      
      transaction-etl:
        reject_threshold: 0.005  # 0.5%
        stop_on_threshold: false
        storage:
          gcs: true
          bigquery: false
```

---

## 🚨 **3. Alerting Mechanism**

### **Solution: Prometheus + AlertManager + Custom Rules**

#### **Components:**
- **Prometheus**: Metrics collection and evaluation
- **AlertManager**: Alert routing and notification
- **Grafana**: Visualization and dashboards
- **Custom Exporters**: Pipeline-specific metrics

#### **Implementation:**

```yaml
# alerting-rules.yaml
apiVersion: monitoring.coreos.com/v1
kind: PrometheusRule
metadata:
  name: pipeline-alerts
  namespace: monitoring
spec:
  groups:
  - name: pipeline.rules
    rules:
    # High Reject Rate Alert
    - alert: HighRejectRate
      expr: |
        (
          rate(pipeline_records_rejected_total[5m]) / 
          rate(pipeline_records_processed_total[5m])
        ) > 0.01
      for: 2m
      labels:
        severity: warning
        team: data-engineering
      annotations:
        summary: "High reject rate detected in pipeline {{ $labels.pipeline_id }}"
        description: "Pipeline {{ $labels.pipeline_id }} has reject rate of {{ $value | humanizePercentage }}"
    
    # Pipeline Failure Alert
    - alert: PipelineFailure
      expr: pipeline_job_status{status="FAILED"} == 1
      for: 0m
      labels:
        severity: critical
        team: data-engineering
      annotations:
        summary: "Pipeline {{ $labels.pipeline_id }} failed"
        description: "Pipeline {{ $labels.pipeline_id }} job {{ $labels.job_id }} failed"
    
    # Long Running Pipeline
    - alert: LongRunningPipeline
      expr: |
        (time() - pipeline_job_start_time) > 3600  # 1 hour
        and pipeline_job_status{status="RUNNING"} == 1
      for: 5m
      labels:
        severity: warning
        team: data-engineering
      annotations:
        summary: "Pipeline {{ $labels.pipeline_id }} running too long"
        description: "Pipeline {{ $labels.pipeline_id }} has been running for {{ $value | humanizeDuration }}"
    
    # Data Freshness Alert
    - alert: StaleData
      expr: |
        (time() - pipeline_last_success_time) > 86400  # 24 hours
      for: 10m
      labels:
        severity: critical
        team: data-engineering
      annotations:
        summary: "Stale data detected in {{ $labels.pipeline_id }}"
        description: "Pipeline {{ $labels.pipeline_id }} hasn't succeeded in {{ $value | humanizeDuration }}"
```

#### **AlertManager Configuration:**

```yaml
# alertmanager-config.yaml
apiVersion: v1
kind: Secret
metadata:
  name: alertmanager-config
  namespace: monitoring
stringData:
  alertmanager.yml: |
    global:
      slack_api_url: 'https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK'
    
    route:
      group_by: ['alertname', 'pipeline_id']
      group_wait: 10s
      group_interval: 10s
      repeat_interval: 1h
      receiver: 'default'
      routes:
      - match:
          severity: critical
        receiver: 'critical-alerts'
      - match:
          team: data-engineering
        receiver: 'data-team'
    
    receivers:
    - name: 'default'
      slack_configs:
      - channel: '#alerts'
        title: 'Pipeline Alert'
        text: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
    
    - name: 'critical-alerts'
      slack_configs:
      - channel: '#critical-alerts'
        title: 'CRITICAL: Pipeline Alert'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
      email_configs:
      - to: 'oncall@company.com'
        subject: 'CRITICAL: Pipeline Alert'
        body: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
    
    - name: 'data-team'
      slack_configs:
      - channel: '#data-engineering'
        title: 'Data Pipeline Alert'
        text: '{{ range .Alerts }}{{ .Annotations.summary }}{{ end }}'
```

---

## 📈 **4. Monitoring vs. Alerting vs. Audit**

### **Monitoring: Centralized Failure Detection**

```python
# pipeline_monitor.py
from prometheus_client import Counter, Histogram, Gauge, start_http_server
import time

# Metrics
pipeline_jobs_total = Counter('pipeline_jobs_total', 'Total pipeline jobs', ['pipeline_id', 'status'])
pipeline_duration = Histogram('pipeline_duration_seconds', 'Pipeline duration', ['pipeline_id'])
pipeline_records_processed = Counter('pipeline_records_processed_total', 'Records processed', ['pipeline_id'])
pipeline_records_rejected = Counter('pipeline_records_rejected_total', 'Records rejected', ['pipeline_id'])
pipeline_last_success = Gauge('pipeline_last_success_time', 'Last successful run', ['pipeline_id'])

class PipelineMonitor:
    def __init__(self):
        start_http_server(8000)  # Prometheus metrics endpoint
    
    def record_job_start(self, pipeline_id, job_id):
        self.job_start_time = time.time()
        logging.info(f"Pipeline {pipeline_id} job {job_id} started")
    
    def record_job_completion(self, pipeline_id, job_id, status, records_processed, records_rejected):
        duration = time.time() - self.job_start_time
        
        # Update metrics
        pipeline_jobs_total.labels(pipeline_id=pipeline_id, status=status).inc()
        pipeline_duration.labels(pipeline_id=pipeline_id).observe(duration)
        pipeline_records_processed.labels(pipeline_id=pipeline_id).inc(records_processed)
        pipeline_records_rejected.labels(pipeline_id=pipeline_id).inc(records_rejected)
        
        if status == 'SUCCESS':
            pipeline_last_success.labels(pipeline_id=pipeline_id).set(time.time())
        
        # Structured logging
        log_entry = {
            "pipeline_id": pipeline_id,
            "job_id": job_id,
            "status": status,
            "duration": duration,
            "records_processed": records_processed,
            "records_rejected": records_rejected,
            "reject_rate": records_rejected / records_processed if records_processed > 0 else 0
        }
        
        logging.info(json.dumps(log_entry))
```

### **Alerting: Threshold-based Triggers**

```python
# threshold_alerter.py
class ThresholdAlerter:
    def __init__(self, config):
        self.config = config
        self.alert_client = AlertManagerClient()
    
    def check_thresholds(self, pipeline_id, metrics):
        """Check if metrics exceed configured thresholds"""
        pipeline_config = self.config.get(pipeline_id, {})
        
        # Reject rate threshold
        reject_threshold = pipeline_config.get('reject_threshold', 0.01)
        if metrics['reject_rate'] > reject_threshold:
            self._send_alert(
                pipeline_id, 
                'HIGH_REJECT_RATE',
                f"Reject rate {metrics['reject_rate']:.2%} exceeds threshold {reject_threshold:.2%}"
            )
            
            # Stop job if configured
            if pipeline_config.get('stop_on_threshold', False):
                self._stop_pipeline(pipeline_id)
        
        # Duration threshold
        duration_threshold = pipeline_config.get('max_duration', 3600)
        if metrics['duration'] > duration_threshold:
            self._send_alert(
                pipeline_id,
                'LONG_RUNNING_PIPELINE',
                f"Pipeline running for {metrics['duration']} seconds"
            )
    
    def _send_alert(self, pipeline_id, alert_type, message):
        alert = {
            "labels": {
                "alertname": alert_type,
                "pipeline_id": pipeline_id,
                "severity": "warning"
            },
            "annotations": {
                "summary": message,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        self.alert_client.send_alert(alert)
```

### **Audit: Summary of Pipeline Execution**

```sql
-- BigQuery Audit Tables
CREATE TABLE `project.pipeline_audit.job_executions` (
  job_id STRING,
  pipeline_id STRING,
  pipeline_name STRING,
  start_time TIMESTAMP,
  end_time TIMESTAMP,
  duration_seconds INT64,
  status STRING,
  source_system STRING,
  source_table STRING,
  target_system STRING,
  target_table STRING,
  records_processed INT64,
  records_rejected INT64,
  reject_percentage FLOAT64,
  error_message STRING,
  environment STRING,
  user_id STRING,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

CREATE TABLE `project.pipeline_audit.reject_records` (
  reject_id STRING,
  pipeline_id STRING,
  job_id STRING,
  reject_timestamp TIMESTAMP,
  reject_reason STRING,
  reject_code STRING,
  severity STRING,
  original_record JSON,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
);

-- Audit Views with Access Control
CREATE VIEW `project.pipeline_audit.job_executions_public` AS
SELECT 
  job_id,
  pipeline_id,
  pipeline_name,
  start_time,
  end_time,
  duration_seconds,
  status,
  records_processed,
  records_rejected,
  reject_percentage,
  environment
FROM `project.pipeline_audit.job_executions`
WHERE environment != 'prod' OR user_id = SESSION_USER();
```

---

## 🚀 **5. Integration and Migration Plan**

### **Phase 1: Foundation (Q4 2024)**

```yaml
# deployment-plan.yaml
phases:
  phase1_foundation:
    duration: "4 weeks"
    deliverables:
      - ELK Stack deployment
      - Prometheus + Grafana setup
      - Basic structured logging
      - Reject record framework
    
  phase2_integration:
    duration: "6 weeks"
    deliverables:
      - Pipeline instrumentation
      - Alert rule configuration
      - Dashboard creation
      - Access control setup
    
  phase3_migration:
    duration: "8 weeks"
    deliverables:
      - Blueprint integration
      - Data migration from Oracle
      - Production deployment
      - Training and documentation
```

### **Kubernetes Deployment:**

```bash
# Deploy complete observability stack
kubectl apply -f observability/
kubectl apply -f logging/
kubectl apply -f monitoring/

# Deploy pipeline components
kubectl apply -f pipelines/
kubectl apply -f reject-handling/
kubectl apply -f alerting/
```

### **Cost Comparison:**

| Component | Open Source | Managed Service | Annual Cost |
|-----------|-------------|-----------------|-------------|
| Logging | ELK Stack | Google Cloud Logging | $50K vs $200K |
| Monitoring | Prometheus | Google Cloud Monitoring | $20K vs $100K |
| Alerting | AlertManager | PagerDuty | $5K vs $50K |
| **Total** | **$75K** | **$350K** | **79% Savings** |

---

## 📊 **Key Benefits**

1. **Cost Effective**: 79% cost savings vs managed services
2. **Vendor Agnostic**: No cloud provider lock-in
3. **Highly Customizable**: Full control over configuration
4. **Scalable**: Kubernetes-native horizontal scaling
5. **Open Standards**: Prometheus, OpenTelemetry compatibility
6. **Rich Ecosystem**: Extensive plugin and integration support

This solution provides enterprise-grade observability while maintaining flexibility and cost efficiency for your data pipeline requirements.