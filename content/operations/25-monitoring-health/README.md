# Tutorial 25: Monitoring & Health Checks in Weaviate

> Set up observability for production Weaviate deployments

## What You'll Learn
- Health check endpoints and their meanings
- Key metrics to monitor
- Setting up alerts for common issues
- Debugging slow queries and imports

## Key Endpoints

| Endpoint | Purpose |
|----------|---------|
| `/v1/.well-known/ready` | Readiness check |
| `/v1/.well-known/live` | Liveness check |
| `/v1/nodes` | Node status and stats |
| `/v1/meta` | Version and module info |

---

*Full implementation in [implementation.py](./implementation.py)*
