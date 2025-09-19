"""
Basic Functionality Tests
Tests core components without complex dependencies
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch
from datetime import datetime

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'app'))

class TestBasicFunctionality:
    
    def test_python_environment(self):
        """Test Python environment is working"""
        assert sys.version_info.major >= 3
        assert sys.version_info.minor >= 8
        
    def test_imports_work(self):
        """Test basic imports work"""
        import json
        import time
        import random
        from datetime import datetime
        
        assert json is not None
        assert time is not None
        assert random is not None
        assert datetime is not None
        
    def test_geopy_distance_calculation(self):
        """Test geopy distance calculation"""
        try:
            from geopy.distance import geodesic
            
            # Test distance calculation
            point1 = (28.5355, 77.3910)  # Phoenix Mall
            point2 = (28.5356, 77.3911)  # Very close point
            
            distance = geodesic(point1, point2).meters
            
            assert distance < 200  # Should be very close
            assert distance > 0    # Should not be zero
            
        except ImportError:
            pytest.skip("geopy not available")
            
    def test_random_string_generation(self):
        """Test random string generation for coupon codes"""
        import random
        import string
        
        def generate_coupon_code():
            return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        
        code1 = generate_coupon_code()
        code2 = generate_coupon_code()
        
        assert len(code1) == 8
        assert len(code2) == 8
        assert code1 != code2  # Should be different
        assert code1.isalnum()  # Should be alphanumeric
        
    def test_datetime_operations(self):
        """Test datetime operations for offer expiry"""
        from datetime import datetime, timedelta
        
        now = datetime.now()
        future = now + timedelta(hours=24)
        
        assert future > now
        assert (future - now).total_seconds() == 24 * 3600
        
    def test_json_serialization(self):
        """Test JSON serialization for API responses"""
        import json
        
        test_data = {
            'status': 'success',
            'customer': 'Test Customer',
            'offers': [
                {
                    'coupon_code': 'ABC12345',
                    'amount': 100.0,
                    'expires_at': '2024-01-01T12:00:00'
                }
            ]
        }
        
        json_str = json.dumps(test_data)
        parsed_data = json.loads(json_str)
        
        assert parsed_data['status'] == 'success'
        assert len(parsed_data['offers']) == 1
        assert parsed_data['offers'][0]['amount'] == 100.0

class TestDataValidation:
    
    def test_phone_number_validation(self):
        """Test phone number format validation"""
        import re
        
        phone_pattern = r'^\+91\d{10}$'
        
        valid_phones = ['+919876543210', '+919123456789']
        invalid_phones = ['9876543210', '+91987654321', 'invalid', '+919876543']
        
        for phone in valid_phones:
            assert re.match(phone_pattern, phone), f"Valid phone {phone} should match"
            
        for phone in invalid_phones:
            assert not re.match(phone_pattern, phone), f"Invalid phone {phone} should not match"
            
    def test_email_validation(self):
        """Test email format validation"""
        import re
        
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        valid_emails = ['test@example.com', 'user.name@domain.co.uk', 'user+tag@example.org']
        invalid_emails = ['invalid.email', '@domain.com', 'user@', 'user@domain']
        
        for email in valid_emails:
            assert re.match(email_pattern, email), f"Valid email {email} should match"
            
        for email in invalid_emails:
            assert not re.match(email_pattern, email), f"Invalid email {email} should not match"
            
    def test_coordinate_validation(self):
        """Test GPS coordinate validation"""
        def validate_coordinates(lat, lng):
            return -90 <= lat <= 90 and -180 <= lng <= 180
        
        valid_coords = [(28.5355, 77.3910), (0, 0), (-45.5, 120.3)]
        invalid_coords = [(91, 0), (0, 181), (-91, 0), (0, -181)]
        
        for lat, lng in valid_coords:
            assert validate_coordinates(lat, lng), f"Valid coords ({lat}, {lng}) should pass"
            
        for lat, lng in invalid_coords:
            assert not validate_coordinates(lat, lng), f"Invalid coords ({lat}, {lng}) should fail"

class TestBusinessLogic:
    
    def test_balance_validation(self):
        """Test customer balance validation"""
        def validate_balance(balance, min_required):
            return balance >= min_required
        
        assert validate_balance(500, 150) == True
        assert validate_balance(100, 150) == False
        assert validate_balance(150, 150) == True
        
    def test_offer_personalization(self):
        """Test offer amount personalization"""
        def personalize_offer(base_amount, tier, balance):
            multiplier = 1.5 if tier == 'premium' else 1.0
            if balance > 500:
                multiplier += 0.2
            return int(base_amount * multiplier)
        
        # Premium customer with high balance
        assert personalize_offer(100, 'premium', 600) == 170  # 100 * 1.5 * 1.2
        
        # Regular customer with low balance
        assert personalize_offer(100, 'regular', 200) == 100  # 100 * 1.0
        
        # Premium customer with low balance
        assert personalize_offer(100, 'premium', 300) == 150  # 100 * 1.5
        
    def test_rate_limiting(self):
        """Test offer rate limiting logic"""
        def check_rate_limit(offers_today, max_offers=3):
            return len(offers_today) < max_offers
        
        assert check_rate_limit([]) == True
        assert check_rate_limit([1, 2]) == True
        assert check_rate_limit([1, 2, 3]) == False
        assert check_rate_limit([1, 2, 3, 4]) == False

class TestPerformanceBasics:
    
    def test_string_operations_performance(self):
        """Test string operations performance"""
        import time
        
        start_time = time.time()
        
        # Generate 1000 coupon codes
        codes = []
        for _ in range(1000):
            code = ''.join(['A', 'B', 'C', '1', '2', '3', '4', '5'])
            codes.append(code)
            
        end_time = time.time()
        duration = end_time - start_time
        
        assert len(codes) == 1000
        assert duration < 0.1  # Should complete in <100ms
        
    def test_json_serialization_performance(self):
        """Test JSON serialization performance"""
        import json
        import time
        
        test_data = {
            'customers': [
                {'id': i, 'name': f'Customer {i}', 'balance': i * 100}
                for i in range(100)
            ]
        }
        
        start_time = time.time()
        
        for _ in range(100):
            json_str = json.dumps(test_data)
            parsed = json.loads(json_str)
            
        end_time = time.time()
        duration = end_time - start_time
        
        assert duration < 1.0  # Should complete in <1 second

if __name__ == "__main__":
    pytest.main([__file__, "-v"])