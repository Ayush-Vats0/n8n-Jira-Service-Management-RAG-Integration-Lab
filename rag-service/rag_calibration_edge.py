import json
import urllib.request

URL = "http://localhost:8000/rag/query"

CASES = [
    ("EDGE-01", "Application latency paraphrase",
     "The application takes much longer to process user requests following a software release."),

    ("EDGE-02", "Sourdough measurement accuracy with performance wording",
     "The sourdough recipe application is showing performance degradation in the accuracy of its ingredient measurements. Users receive incorrect flour and water quantities. This is not a latency or availability issue."),

    ("EDGE-03", "Windows keyboard driver issue",
     "Several keys on a Windows laptop keyboard stopped responding after a device driver update."),

    ("EDGE-04", "Unlisted database backup issue",
     "A scheduled database backup job is failing because the backup destination has insufficient storage."),

    ("EDGE-05", "Application latency with different wording",
     "An application hosted on a Linux virtual machine experiences slow responses and intermittent request timeouts.")
]

results = []

for case_id, description, query in CASES:
    payload = json.dumps({
        "query": query,
        "top_k": 3
    }).encode()

    request = urllib.request.Request(
        URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    print(f"\n{'=' * 65}")
    print(f"{case_id}: {description}")

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode())

        print("Status:", result.get("status"))

        for item in result.get("references", []):
            print(
                item.get("ticket_id"),
                "| distance:",
                item.get("distance")
            )

        results.append({
            "case_id": case_id,
            "query": query,
            "response": result
        })

    except Exception as exc:
        print("ERROR:", exc)
        results.append({
            "case_id": case_id,
            "query": query,
            "error": str(exc)
        })

with open("rag_calibration_edge.json", "w") as file:
    json.dump(results, file, indent=2)

print("\nSaved: rag_calibration_edge.json")
