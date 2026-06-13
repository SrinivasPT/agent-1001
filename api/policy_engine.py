"""
Query Policy Engine

Enforces security policies and query restrictions.
Validates queries before execution to ensure:
- Row-level security
- Query complexity limits
- Field access controls
- Rate limiting (future)
"""

from typing import Dict, Any, Optional, Tuple
from entity_metadata import EntityMetadata
from query_dsl import (
    QueryRequest,
    EntityQuery,
    RelatedEntityQuery,
    TraversalQuery,
    AggregationQuery,
)


class QueryPolicy:
    """
    Policy engine for query validation and security.

    This layer sits between the API and the query builders,
    ensuring all queries comply with security policies.
    """

    # Maximum query complexity limits
    MAX_JOINS = 5
    MAX_FILTER_CONDITIONS = 20
    MAX_RESULTS_WITHOUT_LIMIT = 100
    DEFAULT_LIMIT = 50
    MAX_LIMIT = 1000

    # Field access restrictions (example - can be extended)
    RESTRICTED_FIELDS = {
        "AuditLog": ["ip_address"],  # Example: IP addresses may be restricted
    }

    def __init__(self):
        self.metadata = EntityMetadata()

    def validate_query(
        self, query_request: QueryRequest, user_context: Optional[Dict[str, Any]] = None
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a query request against policies.

        Args:
            query_request: The query to validate
            user_context: Optional user context for RBAC (future)

        Returns:
            (is_valid, error_message) tuple
        """
        query = query_request.query
        query_type = query_request.query_type

        try:
            # Validate based on query type
            if query_type == "entity":
                return self._validate_entity_query(query, user_context)
            elif query_type == "related":
                return self._validate_related_query(query, user_context)
            elif query_type == "traversal":
                return self._validate_traversal_query(query, user_context)
            elif query_type == "aggregation":
                return self._validate_aggregation_query(query, user_context)
            elif query_type == "graph":
                return self._validate_graph_query(query, user_context)
            else:
                return False, f"Unknown query type: {query_type}"

        except Exception as e:
            return False, f"Query validation error: {str(e)}"

    def _validate_entity_query(
        self, query: EntityQuery, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """Validate entity query"""
        # Check entity exists
        if query.entity not in self.metadata.ENTITIES:
            return False, f"Unknown entity: {query.entity}"

        # Check filter complexity
        if len(query.filters) > self.MAX_FILTER_CONDITIONS:
            return (
                False,
                f"Too many filter conditions (max {self.MAX_FILTER_CONDITIONS})",
            )

        # Validate fields
        if query.fields:
            is_valid, error = self._validate_field_access(
                query.entity, query.fields, user_context
            )
            if not is_valid:
                return False, error

        # Enforce reasonable limits
        if query.limit is None:
            # Apply default limit
            query.limit = self.DEFAULT_LIMIT
        elif query.limit > self.MAX_LIMIT:
            return False, f"Limit exceeds maximum ({self.MAX_LIMIT})"

        return True, None

    def _validate_related_query(
        self, query: RelatedEntityQuery, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """Validate related entity query"""
        # Check entities exist
        if query.source_entity not in self.metadata.ENTITIES:
            return False, f"Unknown source entity: {query.source_entity}"
        if query.target_entity not in self.metadata.ENTITIES:
            return False, f"Unknown target entity: {query.target_entity}"

        # Check if relationship path exists
        path = self.metadata.get_relationship_path(
            query.source_entity, query.target_entity
        )
        if not path:
            return (
                False,
                f"No relationship path from {query.source_entity} to {query.target_entity}",
            )

        # Check path length (complexity)
        if len(path) > self.MAX_JOINS:
            return False, f"Relationship path too complex (max {self.MAX_JOINS} joins)"

        # Check filter complexity
        total_filters = len(query.source_filters) + len(query.target_filters)
        if total_filters > self.MAX_FILTER_CONDITIONS:
            return (
                False,
                f"Too many filter conditions (max {self.MAX_FILTER_CONDITIONS})",
            )

        # Validate fields
        if query.fields:
            is_valid, error = self._validate_field_access(
                query.target_entity, query.fields, user_context
            )
            if not is_valid:
                return False, error

        # Enforce limit
        if query.limit is None:
            query.limit = self.DEFAULT_LIMIT
        elif query.limit > self.MAX_LIMIT:
            return False, f"Limit exceeds maximum ({self.MAX_LIMIT})"

        return True, None

    def _validate_traversal_query(
        self, query: TraversalQuery, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """Validate traversal query"""
        # Check path length
        if len(query.path) > self.MAX_JOINS:
            return False, f"Path too long (max {self.MAX_JOINS} entities)"

        # Validate all entities in path
        for entity in query.path:
            if entity not in self.metadata.ENTITIES:
                return False, f"Unknown entity in path: {entity}"

        # Validate relationships exist
        for i in range(len(query.path) - 1):
            source = query.path[i]
            target = query.path[i + 1]
            relationships = self.metadata.get_relationships(source)
            if target not in relationships:
                return False, f"No direct relationship from {source} to {target}"

        # Check filter complexity
        total_filters = sum(len(filters) for filters in query.filters.values())
        if total_filters > self.MAX_FILTER_CONDITIONS:
            return (
                False,
                f"Too many filter conditions (max {self.MAX_FILTER_CONDITIONS})",
            )

        # Validate fields
        return_entity = query.return_entity or query.path[-1]
        if query.fields:
            is_valid, error = self._validate_field_access(
                return_entity, query.fields, user_context
            )
            if not is_valid:
                return False, error

        # Enforce limit
        if query.limit is None:
            query.limit = self.DEFAULT_LIMIT
        elif query.limit > self.MAX_LIMIT:
            return False, f"Limit exceeds maximum ({self.MAX_LIMIT})"

        return True, None

    def _validate_aggregation_query(
        self, query: AggregationQuery, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """Validate aggregation query"""
        # Check entity exists
        if query.entity not in self.metadata.ENTITIES:
            return False, f"Unknown entity: {query.entity}"

        # Check filter complexity
        if len(query.filters) > self.MAX_FILTER_CONDITIONS:
            return (
                False,
                f"Too many filter conditions (max {self.MAX_FILTER_CONDITIONS})",
            )

        # Validate aggregation fields
        entity_fields = self.metadata.get_entity_fields(query.entity)
        for agg in query.aggregations:
            field = agg.get("field")
            if field and field != "*" and field not in entity_fields:
                return False, f"Unknown aggregation field: {field}"

        # Validate group by fields
        if query.group_by:
            for field in query.group_by:
                if field not in entity_fields:
                    return False, f"Unknown group by field: {field}"

        # Enforce limit on grouped results
        if query.limit and query.limit > self.MAX_LIMIT:
            return False, f"Limit exceeds maximum ({self.MAX_LIMIT})"

        return True, None

    def _validate_graph_query(
        self, query, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """Validate graph query"""
        # Check start type exists
        if query.start_type not in self.metadata.ENTITIES:
            return False, f"Unknown start type: {query.start_type}"

        # Check end type if specified
        if query.end_type and query.end_type not in self.metadata.ENTITIES:
            return False, f"Unknown end type: {query.end_type}"

        # Check max depth
        if query.max_depth > 10:
            return False, "Max depth cannot exceed 10"

        # Enforce limit
        if query.limit and query.limit > self.MAX_LIMIT:
            return False, f"Limit exceeds maximum ({self.MAX_LIMIT})"

        return True, None

    def _validate_field_access(
        self, entity: str, fields: list, user_context: Optional[Dict[str, Any]]
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate field access permissions.

        This is a placeholder for future RBAC implementation.
        Currently checks against static restricted fields list.
        """
        # Check if entity has restricted fields
        restricted = self.RESTRICTED_FIELDS.get(entity, [])

        for field in fields:
            if field in restricted:
                # In a real implementation, check user_context for permissions
                return False, f"Access denied to restricted field: {field}"

        return True, None

    def apply_row_level_security(
        self, query: QueryRequest, user_context: Optional[Dict[str, Any]]
    ) -> QueryRequest:
        """
        Apply row-level security filters to query.

        This is a placeholder for future RLS implementation.
        Would add additional filters based on user context.

        Example:
        - Audit users can only see their own audits
        - Department users can only see their department's data
        """
        # Future implementation would modify query to add filters
        # For now, return unchanged
        return query

    @staticmethod
    def sanitize_error_message(error: str) -> str:
        """
        Sanitize error messages to avoid exposing sensitive information.
        """
        # Remove any potential SQL fragments
        sensitive_keywords = [
            "SELECT",
            "FROM",
            "WHERE",
            "JOIN",
            "INSERT",
            "UPDATE",
            "DELETE",
        ]
        sanitized = error

        for keyword in sensitive_keywords:
            if keyword in sanitized:
                sanitized = "Query validation failed. Please check your query syntax."
                break

        return sanitized
