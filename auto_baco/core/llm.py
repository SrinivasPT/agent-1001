"""LLM integration for Auto BACO."""

from typing import Dict, List, Any, Optional
import json


class LLM:
    """
    LLM wrapper for DeepSeek (OpenAI-compatible API).
    """

    def __init__(self, config):
        """
        Initialize LLM with configuration.

        Args:
            config: Config instance
        """
        self.config = config
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize OpenAI client for DeepSeek."""
        try:
            from openai import OpenAI

            api_key = self.config.get("llm.api_key")
            base_url = self.config.get("llm.base_url")

            if not api_key:
                print("WARNING: No API key configured. LLM calls will fail.")
                return

            self.client = OpenAI(api_key=api_key, base_url=base_url)

        except ImportError:
            print("WARNING: openai package not installed. Run: pip install openai")
            self.client = None

    def invoke(self, prompt: str, system: Optional[str] = None) -> str:
        """
        Invoke LLM with a prompt.

        Args:
            prompt: User prompt
            system: Optional system message

        Returns:
            LLM response text
        """
        if not self.client:
            return self._mock_response(prompt)

        try:
            messages = []

            if system:
                messages.append({"role": "system", "content": system})

            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.config.get("llm.model"),
                messages=messages,
                temperature=self.config.get("llm.temperature"),
                max_tokens=self.config.get("llm.max_tokens"),
            )

            content = response.choices[0].message.content
            return content if content else ""

        except Exception as e:
            print(f"LLM Error: {e}")
            return self._mock_response(prompt)

    def plan(self, request: str, available_tasks: List[str]) -> List[Dict[str, Any]]:
        """
        Generate a plan for the given request.

        Args:
            request: User request
            available_tasks: List of available task names

        Returns:
            List of task dictionaries
        """
        system = """You are a planning assistant for an audit compliance system.
Break down user requests into a sequence of tasks.
Return ONLY valid JSON array of task objects."""

        prompt = f"""Break the following request into a sequence of tasks.

Available tasks:
{chr(10).join("- " + task for task in available_tasks)}

User request:
{request}

Return a JSON array like:
[
  {{"task": "analyze regulation", "inputs": {{}}}},
  {{"task": "find RAUs", "inputs": {{}}}},
  {{"task": "generate challenge questions", "inputs": {{}}}}
]

Return ONLY the JSON array, no other text."""

        response = self.invoke(prompt, system)

        try:
            # Extract JSON from response
            response = response.strip()
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()

            plan = json.loads(response)
            return plan if isinstance(plan, list) else []

        except json.JSONDecodeError as e:
            print(f"Failed to parse plan: {e}")
            print(f"Response: {response}")
            # Fallback to default plan
            return self._default_plan(request)

    def execute_skill(
        self, skill_name: str, instruction: str, context: Dict[str, Any]
    ) -> str:
        """
        Execute a skill using LLM.

        Args:
            skill_name: Name of the skill
            instruction: Skill instructions from SKILL.md
            context: Execution context

        Returns:
            Skill output
        """
        system = f"""You are executing the {skill_name} skill for an audit compliance system.
Follow the instructions carefully and produce structured output."""

        prompt = f"""SKILL: {skill_name}

INSTRUCTIONS:
{instruction}

CONTEXT:
{json.dumps(context, indent=2)}

Execute this skill and return structured output (preferably JSON)."""

        return self.invoke(prompt, system)

    def _mock_response(self, prompt: str) -> str:
        """Return mock response when LLM not available."""
        return f"[MOCK] Response to: {prompt[:100]}..."

    def _default_plan(self, request: str) -> List[Dict[str, Any]]:
        """Return default plan when LLM planning fails."""
        # Simple keyword-based fallback
        if "challenge" in request.lower():
            return [
                {"task": "analyze regulation", "inputs": {}},
                {"task": "find RAUs", "inputs": {}},
                {"task": "generate challenge questions", "inputs": {}},
            ]
        else:
            return [
                {"task": "analyze regulation", "inputs": {}},
                {"task": "find RAUs", "inputs": {}},
            ]

    def is_available(self) -> bool:
        """Check if LLM is available."""
        return self.client is not None
