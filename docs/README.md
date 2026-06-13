# Auto BACO Documentation

Welcome to the documentation for **Auto BACO** (Business Assurance and Control Optimization Agent). This documentation is designed to be a living resource for developers and operators working with the system.

## Documentation Map

- [Architecture](architecture.md): High-level system design and principles.
- [Core Components](core_components.md): Deep dive into the orchestrator, planner, and adapters.
- [Skills and Tools](skills_and_tools.md): Guide to extending the system's capabilities.
- [Workflows](workflows.md): Understanding how tasks are planned and executed.
- [Development Guide](development.md): Setup, configuration, and contribution guidelines.
- [Query API](../api/README.md): Semantic query layer for GRC database access.

## Quick Overview

Auto BACO is a minimalist agentic system designed for compliance audit preparation. It uses an LLM (DeepSeek) to plan and analyze regulatory requirements, identifying Risk Assessment Units (RAUs) and generating targeted challenge questions.

Key features:
- **Modular Design**: Decoupled core logic, skills, and adapters.
- **LLM-Powered**: Dynamic planning and reasoning using DeepSeek.
- **Semantic Query Layer**: Safe, LLM-friendly JSON query DSL for database access.
- **Microservice-Ready**: External tools are accessed via REST APIs.
- **Robustness**: Graceful degradation to mock responses when external services are unavailable.
