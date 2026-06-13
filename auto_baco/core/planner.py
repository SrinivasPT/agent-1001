"""Planner for creating task plans using LLM."""


class Planner:
    """
    Creates execution plans from user requests using LLM.
    Falls back to hardcoded templates if LLM unavailable.
    """

    def __init__(self, llm=None, skill_router=None):
        """
        Initialize planner.

        Args:
            llm: LLM instance for dynamic planning
            skill_router: SkillRouter to get available tasks
        """
        self.llm = llm
        self.skill_router = skill_router

        # Fallback templates when LLM not available
        self.plan_templates = {
            "challenge": [
                {"task": "analyze regulation", "inputs": {}},
                {"task": "find RAUs", "inputs": {}},
                {"task": "generate challenge questions", "inputs": {}},
            ],
            "assess": [
                {"task": "analyze regulation", "inputs": {}},
                {"task": "find RAUs", "inputs": {}},
            ],
        }

    def create_plan(self, request):
        """
        Create a plan based on the user request.
        Uses LLM for dynamic planning, falls back to templates.

        Args:
            request: User request string

        Returns:
            List of step dictionaries
        """
        # Try LLM-based planning first
        if self.llm and self.llm.is_available() and self.skill_router:
            try:
                available_tasks = self.skill_router.list_skills()
                plan = self.llm.plan(request, available_tasks)

                if plan and len(plan) > 0:
                    return plan
            except Exception as e:
                print(f"LLM planning failed: {e}, using fallback")

        # Fallback to keyword matching
        request_lower = request.lower()

        if "challenge" in request_lower:
            return self.plan_templates["challenge"]
        elif "assess" in request_lower or "rau" in request_lower:
            return self.plan_templates["assess"]
        else:
            # Default to full challenge workflow
            return self.plan_templates["challenge"]
