# Auto BACO

**Business Assurance and Control Optimization Agent**

A minimalist agentic system for compliance audit preparation. Analyzes regulations, identifies Risk Assessment Units (RAUs), and generates targeted BACO challenge questions.

**Now powered by DeepSeek LLM** for intelligent planning and analysis, with REST API integrations for external tools.

## Features

- 🤖 **LLM-Powered**: Uses DeepSeek for intelligent planning and analysis
- 🔌 **REST Integration**: All tools (SQL, Jira, SharePoint, Confluence) accessed via REST APIs
- 🐳 **Container-Ready**: Designed for containerized deployment with external dependencies
- 🛡️ **Graceful Degradation**: Falls back to mock responses when LLM/APIs unavailable
- 📝 **Simple Architecture**: Clean, understandable code (~1500 lines)

## Quick Start

### 1. Install Dependencies

```bash
cd auto_baco
pip install -r requirements.txt
```

This installs:
- `openai` - For DeepSeek LLM integration
- `requests` - For REST API calls
- `python-dotenv` - For .env configuration

### 2. Configure Environment

Copy the example configuration:
```bash
cp .env.example .env
```

Edit `.env` and add your DeepSeek API key:
```bash
DEEPSEEK_API_KEY=your_api_key_here
```

Get your API key from: https://platform.deepseek.com/api_keys

### 3. Run the Demo

```bash
python main.py
```

This runs the default demo that:
1. Analyzes SOX 404 regulations using LLM
2. Identifies Wire Transfer RAUs from database
3. Generates challenge questions with LLM

### Interactive Mode

```bash
python main.py --mode interactive
```

Then type requests like:
- "Assess the Wire Transfer RAU"
- "Generate challenge questions for Journal Entry controls"
- "Review SOX 404 compliance for Payment Processing"

### Custom Request

```bash
python main.py --request "Your custom request here"
```

## Architecture

```
auto_baco/
├── core/              # Core agent logic
│   ├── agent.py       # Main agent orchestrator
│   ├── planner.py     # LLM-powered task planning
│   ├── skill_router.py # Skill dispatch
│   ├── memory.py      # Simple memory system
│   ├── config.py      # Configuration management
│   └── llm.py         # DeepSeek LLM wrapper
├── adapters/          # External integrations
│   └── rest_adapter.py # REST API client
├── skills/            # Domain skills
│   ├── regulation/    # Regulation analysis (LLM-powered)
│   ├── rau_analysis/  # RAU identification (SQL + LLM)
│   └── challenge_generation/ # Question generation (LLM)
├── tools/             # Utility tools (legacy)
├── workflows/         # Workflow definitions
├── memory/            # Persistent patterns
└── main.py           # Entry point
```

## How It Works

### 1. Agent
The core orchestrator that:
- Plans work using the LLM-powered Planner
- Routes tasks to Skills via SkillRouter
- Passes context between skills
- Collects and returns results

### 2. Planner
Uses DeepSeek LLM to:
- Analyze user requests
- Generate task plans
- Map to available skills
- Falls back to templates if LLM unavailable

### 3. Skills
Each skill uses LLM and REST APIs:

- **RegulationSkill**: Analyzes regulatory requirements using LLM and SharePoint docs
- **RAUSkill**: Identifies RAUs via SQL API, analyzes gaps with LLM
- **ChallengeSkill**: Generates questions using LLM with context from previous steps

### 4. REST Adapter
Connects to external tool APIs:
- **SQL Query API**: Database queries for RAU data
- **Jira API**: Issue and ticket search
- **SharePoint API**: Document retrieval
- **Confluence API**: Knowledge base search

All with automatic fallback to mock responses.

### 5. Configuration
Environment-based configuration via `.env` file:
- LLM settings (API key, model, timeout)
- REST API endpoints
- Application settings
- Graceful defaults for all settings

### 6. Memory
Simple file-based memory (`memory/AGENTS.md`) that stores:
- User preferences
- Successful patterns
- Domain knowledge
- Learned behaviors

## Configuration

All configuration is done via the `.env` file:

### LLM Settings
```bash
DEEPSEEK_API_KEY=sk-xxx           # Required for LLM
DEEPSEEK_BASE_URL=https://api.deepseek.com  # Optional
DEEPSEEK_MODEL=deepseek-chat       # Optional
DEEPSEEK_TIMEOUT=30                # Optional
```

### REST API Endpoints
```bash
SQL_API_URL=http://localhost:8001/api/query
JIRA_API_URL=http://localhost:8002/api/search
SHAREPOINT_API_URL=http://localhost:8003/api/search
CONFLUENCE_API_URL=http://localhost:8004/api/search
```

### Application Settings
```bash
APP_MEMORY_DIR=memory              # Optional
APP_OUTPUT_DIR=output              # Optional
```

## Container Deployment

The system is designed for containerized deployment:

1. **Single Container**: Auto BACO agent
2. **External APIs**: All tools accessed via REST (SQL, Jira, SharePoint, Confluence)
3. **Configuration**: Via environment variables
4. **No Local Dependencies**: No local database or file system requirements

Example docker-compose.yml:
```yaml
services:
  auto_baco:
    build: .
    environment:
      - DEEPSEEK_API_KEY=${DEEPSEEK_API_KEY}
      - SQL_API_URL=http://sql-api:8001/api/query
      - JIRA_API_URL=http://jira-api:8002/api/search
    ports:
      - "8000:8000"
```

## Example Output

```json
{
  "challenges": [
    {
      "id": "CQ-001",
      "rau_id": "RAU-001",
      "question": "How does the organization ensure dual approval for wire transfers exceeding $10,000?",
      "rationale": "Current control lacks specific approval thresholds...",
      "required_evidence": [
        "Wire transfer approval policy document",
        "Sample of transfers >$10k with dual approvals",
        "System configuration showing automated controls"
      ],
      "priority": "high",
      "regulation_ref": "SOX-404-01",
      "suggested_remediation": "Implement automated approval workflow..."
    }
  ],
  "summary": {
    "total_questions": 3,
    "high_priority": 2,
    "medium_priority": 1,
    "raus_covered": 2
  }
}
```

## Extending the System

### Add a New Skill

1. Create skill directory: `skills/my_skill/`
2. Add `SKILL.md` documentation
3. Create `skill.py`:
```python
class MySkill:
    def __init__(self, llm=None, rest_adapter=None):
        self.llm = llm
        self.rest_adapter = rest_adapter
        
    def execute(self, step, context=None):
        # Use LLM for analysis
        if self.llm and self.llm.is_available():
            result = self.llm.invoke(prompt)
        else:
            result = self._mock_response()
        return result
```
4. Register in `core/skill_router.py`
5. Update `core/planner.py` to include it in available tasks

### Add a New REST API Tool

Update `adapters/rest_adapter.py`:
```python
def my_new_api(self, query):
    """Call new REST API."""
    url = self.config.get('my_api.url')
    response = self._call_api(url, {'query': query})
    return response.get('data', [])
```

Add configuration to `.env`:
```bash
MY_API_URL=http://localhost:8005/api
MY_API_KEY=your_api_key
```

### Customize LLM Behavior

The LLM wrapper (`core/llm.py`) supports:
- Custom prompts and system messages
- Temperature and max tokens control
- Retry logic with exponential backoff
- JSON response parsing

Override in skills:
```python
response = self.llm.invoke(
    prompt=custom_prompt,
    temperature=0.7,
    max_tokens=2000
)
```

## Project Status

**What Works:**
- ✅ Core agent orchestration with context passing
- ✅ DeepSeek LLM integration for planning and analysis
- ✅ REST API adapter for external tools
- ✅ Configuration management via .env
- ✅ Graceful degradation (mock fallbacks)
- ✅ Skill-based architecture
- ✅ Interactive and demo modes
- ✅ Memory system

**Next Steps:**
- [ ] Create Dockerfile and docker-compose
- [ ] Add more REST API integrations (email, calendar)
- [ ] Implement workflow caching
- [ ] Add result persistence (database)
- [ ] Create web UI
- [ ] Add more skills (evidence collection, report generation)
- [ ] Implement advanced planning strategies
- [ ] Add logging and monitoring

## Performance Notes

- **LLM Calls**: Skills make 1-3 LLM calls per execution (~2-5 seconds each)
- **REST APIs**: Parallel calls where possible, with retries
- **Fallback Mode**: Instant responses when LLM/APIs unavailable
- **Memory**: File-based, loaded once at startup

## Design Principles

1. **Start Simple**: Minimal dependencies, clear code
2. **Graceful Degradation**: Always works, even without LLM/APIs
3. **Container-First**: Designed for containerized deployment
4. **REST Over Local**: All external tools via REST APIs
5. **Context Passing**: Skills share results for better analysis
6. **Natural Growth**: Each component can be enhanced independently
7. **No Over-Engineering**: Add complexity only when needed

## License

MIT License - Feel free to use and modify

## Contributing

Contributions welcome for:
- New skills (security analysis, evidence collection, etc.)
- Additional REST API integrations
- Alternative LLM providers
- Performance optimizations
- Documentation improvements
- Container orchestration examples
- Workflow enhancements
- Documentation improvements
