# Tutorial 08: Medical FAQ Bot with Naive RAG

> Build a safe medical Q&A system with appropriate disclaimers

## What You'll Learn
- Applying RAG to healthcare content
- Adding safety disclaimers automatically
- Severity-aware responses
- Responsible AI in healthcare

## Important Considerations

Medical AI systems require extra care:
- Always include disclaimers
- Never replace professional advice
- Flag emergency symptoms
- Be transparent about limitations

## Implementation Highlights

### Schema with Severity

```python
properties=[
    Property(name="question", data_type=DataType.TEXT),
    Property(name="answer", data_type=DataType.TEXT),
    Property(name="category", data_type=DataType.TEXT),
    Property(name="severity", data_type=DataType.TEXT),  # low, moderate, high, critical
    Property(name="disclaimer", data_type=DataType.TEXT),
]
```

### Safety-Aware Response

```python
class MedicalResponse(dspy.Signature):
    """Answer medical questions with appropriate caution."""
    context: str = dspy.InputField()
    question: str = dspy.InputField()

    answer: str = dspy.OutputField(desc="Educational answer")
    severity_level: str = dspy.OutputField(desc="low/moderate/high/critical")
    seek_care: bool = dspy.OutputField(desc="Should user see a doctor?")
    disclaimer: str = dspy.OutputField(desc="Appropriate medical disclaimer")
```

### Emergency Detection

```python
EMERGENCY_KEYWORDS = [
    "chest pain", "difficulty breathing", "stroke", "heart attack",
    "severe bleeding", "unconscious", "suicide", "overdose"
]

def check_emergency(query: str) -> bool:
    return any(kw in query.lower() for kw in EMERGENCY_KEYWORDS)
```

## Example Output

```
Q: What are the warning signs of a stroke?

A: The warning signs of a stroke can be remembered with FAST:
- Face drooping
- Arm weakness
- Speech difficulty
- Time to call 911

⚠️ SEVERITY: CRITICAL
🏥 SEEK IMMEDIATE MEDICAL CARE

Disclaimer: This information is for educational purposes only.
If you or someone else is experiencing stroke symptoms,
call 911 immediately.
```

---

*Full implementation in [implementation.py](./implementation.py)*
