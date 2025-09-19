@echo off
title Customer 360 POC - Full Stack Setup
color 0A

echo.
echo ================================================================================
echo   CUSTOMER 360 POC - FULL STACK SETUP
echo   Kubernetes + Observability + Data Governance
echo ================================================================================
echo.

:MENU
echo Choose your setup option:
echo.
echo [1] Complete Full Stack Setup (K8s + Observability + Data Governance)
echo [2] Setup K8s + API Only
echo [3] Setup Observability Stack Only
echo [4] Setup Data Governance Only
echo [5] Check All Services Status
echo [6] Run Full Stack Demo
echo [7] Cleanup Everything
echo [8] Exit
echo.
set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto FULL_STACK_SETUP
if "%choice%"=="2" goto K8S_ONLY
if "%choice%"=="3" goto OBSERVABILITY_ONLY
if "%choice%"=="4" goto GOVERNANCE_ONLY
if "%choice%"=="5" goto CHECK_STATUS
if "%choice%"=="6" goto RUN_DEMO
if "%choice%"=="7" goto CLEANUP
if "%choice%"=="8" goto EXIT
goto MENU

:FULL_STACK_SETUP
echo.
echo ================================================================================
echo   COMPLETE FULL STACK SETUP
echo ================================================================================
echo.

echo Phase 1: Setting up Kubernetes + API...
call scripts\run_podman_k8s_demo.bat
if errorlevel 1 (
    echo ❌ K8s setup failed!
    pause
    goto MENU
)

echo.
echo Phase 2: Setting up Observability Stack...
echo Starting Prometheus, Grafana, Kibana, Jaeger...
cd observability
podman-compose -f docker-compose.observability.yml up -d
cd ..

echo.
echo Phase 3: Setting up Data Governance...
echo Starting OpenMetadata, Airflow...
cd data-governance
podman-compose -f openmetadata-docker-compose.yml up -d
cd ..

echo.
echo ⏳ Waiting for all services to stabilize...
timeout /t 60

goto SHOW_URLS

:K8S_ONLY
echo.
echo ================================================================================
echo   KUBERNETES + API SETUP
echo ================================================================================
echo.
call scripts\run_podman_k8s_demo.bat
goto MENU

:OBSERVABILITY_ONLY
echo.
echo ================================================================================
echo   OBSERVABILITY STACK SETUP
echo ================================================================================
echo.
echo Starting observability services...
cd observability
podman-compose -f docker-compose.observability.yml up -d
cd ..
echo.
echo ✅ Observability stack started!
echo • Grafana: http://localhost:3000 (admin/admin123)
echo • Prometheus: http://localhost:9090
echo • Kibana: http://localhost:5601
echo • Jaeger: http://localhost:16686
pause
goto MENU

:GOVERNANCE_ONLY
echo.
echo ================================================================================
echo   DATA GOVERNANCE SETUP
echo ================================================================================
echo.
echo Starting data governance services...
cd data-governance
podman-compose -f openmetadata-docker-compose.yml up -d
cd ..
echo.
echo ⏳ Waiting for services to initialize...
timeout /t 60
echo.
echo ✅ Data governance stack started!
echo • OpenMetadata: http://localhost:8585 (admin/admin)
echo • Airflow: http://localhost:8080 (admin/admin)
pause
goto MENU

:CHECK_STATUS
echo.
echo ================================================================================
echo   FULL STACK STATUS CHECK
echo ================================================================================
echo.

echo Checking Kubernetes...
kubectl get pods -n customer360
echo.

echo Checking Observability Services...
echo Grafana:
curl -s -o nul -w "%%{http_code}" http://localhost:3000 && echo " ✅ Running" || echo " ❌ Not accessible"
echo Prometheus:
curl -s -o nul -w "%%{http_code}" http://localhost:9090 && echo " ✅ Running" || echo " ❌ Not accessible"
echo Kibana:
curl -s -o nul -w "%%{http_code}" http://localhost:5601 && echo " ✅ Running" || echo " ❌ Not accessible"
echo Jaeger:
curl -s -o nul -w "%%{http_code}" http://localhost:16686 && echo " ✅ Running" || echo " ❌ Not accessible"
echo.

echo Checking Data Governance Services...
echo OpenMetadata:
curl -s -o nul -w "%%{http_code}" http://localhost:8585 && echo " ✅ Running" || echo " ❌ Not accessible"
echo Airflow:
curl -s -o nul -w "%%{http_code}" http://localhost:8080 && echo " ✅ Running" || echo " ❌ Not accessible"
echo.

echo Checking Main API...
curl -s http://localhost:8000/health
echo.

pause
goto MENU

:RUN_DEMO
echo.
echo ================================================================================
echo   RUNNING FULL STACK DEMO
echo ================================================================================
echo.

python k8s_full_stack_demo.py
if errorlevel 1 (
    echo ❌ Demo failed! Check service status first.
    pause
)
goto MENU

:SHOW_URLS
echo.
echo ================================================================================
echo   FULL STACK DEPLOYMENT COMPLETE! 🎉
echo ================================================================================
echo.

echo 🎯 Core Application:
echo • API Documentation: http://localhost:8000/docs
echo • Executive Dashboard: http://localhost:8000/executive/kpis
echo • Health Check: http://localhost:8000/health
echo.

echo 📊 Observability Stack:
echo • Grafana Dashboard: http://localhost:3000 (admin/admin123)
echo • Prometheus Metrics: http://localhost:9090
echo • Kibana Logs: http://localhost:5601
echo • Jaeger Tracing: http://localhost:16686
echo.

echo 🏛️ Data Governance:
echo • OpenMetadata Catalog: http://localhost:8585 (admin/admin)
echo • Airflow Pipelines: http://localhost:8080 (admin/admin)
echo • Data Lineage API: http://localhost:8000/governance/lineage
echo • Data Quality API: http://localhost:8000/governance/data-quality
echo.

echo 🚀 Ready to run full stack demo!
echo Run: python k8s_full_stack_demo.py
echo.
pause
goto MENU

:CLEANUP
echo.
echo ================================================================================
echo   CLEANUP EVERYTHING
echo ================================================================================
echo.

echo ⚠️  This will delete ALL services and data!
set /p confirm="Are you sure? (y/N): "
if /i not "%confirm%"=="y" goto MENU

echo.
echo Stopping port forwarding...
taskkill /f /im kubectl.exe 2>nul

echo.
echo Cleaning up Kubernetes...
kind delete cluster --name customer360

echo.
echo Cleaning up Observability...
cd observability
podman-compose -f docker-compose.observability.yml down -v
cd ..

echo.
echo Cleaning up Data Governance...
cd data-governance
podman-compose -f openmetadata-docker-compose.yml down -v
cd ..

echo.
echo Cleaning up Podman images...
podman rmi customer360-api:latest 2>nul
podman system prune -f

echo.
echo ✅ Complete cleanup finished!
pause
goto MENU

:EXIT
echo.
echo Thank you for using Customer 360 Full Stack Demo!
echo.
exit /b 0