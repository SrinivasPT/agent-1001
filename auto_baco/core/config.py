"""Configuration management for Auto BACO."""

import os
from typing import Dict, Any, Optional


class Config:
    """
    Configuration manager that loads from environment variables.
    Supports .env files for local development.
    """

    def __init__(self):
        self._load_env()
        self._config = self._build_config()

    def _load_env(self):
        """Load .env file if it exists."""
        env_file = ".env"
        if os.path.exists(env_file):
            with open(env_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        os.environ[key.strip()] = value.strip()

    def _build_config(self) -> Dict[str, Any]:
        """Build configuration from environment variables."""
        return {
            # LLM Configuration
            "llm": {
                "provider": os.getenv("LLM_PROVIDER", "deepseek"),
                "api_key": os.getenv("DEEPSEEK_API_KEY", ""),
                "base_url": os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com"),
                "model": os.getenv("DEEPSEEK_MODEL", "deepseek-chat"),
                "temperature": float(os.getenv("LLM_TEMPERATURE", "0.7")),
                "max_tokens": int(os.getenv("LLM_MAX_TOKENS", "2000")),
            },
            # Tool API Endpoints
            "tools": {
                "query_api": os.getenv("QUERY_API_URL", "http://localhost:8000"),
                "sql_api": os.getenv("SQL_API_URL", "http://localhost:8001"),
                "jira_api": os.getenv("JIRA_API_URL", "http://localhost:8002"),
                "sharepoint_api": os.getenv(
                    "SHAREPOINT_API_URL", "http://localhost:8003"
                ),
                "confluence_api": os.getenv(
                    "CONFLUENCE_API_URL", "http://localhost:8004"
                ),
                "timeout": int(os.getenv("TOOL_API_TIMEOUT", "30")),
            },
            # Application Settings
            "app": {
                "debug": os.getenv("DEBUG", "false").lower() == "true",
                "log_level": os.getenv("LOG_LEVEL", "INFO"),
                "memory_dir": os.getenv("MEMORY_DIR", "memory"),
                "output_dir": os.getenv("OUTPUT_DIR", "output"),
            },
        }

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot notation.

        Args:
            key: Configuration key (e.g., 'llm.api_key')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_all(self) -> Dict[str, Any]:
        """Get all configuration."""
        return self._config.copy()

    def validate(self) -> bool:
        """
        Validate required configuration.

        Returns:
            True if valid, False otherwise
        """
        required = ["llm.api_key"]

        for key in required:
            if not self.get(key):
                print(f"WARNING: Missing required configuration: {key}")
                return False

        return True


# Global config instance
config = Config()
