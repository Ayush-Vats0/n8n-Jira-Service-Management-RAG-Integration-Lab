curl -i -X POST \
  http://localhost:5678/webhook/incident-intake \
  -H "Content-Type: application/json" \
  -d '{
    "incident_id": "DEMO-INVALID",
    "description": "Production application is unavailable",
    "source": "portfolio-demo"
  }'
