curl -i -X POST \
http://localhost:5678/webhook/incident-intake \
-H "Content-Type: application/json" \
-d '{
  "incident_id": "DEMO-002",
  "description": "Application performance degradation",
  "source": "portfolio-demo",
  "requester": "demo-user-02"
}'
