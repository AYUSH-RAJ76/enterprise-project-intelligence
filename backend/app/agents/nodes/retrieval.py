import asyncio
from app.integrations.base import IntegrationError
async def retrieve(state, registry):
    tasks = state.get("subtasks", [])
    async def run(task):
        try: return await registry.execute(task["tool"], {k: v for k, v in task["arguments"].items() if v})
        except Exception as exc: return {"error": f'{task["integration"]}: {exc}'}
    results = await asyncio.gather(*(run(task) for task in tasks), return_exceptions=False)
    evidence, errors = [], []
    for result in results:
        if "error" in result: errors.append(result["error"]); continue
        evidence.extend(result.get("results", []))
    return {"retrieved_evidence": evidence, "retrieval_errors": errors, "progress": [{"stage": "retrieve", "message": f"Retrieved {len(evidence)} record(s)"}]}

