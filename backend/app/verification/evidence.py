from datetime import datetime
from collections import defaultdict

def verify_evidence(evidence: list[dict]) -> dict:
    checked = []
    for item in evidence:
        url = item.get("source_url")
        timestamp = item.get("timestamp")
        checked.append({"evidence_id": item.get("evidence_id"), "supported": bool(item.get("content")), "source_available": bool(url), "timestamp_valid": _valid_timestamp(timestamp), "source_url": url})
    return {"verified": all(x["supported"] for x in checked) if checked else False, "claims": checked, "unsupported_count": sum(not x["supported"] for x in checked)}

def detect_conflicts(evidence: list[dict]) -> list[dict]:
    groups = defaultdict(list)
    for item in evidence:
        key = _topic(item.get("content", ""))
        if key: groups[key].append(item)
    conflicts = []
    for topic, items in groups.items():
        states = {"closed" if "closed" in x["content"].lower() or "resolved" in x["content"].lower() else "blocked" if "blocked" in x["content"].lower() or "open" in x["content"].lower() else "other" for x in items}
        if "closed" in states and "blocked" in states:
            conflicts.append({"topic": topic, "records": [{"source": x.get("source"), "evidence_id": x.get("evidence_id"), "timestamp": x.get("timestamp"), "url": x.get("source_url")} for x in items], "explanation": "Sources report different states; timestamps are preserved and neither source is assumed automatically correct."})
    return conflicts

def _valid_timestamp(value):
    if not value: return False
    try: datetime.fromisoformat(str(value).replace("Z", "+00:00")); return True
    except ValueError: return False

def _topic(content):
    words = [x for x in content.lower().split() if len(x) > 4 and x not in {"blocked", "closed", "resolved", "issue", "task"}]
    return " ".join(words[:3])

