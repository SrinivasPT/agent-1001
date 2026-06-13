# Skills and Tools

Auto BACO's capabilities are extended through **Skills**.

## What is a Skill?

A Skill is a Python class located in `auto_baco/skills/`. Each skill represents a discrete capability, such as "analyzing a regulation" or "searching a database".

### Anatomy of a Skill Directory

```text
skills/my_new_skill/
├── __init__.py
├── SKILL.md       # Human-readable instructions and metadata
└── skill.py       # The Python implementation
```

## Creating a New Skill

1.  **Define the Interface**: Create a class that implements an `execute(self, step, context=None)` method.
2.  **Use Dependencies**: Skills should use `self.llm` for analysis and `self.rest_adapter` for data access.
3.  **Register with the Router**: Add the new skill to the `self.skills` dictionary in `auto_baco/core/skill_router.py`.

### Example Skill Template

```python
class MySkill:
    def __init__(self, llm=None, rest_adapter=None):
        self.llm = llm
        self.rest_adapter = rest_adapter

    def execute(self, step, context=None):
        # 1. Extract data using RESTAdapter
        data = self.rest_adapter.call_tool(...)
        
        # 2. Process/Analyze using LLM
        analysis = self.llm.invoke(f"Analyze this: {data}")
        
        return analysis
```

## `SKILL.md` Files

Each skill directory contains a `SKILL.md` file. This file serves two purposes:
1.  **Documentation**: Provides humans with a description of what the skill does.
2.  **Prompt Engineering**: Some skills load the content of `SKILL.md` and pass it to the LLM as part of the system prompt to define the skill's "personality" or specific operational guidelines.

## External Tools

Tools are accessed exclusively via the `RESTAdapter`. The system includes:

### Query API (Primary Data Access)

The Query API provides enterprise-grade semantic query layer for GRC data:

**Methods:**
-   `query_grc_data(query_spec)` - Execute JSON Query DSL
-   `query_grc_entity(entity, filters, fields, limit)` - Simple entity query
-   `query_grc_related(source, target, source_name, filters)` - Relationship query
-   `query_grc_graph(start_node, start_type, end_type, max_depth)` - Graph traversal

**Key Features:**
-   LLM generates JSON queries, not raw SQL
-   Parameterized SQL prevents injection
-   Entity metadata provides business ontology
-   NetworkX graph for complex traversals
-   Policy engine enforces security

**Example Usage in Skills:**
```python
# Find all automated controls
result = self.rest_adapter.query_grc_entity(
    "Control",
    filters={"is_automated": True},
    limit=20
)

# Find controls for a service
result = self.rest_adapter.query_grc_related(
    "Service",
    "Control",
    source_name="Wire Transfer"
)

# Graph traversal
result = self.rest_adapter.query_grc_graph(
    start_node="Wire Transfer",
    start_type="Service",
    end_type="Control",
    max_depth=4
)
```

See `api/README.md` for complete Query API documentation.

### Legacy Tool Methods

While the Query API is preferred, the following legacy methods are still available:

-   `sql_query(query, database)` - Direct SQL execution (use with caution)
-   `jira_search(jql, fields)` - Search Jira issues
-   `sharepoint_search(query, site)` - Search SharePoint documents
-   `confluence_search(query, space)` - Search Confluence pages

The legacy `tools/` folder contains older implementations. Modern approach is to use the Query API or define REST endpoints.
