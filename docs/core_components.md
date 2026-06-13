# Core Components

This document describes the primary classes that drive the Auto BACO agent.

## `Agent` (auto_baco/core/agent.py)

The `Agent` is the central orchestrator. It manages the lifecycle of a user request by:
1.  Sending the request to the `Planner` to generate a sequence of tasks.
2.  Iterating through the tasks and using the `SkillRouter` to find the appropriate `Skill`.
3.  Executing each skill and maintaining a **Context** dictionary that passes outputs from one step as inputs to the next.

## `Planner` (auto_baco/core/planner.py)

The `Planner` is responsible for task decomposition.
-   **Dynamic Planning**: Uses the LLM to analyze the user request and map it to a list of available skill tasks.
-   **Static Fallbacks**: Contains hardcoded templates (e.g., `challenge`, `assess`) to use if the LLM is unreachable or fails to generate a valid plan.

## `SkillRouter` (auto_baco/core/skill_router.py)

The `SkillRouter` acts as a registry for all available skills.
-   Initializes skill instances with their necessary dependencies (`LLM`, `RESTAdapter`).
-   Maps task strings (e.g., "analyze regulation") to specific skill classes.
-   Provides the `Planner` with the list of available tasks for dynamic planning.

## `LLM` (auto_baco/core/llm.py)

A wrapper around the DeepSeek/OpenAI-compatible API.
-   Handles authentication and model parameters.
-   Provides an `invoke` method for general prompts and a `plan` method specifically for the `Planner`.
-   Includes a mock mode that returns pre-defined strings for testing without an API key.

## `RESTAdapter` (auto_baco/adapters/rest_adapter.py)

The gatekeeper for all external communication.
-   Uses `requests` with a retry strategy for robustness.
-   Provides high-level methods for data access and external tools.
-   Normalizes external responses into a consistent format for use by Skills.
-   Includes mock responses for all tool calls when the `session` is unavailable or calls fail.

### Query API Integration

The RESTAdapter now provides semantic query methods that use the Query API service:

-   `query_grc_data(query_spec)` - Execute JSON Query DSL directly
-   `query_grc_entity(entity, filters, fields, limit)` - Simple entity queries
-   `query_grc_related(source, target, source_name, filters)` - Relationship traversal
-   `query_grc_graph(start_node, start_type, end_type, max_depth)` - Graph-based queries

These methods replace direct SQL generation by having the LLM produce JSON query specifications that are safely compiled to parameterized SQL by the Query API backend.

**Security Benefits:**
-   LLM never generates raw SQL
-   All queries use parameterized placeholders
-   Entity/field validation against metadata
-   Query complexity limits enforced
-   Future RBAC support via field access controls

**Example:**
```python
# Skills can query GRC data safely
controls = self.rest_adapter.query_grc_related(
    source_entity="Service",
    target_entity="Control",
    source_name="Wire Transfer"
)
```

### Legacy Tool Methods

The following methods are still available but should be used with caution:
-   `sql_query(query, database)` - Direct SQL execution
-   `jira_search(jql, fields)` - Search Jira issues
-   `sharepoint_search(query, site)` - Search SharePoint documents
-   `confluence_search(query, space)` - Search Confluence pages

## Persistence & Data Model

While the agent itself is stateless during a single run, it interacts with a structured SQL database through the `RESTAdapter`. Key entities in the system include:

-   **RAU (Risk Assessment Unit)**: The primary unit of audit. Can be a business processes, system, or department.
-   **Control**: Specific business or IT controls designed to mitigate risks.
-   **Risk**: Identified threats to business objectives.
-   **Regulation/MCR (Master Control Requirement)**: The source standards (like SOX 404) that define what must be audited.
-   **AuditLog & Conversation**: Tables that track agent activities, LLM usage, and user interactions for auditability.
