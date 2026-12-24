sudo docker stats --no-stream project4-n8n

echo "===== CONTAINER ====="
sudo docker inspect project4-n8n \
  --format 'Status={{.State.Status}} MemoryLimit={{.HostConfig.Memory}} NanoCPUs={{.HostConfig.NanoCpus}}'

echo "===== VOLUME ====="
sudo docker volume ls
