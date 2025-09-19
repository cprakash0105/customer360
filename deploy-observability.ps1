# Customer 360 POC - Observability Deployment
# PowerShell script to deploy Prometheus, Grafana, and monitoring stack

Write-Host "CUSTOMER 360 POC - OBSERVABILITY DEPLOYMENT" -ForegroundColor Green
Write-Host "Deploying Prometheus, Grafana, and monitoring stack..." -ForegroundColor Yellow

# Function to run commands with error handling
function Invoke-SafeCommand {
    param(
        [string]$Command,
        [string]$Description
    )
    
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "STEP: $Description" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    Write-Host "Command: $Command" -ForegroundColor Gray
    
    try {
        Invoke-Expression $Command
        if ($LASTEXITCODE -eq 0) {
            Write-Host "SUCCESS" -ForegroundColor Green
            return $true
        } else {
            Write-Host "FAILED with exit code: $LASTEXITCODE" -ForegroundColor Red
            return $false
        }
    }
    catch {
        Write-Host "ERROR: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# Check if Docker/Podman is available
Write-Host "`nChecking container runtime..." -ForegroundColor Yellow
$dockerAvailable = Get-Command docker -ErrorAction SilentlyContinue
$podmanAvailable = Get-Command podman -ErrorAction SilentlyContinue

if (-not $dockerAvailable -and -not $podmanAvailable) {
    Write-Host "ERROR: Neither Docker nor Podman is available" -ForegroundColor Red
    exit 1
}

$containerCmd = if ($dockerAvailable) { "docker" } else { "podman" }
Write-Host "Using container runtime: $containerCmd" -ForegroundColor Green

# Navigate to observability directory
if (Test-Path "observability") {
    Set-Location observability
} else {
    Write-Host "ERROR: observability directory not found" -ForegroundColor Red
    exit 1
}

# Start observability stack
$success = Invoke-SafeCommand "$containerCmd-compose -f docker-compose.observability.yml up -d" "Starting Observability Stack"

if ($success) {
    Write-Host "`nWaiting for services to initialize..." -ForegroundColor Yellow
    Start-Sleep -Seconds 30
    
    # Check service status
    Write-Host "`n============================================================" -ForegroundColor Cyan
    Write-Host "SERVICE STATUS CHECK" -ForegroundColor Cyan
    Write-Host "============================================================" -ForegroundColor Cyan
    
    $services = @(
        @{Name="Prometheus"; URL="http://localhost:9090"; Port=9090},
        @{Name="Grafana"; URL="http://localhost:3000"; Port=3000},
        @{Name="Elasticsearch"; URL="http://localhost:9200"; Port=9200},
        @{Name="Kibana"; URL="http://localhost:5601"; Port=5601},
        @{Name="Jaeger"; URL="http://localhost:16686"; Port=16686}
    )
    
    foreach ($service in $services) {
        try {
            $response = Invoke-WebRequest -Uri $service.URL -TimeoutSec 5 -UseBasicParsing
            if ($response.StatusCode -eq 200) {
                Write-Host "✅ $($service.Name): $($service.URL)" -ForegroundColor Green
            } else {
                Write-Host "⚠️  $($service.Name): $($service.URL) (Status: $($response.StatusCode))" -ForegroundColor Yellow
            }
        }
        catch {
            Write-Host "❌ $($service.Name): $($service.URL) (Not responding)" -ForegroundColor Red
        }
    }
    
    Write-Host "`n============================================================" -ForegroundColor Green
    Write-Host "OBSERVABILITY STACK DEPLOYED SUCCESSFULLY!" -ForegroundColor Green
    Write-Host "============================================================" -ForegroundColor Green
    
    Write-Host "`nAccess Points:" -ForegroundColor Yellow
    Write-Host "• Prometheus: http://localhost:9090" -ForegroundColor White
    Write-Host "• Grafana: http://localhost:3000 (admin/admin123)" -ForegroundColor White
    Write-Host "• Kibana: http://localhost:5601" -ForegroundColor White
    Write-Host "• Jaeger: http://localhost:16686" -ForegroundColor White
    Write-Host "• Alertmanager: http://localhost:9093" -ForegroundColor White
    
    Write-Host "`nNext Steps:" -ForegroundColor Yellow
    Write-Host "1. Configure Grafana dashboards" -ForegroundColor White
    Write-Host "2. Set up Prometheus targets" -ForegroundColor White
    Write-Host "3. Run: python run_demo.py" -ForegroundColor White
    
    Write-Host "`nTo stop services:" -ForegroundColor Yellow
    Write-Host "$containerCmd-compose -f docker-compose.observability.yml down" -ForegroundColor Gray
    
} else {
    Write-Host "`nObservability deployment failed!" -ForegroundColor Red
    Write-Host "Check the error messages above and try again." -ForegroundColor Yellow
}

# Return to parent directory
Set-Location ..

Write-Host "`nObservability deployment script completed." -ForegroundColor Green