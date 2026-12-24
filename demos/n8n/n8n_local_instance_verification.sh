echo "===== N8N HEALTH ====="
curl -i http://localhost:5678/healthz

echo
echo "===== CONTAINER ====="
sudo docker compose ps

echo
echo "===== PERSISTENT STORAGE ====="
sudo docker volume inspect n8n_n8n_data
