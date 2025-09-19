"""
Unit Tests for ML Rules Engine
Tests the ML-based offer propensity model and enhanced rules engine
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch
import sys
import os

# Add app directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..', 'app'))

from ml_rules_engine import OfferPropensityModel, EnhancedRulesEngine

class TestOfferPropensityModel:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.model = OfferPropensityModel()
        
    def test_model_initialization(self):
        """Test model initializes correctly"""
        assert self.model.is_trained == True
        assert self.model.model is not None
        assert self.model.scaler is not None
        
    def test_feature_extraction(self):
        """Test feature extraction from customer and location data"""
        customer = {
            'id': 1,
            'name': 'Test Customer',
            'tier': 'premium',
            'balance': 500.0
        }
        location_context = {
            'partner': 'subway',
            'location_type': 'restaurant'
        }
        
        features = self.model.extract_features(customer, location_context)
        
        assert features.shape == (1, 5)
        assert features[0][0] == 500.0  # balance
        assert features[0][1] == 1.0    # tier (premium = 1.0)
        
    def test_propensity_prediction(self):
        """Test ML propensity prediction"""
        customer = {
            'id': 1,
            'name': 'Premium Customer',
            'tier': 'premium',
            'balance': 800.0
        }
        location_context = {'partner': 'subway'}
        
        propensity = self.model.predict_offer_propensity(customer, location_context)
        
        assert 0.0 <= propensity <= 1.0
        assert isinstance(propensity, float)
        
    def test_propensity_premium_vs_regular(self):
        """Test premium customers get higher propensity scores"""
        premium_customer = {'tier': 'premium', 'balance': 500.0}
        regular_customer = {'tier': 'regular', 'balance': 500.0}
        location_context = {'partner': 'subway'}
        
        premium_score = self.model.predict_offer_propensity(premium_customer, location_context)
        regular_score = self.model.predict_offer_propensity(regular_customer, location_context)
        
        assert premium_score >= regular_score
        
    def test_should_send_offer_threshold(self):
        """Test offer decision based on threshold"""
        high_propensity_customer = {'tier': 'premium', 'balance': 1000.0}
        low_propensity_customer = {'tier': 'regular', 'balance': 50.0}
        location_context = {'partner': 'subway'}
        
        should_send_high = self.model.should_send_offer(high_propensity_customer, location_context)
        should_send_low = self.model.should_send_offer(low_propensity_customer, location_context)
        
        assert isinstance(should_send_high, (bool, np.bool_))
        assert isinstance(should_send_low, (bool, np.bool_))

class TestEnhancedRulesEngine:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.rules_engine = EnhancedRulesEngine()
        
    def test_rules_engine_initialization(self):
        """Test rules engine initializes with ML model"""
        assert self.rules_engine.ml_model is not None
        assert self.rules_engine.fallback_rules is not None
        
    def test_business_rules_balance_check(self):
        """Test business rules validate customer balance"""
        premium_customer = {'tier': 'premium', 'balance': 200.0}
        regular_customer = {'tier': 'regular', 'balance': 150.0}
        low_balance_customer = {'tier': 'regular', 'balance': 50.0}
        
        assert self.rules_engine._check_business_rules(premium_customer, []) == True
        assert self.rules_engine._check_business_rules(regular_customer, []) == False  # Below 200 threshold
        assert self.rules_engine._check_business_rules(low_balance_customer, []) == False
        
    def test_business_rules_rate_limiting(self):
        """Test daily offer rate limiting"""
        customer = {'tier': 'premium', 'balance': 500.0}
        recent_offers = [{'id': 1}, {'id': 2}, {'id': 3}]  # 3 offers (at limit)
        too_many_offers = [{'id': 1}, {'id': 2}, {'id': 3}, {'id': 4}]  # 4 offers (over limit)
        
        assert self.rules_engine._check_business_rules(customer, recent_offers) == False
        assert self.rules_engine._check_business_rules(customer, too_many_offers) == False
        assert self.rules_engine._check_business_rules(customer, []) == True
        
    def test_offer_eligibility_integration(self):
        """Test complete offer eligibility evaluation"""
        eligible_customer = {'tier': 'premium', 'balance': 500.0}
        location = {'type': 'restaurant', 'partner_offers': {'subway': {}}}
        
        is_eligible, reason = self.rules_engine.evaluate_offer_eligibility(
            eligible_customer, location, []
        )
        
        assert isinstance(is_eligible, bool)
        assert isinstance(reason, str)
        assert reason in ["ML model approved offer", "ML model rejected offer (low propensity)", "Business rules not met"]
        
    def test_personalized_offer_amount(self):
        """Test offer amount personalization"""
        premium_customer = {'tier': 'premium', 'balance': 600.0}
        regular_customer = {'tier': 'regular', 'balance': 300.0}
        base_amount = 100
        
        premium_amount = self.rules_engine.get_personalized_offer_amount(premium_customer, base_amount)
        regular_amount = self.rules_engine.get_personalized_offer_amount(regular_customer, base_amount)
        
        assert premium_amount > base_amount  # Premium gets multiplier
        assert regular_amount >= base_amount  # Regular gets base or bonus
        assert premium_amount > regular_amount  # Premium gets more than regular

class TestMLModelPerformance:
    
    def setup_method(self):
        """Setup performance test fixtures"""
        self.model = OfferPropensityModel()
        
    def test_prediction_latency(self):
        """Test ML prediction meets latency requirements (<20ms)"""
        import time
        
        customer = {'tier': 'premium', 'balance': 500.0}
        location_context = {'partner': 'subway'}
        
        start_time = time.time()
        propensity = self.model.predict_offer_propensity(customer, location_context)
        end_time = time.time()
        
        latency_ms = (end_time - start_time) * 1000
        
        assert latency_ms < 20  # Must be under 20ms
        assert propensity is not None
        
    def test_batch_prediction_performance(self):
        """Test batch prediction performance"""
        import time
        
        customers = [
            {'tier': 'premium', 'balance': 500.0},
            {'tier': 'regular', 'balance': 200.0},
            {'tier': 'premium', 'balance': 800.0}
        ] * 10  # 30 customers
        
        location_context = {'partner': 'subway'}
        
        start_time = time.time()
        predictions = []
        for customer in customers:
            pred = self.model.predict_offer_propensity(customer, location_context)
            predictions.append(pred)
        end_time = time.time()
        
        total_time_ms = (end_time - start_time) * 1000
        avg_time_per_prediction = total_time_ms / len(customers)
        
        assert len(predictions) == len(customers)
        assert avg_time_per_prediction < 10  # Average under 10ms per prediction
        assert all(0.0 <= p <= 1.0 for p in predictions)

if __name__ == "__main__":
    pytest.main([__file__, "-v"])