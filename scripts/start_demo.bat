@echo off
echo Starting Customer 360 POC Demo...
echo.

echo 1. Starting Docker services...
docker-compose up -d

echo.
echo 2. Waiting for services to be ready...
timeout /t 10

echo.
echo 3. Checking API health...
curl http://localhost:8000/health

echo.
echo 4. Running demo scenarios...
python scripts/simulate_events.py

echo.
echo Demo completed! 
echo - API: http://localhost:8000/docs
echo - MailHog: http://localhost:8025
echo - Check logs: docker-compose logs customer360-api

pause