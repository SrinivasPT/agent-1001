"""Core Agent implementation."""


class Agent:
    """
    The main agent that orchestrates plan execution.

    The agent only knows:
    - plan()
    - execute()
    - observe()
    """

    def __init__(self, planner, router):
        self.planner = planner
        self.router = router
        self.results = []

    def run(self, user_input):
        """
        Execute a user request by planning and executing steps.

        Args:
            user_input: The user's request string

        Returns:
            List of results from each step
        """
        print(f"\n{'=' * 60}")
        print(f"Agent received request: {user_input}")
        print(f"{'=' * 60}\n")

        # Plan the work
        plan = self.planner.create_plan(user_input)
        print(f"Planner created {len(plan)} steps:\n")
        for i, step in enumerate(plan, 1):
            print(f"  {i}. {step['task']}")
        print()

        # Execute each step and build context
        results = []
        context = {}

        for i, step in enumerate(plan, 1):
            print(f"\n--- Executing Step {i}: {step['task']} ---")

            skill = self.router.find_skill(step)

            # Pass context to skill if it accepts it
            try:
                output = skill.execute(step, context=context)
            except TypeError:
                # Skill doesn't accept context parameter
                output = skill.execute(step)

            # Add output to context for next steps
            context[step["task"]] = output

            results.append({"step": step, "output": output})

            print(f"✓ Step {i} complete")

        print(f"\n{'=' * 60}")
        print(f"Agent completed all {len(results)} steps")
        print(f"{'=' * 60}\n")

        return results
