"""
ML-based Rules Engine for Customer 360 POC
Simplified version of production ML model
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
import joblib
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class OfferPropensityModel:
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self._train_mock_model()
    
    def _train_mock_model(self):
        """Train a mock model with synthetic data"""
        # Generate synthetic training data
        np.random.seed(42)
        n_samples = 1000
        
        # Features: balance, tier_encoded, hour_of_day, location_frequency, partner_affinity
        X = np.random.rand(n_samples, 5)
        X[:, 0] = np.random.uniform(0, 1000, n_samples)  # balance
        X[:, 1] = np.random.choice([0, 1], n_samples)    # tier (0=regular, 1=premium)
        X[:, 2] = np.random.randint(0, 24, n_samples)    # hour_of_day
        X[:, 3] = np.random.uniform(0, 1, n_samples)     # location_frequency
        X[:, 4] = np.random.uniform(0, 1, n_samples)     # partner_affinity
        
        # Target: offer acceptance (higher probability for premium customers with high balance)
        y = ((X[:, 0] > 200) & (X[:, 1] == 1) & (X[:, 3] > 0.5)).astype(int)
        
        # Add some noise
        noise_indices = np.random.choice(n_samples, size=int(0.1 * n_samples), replace=False)
        y[noise_indices] = 1 - y[noise_indices]
        
        # Train model
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled, y)
        self.is_trained = True
        
        logger.info("Mock ML model trained successfully")
    
    def extract_features(self, customer, location_context):
        """Extract features for ML model"""
        current_hour = datetime.now().hour
        
        # Mock location frequency (in production, this comes from feature store)
        location_frequency = np.random.uniform(0.1, 0.9)
        
        # Mock partner affinity based on customer tier
        partner_affinity = 0.8 if customer.get('tier') == 'premium' else 0.4
        
        features = np.array([
            float(customer.get('balance', 0)),
            1.0 if customer.get('tier') == 'premium' else 0.0,
            float(current_hour),
            location_frequency,
            partner_affinity
        ]).reshape(1, -1)
        
        return features
    
    def predict_offer_propensity(self, customer, location_context):
        """Predict likelihood of offer acceptance"""
        if not self.is_trained:
            return 0.5  # Default probability
        
        features = self.extract_features(customer, location_context)
        features_scaled = self.scaler.transform(features)
        
        # Get probability of positive class (offer acceptance)
        propensity = self.model.predict_proba(features_scaled)[0][1]
        
        logger.info(f"ML propensity score for customer {customer.get('name')}: {propensity:.3f}")
        return propensity
    
    def should_send_offer(self, customer, location_context, threshold=0.6):
        """Decision function based on ML model"""
        propensity = self.predict_offer_propensity(customer, location_context)
        return propensity > threshold

class EnhancedRulesEngine:
    def __init__(self):
        self.ml_model = OfferPropensityModel()
        self.fallback_rules = {
            'min_balance_premium': 150,
            'min_balance_regular': 200,
            'max_offers_per_day': 3,
            'cooldown_hours': 2
        }
    
    def evaluate_offer_eligibility(self, customer, location, recent_offers=None):
        """Enhanced rules engine with ML + business rules"""
        
        # Business rule checks first
        if not self._check_business_rules(customer, recent_offers):
            return False, "Business rules not met"
        
        # ML model evaluation
        location_context = {
            'partner': location.get('partner_offers', {}).keys(),
            'location_type': location.get('type'),
            'time_context': datetime.now().hour
        }
        
        ml_decision = self.ml_model.should_send_offer(customer, location_context)
        
        if ml_decision:
            return True, "ML model approved offer"
        else:
            return False, "ML model rejected offer (low propensity)"
    
    def _check_business_rules(self, customer, recent_offers):
        """Traditional business rules as fallback"""
        balance = float(customer.get('balance', 0))
        tier = customer.get('tier', 'regular')
        
        # Balance check
        min_balance = (self.fallback_rules['min_balance_premium'] 
                      if tier == 'premium' 
                      else self.fallback_rules['min_balance_regular'])
        
        if balance < min_balance:
            logger.info(f"Balance {balance} below minimum {min_balance}")
            return False
        
        # Rate limiting check
        if recent_offers and len(recent_offers) >= self.fallback_rules['max_offers_per_day']:
            logger.info("Daily offer limit reached")
            return False
        
        return True
    
    def get_personalized_offer_amount(self, customer, base_amount):
        """Personalize offer amount based on customer profile"""
        tier = customer.get('tier', 'regular')
        balance = float(customer.get('balance', 0))
        
        # Premium customers get higher offers
        if tier == 'premium':
            multiplier = 1.5
        else:
            multiplier = 1.0
        
        # High balance customers get bonus
        if balance > 500:
            multiplier += 0.2
        
        personalized_amount = int(base_amount * multiplier)
        logger.info(f"Personalized offer: {base_amount} → {personalized_amount} for {customer.get('name')}")
        
        return personalized_amount