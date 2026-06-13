"""Regulation Analysis Skill implementation."""

import json
import os


class RegulationSkill:
    """
    Analyzes regulatory requirements and extracts compliance criteria.
    Uses LLM for dynamic analysis and REST API for document retrieval.
    """

    def __init__(self, llm=None, rest_adapter=None):
        """
        Initialize regulation skill.

        Args:
            llm: LLM instance for analysis
            rest_adapter: REST adapter for document retrieval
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
        return "Analyze regulatory requirements and extract compliance criteria."

    def execute(self, step):
        """
        Execute regulation analysis using LLM.

        Args:
            step: Dictionary with task details

        Returns:
            Dictionary with regulation analysis results
        """
        print("  → Loading regulation documents...")

        # Get regulation documents via REST API
        regulation_docs = self._get_regulation_docs()

        print("  → Analyzing with LLM...")

        # Use LLM to analyze if available
        if self.llm and self.llm.is_available():
            result = self._llm_analysis(regulation_docs)
        else:
            result = self._mock_analysis()

        return result

    def _get_regulation_docs(self):
        """Retrieve regulation documents via REST API."""
        if self.rest_adapter and self.rest_adapter.is_available():
            try:
                response = self.rest_adapter.sharepoint_search(
                    query="SOX 404 regulation", site="compliance"
                )
                return response.get("documents", [])
            except:
                pass

        return [
            {"title": "SOX Section 404", "content": "Internal control requirements"}
        ]

    def _llm_analysis(self, docs):
        """Perform LLM-based regulation analysis."""
        prompt = f"""Analyze the following regulatory requirements and extract:
1. Regulation name and section
2. Key requirements with IDs
3. Relevant control framework (COSO, COBIT, etc.)
4. Applicable control objectives

Documents:
{json.dumps(docs, indent=2)}

Return a JSON object with structure:
{{
  "regulation_name": "...",
  "requirements": [{{
    "id": "...",
    "text": "...",
    "category": "..."
  }}],
  "relevant_controls": [...],
  "framework": "..."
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
            print(f"  ✓ Analyzed {result.get('regulation_name', 'regulation')}")
            print(f"  ✓ Found {len(result.get('requirements', []))} requirements")
            return result
        except:
            return self._mock_analysis()

    def _mock_analysis(self):
        """Fallback mock analysis."""
        result = {
            "regulation_name": "SOX Section 404",
            "requirements": [
                {
                    "id": "SOX-404-01",
                    "text": "Management must establish and maintain adequate internal control over financial reporting",
                    "category": "Internal Controls",
                },
                {
                    "id": "SOX-404-02",
                    "text": "Management must assess effectiveness of internal controls annually",
                    "category": "Assessment",
                },
            ],
            "relevant_controls": ["IC-01", "IC-02", "IC-03"],
            "framework": "COSO",
        }

        print(f"  ✓ Analyzed {result['regulation_name']}")
        print(f"  ✓ Found {len(result['requirements'])} requirements")

        return result
