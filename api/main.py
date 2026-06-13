"""
Auto BACO Query API

REST API service providing semantic query layer over GRC database.
Implements the architecture from 1003.md discussion:
- JSON Query DSL instead of raw SQL generation
- Entity metadata semantic layer
- NetworkX graph queries
- Policy-based query validation
- Parameterized SQL for security
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
import logging
from contextlib import asynccontextmanager

# Import our modules
from database import DatabaseManager
from entity_metadata import EntityMetadata
from query_dsl import QueryRequest, QueryResponse, EntityQuery, GraphQuery
from sql_query_builder import SQLQueryBuilder
from graph_query_engine import GraphQueryEngine
from policy_engine import QueryPolicy

# Configure logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Global instances
db_manager = None
graph_engine = None
query_builder = None
policy_engine = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle manager for FastAPI app"""
    global db_manager, graph_engine, query_builder, policy_engine

    logger.info("Initializing Auto BACO Query API...")

    # Initialize components
    db_manager = DatabaseManager()
    graph_engine = GraphQueryEngine()
    query_builder = SQLQueryBuilder()
    policy_engine = QueryPolicy()

    # Test database connection
    test_result = db_manager.test_connection()
    if test_result["success"]:
        logger.info(f"Connected to database: {test_result['database']}")
    else:
        logger.error(f"Database connection failed: {test_result['error']}")

    # Load graph from database
    try:
        conn = db_manager.get_connection()
        load_result = graph_engine.load_from_database(conn)
        logger.info(
            f"Graph loaded: {load_result['nodes']} nodes, {load_result['edges']} edges"
        )
    except Exception as e:
        logger.error(f"Failed to load graph: {e}")

    yield

    # Cleanup
    logger.info("Shutting down Auto BACO Query API...")
    if db_manager:
        db_manager.close()


# Create FastAPI app
app = FastAPI(
    title="Auto BACO Query API",
    description="Semantic query layer for GRC data - SQL and Graph queries via JSON DSL",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint"""
    db_status = db_manager.test_connection() if db_manager else {"success": False}
    graph_stats = (
        graph_engine.get_statistics() if graph_engine else {"initialized": False}
    )

    return {
        "status": "healthy" if db_status["success"] else "unhealthy",
        "database": db_status,
        "graph": graph_stats,
        "version": "1.0.0",
    }


# Metadata endpoints
@app.get("/api/metadata/entities", tags=["Metadata"])
async def list_entities():
    """List all available entities"""
    metadata = EntityMetadata()
    entities = []

    for entity_name in metadata.get_entities():
        entity_info = metadata.get_entity(entity_name)
        entities.append(
            {
                "name": entity_name,
                "description": entity_info["description"],
                "fields": list(entity_info["fields"].keys()),
            }
        )

    return {"entities": entities, "count": len(entities)}


@app.get("/api/metadata/entities/{entity_name}", tags=["Metadata"])
async def get_entity_metadata(entity_name: str):
    """Get detailed metadata for a specific entity"""
    metadata = EntityMetadata()
    entity = metadata.get_entity(entity_name)

    if not entity:
        raise HTTPException(status_code=404, detail=f"Entity not found: {entity_name}")

    relationships = metadata.get_relationships(entity_name)

    return {
        "entity": entity_name,
        "description": entity["description"],
        "table": entity["table"],
        "primary_key": entity["primary_key"],
        "fields": entity["fields"],
        "searchable_fields": entity.get("searchable_fields", []),
        "relationships": relationships,
    }


@app.get("/api/metadata/relationships", tags=["Metadata"])
async def get_relationship_graph():
    """Get the complete relationship graph"""
    metadata = EntityMetadata()
    return {"relationships": metadata.RELATIONSHIPS}


@app.post("/api/metadata/path", tags=["Metadata"])
async def find_relationship_path(source: str, target: str):
    """Find relationship path between two entities"""
    metadata = EntityMetadata()
    path = metadata.get_relationship_path(source, target)

    if not path:
        raise HTTPException(
            status_code=404,
            detail=f"No relationship path found from {source} to {target}",
        )

    return {"source": source, "target": target, "path": path, "length": len(path)}


# Query endpoints
@app.post("/api/query", response_model=QueryResponse, tags=["Query"])
async def execute_query(request: QueryRequest, user_id: Optional[str] = None):
    """
    Execute a query using the JSON Query DSL.

    Supports multiple query types:
    - entity: Simple entity queries with filters
    - related: Cross-entity relationship queries
    - traversal: Explicit path traversal queries
    - aggregation: Aggregation and grouping queries
    - graph: NetworkX graph traversal queries
    """
    try:
        # Validate query against policies
        user_context = {"user_id": user_id} if user_id else None
        is_valid, error = policy_engine.validate_query(request, user_context)

        if not is_valid:
            raise HTTPException(
                status_code=400, detail=policy_engine.sanitize_error_message(error)
            )

        # Route to appropriate query handler
        if request.query_type == "graph":
            # Graph query
            result = graph_engine.execute_query(request.query)

            if not result.get("success"):
                raise HTTPException(status_code=400, detail=result.get("error"))

            return QueryResponse(
                success=True,
                data=result["data"],
                count=result["count"],
                query_info={"query_type": "graph"},
            )

        else:
            # SQL query (entity, related, traversal, aggregation)
            sql, params = None, []

            if request.query_type == "entity":
                sql, params = query_builder.build_entity_query(request.query)
            elif request.query_type == "related":
                sql, params = query_builder.build_related_query(request.query)
            elif request.query_type == "traversal":
                sql, params = query_builder.build_traversal_query(request.query)
            elif request.query_type == "aggregation":
                sql, params = query_builder.build_aggregation_query(request.query)
            else:
                raise HTTPException(
                    status_code=400, detail=f"Unknown query type: {request.query_type}"
                )

            # Execute SQL
            logger.info(f"Executing {request.query_type} query: {sql[:100]}...")
            results = db_manager.execute_query(sql, params)

            return QueryResponse(
                success=True,
                data=results,
                count=len(results),
                query_info={
                    "query_type": request.query_type,
                    "sql_preview": sql[:200] + "..." if len(sql) > 200 else sql,
                },
            )

    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Query execution error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error")


# Convenience endpoints for common queries
@app.post("/api/query/entity/{entity_name}", tags=["Query - Simple"])
async def query_entity_simple(
    entity_name: str,
    filters: Optional[Dict[str, Any]] = None,
    fields: Optional[List[str]] = None,
    limit: int = 50,
):
    """
    Simplified entity query endpoint.

    Example: POST /api/query/entity/Control
    Body: {
        "filters": {"control_type": "preventive", "is_automated": true},
        "fields": ["control_id", "control_name"],
        "limit": 20
    }
    """
    from query_dsl import FilterCondition, FilterOperator

    # Convert simple filters to filter conditions
    filter_conditions = []
    if filters:
        for field, value in filters.items():
            filter_conditions.append(
                FilterCondition(
                    field=field, operator=FilterOperator.EQUALS, value=value
                )
            )

    query = EntityQuery(
        entity=entity_name, filters=filter_conditions, fields=fields, limit=limit
    )

    request = QueryRequest(query_type="entity", query=query)
    return await execute_query(request)


@app.post("/api/query/related", tags=["Query - Simple"])
async def query_related_simple(
    source_entity: str,
    target_entity: str,
    source_name: Optional[str] = None,
    filters: Optional[Dict[str, Any]] = None,
    limit: int = 50,
):
    """
    Simplified related query endpoint.

    Example: Find all Controls for "Wire Transfer" Service
    POST /api/query/related?source_entity=Service&target_entity=Control&source_name=Wire Transfer
    """
    from query_dsl import FilterCondition, FilterOperator, RelatedEntityQuery

    source_filters = []
    if source_name:
        # Get the display name field for source entity
        metadata = EntityMetadata()
        source_meta = metadata.get_entity(source_entity)
        name_field = source_meta.get("display_name_field", "name")
        source_filters.append(
            FilterCondition(
                field=name_field, operator=FilterOperator.EQUALS, value=source_name
            )
        )

    target_filters = []
    if filters:
        for field, value in filters.items():
            target_filters.append(
                FilterCondition(
                    field=field, operator=FilterOperator.EQUALS, value=value
                )
            )

    query = RelatedEntityQuery(
        source_entity=source_entity,
        source_filters=source_filters,
        target_entity=target_entity,
        target_filters=target_filters,
        limit=limit,
    )

    request = QueryRequest(query_type="related", query=query)
    return await execute_query(request)


# Graph endpoints
@app.post("/api/graph/reload", tags=["Graph"])
async def reload_graph():
    """Reload graph from database"""
    try:
        conn = db_manager.get_connection()
        result = graph_engine.load_from_database(conn)
        return result
    except Exception as e:
        logger.error(f"Failed to reload graph: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/graph/stats", tags=["Graph"])
async def get_graph_stats():
    """Get graph statistics"""
    return graph_engine.get_statistics()


# Test/Debug endpoint (remove in production)
@app.post("/api/query/raw-sql", tags=["Debug"])
async def execute_raw_sql_debug(sql: str, params: Optional[List[Any]] = None):
    """
    DEBUG ONLY: Execute raw SQL.
    This endpoint should be removed or restricted in production.
    """
    try:
        # Add safety check - only allow SELECT
        if not sql.strip().upper().startswith("SELECT"):
            raise HTTPException(status_code=400, detail="Only SELECT queries allowed")

        results = db_manager.execute_query(sql, params)
        return {"success": True, "data": results, "count": len(results)}
    except Exception as e:
        logger.error(f"Raw SQL execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code, content={"success": False, "error": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500, content={"success": False, "error": "Internal server error"}
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
