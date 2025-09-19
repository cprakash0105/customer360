"""
Data Governance Endpoints for Customer 360 POC
Integration with OpenMetadata for cataloging and compliance
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List
import json
from datetime import datetime
import sys
import os

# Add data-governance to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'data-governance'))
# from data_catalog_config import DataCatalogManager

router = APIRouter(prefix="/governance", tags=["data-governance"])

# catalog_manager = DataCatalogManager()
catalog_manager = None

@router.get("/catalog")
async def get_data_catalog():
    """Get complete data catalog configuration"""
    return {
        "catalog_name": "Customer 360 Data Catalog",
        "version": "1.0.0",
        "last_updated": datetime.now().isoformat(),
        "catalog_config": catalog_manager.catalog_config
    }

@router.get("/catalog/tables")
async def get_table_catalog():
    """Get table-level metadata and documentation"""
    return {
        "tables": catalog_manager.catalog_config["tables"],
        "total_tables": len(catalog_manager.catalog_config["tables"])
    }

@router.get("/catalog/tables/{table_name}")
async def get_table_details(table_name: str):
    """Get detailed metadata for a specific table"""
    tables = catalog_manager.catalog_config["tables"]
    
    if table_name not in tables:
        raise HTTPException(status_code=404, detail=f"Table {table_name} not found")
    
    table_info = tables[table_name]
    
    # Add runtime metadata
    table_info["metadata"] = {
        "last_accessed": datetime.now().isoformat(),
        "estimated_size": "1.2 GB" if table_name == "location_events" else "50 MB",
        "row_count": 1000000 if table_name == "location_events" else 10000,
        "partitioned": table_name == "location_events"
    }
    
    return {
        "table_name": table_name,
        "details": table_info
    }

@router.get("/data-quality")
async def get_data_quality_dashboard():
    """Get data quality metrics and dashboard"""
    return catalog_manager.get_data_quality_dashboard()

@router.get("/data-quality/rules")
async def get_quality_rules():
    """Get all data quality rules and validations"""
    return {
        "quality_rules": catalog_manager.catalog_config["data_quality_rules"],
        "total_rules": len(catalog_manager.catalog_config["data_quality_rules"])
    }

@router.post("/data-quality/validate/{table_name}")
async def validate_table_quality(table_name: str):
    """Run data quality validation for a specific table"""
    if table_name not in catalog_manager.catalog_config["tables"]:
        raise HTTPException(status_code=404, detail=f"Table {table_name} not found")
    
    # Simulate data quality validation
    validation_results = {
        "table_name": table_name,
        "validation_timestamp": datetime.now().isoformat(),
        "overall_score": 94.2,
        "rule_results": [
            {
                "rule": "not_null_check",
                "status": "PASSED",
                "records_checked": 10000,
                "failed_records": 0
            },
            {
                "rule": "uniqueness_check", 
                "status": "PASSED",
                "records_checked": 10000,
                "failed_records": 0
            },
            {
                "rule": "phone_format_validation",
                "status": "WARNING",
                "records_checked": 10000,
                "failed_records": 23,
                "failure_rate": 0.23
            }
        ],
        "recommendations": [
            "Fix 23 records with invalid phone format",
            "Implement real-time validation at API level"
        ]
    }
    
    return validation_results

@router.get("/governance/policies")
async def get_governance_policies():
    """Get data governance policies and compliance rules"""
    return {
        "governance_policies": catalog_manager.catalog_config["governance_policies"],
        "compliance_status": "COMPLIANT",
        "last_audit": datetime.now().isoformat()
    }

@router.get("/lineage")
async def get_data_lineage():
    """Get complete data lineage mappings"""
    return {
        "lineage_mappings": catalog_manager.catalog_config["lineage_mappings"],
        "visualization_url": "http://localhost:8585/lineage"
    }

@router.get("/lineage/{entity_name}")
async def get_entity_lineage(entity_name: str):
    """Get lineage for a specific data entity"""
    lineage = catalog_manager.catalog_config["lineage_mappings"]["data_flow"]
    
    if entity_name not in lineage:
        raise HTTPException(status_code=404, detail=f"Entity {entity_name} not found in lineage")
    
    entity_lineage = lineage[entity_name]
    
    # Add upstream and downstream details
    upstream_entities = entity_lineage.get("upstream", [])
    downstream_entities = entity_lineage.get("downstream", [])
    
    return {
        "entity_name": entity_name,
        "upstream_count": len(upstream_entities),
        "downstream_count": len(downstream_entities),
        "lineage_details": entity_lineage,
        "impact_analysis": {
            "upstream_dependencies": upstream_entities,
            "downstream_impacts": downstream_entities
        }
    }

@router.get("/compliance/pii-audit")
async def get_pii_audit():
    """Get PII data audit and compliance report"""
    pii_audit = {
        "audit_timestamp": datetime.now().isoformat(),
        "pii_tables": ["customers", "location_events"],
        "pii_columns": {
            "customers": ["phone", "name", "email"],
            "location_events": ["latitude", "longitude"]
        },
        "compliance_status": {
            "encryption_at_rest": "COMPLIANT",
            "access_logging": "COMPLIANT", 
            "data_masking": "COMPLIANT",
            "retention_policies": "COMPLIANT"
        },
        "access_audit": [
            {
                "user": "marketing_team",
                "table": "customers",
                "columns": ["name", "tier"],
                "access_time": datetime.now().isoformat(),
                "purpose": "Campaign targeting"
            },
            {
                "user": "analytics_team",
                "table": "location_events",
                "columns": ["latitude", "longitude"],
                "access_time": datetime.now().isoformat(),
                "purpose": "Geofence optimization"
            }
        ],
        "recommendations": [
            "Implement column-level access controls",
            "Set up automated PII discovery",
            "Enable data anonymization for analytics"
        ]
    }
    
    return pii_audit

@router.get("/openmetadata/config")
async def get_openmetadata_config():
    """Get OpenMetadata ingestion configuration"""
    return {
        "openmetadata_config": catalog_manager.generate_openmetadata_config(),
        "ingestion_url": "http://localhost:8080",
        "metadata_server": "http://localhost:8585"
    }

@router.post("/openmetadata/ingest")
async def trigger_metadata_ingestion():
    """Trigger OpenMetadata ingestion workflow"""
    # In production, this would trigger actual OpenMetadata ingestion
    ingestion_status = {
        "workflow_id": f"customer360_ingestion_{int(datetime.now().timestamp())}",
        "status": "STARTED",
        "start_time": datetime.now().isoformat(),
        "estimated_duration": "5 minutes",
        "tables_to_ingest": ["customers", "locations", "location_events", "offers"],
        "ingestion_steps": [
            "Connect to PostgreSQL",
            "Discover table schemas",
            "Extract column metadata",
            "Generate data lineage",
            "Publish to OpenMetadata"
        ]
    }
    
    return ingestion_status

@router.get("/metrics/catalog-health")
async def get_catalog_health():
    """Get data catalog health metrics"""
    return {
        "catalog_health": {
            "total_tables": 4,
            "documented_tables": 4,
            "tables_with_owners": 4,
            "tables_with_quality_rules": 4,
            "documentation_coverage": 100.0
        },
        "governance_health": {
            "classified_tables": 4,
            "policy_compliance": 100.0,
            "pii_identified": True,
            "retention_policies_defined": True
        },
        "quality_health": {
            "overall_quality_score": 92.5,
            "tables_passing_quality": 3,
            "tables_with_warnings": 1,
            "critical_issues": 0
        },
        "lineage_health": {
            "entities_with_lineage": 6,
            "lineage_coverage": 85.7,
            "broken_lineage_links": 0
        }
    }