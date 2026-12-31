curl -i -X POST \
  "http://localhost:5678/webhook-test/incident-intake" \
  -H "Content-Type: application/json" \
  -d '{
  "incident_id": "DEMO-020",
  "description": "The application is experiencing high latency while processing requests. Final client-timeout reconciliation test.",
  "source": "portfolio-demo",
  "requester": "demo-user-20"
}'
