"""
Data Catalog Configuration for Customer 360 POC
OpenMetadata integration for enterprise data governance
"""

import json
from typing import Dict, List
from datetime import datetime

class DataCatalogManager:
    def __init__(self):
        self.catalog_config = {
            "databases": {
                "customer360_postgres": {
                    "type": "PostgreSQL",
                    "host": "localhost",
                    "port": 5432,
                    "database": "customer360",
                    "description": "Customer 360 operational database",
                    "owner": "data-engineering-team",
                    "classification": "Internal",
                    "retention_policy": "7 years"
                }
            },
            "tables": self._define_table_catalog(),
            "data_quality_rules": self._define_quality_rules(),
            "governance_policies": self._define_governance_policies(),
            "lineage_mappings": self._define_lineage_mappings()
        }
    
    def _define_table_catalog(self) -> Dict:
        return {
            "customers": {
                "description": "Customer master data with profile information",
                "business_owner": "Customer Experience Team",
                "technical_owner": "Data Engineering Team",
                "classification": "PII - Restricted",
                "retention_period": "7 years",
                "update_frequency": "Real-time",
                "columns": {
                    "id": {
                        "type": "SERIAL",
                        "description": "Unique customer identifier",
                        "classification": "Public",
                        "is_primary_key": True
                    },
                    "phone": {
                        "type": "VARCHAR(15)",
                        "description": "Customer mobile phone number",
                        "classification": "PII - Sensitive",
                        "data_quality_rules": ["phone_format_validation", "uniqueness_check"],
                        "privacy_policy": "Encrypted at rest, masked in non-prod"
                    },
                    "name": {
                        "type": "VARCHAR(100)",
                        "description": "Customer full name",
                        "classification": "PII - Sensitive",
                        "data_quality_rules": ["not_null_check", "name_format_validation"]
                    },
                    "email": {
                        "type": "VARCHAR(100)",
                        "description": "Customer email address",
                        "classification": "PII - Sensitive",
                        "data_quality_rules": ["email_format_validation"]
                    },
                    "tier": {
                        "type": "VARCHAR(20)",
                        "description": "Customer tier (premium/regular)",
                        "classification": "Internal",
                        "allowed_values": ["premium", "regular"],
                        "data_quality_rules": ["enum_validation"]
                    },
                    "balance": {
                        "type": "DECIMAL(10,2)",
                        "description": "Current account balance in rupees",
                        "classification": "Financial - Restricted",
                        "data_quality_rules": ["non_negative_check", "balance_range_validation"]
                    }
                }
            },
            "locations": {
                "description": "Partner store locations with geofence definitions",
                "business_owner": "Partnership Team",
                "technical_owner": "Data Engineering Team",
                "classification": "Internal",
                "retention_period": "Indefinite",
                "update_frequency": "Weekly",
                "columns": {
                    "id": {"type": "SERIAL", "description": "Location identifier", "is_primary_key": True},
                    "name": {"type": "VARCHAR(100)", "description": "Store/location name"},
                    "type": {"type": "VARCHAR(50)", "description": "Location type (restaurant/cafe)"},
                    "latitude": {"type": "DECIMAL(10,8)", "description": "GPS latitude coordinate", "data_quality_rules": ["coordinate_range_validation"]},
                    "longitude": {"type": "DECIMAL(11,8)", "description": "GPS longitude coordinate", "data_quality_rules": ["coordinate_range_validation"]},
                    "radius_meters": {"type": "INTEGER", "description": "Geofence radius in meters"},
                    "partner_offers": {"type": "JSONB", "description": "Partner-specific offer configurations"}
                }
            },
            "location_events": {
                "description": "Customer location tracking events for geofencing",
                "business_owner": "Marketing Team",
                "technical_owner": "Data Engineering Team",
                "classification": "PII - Location Data",
                "retention_period": "90 days",
                "update_frequency": "Real-time streaming",
                "data_sources": ["Mobile Apps", "Cell Tower Data"],
                "columns": {
                    "id": {"type": "SERIAL", "description": "Event identifier", "is_primary_key": True},
                    "customer_id": {"type": "INTEGER", "description": "Reference to customer", "foreign_key": "customers.id"},
                    "location_id": {"type": "INTEGER", "description": "Reference to location", "foreign_key": "locations.id"},
                    "latitude": {"type": "DECIMAL(10,8)", "description": "Customer GPS latitude"},
                    "longitude": {"type": "DECIMAL(11,8)", "description": "Customer GPS longitude"},
                    "event_time": {"type": "TIMESTAMP", "description": "Event occurrence timestamp"},
                    "event_type": {"type": "VARCHAR(20)", "description": "Event type (entry/exit/dwell)"}
                }
            },
            "offers": {
                "description": "Generated marketing offers and coupons",
                "business_owner": "Marketing Team",
                "technical_owner": "Data Engineering Team",
                "classification": "Internal",
                "retention_period": "2 years",
                "update_frequency": "Real-time",
                "columns": {
                    "id": {"type": "SERIAL", "description": "Offer identifier", "is_primary_key": True},
                    "customer_id": {"type": "INTEGER", "description": "Target customer", "foreign_key": "customers.id"},
                    "location_id": {"type": "INTEGER", "description": "Triggering location", "foreign_key": "locations.id"},
                    "offer_type": {"type": "VARCHAR(50)", "description": "Partner brand (subway/starbucks/kfc)"},
                    "coupon_code": {"type": "VARCHAR(20)", "description": "Unique coupon code", "data_quality_rules": ["uniqueness_check"]},
                    "amount": {"type": "DECIMAL(10,2)", "description": "Coupon value in rupees"},
                    "min_spend": {"type": "DECIMAL(10,2)", "description": "Minimum spend requirement"},
                    "expires_at": {"type": "TIMESTAMP", "description": "Offer expiration time"},
                    "status": {"type": "VARCHAR(20)", "description": "Offer status (active/used/expired)"}
                }
            }
        }
    
    def _define_quality_rules(self) -> Dict:
        return {
            "phone_format_validation": {
                "rule_type": "regex",
                "pattern": r"^\+91\d{10}$",
                "description": "Validate Indian mobile number format",
                "severity": "ERROR"
            },
            "email_format_validation": {
                "rule_type": "regex", 
                "pattern": r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
                "description": "Validate email format",
                "severity": "ERROR"
            },
            "coordinate_range_validation": {
                "rule_type": "range",
                "min_lat": -90, "max_lat": 90,
                "min_lng": -180, "max_lng": 180,
                "description": "Validate GPS coordinates within valid range",
                "severity": "ERROR"
            },
            "balance_range_validation": {
                "rule_type": "range",
                "min_value": 0, "max_value": 100000,
                "description": "Validate customer balance within reasonable range",
                "severity": "WARNING"
            },
            "uniqueness_check": {
                "rule_type": "uniqueness",
                "description": "Ensure column values are unique",
                "severity": "ERROR"
            },
            "not_null_check": {
                "rule_type": "completeness",
                "description": "Ensure required fields are not null",
                "severity": "ERROR"
            },
            "enum_validation": {
                "rule_type": "enum",
                "description": "Validate against allowed values",
                "severity": "ERROR"
            }
        }
    
    def _define_governance_policies(self) -> Dict:
        return {
            "data_classification": {
                "PII - Sensitive": {
                    "access_control": "Role-based access only",
                    "encryption": "Required at rest and in transit",
                    "masking": "Required in non-production environments",
                    "audit_logging": "All access must be logged"
                },
                "Financial - Restricted": {
                    "access_control": "Finance team and authorized personnel only",
                    "encryption": "AES-256 encryption required",
                    "retention": "7 years as per regulatory requirements",
                    "audit_logging": "Comprehensive audit trail required"
                },
                "PII - Location Data": {
                    "access_control": "Marketing and analytics teams only",
                    "retention": "90 days maximum",
                    "anonymization": "Required after retention period",
                    "consent_tracking": "Customer consent required"
                }
            },
            "data_retention": {
                "customer_data": "7 years",
                "location_events": "90 days",
                "offers": "2 years",
                "audit_logs": "10 years"
            },
            "privacy_compliance": {
                "gdpr_compliance": True,
                "data_subject_rights": ["access", "rectification", "erasure", "portability"],
                "consent_management": "Required for location tracking",
                "breach_notification": "72 hours"
            }
        }
    
    def _define_lineage_mappings(self) -> Dict:
        return {
            "data_flow": {
                "mobile_apps": {
                    "downstream": ["location_events"],
                    "description": "Mobile apps generate location events"
                },
                "location_events": {
                    "upstream": ["mobile_apps"],
                    "downstream": ["ml_model", "offers"],
                    "transformations": ["geofence_detection", "distance_calculation"]
                },
                "customers": {
                    "downstream": ["ml_model", "offers"],
                    "description": "Customer profile data feeds ML model and offer generation"
                },
                "ml_model": {
                    "upstream": ["customers", "location_events", "locations"],
                    "downstream": ["offers"],
                    "transformations": ["feature_engineering", "propensity_scoring"]
                },
                "offers": {
                    "upstream": ["ml_model", "customers", "locations"],
                    "downstream": ["notification_service"],
                    "transformations": ["offer_personalization", "coupon_generation"]
                },
                "notification_service": {
                    "upstream": ["offers"],
                    "downstream": ["sms_gateway", "email_service"],
                    "description": "Sends marketing messages to customers"
                }
            },
            "business_processes": {
                "location_based_marketing": {
                    "steps": [
                        "Customer enters geofence",
                        "Location event captured",
                        "ML model evaluates propensity",
                        "Personalized offer generated",
                        "Marketing message sent"
                    ],
                    "data_assets": ["location_events", "customers", "locations", "offers"],
                    "business_rules": ["geofence_radius", "offer_eligibility", "rate_limiting"]
                }
            }
        }
    
    def generate_openmetadata_config(self) -> str:
        """Generate OpenMetadata configuration JSON"""
        config = {
            "source": {
                "type": "postgres",
                "serviceName": "customer360-postgres",
                "serviceConnection": {
                    "config": {
                        "type": "Postgres",
                        "hostPort": "localhost:5432",
                        "username": "postgres",
                        "password": "postgres",
                        "database": "customer360"
                    }
                },
                "sourceConfig": {
                    "config": {
                        "type": "DatabaseMetadata",
                        "schemaFilterPattern": {
                            "includes": ["public"]
                        },
                        "tableFilterPattern": {
                            "includes": ["customers", "locations", "location_events", "offers"]
                        }
                    }
                }
            },
            "sink": {
                "type": "metadata-rest",
                "config": {}
            },
            "workflowConfig": {
                "openMetadataServerConfig": {
                    "hostPort": "http://localhost:8585/api",
                    "authProvider": "openmetadata",
                    "securityConfig": {
                        "jwtToken": "eyJraWQiOiJHYjM4OWEtOWY3Ni1nZGpzLWE5MmotMDI0MmJrOTQzNTYiLCJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9"
                    }
                }
            }
        }
        
        return json.dumps(config, indent=2)
    
    def get_data_quality_dashboard(self) -> Dict:
        """Generate data quality dashboard metrics"""
        return {
            "timestamp": datetime.now().isoformat(),
            "overall_score": 92.5,
            "table_scores": {
                "customers": {
                    "completeness": 98.5,
                    "validity": 95.2,
                    "uniqueness": 100.0,
                    "consistency": 89.1
                },
                "location_events": {
                    "completeness": 99.8,
                    "validity": 87.3,
                    "uniqueness": 100.0,
                    "timeliness": 95.6
                },
                "offers": {
                    "completeness": 100.0,
                    "validity": 94.7,
                    "uniqueness": 100.0,
                    "accuracy": 91.2
                }
            },
            "failed_rules": [
                {
                    "table": "customers",
                    "rule": "email_format_validation",
                    "failed_records": 23,
                    "severity": "ERROR"
                },
                {
                    "table": "location_events",
                    "rule": "coordinate_range_validation", 
                    "failed_records": 5,
                    "severity": "WARNING"
                }
            ],
            "recommendations": [
                "Implement email validation at API level",
                "Add GPS coordinate bounds checking",
                "Set up automated data quality monitoring"
            ]
        }