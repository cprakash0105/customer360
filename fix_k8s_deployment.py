#!/usr/bin/env python3
"""
Fix K8s Deployment for Customer 360 POC
Handles existing cluster and deploys properly
"""

import subprocess
import time
import sys

def run_command(cmd, description, ignore_errors=False):
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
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

def check_cluster_status():
    """Check if cluster exists and is running"""
    print("CUSTOMER 360 POC - K8S DEPLOYMENT FIX")
    print("Checking existing cluster status...")
    
    # Check if cluster exists
    result = subprocess.run("kind get clusters", shell=True, capture_output=True, text=True)
    if "customer360" in result.stdout:
        print("Kind cluster 'customer360' exists")
        
        # Check cluster health
        result = subprocess.run("kubectl get nodes", shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print("Cluster is accessible")
            return True
        else:
            print("Cluster not accessible")
            return False
    else:
        print("Cluster 'customer360' not found")
        return False

def fix_deployment():
    """Fix the K8s deployment"""
    
    # Delete existing failed pods
    run_command("kubectl delete pods --all -n customer360", "Cleaning up failed pods", ignore_errors=True)
    
    # Apply namespace first
    run_command("kubectl apply -f k8s\\namespace.yaml", "Creating namespace")
    
    # Apply postgres init configmap
    run_command("kubectl apply -f k8s\\postgres-init.yaml", "Creating postgres init config")
    
    # Apply fixed postgres deployment
    run_command("kubectl apply -f k8s\\postgres.yaml", "Deploying PostgreSQL")
    
    # Wait for postgres to be ready
    print("\nWaiting for PostgreSQL to be ready...")
    time.sleep(30)
    
    # Build and load API image
    run_command("docker build -t customer360-api:latest .", "Building API image")
    run_command("kind load docker-image customer360-api:latest --name customer360", "Loading image to cluster")
    
    # Deploy API
    run_command("kubectl apply -f k8s\\app.yaml", "Deploying Customer 360 API")
    
    # Wait for deployment
    print("\nWaiting for deployments to be ready...")
    time.sleep(20)
    
    # Check status
    run_command("kubectl get pods -n customer360", "Checking pod status")
    
    # Setup port forwarding info
    print(f"\n{'='*60}")
    print("PORT FORWARDING SETUP")
    print(f"{'='*60}")
    print("Run these commands in separate terminals:")
    print("1. kubectl port-forward svc/customer360-api 8000:80 -n customer360")
    print("2. kubectl port-forward svc/postgres 5432:5432 -n customer360")
    
    print(f"\n{'='*60}")
    print("K8S DEPLOYMENT COMPLETE")
    print(f"{'='*60}")
    print("Access points (after port forwarding):")
    print("• API: http://localhost:8000")
    print("• API Docs: http://localhost:8000/docs")
    print("• Database: localhost:5432")

def main():
    if check_cluster_status():
        fix_deployment()
    else:
        print("\nCluster not ready. Run: kind create cluster --name customer360")
        sys.exit(1)

if __name__ == "__main__":
    main()