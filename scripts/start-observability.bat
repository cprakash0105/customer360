@echo off
echo Starting Customer 360 Observability Stack...
echo.

echo 1. Starting observability services...
cd observability
podman-compose -f docker-compose.observability.yml up -d

echo.
echo 2. Waiting for services to be ready...
timeout /t 30

echo.
echo 3. Services started successfully!
echo.
echo Access URLs:
echo - Grafana Dashboard: http://localhost:3000 (admin/admin123)
echo - Prometheus: http://localhost:9090
echo - Kibana: http://localhost:5601
echo - Jaeger Tracing: http://localhost:16686
echo - Alertmanager: http://localhost:9093
echo.
echo 4. Starting main application...
cd ..
podman-compose up -d

echo.
echo 5. Executive Dashboard URLs:
echo - API Docs: http://localhost:8000/docs
echo - Executive KPIs: http://localhost:8000/executive/kpis
echo - Business Dashboard: http://localhost:8000/executive/dashboard
echo - Metrics: http://localhost:8000/metrics
echo.

pause