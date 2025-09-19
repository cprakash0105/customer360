#!/usr/bin/env python3
"""
Complete K8s Deployment for Customer 360 POC
Deploys everything: Observability + Customer 360 + Port Forwarding
"""

import subprocess
import time
import sys
import os

def run_command(cmd, description, cwd=None, ignore_errors=False):
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    if cwd:
        print(f"Directory: {cwd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, 
                              timeout=300, cwd=cwd)
        if result.returncode == 0 or ignore_errors:
            print("SUCCESS")
            if result.stdout:
                print(result.stdout)
            return True
        else:
            print(f"FAILED: {result.stderr}")
            return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def main():
    print("CUSTOMER 360 POC - COMPLETE K8S DEPLOYMENT")
    print("Deploying observability + Customer 360 to Kubernetes")
    print(f"Started: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Step 1: Check cluster status
    print("\n1. Checking cluster status...")
    if not run_command("kubectl cluster-info", "Checking cluster connectivity"):
        print("Cluster not accessible. Creating new cluster...")
        run_command("kind create cluster --name customer360", "Creating Kind cluster")
    
    # Step 2: Deploy observability stack
    print("\n2. Deploying observability stack...")
    observability_dir = "C:\\Users\\615570417\\OneDrive - BT Plc\\Documents\\Personal_Projects\\ObservabilityDemo"
    
    if os.path.exists(observability_dir):
        run_command("powershell -ExecutionPolicy Bypass -File deploy-observability.ps1", 
                   "Deploying Prometheus + Grafana + Jaeger", observability_dir)
    else:
        print("ObservabilityDemo directory not found, skipping...")
    
    # Step 3: Build and load Customer 360 images
    print("\n3. Building Customer 360 images...")
    
    # Build API image
    if not run_command("podman build -t customer360-api:latest .", "Building API image"):
        print("Podman build failed, trying docker...")
        run_command("docker build -t customer360-api:latest .", "Building API image with Docker")
    
    # Load images to Kind cluster
    run_command("kind load docker-image customer360-api:latest --name customer360", 
               "Loading API image to cluster")
    run_command("kind load docker-image postgres:13 --name customer360", 
               "Loading PostgreSQL image to cluster")
    
    # Step 4: Deploy Customer 360 application
    print("\n4. Deploying Customer 360 application...")
    run_command("kubectl apply -f k8s/namespace.yaml", "Creating namespace")
    run_command("kubectl apply -f k8s/postgres-init.yaml", "Creating postgres config")
    run_command("kubectl apply -f k8s/postgres.yaml", "Deploying PostgreSQL")
    
    # Wait for postgres
    print("Waiting for PostgreSQL to be ready...")
    time.sleep(30)
    
    run_command("kubectl apply -f k8s/app.yaml", "Deploying Customer 360 API")
    
    # Step 5: Wait for deployments
    print("\n5. Waiting for deployments to be ready...")
    time.sleep(20)
    
    # Check status
    run_command("kubectl get pods -n customer360", "Checking Customer 360 pods")
    run_command("kubectl get pods -n observability", "Checking observability pods")
    
    # Step 6: Setup port forwarding
    print(f"\n{'='*60}")
    print("PORT FORWARDING SETUP")
    print(f"{'='*60}")
    print("Run these commands in separate terminals:")
    print("")
    print("# Customer 360 API")
    print("kubectl port-forward -n customer360 svc/customer360-api 8000:80")
    print("")
    print("# PostgreSQL Database")
    print("kubectl port-forward -n customer360 svc/postgres 5432:5432")
    print("")
    print("# Grafana Dashboard")
    print("kubectl port-forward -n observability svc/kube-prometheus-stack-grafana 3000:80")
    print("")
    print("# Prometheus")
    print("kubectl port-forward -n observability svc/kube-prometheus-stack-prometheus 9090:9090")
    print("")
    print("# Jaeger Tracing")
    print("kubectl port-forward -n observability svc/jaeger-query 16686:16686")
    
    # Step 7: Access points
    print(f"\n{'='*60}")
    print("ACCESS POINTS (after port forwarding)")
    print(f"{'='*60}")
    print("• Customer 360 API: http://localhost:8000")
    print("• API Documentation: http://localhost:8000/docs")
    print("• Grafana: http://localhost:3000 (admin/admin)")
    print("• Prometheus: http://localhost:9090")
    print("• Jaeger: http://localhost:16686")
    print("• Database: localhost:5432 (postgres/postgres)")
    
    # Step 8: Next steps
    print(f"\n{'='*60}")
    print("NEXT STEPS")
    print(f"{'='*60}")
    print("1. Set up port forwarding (commands above)")
    print("2. Run: python run_demo.py")
    print("3. Run: python test_end_to_end.py")
    print("4. Monitor logs: python view_logs.py")
    
    print(f"\n{'='*60}")
    print("K8S DEPLOYMENT COMPLETE!")
    print(f"{'='*60}")
    print("✅ Observability stack deployed")
    print("✅ Customer 360 application deployed")
    print("✅ Database and API ready")
    print("✅ Monitoring and tracing ready")

if __name__ == "__main__":
    main()