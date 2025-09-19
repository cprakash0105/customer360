@echo off
echo Starting Customer 360 Data Governance Stack...
echo.

echo 1. Starting OpenMetadata services...
cd data-governance
podman-compose -f openmetadata-docker-compose.yml up -d

echo.
echo 2. Waiting for services to initialize...
timeout /t 60

echo.
echo 3. Services started successfully!
echo.
echo Data Governance Access URLs:
echo - OpenMetadata UI: http://localhost:8585
echo - Airflow (Ingestion): http://localhost:8080
echo - MySQL (Metadata DB): localhost:3306
echo - Elasticsearch: http://localhost:9200
echo.

echo 4. Starting main application with governance...
cd ..
podman-compose up -d

echo.
echo 5. Data Governance API Endpoints:
echo - Data Catalog: http://localhost:8000/governance/catalog
echo - Data Quality: http://localhost:8000/governance/data-quality
echo - Data Lineage: http://localhost:8000/governance/lineage
echo - PII Audit: http://localhost:8000/governance/compliance/pii-audit
echo - OpenMetadata Config: http://localhost:8000/governance/openmetadata/config
echo.

echo 6. Default Credentials:
echo - OpenMetadata: admin / admin
echo - Airflow: admin / admin
echo - MySQL: openmetadata_user / openmetadata_password
echo.

pause