curl -i -X POST \
http://localhost:5678/webhook/incident-intake \
-H "Content-Type: application/json" \
-d '{
  "incident_id": "DEMO-004",
  "description": "The application displays an unexpected message",
  "source": "portfolio-demo",
  "requester": "demo-user-04"
}'
