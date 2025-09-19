@echo off
echo Creating Kind cluster for Customer 360 POC...

echo 1. Creating cluster...
kind create cluster --name customer360 --config scripts/kind-config.yaml

echo 2. Loading local images...
kind load docker-image postgres:latest --name customer360

echo 3. Applying Kubernetes manifests...
kubectl apply -f k8s/

echo 4. Waiting for pods to be ready...
kubectl wait --for=condition=ready pod -l app=postgres -n customer360 --timeout=300s

echo 5. Port forwarding API...
start kubectl port-forward svc/customer360-api 8000:80 -n customer360

echo.
echo Cluster ready! API available at: http://localhost:8000
pause