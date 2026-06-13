"""
GRC Entity Metadata - Business Ontology Definition

This module defines the semantic layer between the LLM and the database.
It provides entity definitions, field metadata, and relationship mappings
that allow the LLM to reason about business concepts rather than raw SQL.
"""

from typing import Dict, List, Optional, Any
from enum import Enum


class EntityType(str, Enum):
    """Core GRC entity types"""

    SERVICE = "Service"
    PROCESS = "Process"
    PROCESS_STEP = "ProcessStep"
    RAU = "RAU"
    CONTROL = "Control"
    RISK = "Risk"
    MCR = "MCR"
    REGULATION = "Regulation"
    EVIDENCE = "Evidence"


class RelationType(str, Enum):
    """Relationship types between entities"""

    HAS_PROCESS = "has_process"
    HAS_STEP = "has_step"
    HAS_RAU = "has_rau"
    HAS_CONTROL = "has_control"
    HAS_RISK = "has_risk"
    GOVERNED_BY = "governed_by"
    IMPLEMENTS = "implements"
    MITIGATES = "mitigates"
    REQUIRES = "requires"
    DOCUMENTED_BY = "documented_by"


class EntityMetadata:
    """
    Metadata repository for GRC entities.

    This class provides the semantic layer that maps business concepts
    to database structures without exposing raw SQL to the LLM.
    """

    # Entity definitions with field metadata
    ENTITIES = {
        "Service": {
            "description": "Business services provided by the organization",
            "table": "Service",
            "primary_key": "service_id",
            "fields": {
                "service_id": {
                    "type": "string",
                    "description": "Unique service identifier",
                },
                "service_name": {"type": "string", "description": "Service name"},
                "description": {"type": "string", "description": "Service description"},
                "owner": {"type": "string", "description": "Service owner"},
                "criticality": {
                    "type": "string",
                    "description": "Business criticality level",
                },
            },
            "searchable_fields": ["service_name", "description"],
            "display_name_field": "service_name",
        },
        "Process": {
            "description": "Business processes supporting services",
            "table": "Process",
            "primary_key": "process_id",
            "fields": {
                "process_id": {
                    "type": "string",
                    "description": "Unique process identifier",
                },
                "process_name": {"type": "string", "description": "Process name"},
                "description": {"type": "string", "description": "Process description"},
                "service_id": {"type": "string", "description": "Parent service ID"},
                "owner": {"type": "string", "description": "Process owner"},
            },
            "searchable_fields": ["process_name", "description"],
            "display_name_field": "process_name",
        },
        "ProcessStep": {
            "description": "Individual steps within a process",
            "table": "ProcessStep",
            "primary_key": "step_id",
            "fields": {
                "step_id": {"type": "int", "description": "Unique step identifier"},
                "rau_id": {"type": "string", "description": "Associated RAU ID"},
                "step_number": {"type": "int", "description": "Step sequence number"},
                "step_name": {"type": "string", "description": "Step name"},
                "description": {"type": "string", "description": "Step description"},
                "actor": {"type": "string", "description": "Who performs this step"},
            },
            "searchable_fields": ["step_name", "description"],
            "display_name_field": "step_name",
        },
        "RAU": {
            "description": "Risk Assessment Units - the primary audit focus areas",
            "table": "RAU",
            "primary_key": "rau_id",
            "fields": {
                "rau_id": {"type": "string", "description": "Unique RAU identifier"},
                "rau_name": {"type": "string", "description": "RAU name"},
                "description": {"type": "string", "description": "RAU description"},
                "process_id": {"type": "string", "description": "Parent process ID"},
                "risk_rating": {"type": "string", "description": "Overall risk rating"},
                "last_audit_date": {
                    "type": "date",
                    "description": "Most recent audit date",
                },
            },
            "searchable_fields": ["rau_name", "description"],
            "display_name_field": "rau_name",
        },
        "Control": {
            "description": "Controls that mitigate risks",
            "table": "Control",
            "primary_key": "control_id",
            "fields": {
                "control_id": {
                    "type": "string",
                    "description": "Unique control identifier",
                },
                "control_name": {"type": "string", "description": "Control name"},
                "description": {"type": "string", "description": "Control description"},
                "control_type": {
                    "type": "string",
                    "description": "Type of control (preventive, detective, etc.)",
                },
                "is_automated": {
                    "type": "boolean",
                    "description": "Whether control is automated",
                },
                "frequency": {
                    "type": "string",
                    "description": "Control execution frequency",
                },
            },
            "searchable_fields": ["control_name", "description"],
            "display_name_field": "control_name",
        },
        "Risk": {
            "description": "Identified business risks",
            "table": "Risk",
            "primary_key": "risk_id",
            "fields": {
                "risk_id": {"type": "string", "description": "Unique risk identifier"},
                "risk_name": {"type": "string", "description": "Risk name"},
                "description": {"type": "string", "description": "Risk description"},
                "category": {"type": "string", "description": "Risk category"},
                "inherent_risk": {
                    "type": "string",
                    "description": "Inherent risk level",
                },
                "residual_risk": {
                    "type": "string",
                    "description": "Residual risk level",
                },
            },
            "searchable_fields": ["risk_name", "description"],
            "display_name_field": "risk_name",
        },
        "MCR": {
            "description": "Master Control Requirements from regulations",
            "table": "MCR",
            "primary_key": "mcr_id",
            "fields": {
                "mcr_id": {"type": "string", "description": "Unique MCR identifier"},
                "mcr_name": {"type": "string", "description": "MCR name"},
                "requirement": {
                    "type": "text",
                    "description": "Detailed requirement text",
                },
                "description": {"type": "string", "description": "MCR description"},
            },
            "searchable_fields": ["mcr_name", "requirement", "description"],
            "display_name_field": "mcr_name",
        },
        "Regulation": {
            "description": "Regulatory frameworks and standards",
            "table": "Regulation",
            "primary_key": "regulation_id",
            "fields": {
                "regulation_id": {
                    "type": "int",
                    "description": "Unique regulation identifier",
                },
                "regulation_name": {"type": "string", "description": "Regulation name"},
                "description": {
                    "type": "string",
                    "description": "Regulation description",
                },
                "effective_date": {
                    "type": "date",
                    "description": "When regulation became effective",
                },
                "authority": {"type": "string", "description": "Regulatory authority"},
            },
            "searchable_fields": ["regulation_name", "description"],
            "display_name_field": "regulation_name",
        },
    }

    # Relationship mappings
    RELATIONSHIPS = {
        "Service": {
            "Process": {
                "type": "one_to_many",
                "relation": "has_process",
                "join_table": "Process_Service",
                "source_key": "service_id",
                "target_key": "process_id",
            }
        },
        "Process": {
            "Service": {
                "type": "many_to_one",
                "relation": "belongs_to_service",
                "join_table": "Process_Service",
                "source_key": "process_id",
                "target_key": "service_id",
            },
            "RAU": {
                "type": "one_to_many",
                "relation": "has_rau",
                "via_field": "process_id",
            },
            "ProcessStep": {
                "type": "one_to_many",
                "relation": "has_step",
                "via_table": "ProcessStep",
                "via_field": "rau_id",
            },
        },
        "RAU": {
            "Process": {
                "type": "many_to_one",
                "relation": "belongs_to_process",
                "via_field": "process_id",
            },
            "Control": {
                "type": "many_to_many",
                "relation": "has_control",
                "join_table": "RAU_Control",
                "source_key": "rau_id",
                "target_key": "control_id",
            },
            "Risk": {
                "type": "many_to_many",
                "relation": "has_risk",
                "join_table": "RAU_Risk",
                "source_key": "rau_id",
                "target_key": "risk_id",
            },
        },
        "Control": {
            "RAU": {
                "type": "many_to_many",
                "relation": "controls",
                "join_table": "RAU_Control",
                "source_key": "control_id",
                "target_key": "rau_id",
            },
            "Risk": {
                "type": "many_to_many",
                "relation": "mitigates",
                "join_table": "Control_Risk",
                "source_key": "control_id",
                "target_key": "risk_id",
            },
            "MCR": {
                "type": "many_to_many",
                "relation": "implements",
                "join_table": "Control_MCR",
                "source_key": "control_id",
                "target_key": "mcr_id",
            },
        },
        "Risk": {
            "Control": {
                "type": "many_to_many",
                "relation": "mitigated_by",
                "join_table": "Control_Risk",
                "source_key": "risk_id",
                "target_key": "control_id",
            },
            "RAU": {
                "type": "many_to_many",
                "relation": "exists_in",
                "join_table": "RAU_Risk",
                "source_key": "risk_id",
                "target_key": "rau_id",
            },
        },
        "MCR": {
            "Control": {
                "type": "many_to_many",
                "relation": "implemented_by",
                "join_table": "Control_MCR",
                "source_key": "mcr_id",
                "target_key": "control_id",
            },
            "Regulation": {
                "type": "many_to_many",
                "relation": "defined_by",
                "join_table": "MCR_Regulation",
                "source_key": "mcr_id",
                "target_key": "regulation_id",
            },
        },
        "Regulation": {
            "MCR": {
                "type": "one_to_many",
                "relation": "defines",
                "join_table": "MCR_Regulation",
                "source_key": "regulation_id",
                "target_key": "mcr_id",
            }
        },
    }

    @classmethod
    def get_entity(cls, entity_name: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific entity"""
        return cls.ENTITIES.get(entity_name)

    @classmethod
    def get_entities(cls) -> List[str]:
        """Get list of all available entities"""
        return list(cls.ENTITIES.keys())

    @classmethod
    def get_entity_fields(cls, entity_name: str) -> Dict[str, Any]:
        """Get field definitions for an entity"""
        entity = cls.get_entity(entity_name)
        return entity.get("fields", {}) if entity else {}

    @classmethod
    def get_relationships(cls, entity_name: str) -> Dict[str, Any]:
        """Get relationship definitions for an entity"""
        return cls.RELATIONSHIPS.get(entity_name, {})

    @classmethod
    def get_relationship_path(cls, source: str, target: str) -> Optional[List[str]]:
        """
        Find the shortest relationship path between two entities.
        Returns list of entity names forming the path, or None if no path exists.
        """
        # Simple BFS to find path
        from collections import deque

        if source == target:
            return [source]

        queue = deque([(source, [source])])
        visited = {source}

        while queue:
            current, path = queue.popleft()

            # Get neighbors
            relations = cls.get_relationships(current)
            for neighbor in relations.keys():
                if neighbor == target:
                    return path + [neighbor]

                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return None

    @classmethod
    def validate_query(
        cls, entity: str, filters: Dict[str, Any]
    ) -> tuple[bool, Optional[str]]:
        """
        Validate a query against entity metadata.
        Returns (is_valid, error_message)
        """
        # Check if entity exists
        if entity not in cls.ENTITIES:
            return (
                False,
                f"Unknown entity: {entity}. Available: {', '.join(cls.get_entities())}",
            )

        # Check if filter fields are valid
        entity_fields = cls.get_entity_fields(entity)
        for field in filters.keys():
            if field not in entity_fields and field not in ["_related", "_traverse"]:
                return (
                    False,
                    f"Unknown field '{field}' for entity '{entity}'. Available: {', '.join(entity_fields.keys())}",
                )

        return True, None
