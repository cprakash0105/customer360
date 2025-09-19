# Customer 360 POC - Kubernetes Integrated Demo

## 🚀 Quick Start

### Option 1: Automated Setup with Podman (Recommended)
```bash
# Run the Podman-compatible setup script
scripts\run_podman_k8s_demo.bat

# Choose option 1 for full setup + demo
```

### Option 2: Manual Setup
```bash
# 1. Build Podman image
podman build -t customer360-api:latest .

# 2. Create Kind cluster
kind create cluster --name customer360 --config scripts/kind-config.yaml

# 3. Load images
podman save customer360-api:latest | kind load image-archive /dev/stdin --name customer360
podman pull postgres:13
podman save postgres:13 | kind load image-archive /dev/stdin --name customer360

# 4. Deploy to Kubernetes
kubectl apply -f k8s/

# 5. Wait for pods
kubectl wait --for=condition=ready pod -l app=postgres -n customer360 --timeout=300s
kubectl wait --for=condition=ready pod -l app=customer360-api -n customer360 --timeout=300s

# 6. Port forward
kubectl port-forward svc/customer360-api 8000:80 -n customer360
```

## 🎭 Demo Options

### Interactive Demo (Recommended for Presentations)
```bash
python k8s_demo_interactive.py
```
- Multiple pre-configured scenarios
- Different customer types and cities
- Interactive scenario selection
- Professional presentation format

### Simple Demo (Quick Testing)
```bash
python k8s_integrated_demo.py
```
- Random scenario generation
- Quick execution
- Basic output format

### Original Demo (Specific Scenario)
```bash
python demo_tom_bengaluru.py
```
- Fixed Tom/Bengaluru scenario
- Detailed step-by-step output

## 📋 Available Demo Scenarios

| Scenario | Customer | Location | Tier | City |
|----------|----------|----------|------|------|
| Mumbai Premium | Sarah Johnson | Phoenix MarketCity | Premium | Mumbai |
| Bengaluru Tech | Raj Patel | Forum Mall Starbucks | Gold | Bengaluru |
| Delhi Family | Priya Sharma | Select City Walk KFC | Silver | Delhi |
| Chennai Student | Arjun Kumar | Express Avenue Subway | Bronze | Chennai |
| Hyderabad Executive | Meera Reddy | Inorbit Mall Pizza Hut | Platinum | Hyderabad |

## 🔧 Customization

### Adding New Scenarios
Edit `demo_scenarios.json`:
```json
{
  "scenarios": [
    {
      "id": "new_scenario",
      "name": "Custom Scenario Name",
      "customer": {
        "name": "Customer Name",
        "phone": "+919876543XXX",
        "tier": "premium"
      },
      "location": {
        "name": "Location Name",
        "partner": "partner_name",
        "city": "City Name",
        "latitude": 12.9698,
        "longitude": 77.7500
      }
    }
  ]
}
```

### Demo Settings
```json
{
  "demo_settings": {
    "api_timeout": 10,
    "step_delay": 1,
    "show_detailed_responses": false,
    "auto_cleanup": false
  }
}
```

## 🛠️ Troubleshooting

### Common Issues

**API Not Responding**
```bash
# Check port forwarding
netstat -an | findstr :8000

# Restart port forwarding
kubectl port-forward svc/customer360-api 8000:80 -n customer360
```

**Pods Not Ready**
```bash
# Check pod status
kubectl get pods -n customer360

# Check logs
kubectl logs -l app=customer360-api -n customer360
```

**Cluster Issues**
```bash
# Recreate cluster
kind delete cluster --name customer360
scripts\run_k8s_demo.bat  # Choose option 1
```

## 📊 Access Points

- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Executive KPIs**: http://localhost:8000/executive/kpis
- **Customer Profile**: http://localhost:8000/customers/{phone}
- **Active Offers**: http://localhost:8000/customers/{phone}/offers

## 🧹 Cleanup

```bash
# Using script (recommended)
scripts\run_podman_k8s_demo.bat  # Choose option 4

# Manual cleanup
kind delete cluster --name customer360
podman rmi customer360-api:latest
```

## 🎯 Demo Flow

1. **System Health Check** - Verify K8s cluster and API
2. **Customer Onboarding** - Add customer to system
3. **Location Setup** - Configure geofence and partner
4. **Mobile Recharge** - Customer recharges mobile
5. **Geofence Entry** - Customer enters location
6. **AI/ML Prediction** - Run propensity model
7. **Offer Generation** - Create personalized offers
8. **Executive KPIs** - Show business metrics
9. **Data Governance** - Compliance tracking

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Kind Cluster  │    │  Customer360 API │    │   PostgreSQL    │
│                 │    │                 │    │                 │
│  ┌───────────┐  │    │  ┌───────────┐  │    │  ┌───────────┐  │
│  │    Pod    │  │◄───┤  │  Service  │  │◄───┤  │  Service  │  │
│  └───────────┘  │    │  └───────────┘  │    │  └───────────┘  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         ▲                        ▲                        ▲
         │                        │                        │
    Port Forward              LoadBalancer              ClusterIP
    localhost:8000                 :80                    :5432
```

## 📈 Business Value Demonstrated

- ✅ **Real-time Marketing**: Location-based offer triggers
- ✅ **AI/ML Personalization**: Propensity scoring engine  
- ✅ **Cloud-Native**: Kubernetes deployment ready
- ✅ **Enterprise Scale**: Microservices architecture
- ✅ **Data Governance**: GDPR compliance built-in
- ✅ **Observability**: Full monitoring and alerting
- ✅ **Partner Ecosystem**: Multi-tenant support