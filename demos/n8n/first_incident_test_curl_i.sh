curl -i -X POST \
  http://localhost:5678/webhook-test/incident-intake \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "DEMO-001",
    "description": "Production application is unavailable",
    "source": "portfolio-demo",
    "requester": "demo-user-01"
  }'
