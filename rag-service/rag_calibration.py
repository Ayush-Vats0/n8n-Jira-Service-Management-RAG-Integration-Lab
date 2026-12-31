import json
import urllib.request
import urllib.error
from datetime import datetime, timezone

URL = "http://localhost:8000/rag/query"

CASES = [
    ("RAG-E01", "Direct match: application latency",
     "Users are reporting increased application response times and intermittent timeouts after deployment."),
    ("RAG-E02", "Paraphrased match: Linux disk usage",
     "A Linux server is running out of storage because old application logs are accumulating."),
    ("RAG-E03", "Direct match: Docker restart loop",
     "A Docker container keeps restarting because a required environment variable is missing."),
    ("RAG-E04", "Paraphrased match: HTTP 502/503",
     "Users cannot reach the application because the reverse proxy reports gateway and service unavailable errors."),
    ("RAG-E05", "Internal API DNS failure",
     "An application cannot connect to an internal API because its hostname cannot be resolved."),
    ("RAG-E06", "Expired HTTPS certificate",
     "HTTPS connections are failing because the server TLS certificate has expired."),
    ("RAG-E07", "Application authorization failure",
     "A user can authenticate but receives access denied when opening a restricted application resource."),
    ("RAG-E08", "Unrelated sourdough query",
     "How do I bake a sourdough loaf?"),
    ("RAG-E09", "Unrelated recipe measurement query",
     "The sourdough recipe application has incorrect flour and water quantities. This is an ingredient measurement accuracy problem, not application latency or service availability."),
    ("RAG-E10", "IT support topic absent from KB",
     "A Windows laptop keyboard has several keys that do not respond after a driver update."),
]

results = []

for case_id, description, query in CASES:
    payload = json.dumps({
        "query": query,
        "top_k": 3
    }).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    print(f"\n{'=' * 70}")
    print(f"{case_id}: {description}")
    print(f"Query: {query}")

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))

        print(f"Status: {result.get('status')}")
        print(f"Retrieved count: {result.get('retrieved_count')}")

        for item in result.get("references", []):
            print(
                f"  {item.get('ticket_id')} | "
                f"distance={item.get('distance')}"
            )

        results.append({
            "case_id": case_id,
            "description": description,
            "query": query,
            "response": result
        })

    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        results.append({
            "case_id": case_id,
            "description": description,
            "query": query,
            "error": str(exc)
        })

output = {
    "evaluation": "RAG relevance calibration baseline",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "endpoint": URL,
    "cases": results
}

filename = "rag_calibration_baseline.json"

with open(filename, "w", encoding="utf-8") as file:
    json.dump(output, file, indent=2, ensure_ascii=False)

print(f"\nCalibration results saved to: {filename}")
print(f"Completed cases: {len(results)}")
