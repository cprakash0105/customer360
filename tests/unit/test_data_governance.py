"""
Unit Tests for Data Governance Module
Tests data catalog configuration, quality rules, and governance policies
"""

import pytest
from unittest.mock import Mock, patch
import json
import sys
import os

# Add data-governance directory to path
data_governance_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data-governance')
sys.path.append(data_governance_path)

try:
    from data_catalog_config import DataCatalogManager
except ImportError:
    # Skip data governance tests if module not available
    pytest.skip("data_catalog_config module not available", allow_module_level=True)

class TestDataCatalogManager:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.catalog_manager = DataCatalogManager()
        
    def test_catalog_manager_initialization(self):
        """Test catalog manager initializes with complete configuration"""
        assert self.catalog_manager.catalog_config is not None
        assert 'databases' in self.catalog_manager.catalog_config
        assert 'tables' in self.catalog_manager.catalog_config
        assert 'data_quality_rules' in self.catalog_manager.catalog_config
        assert 'governance_policies' in self.catalog_manager.catalog_config
        assert 'lineage_mappings' in self.catalog_manager.catalog_config
        
    def test_table_catalog_structure(self):
        """Test table catalog has correct structure"""
        tables = self.catalog_manager.catalog_config['tables']
        
        # Verify all expected tables are present
        expected_tables = ['customers', 'locations', 'location_events', 'offers']
        for table in expected_tables:
            assert table in tables
            
        # Verify table metadata structure
        customers_table = tables['customers']
        assert 'description' in customers_table
        assert 'business_owner' in customers_table
        assert 'technical_owner' in customers_table
        assert 'classification' in customers_table
        assert 'columns' in customers_table
        
    def test_column_metadata_completeness(self):
        """Test column metadata is complete"""
        customers_table = self.catalog_manager.catalog_config['tables']['customers']
        columns = customers_table['columns']
        
        # Verify critical columns have complete metadata
        phone_column = columns['phone']
        assert phone_column['type'] == 'VARCHAR(15)'
        assert phone_column['classification'] == 'PII - Sensitive'
        assert 'data_quality_rules' in phone_column
        assert 'privacy_policy' in phone_column
        
        balance_column = columns['balance']
        assert balance_column['classification'] == 'Financial - Restricted'
        assert 'data_quality_rules' in balance_column
        
    def test_data_quality_rules_structure(self):
        """Test data quality rules are properly structured"""
        quality_rules = self.catalog_manager.catalog_config['data_quality_rules']
        
        # Verify key quality rules exist
        expected_rules = [
            'phone_format_validation',
            'email_format_validation',
            'coordinate_range_validation',
            'balance_range_validation',
            'uniqueness_check',
            'not_null_check'
        ]
        
        for rule in expected_rules:
            assert rule in quality_rules
            rule_config = quality_rules[rule]
            assert 'rule_type' in rule_config
            assert 'description' in rule_config
            assert 'severity' in rule_config
            
    def test_governance_policies_completeness(self):
        """Test governance policies are comprehensive"""
        policies = self.catalog_manager.catalog_config['governance_policies']
        
        assert 'data_classification' in policies
        assert 'data_retention' in policies
        assert 'privacy_compliance' in policies
        
        # Verify data classification policies
        classification = policies['data_classification']
        assert 'PII - Sensitive' in classification
        assert 'Financial - Restricted' in classification
        assert 'PII - Location Data' in classification
        
        # Verify privacy compliance
        privacy = policies['privacy_compliance']
        assert privacy['gdpr_compliance'] == True
        assert 'data_subject_rights' in privacy
        
    def test_lineage_mappings_structure(self):
        """Test data lineage mappings are properly structured"""
        lineage = self.catalog_manager.catalog_config['lineage_mappings']
        
        assert 'data_flow' in lineage
        assert 'business_processes' in lineage
        
        data_flow = lineage['data_flow']
        
        # Verify key data flow mappings
        assert 'mobile_apps' in data_flow
        assert 'location_events' in data_flow
        assert 'ml_model' in data_flow
        assert 'offers' in data_flow
        
        # Verify flow structure
        location_events_flow = data_flow['location_events']
        assert 'upstream' in location_events_flow
        assert 'downstream' in location_events_flow
        assert 'transformations' in location_events_flow
        
    def test_openmetadata_config_generation(self):
        """Test OpenMetadata configuration generation"""
        config_json = self.catalog_manager.generate_openmetadata_config()
        
        assert isinstance(config_json, str)
        
        # Parse and validate JSON structure
        config = json.loads(config_json)
        assert 'source' in config
        assert 'sink' in config
        assert 'workflowConfig' in config
        
        # Verify source configuration
        source = config['source']
        assert source['type'] == 'postgres'
        assert source['serviceName'] == 'customer360-postgres'
        
    def test_data_quality_dashboard_generation(self):
        """Test data quality dashboard metrics generation"""
        dashboard = self.catalog_manager.get_data_quality_dashboard()
        
        assert isinstance(dashboard, dict)
        assert 'timestamp' in dashboard
        assert 'overall_score' in dashboard
        assert 'table_scores' in dashboard
        assert 'failed_rules' in dashboard
        assert 'recommendations' in dashboard
        
        # Verify score structure
        table_scores = dashboard['table_scores']
        assert 'customers' in table_scores
        assert 'location_events' in table_scores
        assert 'offers' in table_scores
        
        # Verify score metrics
        customers_score = table_scores['customers']
        assert 'completeness' in customers_score
        assert 'validity' in customers_score
        assert 'uniqueness' in customers_score

class TestDataQualityRules:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.catalog_manager = DataCatalogManager()
        self.quality_rules = self.catalog_manager.catalog_config['data_quality_rules']
        
    def test_phone_format_validation_rule(self):
        """Test phone format validation rule"""
        rule = self.quality_rules['phone_format_validation']
        
        assert rule['rule_type'] == 'regex'
        assert rule['pattern'] == r'^\+91\d{10}$'
        assert rule['severity'] == 'ERROR'
        
        # Test pattern matching
        import re
        pattern = re.compile(rule['pattern'])
        
        assert pattern.match('+919876543210')  # Valid
        assert not pattern.match('9876543210')  # Invalid (no +91)
        assert not pattern.match('+91987654321')  # Invalid (too many digits)
        
    def test_coordinate_validation_rule(self):
        """Test GPS coordinate validation rule"""
        rule = self.quality_rules['coordinate_range_validation']
        
        assert rule['rule_type'] == 'range'
        assert rule['min_lat'] == -90
        assert rule['max_lat'] == 90
        assert rule['min_lng'] == -180
        assert rule['max_lng'] == 180
        assert rule['severity'] == 'ERROR'
        
    def test_balance_validation_rule(self):
        """Test balance range validation rule"""
        rule = self.quality_rules['balance_range_validation']
        
        assert rule['rule_type'] == 'range'
        assert rule['min_value'] == 0
        assert rule['max_value'] == 100000
        assert rule['severity'] == 'WARNING'
        
    def test_email_format_validation_rule(self):
        """Test email format validation rule"""
        rule = self.quality_rules['email_format_validation']
        
        assert rule['rule_type'] == 'regex'
        assert rule['severity'] == 'ERROR'
        
        # Test pattern matching
        import re
        pattern = re.compile(rule['pattern'])
        
        assert pattern.match('test@example.com')  # Valid
        assert pattern.match('user.name+tag@domain.co.uk')  # Valid
        assert not pattern.match('invalid.email')  # Invalid (no @)
        assert not pattern.match('@domain.com')  # Invalid (no local part)

class TestGovernancePolicies:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.catalog_manager = DataCatalogManager()
        self.policies = self.catalog_manager.catalog_config['governance_policies']
        
    def test_data_classification_policies(self):
        """Test data classification policies"""
        classification = self.policies['data_classification']
        
        # Verify PII Sensitive policy
        pii_sensitive = classification['PII - Sensitive']
        assert 'access_control' in pii_sensitive
        assert 'encryption' in pii_sensitive
        assert 'masking' in pii_sensitive
        assert 'audit_logging' in pii_sensitive
        
        # Verify Financial Restricted policy
        financial = classification['Financial - Restricted']
        assert 'access_control' in financial
        assert 'encryption' in financial
        assert 'retention' in financial
        
    def test_retention_policies(self):
        """Test data retention policies"""
        retention = self.policies['data_retention']
        
        assert retention['customer_data'] == '7 years'
        assert retention['location_events'] == '90 days'
        assert retention['offers'] == '2 years'
        assert retention['audit_logs'] == '10 years'
        
    def test_privacy_compliance_policies(self):
        """Test privacy compliance policies"""
        privacy = self.policies['privacy_compliance']
        
        assert privacy['gdpr_compliance'] == True
        assert 'access' in privacy['data_subject_rights']
        assert 'rectification' in privacy['data_subject_rights']
        assert 'erasure' in privacy['data_subject_rights']
        assert 'portability' in privacy['data_subject_rights']
        assert privacy['breach_notification'] == '72 hours'

class TestLineageMappings:
    
    def setup_method(self):
        """Setup test fixtures"""
        self.catalog_manager = DataCatalogManager()
        self.lineage = self.catalog_manager.catalog_config['lineage_mappings']
        
    def test_data_flow_mappings(self):
        """Test data flow lineage mappings"""
        data_flow = self.lineage['data_flow']
        
        # Test mobile apps to location events flow
        mobile_apps = data_flow['mobile_apps']
        assert 'location_events' in mobile_apps['downstream']
        
        # Test location events flow
        location_events = data_flow['location_events']
        assert 'mobile_apps' in location_events['upstream']
        assert 'ml_model' in location_events['downstream']
        assert 'offers' in location_events['downstream']
        assert 'transformations' in location_events
        
        # Test ML model flow
        ml_model = data_flow['ml_model']
        assert 'customers' in ml_model['upstream']
        assert 'location_events' in ml_model['upstream']
        assert 'offers' in ml_model['downstream']
        
    def test_business_process_mappings(self):
        """Test business process lineage mappings"""
        business_processes = self.lineage['business_processes']
        
        # Test location-based marketing process
        marketing_process = business_processes['location_based_marketing']
        assert 'steps' in marketing_process
        assert 'data_assets' in marketing_process
        assert 'business_rules' in marketing_process
        
        # Verify process steps
        steps = marketing_process['steps']
        assert len(steps) == 5
        assert 'Customer enters geofence' in steps
        assert 'Personalized offer generated' in steps

class TestCatalogPerformance:
    
    def setup_method(self):
        """Setup performance test fixtures"""
        self.catalog_manager = DataCatalogManager()
        
    def test_config_generation_performance(self):
        """Test configuration generation performance"""
        import time
        
        start_time = time.time()
        config = self.catalog_manager.generate_openmetadata_config()
        end_time = time.time()
        
        generation_time = end_time - start_time
        
        assert generation_time < 0.1  # Should generate in <100ms
        assert len(config) > 0
        
    def test_dashboard_generation_performance(self):
        """Test dashboard generation performance"""
        import time
        
        start_time = time.time()
        dashboard = self.catalog_manager.get_data_quality_dashboard()
        end_time = time.time()
        
        generation_time = end_time - start_time
        
        assert generation_time < 0.05  # Should generate in <50ms
        assert dashboard['overall_score'] > 0

if __name__ == "__main__":
    pytest.main([__file__, "-v"])