"""Simple memory system for persistent patterns and preferences."""

import os


class Memory:
    """
    Manages agent memory from markdown files.

    For MVP, this is a simple file-based system that loads
    preferences and patterns before each request.
    """

    def __init__(self, memory_dir="memory"):
        self.memory_dir = memory_dir
        self.agents_file = os.path.join(memory_dir, "AGENTS.md")
        self.content = ""

    def load(self):
        """Load memory from AGENTS.md file."""
        if os.path.exists(self.agents_file):
            with open(self.agents_file, "r", encoding="utf-8") as f:
                self.content = f.read()
        return self.content

    def save(self, content):
        """Save memory to AGENTS.md file."""
        os.makedirs(self.memory_dir, exist_ok=True)
        with open(self.agents_file, "w", encoding="utf-8") as f:
            f.write(content)

    def append(self, section, content):
        """Append new content to a memory section."""
        current = self.load()
        current += f"\n\n## {section}\n\n{content}"
        self.save(current)

    def get_context(self):
        """Get memory content as context for LLM calls."""
        self.load()
        return self.content if self.content else "No memory loaded yet."
