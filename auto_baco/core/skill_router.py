"""Skill router for finding and dispatching to skills."""

from skills.regulation.skill import RegulationSkill
from skills.rau_analysis.skill import RAUSkill
from skills.challenge_generation.skill import ChallengeSkill


class SkillRouter:
    """
    Routes tasks to appropriate skills.

    Maintains a registry of available skills and maps tasks to them.
    """

    def __init__(self, llm=None, rest_adapter=None):
        """
        Initialize skill router.

        Args:
            llm: LLM instance to pass to skills
            rest_adapter: REST adapter instance to pass to skills
        """
        self.llm = llm
        self.rest_adapter = rest_adapter

        # Initialize all available skills with dependencies
        self.skills = {
            "analyze regulation": RegulationSkill(llm=llm, rest_adapter=rest_adapter),
            "find RAUs": RAUSkill(llm=llm, rest_adapter=rest_adapter),
            "generate challenge questions": ChallengeSkill(
                llm=llm, rest_adapter=rest_adapter
            ),
        }

        # Store execution context for passing between skills
        self.context = {}

    def find_skill(self, step):
        """
        Find the appropriate skill for a given step.

        Args:
            step: Dictionary with 'task' key

        Returns:
            The skill instance that can handle this task

        Raises:
            KeyError: If no skill is registered for this task
        """
        task = step["task"]

        if task not in self.skills:
            raise KeyError(f"No skill registered for task: {task}")

        return self.skills[task]

    def list_skills(self):
        """Return list of all registered skill names."""
        return list(self.skills.keys())
