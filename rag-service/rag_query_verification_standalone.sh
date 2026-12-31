curl -i -X POST http://127.0.0.1:8000/rag/query \
  -H "Content-Type: application/json" \
  -d '{"query":"The Linux application server is running out of disk space","top_k":3}'
