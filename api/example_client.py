"""
Example client for Auto BACO Query API

Demonstrates how to use the semantic query layer from Python code.
"""

import requests
from typing import Dict, Any, List, Optional
import json


class QueryAPIClient:
    """
    Client for Auto BACO Query API

    Example usage:
        client = QueryAPIClient("http://localhost:8000")

        # Simple entity query
        controls = client.query_entity(
            "Control",
            filters={"control_type": "preventive"},
            limit=10
        )

        # Related query
        controls = client.query_related(
            "Service",
            "Control",
            source_name="Wire Transfer"
        )
    """

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()

    def list_entities(self) -> List[Dict[str, Any]]:
        """List all available entities"""
        response = self.session.get(f"{self.base_url}/api/metadata/entities")
        response.raise_for_status()
        return response.json()["entities"]

    def get_entity_metadata(self, entity_name: str) -> Dict[str, Any]:
        """Get metadata for a specific entity"""
        response = self.session.get(
            f"{self.base_url}/api/metadata/entities/{entity_name}"
        )
        response.raise_for_status()
        return response.json()

    def find_path(self, source: str, target: str) -> List[str]:
        """Find relationship path between entities"""
        response = self.session.post(
            f"{self.base_url}/api/metadata/path",
            params={"source": source, "target": target},
        )
        response.raise_for_status()
        return response.json()["path"]

    def query(self, query_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a query using full Query DSL.

        Args:
            query_request: Complete query request with query_type and query

        Returns:
            Query response with data and metadata
        """
        response = self.session.post(f"{self.base_url}/api/query", json=query_request)
        response.raise_for_status()
        return response.json()

    def query_entity(
        self,
        entity: str,
        filters: Optional[Dict[str, Any]] = None,
        fields: Optional[List[str]] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Simple entity query.

        Args:
            entity: Entity name (e.g., "Control", "RAU")
            filters: Simple field=value filters
            fields: Fields to return (None = all)
            limit: Maximum results

        Returns:
            List of result dictionaries
        """
        # Build filter conditions
        filter_conditions = []
        if filters:
            for field, value in filters.items():
                filter_conditions.append(
                    {"field": field, "operator": "equals", "value": value}
                )

        query_request = {
            "query_type": "entity",
            "query": {
                "entity": entity,
                "filters": filter_conditions,
                "fields": fields,
                "limit": limit,
            },
        }

        result = self.query(query_request)
        return result.get("data", [])

    def query_related(
        self,
        source_entity: str,
        target_entity: str,
        source_name: Optional[str] = None,
        target_filters: Optional[Dict[str, Any]] = None,
        fields: Optional[List[str]] = None,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Query for related entities.

        Args:
            source_entity: Starting entity type
            target_entity: Target entity type
            source_name: Name of source entity instance
            target_filters: Filters on target entity
            fields: Fields to return from target
            limit: Maximum results

        Returns:
            List of target entity instances
        """
        source_filters = []
        if source_name:
            # Get the display name field
            meta = self.get_entity_metadata(source_entity)
            name_field = meta.get("display_name_field", "name")
            source_filters.append(
                {"field": name_field, "operator": "equals", "value": source_name}
            )

        target_filter_conditions = []
        if target_filters:
            for field, value in target_filters.items():
                target_filter_conditions.append(
                    {"field": field, "operator": "equals", "value": value}
                )

        query_request = {
            "query_type": "related",
            "query": {
                "source_entity": source_entity,
                "source_filters": source_filters,
                "target_entity": target_entity,
                "target_filters": target_filter_conditions,
                "fields": fields,
                "limit": limit,
            },
        }

        result = self.query(query_request)
        return result.get("data", [])

    def query_graph(
        self,
        start_node: str,
        start_type: str,
        end_type: Optional[str] = None,
        max_depth: int = 3,
        filters: Optional[Dict[str, Dict[str, Any]]] = None,
        return_path: bool = False,
        limit: int = 50,
    ) -> List[Dict[str, Any]]:
        """
        Execute graph traversal query.

        Args:
            start_node: Starting node name or ID
            start_type: Type of starting node
            end_type: Target node type (None = all reachable)
            max_depth: Maximum traversal depth
            filters: Filters by node type
            return_path: Return full paths vs just end nodes
            limit: Maximum results

        Returns:
            List of nodes or paths
        """
        query_request = {
            "query_type": "graph",
            "query": {
                "start_node": start_node,
                "start_type": start_type,
                "end_type": end_type,
                "max_depth": max_depth,
                "filters": filters or {},
                "return_path": return_path,
                "limit": limit,
            },
        }

        result = self.query(query_request)
        return result.get("data", [])


# Example usage
if __name__ == "__main__":
    # Initialize client
    client = QueryAPIClient("http://localhost:8000")

    # Check health
    print("=" * 60)
    print("Health Check")
    print("=" * 60)
    health = client.health_check()
    print(json.dumps(health, indent=2))

    # List entities
    print("\n" + "=" * 60)
    print("Available Entities")
    print("=" * 60)
    entities = client.list_entities()
    for entity in entities:
        print(f"- {entity['name']}: {entity['description']}")

    # Example 1: Query all preventive controls
    print("\n" + "=" * 60)
    print("Example 1: Query Preventive Controls")
    print("=" * 60)
    controls = client.query_entity(
        "Control",
        filters={"control_type": "preventive"},
        fields=["control_id", "control_name", "description"],
        limit=5,
    )
    print(f"Found {len(controls)} controls:")
    for control in controls:
        print(f"  - {control.get('control_id')}: {control.get('control_name')}")

    # Example 2: Find controls for a specific service
    print("\n" + "=" * 60)
    print("Example 2: Find Controls for Wire Transfer Service")
    print("=" * 60)
    try:
        controls = client.query_related(
            source_entity="Service",
            target_entity="Control",
            source_name="Wire Transfer",
            fields=["control_id", "control_name"],
            limit=10,
        )
        print(f"Found {len(controls)} controls:")
        for control in controls:
            print(f"  - {control.get('control_id')}: {control.get('control_name')}")
    except Exception as e:
        print(f"Error: {e}")

    # Example 3: Find relationship path
    print("\n" + "=" * 60)
    print("Example 3: Find Path from Service to Control")
    print("=" * 60)
    try:
        path = client.find_path("Service", "Control")
        print(f"Path: {' -> '.join(path)}")
    except Exception as e:
        print(f"Error: {e}")

    # Example 4: Graph traversal
    print("\n" + "=" * 60)
    print("Example 4: Graph Traversal from Service to Control")
    print("=" * 60)
    try:
        results = client.query_graph(
            start_node="Wire Transfer",
            start_type="Service",
            end_type="Control",
            max_depth=4,
            filters={"Control": {"is_automated": True}},
            limit=10,
        )
        print(f"Found {len(results)} automated controls:")
        for node in results[:5]:
            print(f"  - {node.get('id')}: {node.get('name')}")
    except Exception as e:
        print(f"Error: {e}")

    # Example 5: Aggregation query
    print("\n" + "=" * 60)
    print("Example 5: Count Controls by Type")
    print("=" * 60)
    query_request = {
        "query_type": "aggregation",
        "query": {
            "entity": "Control",
            "aggregations": [
                {"function": "count", "field": "control_id", "alias": "control_count"}
            ],
            "group_by": ["control_type"],
            "sort": [{"field": "control_type", "order": "asc"}],
        },
    }
    try:
        result = client.query(query_request)
        print(f"Control counts by type:")
        for row in result.get("data", []):
            print(f"  - {row.get('control_type')}: {row.get('control_count')}")
    except Exception as e:
        print(f"Error: {e}")
