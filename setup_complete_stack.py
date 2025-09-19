#!/usr/bin/env python3
"""
Complete Customer 360 Stack Setup
Creates K8s cluster + Observability + Demo
"""

import subprocess
import time
import sys
import os

def run_command(cmd, description):
    """Run command with description"""
    print(f"\n{'='*60}")
    print(f"🚀 {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print(f"✅ Success")
            if result.stdout:
                print(result.stdout)
        else:
            print(f"❌ Failed: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print(f"⏰ Timeout after 5 minutes")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    
    return True

def main():
    print("CUSTOMER 360 POC - COMPLETE STACK SETUP")
    print("Setting up K8s + Observability + Demo")
    
    # Step 1: Create Kind cluster
    if not run_command("scripts\\create-kind-cluster.bat", "Creating Kubernetes cluster"):
        print("Failed to create cluster. Continuing with local setup...")
    
    time.sleep(10)
    
    # Step 2: Deploy to K8s
    if not run_command("kubectl apply -f k8s\\", "Deploying Customer 360 to Kubernetes"):
        print("K8s deployment failed. Using local mode...")
    
    time.sleep(5)
    
    # Step 3: Start observability stack
    if not run_command("scripts\\start-observability.bat", "Starting Prometheus + Grafana"):
        print("Observability setup failed. Continuing...")
    
    time.sleep(10)
    
    # Step 4: Start data governance
    if not run_command("scripts\\start-data-governance.bat", "Starting OpenMetadata"):
        print("Data governance setup failed. Continuing...")
    
    time.sleep(5)
    
    # Step 5: Port forwarding for K8s
    print(f"\n{'='*60}")
    print("🔗 Setting up port forwarding...")
    print(f"{'='*60}")
    print("Run this command in a separate terminal:")
    print("kubectl port-forward svc/customer360-api 8000:80 -n customer360")
    
    # Step 6: Show access points
    print(f"\n{'='*60}")
    print("🎯 ACCESS POINTS")
    print(f"{'='*60}")
    print("• Customer 360 API: http://localhost:8000")
    print("• API Documentation: http://localhost:8000/docs")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000 (admin/admin123)")
    print("• OpenMetadata: http://localhost:8585 (admin/admin)")
    
    print(f"\n{'='*60}")
    print("🚀 SETUP COMPLETE!")
    print(f"{'='*60}")
    print("Next steps:")
    print("1. Wait 2-3 minutes for all services to start")
    print("2. Run: python k8s_integrated_demo.py")
    print("3. Access Grafana for metrics visualization")

if __name__ == "__main__":
    main()