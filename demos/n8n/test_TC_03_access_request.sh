curl -i -X POST \
http://localhost:5678/webhook/incident-intake \
-H "Content-Type: application/json" \
-d '{
  "incident_id": "DEMO-003",
  "description": "General user access request",
  "source": "portfolio-demo",
  "requester": "demo-user-03"
}'
