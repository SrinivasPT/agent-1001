# Auto BACO Query API

Enterprise-grade semantic query layer for GRC data that never exposes raw SQL to LLMs.

## Architecture Overview

This API implements the architecture discussed in `work/1003.md`, providing:

1. **JSON Query DSL** - LLMs generate JSON, not SQL
2. **Entity Metadata Layer** - Business ontology abstraction
3. **Parameterized SQL** - All queries use proper parameterization
4. **NetworkX Graph Queries** - Complex relationship traversal
5. **Policy Engine** - Query validation and security controls

### Why This Architecture?

**Problem**: Letting LLMs generate raw SQL leads to:
- SQL injection risks
- Hallucinated table names
- Security review failures (Checkmarx, SonarQube)
- No auditability or governance

**Solution**: Semantic query layer where:
- LLM reasons about business entities (Service, Process, RAU, Control)
- Query expressed as JSON DSL
- Backend compiles to safe, parameterized SQL
- All queries validated against metadata and policies

## Installation

```bash
cd api
pip install -r requirements.txt
```

## Configuration

Create or update `.env` file:

```env
# Database Configuration
DB_SERVER=localhost
DB_DATABASE=GRC_Copilot
DB_USERNAME=grc_copilot_user
DB_PASSWORD=your_password
DB_DRIVER={ODBC Driver 18 for SQL Server}
DB_TRUSTED_CONNECTION=False
DB_TRUST_SERVER_CERTIFICATE=True
DB_CONNECTION_TIMEOUT=30
DB_QUERY_TIMEOUT=60
```

## Running the API

```bash
# Development
python main.py

# Production with Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

API will be available at: `http://localhost:8000`
- Interactive docs: `http://localhost:8000/docs`
- OpenAPI spec: `http://localhost:8000/openapi.json`

## API Endpoints

### Metadata Endpoints

```http
GET  /api/metadata/entities              # List all entities
GET  /api/metadata/entities/{name}       # Get entity details
GET  /api/metadata/relationships         # Get relationship graph
POST /api/metadata/path                  # Find path between entities
```

### Query Endpoints

```http
POST /api/query                          # Execute query DSL
POST /api/query/entity/{name}            # Simple entity query
POST /api/query/related                  # Related entity query
```

### Graph Endpoints

```http
GET  /api/graph/stats                    # Graph statistics
POST /api/graph/reload                   # Reload graph from DB
```

### System Endpoints

```http
GET  /health                             # Health check
```

## Query DSL Examples

### 1. Simple Entity Query

Find all automated preventive controls:

```json
{
  "query_type": "entity",
  "query": {
    "entity": "Control",
    "filters": [
      {
        "field": "control_type",
        "operator": "equals",
        "value": "preventive"
      },
      {
        "field": "is_automated",
        "operator": "equals",
        "value": true
      }
    ],
    "fields": ["control_id", "control_name", "description"],
    "sort": [{"field": "control_name", "order": "asc"}],
    "limit": 20
  }
}
```

**Backend generates parameterized SQL**:
```sql
SELECT TOP 20 [control_id], [control_name], [description]
FROM [dbo].[Control]
WHERE [control_type] = ? AND [is_automated] = ?
ORDER BY [control_name] ASC
```

### 2. Related Entity Query

Find all Controls for "Wire Transfer" service:

```json
{
  "query_type": "related",
  "query": {
    "source_entity": "Service",
    "source_filters": [
      {
        "field": "service_name",
        "operator": "equals",
        "value": "Wire Transfer"
      }
    ],
    "target_entity": "Control",
    "fields": ["control_id", "control_name"],
    "limit": 50
  }
}
```

**Backend automatically determines path**: Service → Process → RAU → Control

### 3. Traversal Query

Explicit path traversal with filters at multiple points:

```json
{
  "query_type": "traversal",
  "query": {
    "path": ["Service", "Process", "RAU", "Control"],
    "filters": {
      "Service": [
        {"field": "service_name", "operator": "equals", "value": "Wire Transfer"}
      ],
      "Control": [
        {"field": "control_type", "operator": "equals", "value": "preventive"}
      ]
    },
    "return_entity": "Control",
    "fields": ["control_id", "control_name"],
    "limit": 20
  }
}
```

### 4. Aggregation Query

Count controls by type:

```json
{
  "query_type": "aggregation",
  "query": {
    "entity": "Control",
    "aggregations": [
      {
        "function": "count",
        "field": "control_id",
        "alias": "total_controls"
      }
    ],
    "group_by": ["control_type"],
    "sort": [{"field": "control_type", "order": "asc"}]
  }
}
```

### 5. Graph Query

Find all Controls reachable from "Wire Transfer" service:

```json
{
  "query_type": "graph",
  "query": {
    "start_node": "Wire Transfer",
    "start_type": "Service",
    "end_type": "Control",
    "max_depth": 4,
    "filters": {
      "Control": {"is_automated": true}
    },
    "return_path": false,
    "limit": 50
  }
}
```

## Supported Filter Operators

- `equals` / `not_equals`
- `contains` / `starts_with` / `ends_with`
- `in` / `not_in`
- `greater_than` / `less_than` / `greater_equal` / `less_equal`
- `is_null` / `is_not_null`
- `between`

## Available Entities

- **Service**: Business services
- **Process**: Business processes
- **ProcessStep**: Process steps
- **RAU**: Risk Assessment Units (primary audit focus)
- **Control**: Controls that mitigate risks
- **Risk**: Identified business risks
- **MCR**: Master Control Requirements
- **Regulation**: Regulatory frameworks

## Security Features

### 1. No Raw SQL from LLM
LLM generates JSON queries, never SQL. All SQL constructed server-side with parameterization.

### 2. Query Validation
- Entity/field validation against metadata
- Relationship path validation
- Complexity limits (max joins, filters, results)
- Field access controls

### 3. Policy Engine
- Row-level security (placeholder for RBAC)
- Query complexity limits
- Result set size limits
- Sensitive field restrictions

### 4. Parameterized SQL
All SQL uses `?` placeholders with parameter arrays, preventing SQL injection.

### 5. Error Sanitization
Error messages never expose SQL fragments or internal schema details.

## Integration with Auto BACO

Update `auto_baco/adapters/rest_adapter.py` to use this API:

```python
def query_grc_data(self, query_spec: Dict[str, Any]) -> Dict[str, Any]:
    """
    Query GRC data using semantic query DSL.
    
    Args:
        query_spec: Query specification (entity, filters, etc.)
    
    Returns:
        Query results
    """
    endpoint = f"{self.config.get('tools.query_api')}/api/query"
    return self.call_tool("query", endpoint, query_spec)
```

## Example: LLM Usage Pattern

**User**: "What controls support Wire Transfer?"

**LLM generates**:
```json
{
  "query_type": "related",
  "query": {
    "source_entity": "Service",
    "source_filters": [
      {"field": "service_name", "operator": "equals", "value": "Wire Transfer"}
    ],
    "target_entity": "Control"
  }
}
```

**API returns**:
```json
{
  "success": true,
  "data": [
    {"control_id": "CTL-001", "control_name": "Dual Authorization"},
    {"control_id": "CTL-002", "control_name": "Amount Limit Check"}
  ],
  "count": 2
}
```

**Key point**: LLM never sees or generates SQL. It works with business entities and relationships.

## Testing

Test the API:

```bash
# Health check
curl http://localhost:8000/health

# List entities
curl http://localhost:8000/api/metadata/entities

# Simple query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query_type": "entity",
    "query": {
      "entity": "Control",
      "limit": 5
    }
  }'
```

## Performance Considerations

1. **Graph Loading**: Graph is loaded into memory at startup. Reload when data changes.
2. **Connection Pooling**: Database connections are reused.
3. **Query Limits**: Default limit of 50, max 1000 to prevent large result sets.
4. **Caching**: Consider adding Redis for metadata caching in production.

## Production Deployment

1. **Remove debug endpoints** in `main.py`
2. **Configure CORS** appropriately
3. **Add authentication** (API keys, OAuth)
4. **Enable rate limiting**
5. **Add monitoring** (Prometheus, DataDog)
6. **Use production WSGI server** (Uvicorn with workers)

```bash
# Production deployment
uvicorn main:app \
  --host 0.0.0.0 \
  --port 8000 \
  --workers 4 \
  --log-config logging.yaml
```

## Troubleshooting

### Graph not loading
- Check database connectivity
- Verify tables have data
- Check logs for specific errors

### Queries failing
- Validate entity names against metadata
- Check filter field names
- Verify relationship paths exist

### Performance issues
- Reduce query complexity
- Add database indexes on foreign keys
- Consider result set pagination

## Future Enhancements

1. **RBAC**: Row-level security based on user roles
2. **Caching**: Redis cache for metadata and frequent queries
3. **Rate Limiting**: Per-user/API-key rate limits
4. **Audit Logging**: Track all queries for compliance
5. **Query Optimization**: Intelligent query plan selection
6. **Async Processing**: Background query execution for large queries

## License

Internal use only - Enterprise GRC System
