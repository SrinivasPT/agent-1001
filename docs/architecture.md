# System Architecture

Auto BACO is built with a minimalist and modular architecture. The system is designed to be lightweight, understandable, and easily integrable into containerized environments.

## Design Principles

1.  **Orchestrator Pattern**: A central `Agent` coordinates the flow of information between a `Planner`, a `SkillRouter`, and various `Skills`.
2.  **Externalized Logic (Skills)**: Domain-specific logic is encapsulated in "Skills", which are independent modules that can be added or updated without changing the core engine.
3.  **Adapter Layer**: All external integrations (SQL, Jira, etc.) are handled through a `RESTAdapter`, treating external tools as microservices.
4.  **Semantic Query Layer**: A JSON Query DSL provides enterprise-grade database access without exposing raw SQL to the LLM.
5.  **Graceful Degradation**: The system is designed to function (in a mock/simulated capacity) even when the LLM or external APIs are unavailable, facilitating testing and local development.

## Schematic Overview

```mermaid
graph TD
    User([User Request]) --> Agent[Agent Orchestrator]
    Agent --> Planner[LLM Planner]
    Planner --> LLM[DeepSeek LLM]
    Agent --> SkillRouter[Skill Router]
    SkillRouter --> Skills[Skills Registry]
    
    subgraph "Skills Layer"
        Regulation[Regulation Skill]
        RAU[RAU Analysis Skill]
        Challenge[Challenge Skill]
    end
    
    Skills --> Regulation
    Skills --> RAU
    Skills --> Challenge
    
    subgraph "Query API Layer"
        QueryAPI[Query API Service]
        EntityMeta[Entity Metadata]
        QueryDSL[JSON Query DSL]
        SQLBuilder[SQL Query Builder]
        GraphEngine[Graph Query Engine]
        PolicyEngine[Policy Engine]
    end
    
    subgraph "External Integration"
        REST[REST Adapter]
        SQL[(SQL Database)]
        Graph[(NetworkX Graph)]
        Jira[Jira API]
        SharePoint[SharePoint API]
    end
    
    Regulation --> REST
    RAU --> REST
    Challenge --> REST
    
    REST --> QueryAPI
    QueryAPI --> EntityMeta
    QueryAPI --> QueryDSL
    QueryDSL --> SQLBuilder
    QueryDSL --> GraphEngine
    QueryAPI --> PolicyEngine
    SQLBuilder --> SQL
    GraphEngine --> Graph
    REST --> Jira
    REST --> SharePoint
```

## Layer Responsibilities

-   **Core Layer**: Handles the agent loop, task planning, and skill dispatching.
-   **Skill Layer**: Implementation of specific domain tasks (e.g., "analyze regulation"). Skills use the LLM for reasoning and the REST Adapter for data.
-   **Query API Layer**: Semantic query layer that converts JSON queries to safe, parameterized SQL or graph traversals. Prevents SQL injection and enforces security policies.
-   **Adapter Layer**: Manages communication with external RESTful services.
-   **Data/External Layer**: The actual microservices and databases the agent interacts with.

## Query API Architecture

The Query API implements a semantic layer based on the architecture discussed in `work/1003.md`:

### Key Components

1. **Entity Metadata**: Business ontology that maps GRC concepts (Service, Process, RAU, Control) to database structures
2. **JSON Query DSL**: Type-safe query language that LLMs use instead of generating raw SQL
3. **SQL Query Builder**: Compiles JSON queries to parameterized SQL with proper joins and filters
4. **NetworkX Graph Engine**: Provides graph traversal capabilities for complex relationship queries
5. **Policy Engine**: Validates queries, enforces security policies, and limits query complexity

### Security Features

-   **No Raw SQL from LLM**: LLM generates JSON, never SQL
-   **Parameterized Queries**: All SQL uses `?` placeholders to prevent injection
-   **Query Validation**: Entity/field validation against metadata
-   **Complexity Limits**: Max joins, filters, and result sizes
-   **Field Access Controls**: Restricted field policies (future RBAC)
-   **Error Sanitization**: Never expose SQL fragments in errors
