# Sample Data

This folder contains sample data for testing the agentic patterns.

## Files

- `sample_communications.json` - Customer support conversations for RAG examples

## Loading Data

Use the utility script in `examples/weaviate_utils.py` to load this data:

```python
from examples.weaviate_utils import get_weaviate_client
import json

client = get_weaviate_client()
collection = client.collections.get("Communications")

with open("data/sample_communications.json") as f:
    data = json.load(f)

for item in data:
    collection.data.insert(item)
```

## Schema

The Communications collection expects:

| Property | Type | Description |
|----------|------|-------------|
| conversation_id | string | Unique conversation identifier |
| author | string | Message author name |
| sender_type | string | "customer" or "agent" |
| subject | string | Message subject |
| content | string | Message body |
| timestamp | date | ISO 8601 timestamp |
