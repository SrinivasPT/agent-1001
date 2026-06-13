# Workflows

Workflows in Auto BACO are sequences of tasks designed to achieve a specific audit objective.

## Workflow Types

The system currently supports two primary work patterns:

1.  **Challenge Workflow** (`challenge_rau.yaml`):
    -   `analyze regulation`: Extracts criteria from SOX or other standards.
    -   `find RAUs`: Matches criteria against business units (RAUs).
    -   `generate challenge questions`: Creates audit questions based on the identified risks.

2.  **Assessment Workflow** (`assess_rau.yaml`):
    -   `analyze regulation`
    -   `find RAUs`
    -   (Stops after identifying RAUs for a higher-level risk assessment).

## Execution Flow

1.  **User Input**: "Assess the Wire Transfer unit against SOX 404".
2.  **Planning**: The `Planner` sees "Assess" and decides on the `assess` workflow.
3.  **Step-by-Step execution**:
    -   **Step 1**: `RegulationSkill` retrieves docs from SharePoint via `RESTAdapter` and analyzes them with `LLM`. Output is stored in context as `regulation_analysis`.
    -   **Step 2**: `RAUSkill` receives `regulation_analysis` from context, queries the SQL DB via `RESTAdapter` for business units, and filters them based on the regulation.

## Workflow Definitions (`workflows/`)

Workflows are documented in YAML files in the `workflows/` directory. These files serve as the "blueprints" that the `Planner` uses to understand the available paths.

```yaml
name: challenge_rau
steps:
  - task: analyze regulation
  - task: find RAUs
  - task: generate challenge questions
```

The `Planner` can either use these blueprints directly (Hardcoded Fallback) or use the descriptions within them to inform the LLM about how to construct a custom sequence (Dynamic Planning).
