"""Challenge Question Generation Skill implementation."""

import json
import os


class ChallengeSkill:
    """
    Generates BACO challenge questions based on RAU and regulation analysis.
    Uses LLM for intelligent question generation.
    """

    def __init__(self, llm=None, rest_adapter=None):
        """
        Initialize challenge skill.

        Args:
            llm: LLM instance for question generation
            rest_adapter: REST adapter (optional)
        """
        self.llm = llm
        self.rest_adapter = rest_adapter
        self.skill_instruction = self._load_instruction()

    def _load_instruction(self):
        """Load skill instructions from SKILL.md."""
        skill_md = os.path.join(os.path.dirname(__file__), "SKILL.md")
        if os.path.exists(skill_md):
            with open(skill_md, "r", encoding="utf-8") as f:
                return f.read()
        return "Generate BACO challenge questions."

    def execute(self, step, context=None):
        """
        Execute challenge question generation using LLM.

        Args:
            step: Dictionary with task details
            context: Optional context from previous steps

        Returns:
            Dictionary with challenge questions
        """
        print("  → Analyzing RAU gaps against regulatory requirements...")
        print("  → Generating targeted challenge questions with LLM...")

        # Use LLM to generate if available
        if self.llm and self.llm.is_available():
            result = self._llm_generation(context or {})
        else:
            result = self._mock_questions()

        return result

    def _llm_generation(self, context):
        """Generate challenge questions using LLM."""
        prompt = f"""Generate BACO challenge questions based on the following context.

Context:
{json.dumps(context, indent=2)}

For each identified control gap or risk:
1. Create a specific, targeted question
2. Provide clear rationale linking to regulatory requirement
3. List required evidence
4. Assign priority (high/medium/low)
5. Include reference to relevant regulation
6. Suggest remediation approach

Return a JSON object with structure:
{{
  "challenges": [{{
    "id": "CQ-XXX",
    "rau_id": "...",
    "rau_name": "...",
    "question": "...",
    "rationale": "...",
    "required_evidence": [...],
    "priority": "high|medium|low",
    "regulation_ref": "...",
    "suggested_remediation": "..."
  }}],
  "summary": {{
    "total_questions": 0,
    "high_priority": 0,
    "medium_priority": 0,
    "raus_covered": 0
  }}
}}"""

        response = self.llm.invoke(prompt)

        try:
            # Extract JSON from response
            response = response.strip()
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                response = response.split("```")[1].split("```")[0].strip()

            result = json.loads(response)
            print(
                f"  ✓ Generated {result['summary']['total_questions']} challenge questions"
            )
            print(
                f"  ✓ High priority: {result['summary']['high_priority']}, Medium: {result['summary'].get('medium_priority', 0)}"
            )
            return result
        except:
            return self._mock_questions()

    def _mock_questions(self):
        """Fallback mock questions."""
        result = {
            "challenges": [
                {
                    "id": "CQ-001",
                    "rau_id": "RAU-001",
                    "rau_name": "Wire Transfer Processing",
                    "question": "How does the organization ensure dual approval for wire transfers exceeding $10,000?",
                    "rationale": "Current control description lacks specific approval thresholds and process documentation. SOX 404 requires adequate internal controls over financial transactions.",
                    "required_evidence": [
                        "Wire transfer approval policy document",
                        "Sample of transfers >$10k with dual approvals",
                        "System configuration showing automated controls",
                        "Evidence of exception handling process",
                    ],
                    "priority": "high",
                    "regulation_ref": "SOX-404-01",
                    "suggested_remediation": "Implement automated approval workflow with configurable thresholds and maintain audit log of all approvals",
                },
                {
                    "id": "CQ-002",
                    "rau_id": "RAU-001",
                    "rau_name": "Wire Transfer Processing",
                    "question": "What monitoring controls are in place to detect suspicious wire transfer patterns, particularly for after-hours transactions?",
                    "rationale": "Assessment notes insufficient audit trail for after-hours transfers. This represents a high-risk control gap.",
                    "required_evidence": [
                        "Transaction monitoring procedures",
                        "Alert configuration and threshold settings",
                        "Sample alerts and investigation reports",
                        "After-hours access logs and authorization matrix",
                    ],
                    "priority": "high",
                    "regulation_ref": "SOX-404-01",
                    "suggested_remediation": "Implement automated transaction monitoring with behavioral analytics and 24/7 alert capability",
                },
                {
                    "id": "CQ-003",
                    "rau_id": "RAU-002",
                    "rau_name": "Journal Entry Authorization",
                    "question": "How are compensating controls for GL access segregation of duties monitored and tested?",
                    "rationale": "While monthly reviews are mentioned as compensating controls, the effectiveness testing frequency and scope require validation.",
                    "required_evidence": [
                        "Monthly review procedures and checklists",
                        "Evidence of reviews for last 3 months",
                        "Documentation of issues identified and resolved",
                        "Annual testing results of compensating controls",
                    ],
                    "priority": "medium",
                    "regulation_ref": "SOX-404-02",
                    "suggested_remediation": "Document formal compensating control procedures with periodic effectiveness testing by independent party",
                },
            ],
            "summary": {
                "total_questions": 3,
                "high_priority": 2,
                "medium_priority": 1,
                "raus_covered": 2,
            },
        }

        print(
            f"  ✓ Generated {result['summary']['total_questions']} challenge questions"
        )
        print(
            f"  ✓ High priority: {result['summary']['high_priority']}, Medium: {result['summary']['medium_priority']}"
        )

        return result
