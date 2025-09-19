"""
Test Runner for Customer 360 POC
Runs all unit and integration tests with comprehensive reporting
"""

import pytest
import sys
import os
import time
from datetime import datetime

def run_all_tests():
    """Run all tests with detailed reporting"""
    
    print("🚀 Customer 360 POC - Test Suite Execution")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Test configuration
    test_args = [
        "-v",  # Verbose output
        "--tb=short",  # Short traceback format
        "--durations=10",  # Show 10 slowest tests
        "--cov=app",  # Code coverage for app directory
        "--cov-report=html",  # HTML coverage report
        "--cov-report=term-missing",  # Terminal coverage report
        "--junit-xml=test-results.xml",  # JUnit XML for CI/CD
    ]
    
    # Add test directories
    test_dirs = [
        "tests/unit/",
        "tests/integration/"
    ]
    
    print("📋 Test Plan:")
    print("- Unit Tests: ML Rules Engine, Streaming Simulator, Observability, Data Governance")
    print("- Integration Tests: API Endpoints, Database Integration")
    print("- Performance Tests: Latency, Throughput, Memory Usage")
    print("- Code Coverage: Minimum 80% target")
    print()
    
    # Run tests
    start_time = time.time()
    
    try:
        # Run pytest with all arguments
        exit_code = pytest.main(test_args + test_dirs)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print()
        print("=" * 60)
        print(f"✅ Test execution completed in {duration:.2f} seconds")
        
        if exit_code == 0:
            print("🎉 All tests passed successfully!")
            print()
            print("📊 Next Steps:")
            print("1. Review coverage report: htmlcov/index.html")
            print("2. Check test results: test-results.xml")
            print("3. Ready for deployment!")
        else:
            print("❌ Some tests failed. Please review the output above.")
            print()
            print("🔧 Troubleshooting:")
            print("1. Check failed test details above")
            print("2. Verify all dependencies are installed")
            print("3. Ensure database connections are mocked properly")
            
        return exit_code
        
    except Exception as e:
        print(f"❌ Test execution failed with error: {e}")
        return 1

def run_unit_tests_only():
    """Run only unit tests"""
    print("🧪 Running Unit Tests Only")
    print("-" * 40)
    
    test_args = ["-v", "--tb=short", "tests/unit/"]
    return pytest.main(test_args)

def run_integration_tests_only():
    """Run only integration tests"""
    print("🔗 Running Integration Tests Only")
    print("-" * 40)
    
    test_args = ["-v", "--tb=short", "tests/integration/"]
    return pytest.main(test_args)

def run_performance_tests():
    """Run performance-focused tests"""
    print("⚡ Running Performance Tests")
    print("-" * 40)
    
    test_args = [
        "-v", 
        "--tb=short",
        "-k", "performance or latency or concurrent",
        "tests/"
    ]
    return pytest.main(test_args)

def check_test_environment():
    """Check if test environment is properly set up"""
    print("🔍 Checking Test Environment")
    print("-" * 40)
    
    # Check Python version
    python_version = sys.version_info
    print(f"Python Version: {python_version.major}.{python_version.minor}.{python_version.micro}")
    
    # Check required packages
    required_packages = [
        'pytest', 'fastapi', 'sqlalchemy', 'psycopg2', 
        'scikit-learn', 'numpy', 'pandas', 'prometheus_client'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - MISSING")
            missing_packages.append(package)
    
    if missing_packages:
        print()
        print("⚠️  Missing packages detected!")
        print("Install with: pip install " + " ".join(missing_packages))
        return False
    
    print()
    print("✅ Test environment is ready!")
    return True

if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "unit":
            exit_code = run_unit_tests_only()
        elif command == "integration":
            exit_code = run_integration_tests_only()
        elif command == "performance":
            exit_code = run_performance_tests()
        elif command == "check":
            if check_test_environment():
                exit_code = 0
            else:
                exit_code = 1
        elif command == "help":
            print("Customer 360 POC Test Runner")
            print()
            print("Usage:")
            print("  python run_tests.py          # Run all tests")
            print("  python run_tests.py unit     # Run unit tests only")
            print("  python run_tests.py integration  # Run integration tests only")
            print("  python run_tests.py performance  # Run performance tests only")
            print("  python run_tests.py check    # Check test environment")
            print("  python run_tests.py help     # Show this help")
            exit_code = 0
        else:
            print(f"Unknown command: {command}")
            print("Use 'python run_tests.py help' for usage information")
            exit_code = 1
    else:
        # Check environment first
        if not check_test_environment():
            exit_code = 1
        else:
            # Run all tests
            exit_code = run_all_tests()
    
    sys.exit(exit_code)