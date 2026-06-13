# Challenge Question Generation Skill

## Purpose
Generate BACO (Business Assurance and Control Optimization) challenge questions based on RAU assessments and regulatory requirements.

## Domain
Audit preparation, internal control testing, and compliance validation.

## Steps

1. **Review RAU Assessment**
   - Analyze RAU findings from previous step
   - Identify weak justifications
   - Note control gaps

2. **Compare with Regulations**
   - Map RAU gaps to regulatory requirements
   - Identify compliance deficiencies
   - Assess severity

3. **Identify Weak Justifications**
   - Analyze control narratives
   - Find insufficient evidence
   - Spot logical gaps

4. **Produce Challenge Questions**
   - Generate targeted questions
   - Focus on high-risk areas
   - Include evidence requirements
   - Provide remediation guidance

## Tools Used
- File reading tool (for templates)
- LLM (for question generation)

## Output Format
```json
{
  "challenges": [
    {
      "rau_id": "RAU-001",
      "question": "How does the organization ensure...",
      "rationale": "Current control lacks...",
      "required_evidence": ["Process documentation", "Test results"],
      "priority": "high"
    }
  ]
}
```

## Example Usage
```python
skill = ChallengeSkill()
result = skill.execute({
    "task": "generate challenge questions",
    "rau_data": rau_results,
    "regulation_data": reg_results
})
```
