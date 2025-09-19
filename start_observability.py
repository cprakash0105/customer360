#!/usr/bin/env python3
"""
Customer 360 POC - Observability & Data Governance
Starts Prometheus, Grafana, OpenMetadata, ELK stack
"""

import subprocess
import time
import sys
import os

def run_command(cmd, description, cwd=None):
    print(f"\n{'='*60}")
    print(f"STEP: {description}")
    print(f"{'='*60}")
    print(f"Command: {cmd}")
    if cwd:
        print(f"Directory: {cwd}")
    
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, 
                              timeout=120, cwd=cwd)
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
    print("CUSTOMER 360 POC - OBSERVABILITY & DATA GOVERNANCE")
    print("Starting monitoring and governance stack")
    
    # Step 1: Start Observability Stack
    print("\n1. Starting Prometheus + Grafana + ELK...")
    observability_dir = os.path.join(os.getcwd(), "observability")
    if not run_command("docker-compose -f docker-compose.observability.yml up -d", 
                      "Starting observability stack", observability_dir):
        print("Observability stack failed to start")
    else:
        print("Waiting for services to initialize...")
        time.sleep(30)
    
    # Step 2: Start Data Governance
    print("\n2. Starting OpenMetadata...")
    governance_dir = os.path.join(os.getcwd(), "data-governance")
    if not run_command("docker-compose -f openmetadata-docker-compose.yml up -d", 
                      "Starting OpenMetadata", governance_dir):
        print("OpenMetadata failed to start")
    else:
        print("Waiting for OpenMetadata to initialize...")
        time.sleep(45)
    
    # Step 3: Check service status
    print("\n3. Checking service status...")
    services = [
        ("Prometheus", "http://localhost:9090"),
        ("Grafana", "http://localhost:3000"),
        ("Elasticsearch", "http://localhost:9200"),
        ("Kibana", "http://localhost:5601"),
        ("OpenMetadata", "http://localhost:8585")
    ]
    
    for service, url in services:
        try:
            import requests
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                print(f"✅ {service}: {url}")
            else:
                print(f"⚠️  {service}: {url} (Status: {response.status_code})")
        except:
            print(f"❌ {service}: {url} (Not responding)")
    
    print(f"\n{'='*60}")
    print("OBSERVABILITY STACK READY")
    print(f"{'='*60}")
    
    print("Access Points:")
    print("• Prometheus: http://localhost:9090")
    print("• Grafana: http://localhost:3000 (admin/admin123)")
    print("• Kibana: http://localhost:5601")
    print("• OpenMetadata: http://localhost:8585 (admin/admin)")
    print("• Jaeger: http://localhost:16686")
    
    print(f"\nNext step:")
    print("• Run: python run_demo.py")
    
    print(f"\nTo stop all services:")
    print("• docker-compose -f observability/docker-compose.observability.yml down")
    print("• docker-compose -f data-governance/openmetadata-docker-compose.yml down")

if __name__ == "__main__":
    main()