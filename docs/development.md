# Development Guide

This guide describes how to set up the environment and contribute to Auto BACO.

## Local Setup

### 1. Prerequisites
- Python 3.9+
- Pip

### 2. Installation

Install main dependencies:
```bash
pip install -r requirements.txt
```

Install Query API dependencies:
```bash
cd api
pip install -r requirements.txt
cd ..
```

### 3. Environment Configuration

Create a `.env` file in the root directory:
```env
# LLM Settings
DEEPSEEK_API_KEY=your_key_here
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com

# Tool API Settings
QUERY_API_URL=http://localhost:8000
SQL_API_URL=http://sql-service:5000
JIRA_API_URL=http://jira-service:5000
SHAREPOINT_API_URL=http://sharepoint-service:5000
```

Configure the Query API by creating `api/.env`:
```env
# Database Configuration
DB_SERVER=localhost
DB_DATABASE=GRC_Copilot
DB_USERNAME=sa
DB_PASSWORD=your_password

# Optional: Use Windows Authentication
DB_TRUSTED_CONNECTION=yes

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
```

## Running Services

### Start the Query API

The Query API provides secure, semantic access to the GRC database:

```bash
# Option 1: Using Python directly
python api/main.py

# Option 2: Using uvicorn
uvicorn api.main:app --host 0.0.0.0 --port 8000

# Option 3: With auto-reload for development
uvicorn api.main:app --reload
```

The API will be available at `http://localhost:8000`. Check health:
```bash
curl http://localhost:8000/health
```

See [Query API Documentation](../api/README.md) for complete API reference.

## Running the Agent

First, ensure the Query API is running (see above). Then run the agent:

-   **Demo Mode**: `python main.py` (Runs a default SOX 404 analysis).
-   **Interactive Mode**: `python main.py --mode interactive` (Chat with the agent).
-   **Specific Request**: `python main.py --request "Assess Payment Processing"`

The agent will automatically use the Query API for GRC data access when available.

## Mock Mode & Testing

If you don't have a DeepSeek API key or the external REST services are not running, the system will automatically fall back to **Mock Mode**.
-   **LLM Mocks**: Located in `auto_baco/core/llm.py` under `_mock_response`.
-   **Tool Mocks**: Located in `auto_baco/adapters/rest_adapter.py` under `_mock_response`.

To test new skill logic without spending API credits, you can simply disconnect your internet or provide an invalid API key, and the system will use mocks.

## Roadmap & Future Changes

Auto BACO is a living project. Planned improvements include:
-   **Persistence**: Implementing `auto_baco/core/memory.py` to store past audit results.
-   **Advanced Planner**: Improving the LLM planner to handle multi-turn conversations and task corrections.
-   **Frontend**: A simple React or Streamlit UI for non-technical auditors.
