# Regulation Analysis Skill

## Purpose
Analyze regulatory requirements and extract relevant compliance criteria.

## Domain
Compliance and regulatory analysis for financial controls and audit processes.

## Steps

1. **Load Regulation Document**
   - Read the regulation file or database entry
   - Extract key sections and requirements

2. **Identify Key Requirements**
   - Parse regulatory text
   - Extract specific compliance requirements
   - Identify relevant control objectives

3. **Map to Control Framework**
   - Match regulations to control frameworks (SOX, COSO, etc.)
   - Identify applicable sections

4. **Output Structured Results**
   - Return structured regulation analysis
   - Include citations and requirement IDs

## Tools Used
- File reading tool
- Search tool (for regulation databases)

## Output Format
```json
{
  "regulation_name": "SOX Section 404",
  "requirements": [
    {
      "id": "SOX-404-01",
      "text": "Management must establish and maintain adequate internal control",
      "category": "Internal Controls"
    }
  ],
  "relevant_controls": ["IC-01", "IC-02"]
}
```

## Example Usage
```python
skill = RegulationSkill()
result = skill.execute({"task": "analyze regulation", "regulation": "SOX 404"})
```
