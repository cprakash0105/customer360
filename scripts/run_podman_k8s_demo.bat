@echo off
title Customer 360 POC - Podman + Kubernetes Demo
color 0A

echo.
echo ================================================================================
echo   CUSTOMER 360 POC - PODMAN + KUBERNETES DEMO
echo ================================================================================
echo.

:MENU
echo Choose your option:
echo.
echo [1] Full Setup + Demo (First time setup)
echo [2] Quick Demo (Cluster already running)
echo [3] Check Cluster Status
echo [4] Cleanup Everything
echo [5] Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" goto FULL_SETUP
if "%choice%"=="2" goto QUICK_DEMO
if "%choice%"=="3" goto CHECK_STATUS
if "%choice%"=="4" goto CLEANUP
if "%choice%"=="5" goto EXIT
goto MENU

:FULL_SETUP
echo.
echo ================================================================================
echo   FULL SETUP + DEMO (Using Podman)
echo ================================================================================
echo.

echo Step 1: Building Podman image...
podman build -t customer360-api:latest .
if errorlevel 1 (
    echo ❌ Podman build failed!
    echo 💡 Make sure Podman is installed and running
    pause
    goto MENU
)

echo.
echo Step 2: Creating Kind cluster...
kind create cluster --name customer360 --config scripts/kind-config.yaml
if errorlevel 1 (
    echo ❌ Kind cluster creation failed!
    echo 💡 Make sure Kind is installed
    pause
    goto MENU
)

echo.
echo Step 3: Loading images into cluster...
echo Loading customer360-api image...
podman save customer360-api:latest | kind load image-archive /dev/stdin --name customer360

echo Loading postgres image...
podman pull postgres:13
podman save postgres:13 | kind load image-archive /dev/stdin --name customer360

echo.
echo Step 4: Applying Kubernetes manifests...
kubectl apply -f k8s/
if errorlevel 1 (
    echo ❌ Kubernetes deployment failed!
    pause
    goto MENU
)

echo.
echo Step 5: Waiting for pods to be ready...
echo This may take a few minutes...
kubectl wait --for=condition=ready pod -l app=postgres -n customer360 --timeout=300s
kubectl wait --for=condition=ready pod -l app=customer360-api -n customer360 --timeout=300s

echo.
echo Step 6: Setting up port forwarding...
start /min kubectl port-forward svc/customer360-api 8000:80 -n customer360

echo.
echo ⏳ Waiting for services to stabilize...
timeout /t 15

goto RUN_DEMO

:QUICK_DEMO
echo.
echo ================================================================================
echo   QUICK DEMO (Using existing cluster)
echo ================================================================================
echo.

echo Checking cluster status...
kubectl get pods -n customer360
if errorlevel 1 (
    echo ❌ Cluster not found! Use option 1 for full setup.
    pause
    goto MENU
)

echo.
echo Ensuring port forwarding...
taskkill /f /im kubectl.exe 2>nul
start /min kubectl port-forward svc/customer360-api 8000:80 -n customer360
timeout /t 5

goto RUN_DEMO

:RUN_DEMO
echo.
echo ================================================================================
echo   RUNNING INTEGRATED DEMO
echo ================================================================================
echo.

echo Running interactive demo...
python k8s_demo_interactive.py
if errorlevel 1 (
    echo ❌ Demo execution failed!
    echo.
    echo Troubleshooting:
    echo 1. Check if port forwarding is active: netstat -an | findstr :8000
    echo 2. Check pod status: kubectl get pods -n customer360
    echo 3. Check logs: kubectl logs -l app=customer360-api -n customer360
    echo 4. Verify Podman images: podman images
    pause
    goto MENU
)

echo.
echo ✅ Demo completed successfully!
echo.
echo Additional commands:
echo • View pods: kubectl get pods -n customer360
echo • View logs: kubectl logs -l app=customer360-api -n customer360
echo • API docs: http://localhost:8000/docs
echo • Podman images: podman images
echo.
pause
goto MENU

:CHECK_STATUS
echo.
echo ================================================================================
echo   CLUSTER STATUS CHECK
echo ================================================================================
echo.

echo Checking Kind cluster...
kind get clusters
echo.

echo Checking Podman images...
podman images | findstr customer360
echo.

echo Checking Kubernetes pods...
kubectl get pods -n customer360
echo.

echo Checking services...
kubectl get svc -n customer360
echo.

echo Checking port forwarding...
netstat -an | findstr :8000
echo.

echo Testing API health...
curl -s http://localhost:8000/health
echo.

pause
goto MENU

:CLEANUP
echo.
echo ================================================================================
echo   CLEANUP EVERYTHING
echo ================================================================================
echo.

echo ⚠️  This will delete the entire cluster and all data!
set /p confirm="Are you sure? (y/N): "
if /i not "%confirm%"=="y" goto MENU

echo.
echo Stopping port forwarding...
taskkill /f /im kubectl.exe 2>nul

echo.
echo Deleting Kind cluster...
kind delete cluster --name customer360

echo.
echo Cleaning up Podman images...
podman rmi customer360-api:latest 2>nul
podman rmi postgres:13 2>nul

echo.
echo ✅ Cleanup completed!
pause
goto MENU

:EXIT
echo.
echo Thank you for using Customer 360 POC Demo with Podman!
echo.
exit /b 0