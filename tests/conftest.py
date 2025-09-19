"""
Pytest configuration and fixtures for Customer 360 tests
"""

import pytest
import sys
import os
from unittest.mock import Mock

# Add app and data-governance directories to Python path
app_path = os.path.join(os.path.dirname(__file__), '..', 'app')
data_governance_path = os.path.join(os.path.dirname(__file__), '..', 'data-governance')

sys.path.insert(0, app_path)
sys.path.insert(0, data_governance_path)

@pytest.fixture
def mock_database():
    """Mock database connection for tests"""
    mock_conn = Mock()
    mock_cursor = Mock()
    mock_conn.cursor.return_value = mock_cursor
    return mock_conn, mock_cursor

@pytest.fixture
def sample_customer():
    """Sample customer data for tests"""
    return {
        'id': 1,
        'name': 'Test Customer',
        'phone': '+919876543210',
        'email': 'test@example.com',
        'tier': 'premium',
        'balance': 500.0
    }

@pytest.fixture
def sample_location():
    """Sample location data for tests"""
    return {
        'id': 1,
        'name': 'Test Location',
        'type': 'restaurant',
        'latitude': 28.5355,
        'longitude': 77.3910,
        'radius_meters': 50,
        'partner_offers': {
            'subway': {
                'min_recharge': 150,
                'coupon_value': 100,
                'min_spend': 300
            }
        }
    }

@pytest.fixture
def sample_location_event():
    """Sample location event data for tests"""
    return {
        'customer_phone': '+919876543210',
        'latitude': 28.5355,
        'longitude': 77.3910,
        'event_type': 'entry'
    }