# Customer 360 Location-Based Marketing POC

A minimal viable demo of location-based marketing for telecom customers using geofencing and real-time offer triggers.

## Architecture

```
Customer Location → FastAPI → PostgreSQL → Offer Engine → SMS/Email
```

## Features

✅ **Location Trigger Service**: Detects when customers enter partner store geofences  
✅ **Offer Engine**: Rule-based logic for personalized offers  
✅ **Mock Messaging**: Simulated SMS/Email via logs  
✅ **Customer 360 Data**: Customer profiles, location history, offers  
✅ **GitOps Ready**: Kubernetes manifests + GitLab CI/CD  

## Quick Start

### Local Development

1. **Start Services**
```bash
docker-compose up -d
```

2. **Test API**
```bash
curl http://localhost:8000/health
```

3. **Run Demo**
```bash
python scripts/simulate_events.py
```

### Demo Scenario

1. **Rahul** walks near Phoenix Mall Subway
2. Recharges ₹200 (above ₹150 threshold)  
3. Enters geofence → Triggers offer: "₹100 Subway coupon on ₹300+ spend"
4. **Priya** recharges ₹150 and enters KFC geofence
5. Gets ₹75 KFC coupon offer

## API Endpoints

- `POST /location-event` - Process customer location
- `POST /recharge` - Process customer recharge  
- `GET /customers/{phone}/offers` - Get active offers
- `GET /health` - Health check

## Database Schema

- **customers**: Profile, balance, tier
- **locations**: Store coordinates, geofence radius, partner offers
- **location_events**: Customer location history
- **offers**: Generated coupons and offers

## Kubernetes Deployment

```bash
kubectl apply -f k8s/
```

## GitOps with ArgoCD

1. Connect ArgoCD to this repo
2. Create Application pointing to `k8s/` folder
3. Auto-sync enabled for continuous deployment

## Mock Data

- 3 customers (Rahul, Priya, Amit)
- 3 partner locations (Subway, Starbucks, KFC)
- Geofence radius: 50-75 meters
- Offer rules: Recharge thresholds + location proximity

## Logs & Monitoring

- Marketing messages logged to console
- Location events tracked in database
- Health checks for Kubernetes probes

---

**Tech Stack**: FastAPI, PostgreSQL, Docker, Kubernetes, GitLab CI/CD