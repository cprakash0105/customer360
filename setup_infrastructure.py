#!/usr/bin/env python3
"""
Customer 360 POC - Infrastructure Setup
Sets up K8s cluster and core services
"""

import subprocess
import time
import sys

def run_command(cmd, description):
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print("SUCCESS")
            return True
        else:
            print(f"FAILED: {result.stderr}")
            return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def main():
    print("CUSTOMER 360 POC - INFRASTRUCTURE SETUP")
    print("Setting up Kubernetes cluster and core services")
    
    # Step 1: Create Kind cluster
    print("\n1. Creating Kubernetes cluster...")
    if not run_command("scripts\\create-kind-cluster.bat", "Creating Kind cluster"):
        print("Cluster creation failed. Continuing with local setup...")
    else:
        time.sleep(10)
        
        # Step 2: Deploy to K8s
        print("\n2. Deploying Customer 360 to Kubernetes...")
        if not run_command("kubectl apply -f k8s\\", "Deploying to K8s"):
            print("K8s deployment failed")
        else:
            time.sleep(5)
            
            # Step 3: Port forwarding info
            print(f"\n{'='*60}")
            print("PORT FORWARDING REQUIRED")
            print(f"{'='*60}")
            print("Run this in a separate terminal:")
            print("kubectl port-forward svc/customer360-api 8000:80 -n customer360")
    
    # Step 4: Start PostgreSQL
    print("\n3. Starting PostgreSQL database...")
    if not run_command("docker-compose up -d", "Starting PostgreSQL"):
        print("Database startup failed")
    
    print(f"\n{'='*60}")
    print("INFRASTRUCTURE SETUP COMPLETE")
    print(f"{'='*60}")
    print("Next steps:")
    print("1. Run: python start_observability.py")
    print("2. Run: python run_demo.py")
    
    print(f"\nAccess points:")
    print("• API: http://localhost:8000")
    print("• API Docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main()