# RAU (Risk Assessment Unit) Analysis Skill

## Purpose
Identify and analyze Risk Assessment Units within an organization's control environment.

## Domain
Risk assessment, internal controls, and compliance audit preparation.

## Steps

1. **Retrieve RAU Data**
   - Query RAU database or assessment files
   - Load relevant RAU documentation

2. **Analyze Control Environment**
   - Review existing controls
   - Identify control gaps
   - Assess control effectiveness

3. **Map to Regulations**
   - Link RAUs to regulatory requirements
   - Identify compliance gaps
   - Assess risk levels

4. **Generate Findings**
   - Document weak areas
   - Identify areas needing strengthening
   - Prioritize by risk level

## Tools Used
- SQL tool (for RAU database queries)
- File reading tool
- Search tool

## Output Format
```json
{
  "raus": [
    {
      "id": "RAU-001",
      "name": "Wire Transfer Processing",
      "controls": ["C-101", "C-102"],
      "risk_level": "high",
      "gaps": ["Missing dual approval for amounts > $10k"],
      "compliance_status": "partial"
    }
  ]
}
```

## Example Usage
```python
skill = RAUSkill()
result = skill.execute({"task": "find RAUs", "focus_area": "wire_transfers"})
```
