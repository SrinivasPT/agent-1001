"""
Query DSL Models

This module defines the JSON query language that the LLM uses to express
queries without writing raw SQL. All queries are validated and compiled
to parameterized SQL by the query builder.
"""

from typing import Dict, List, Optional, Any, Union
from pydantic import BaseModel, Field, validator
from enum import Enum


class FilterOperator(str, Enum):
    """Supported filter operators"""

    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    CONTAINS = "contains"
    STARTS_WITH = "starts_with"
    ENDS_WITH = "ends_with"
    IN = "in"
    NOT_IN = "not_in"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    GREATER_EQUAL = "greater_equal"
    LESS_EQUAL = "less_equal"
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"
    BETWEEN = "between"


class SortOrder(str, Enum):
    """Sort order"""

    ASC = "asc"
    DESC = "desc"


class FilterCondition(BaseModel):
    """A single filter condition"""

    field: str = Field(..., description="Field name to filter on")
    operator: FilterOperator = Field(..., description="Filter operator")
    value: Optional[Any] = Field(
        None, description="Filter value (not needed for is_null/is_not_null)"
    )

    class Config:
        use_enum_values = True


class SortCriteria(BaseModel):
    """Sort criteria"""

    field: str = Field(..., description="Field to sort by")
    order: SortOrder = Field(default=SortOrder.ASC, description="Sort order")

    class Config:
        use_enum_values = True


class EntityQuery(BaseModel):
    """
    Simple entity query - retrieve entities with optional filters

    Example:
    {
        "entity": "Control",
        "filters": [
            {"field": "control_type", "operator": "equals", "value": "preventive"},
            {"field": "is_automated", "operator": "equals", "value": true}
        ],
        "fields": ["control_id", "control_name", "description"],
        "sort": [{"field": "control_name", "order": "asc"}],
        "limit": 20
    }
    """

    entity: str = Field(..., description="Entity name to query")
    filters: List[FilterCondition] = Field(
        default_factory=list, description="Filter conditions"
    )
    fields: Optional[List[str]] = Field(
        None, description="Fields to return (None = all fields)"
    )
    sort: Optional[List[SortCriteria]] = Field(None, description="Sort criteria")
    limit: Optional[int] = Field(
        None, description="Maximum number of results", ge=1, le=1000
    )
    offset: Optional[int] = Field(None, description="Number of results to skip", ge=0)

    class Config:
        use_enum_values = True


class RelatedEntityQuery(BaseModel):
    """
    Query for related entities across relationships

    Example:
    {
        "source_entity": "Service",
        "source_filters": [
            {"field": "service_name", "operator": "equals", "value": "Wire Transfer"}
        ],
        "target_entity": "Control",
        "target_filters": [
            {"field": "is_automated", "operator": "equals", "value": true}
        ],
        "fields": ["control_id", "control_name"],
        "limit": 50
    }

    The system will automatically compute the relationship path
    (Service -> Process -> RAU -> Control) and generate appropriate joins.
    """

    source_entity: str = Field(..., description="Starting entity")
    source_filters: List[FilterCondition] = Field(
        default_factory=list, description="Filters on source entity"
    )
    target_entity: str = Field(..., description="Target entity to retrieve")
    target_filters: List[FilterCondition] = Field(
        default_factory=list, description="Filters on target entity"
    )
    fields: Optional[List[str]] = Field(
        None, description="Fields to return from target entity"
    )
    sort: Optional[List[SortCriteria]] = Field(None, description="Sort criteria")
    limit: Optional[int] = Field(
        None, description="Maximum number of results", ge=1, le=1000
    )

    class Config:
        use_enum_values = True


class TraversalQuery(BaseModel):
    """
    Explicit traversal query with specified path

    Example:
    {
        "path": ["Service", "Process", "RAU", "Control"],
        "filters": {
            "Service": [{"field": "service_name", "operator": "equals", "value": "Wire Transfer"}],
            "Control": [{"field": "control_type", "operator": "equals", "value": "preventive"}]
        },
        "return_entity": "Control",
        "fields": ["control_id", "control_name"],
        "limit": 20
    }
    """

    path: List[str] = Field(..., description="Entity path to traverse", min_items=2)
    filters: Dict[str, List[FilterCondition]] = Field(
        default_factory=dict, description="Filters per entity in path"
    )
    return_entity: Optional[str] = Field(
        None, description="Which entity to return (default: last in path)"
    )
    fields: Optional[List[str]] = Field(None, description="Fields to return")
    sort: Optional[List[SortCriteria]] = Field(None, description="Sort criteria")
    limit: Optional[int] = Field(
        None, description="Maximum number of results", ge=1, le=1000
    )

    @validator("return_entity")
    def validate_return_entity(cls, v, values):
        if v and "path" in values and v not in values["path"]:
            raise ValueError(f"return_entity must be in path")
        return v

    class Config:
        use_enum_values = True


class AggregationFunction(str, Enum):
    """Supported aggregation functions"""

    COUNT = "count"
    SUM = "sum"
    AVG = "avg"
    MIN = "min"
    MAX = "max"


class AggregationQuery(BaseModel):
    """
    Aggregation query

    Example:
    {
        "entity": "Control",
        "aggregations": [
            {"function": "count", "field": "control_id", "alias": "total_controls"},
            {"function": "count", "field": "control_id", "alias": "automated_controls",
             "filter": {"field": "is_automated", "operator": "equals", "value": true}}
        ],
        "group_by": ["control_type"],
        "filters": [
            {"field": "control_type", "operator": "in", "value": ["preventive", "detective"]}
        ]
    }
    """

    entity: str = Field(..., description="Entity to aggregate")
    aggregations: List[Dict[str, Any]] = Field(..., description="Aggregation functions")
    group_by: Optional[List[str]] = Field(None, description="Fields to group by")
    filters: List[FilterCondition] = Field(
        default_factory=list, description="Filter conditions"
    )
    having: Optional[List[FilterCondition]] = Field(
        None, description="Having conditions (post-aggregation filters)"
    )
    sort: Optional[List[SortCriteria]] = Field(None, description="Sort criteria")
    limit: Optional[int] = Field(
        None, description="Maximum number of results", ge=1, le=1000
    )

    class Config:
        use_enum_values = True


class GraphQuery(BaseModel):
    """
    Graph traversal query for NetworkX

    Example:
    {
        "start_node": "Wire Transfer",
        "start_type": "Service",
        "end_type": "Control",
        "max_depth": 4,
        "filters": {
            "Control": {"is_automated": true}
        },
        "return_path": true
    }
    """

    start_node: Union[str, List[str]] = Field(..., description="Starting node(s)")
    start_type: str = Field(..., description="Type of starting node")
    end_type: Optional[str] = Field(
        None, description="Target node type (None = all reachable)"
    )
    max_depth: int = Field(
        default=3, description="Maximum traversal depth", ge=1, le=10
    )
    filters: Dict[str, Dict[str, Any]] = Field(
        default_factory=dict, description="Filters by node type"
    )
    return_path: bool = Field(
        default=False, description="Return full path, not just end nodes"
    )
    limit: Optional[int] = Field(
        None, description="Maximum number of results", ge=1, le=1000
    )

    class Config:
        use_enum_values = True


class QueryRequest(BaseModel):
    """
    Main query request wrapper

    Supports different query types:
    - entity: Simple entity query
    - related: Cross-entity relationship query
    - traversal: Explicit path traversal
    - aggregation: Aggregation/grouping query
    - graph: Graph traversal query
    """

    query_type: str = Field(
        ..., description="Type of query: entity, related, traversal, aggregation, graph"
    )
    query: Union[
        EntityQuery, RelatedEntityQuery, TraversalQuery, AggregationQuery, GraphQuery
    ] = Field(..., description="Query specification")

    class Config:
        use_enum_values = True


class QueryResponse(BaseModel):
    """Query response wrapper"""

    success: bool = Field(..., description="Whether query succeeded")
    data: Optional[List[Dict[str, Any]]] = Field(None, description="Query results")
    count: Optional[int] = Field(None, description="Number of results returned")
    total: Optional[int] = Field(
        None, description="Total matching results (if different from count)"
    )
    query_info: Optional[Dict[str, Any]] = Field(
        None, description="Query execution metadata"
    )
    error: Optional[str] = Field(None, description="Error message if failed")

    class Config:
        use_enum_values = True
