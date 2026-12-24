# n8n — Deployment and Configuration Guide

## 1. Purpose

This document describes the deployment and operational configuration of the n8n Community Edition instance used in the Multi-Platform Agent Deployment & Automation Lab.

The deployment uses Docker Engine inside Ubuntu WSL2 on a Windows 10 host.

The guide covers the deployment configuration, container lifecycle, application access, health verification, persistent storage, resource limits,
and operational checks.

## 2. Deployment Environment

| Component | Configuration |
|---|---|
| Host OS | Windows 10 |
| Linux environment | Ubuntu WSL2 |
| Container runtime | Docker Engine |
| Container orchestration | Docker Compose |
| Automation platform | n8n Community Edition |
| Container name | `project4-n8n` |
| Application port | 5678 |
| Browser | Firefox |
| Timezone | Asia/Kolkata |

The n8n application runs inside a Docker container managed from the Ubuntu WSL2 environment.

## 3. Deployment Directory

The deployment configuration is maintained inside the project repository:

```text
agent-deployment-microdemos/
└── demos/
    └── n8n/
        ├── compose.yaml
        ├── p4-incident-intake-routing.json
        ├── docker_stats.sh
        ├── n8n_local_instance_verification.sh
        └── test_TC_*.sh
```

The Docker Compose configuration is located at:

`demos/n8n/compose.yaml`

## 4. Docker Compose Configuration

The deployment uses the following Compose configuration:

```yaml
services:
  n8n:
    image: docker.n8n.io/n8nio/n8n:latest
    container_name: project4-n8n

    restart: unless-stopped

    ports:
      - "127.0.0.1:5678:5678"

    environment:
      - TZ=Asia/Kolkata
      - GENERIC_TIMEZONE=Asia/Kolkata
      - N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS=true
      - N8N_HOST=localhost
      - N8N_PORT=5678
      - N8N_PROTOCOL=http

    volumes:
      - n8n_data:/home/node/.n8n

    mem_limit: 1536m
    cpus: 1.5
    pids_limit: 256

volumes:
  n8n_data:
```

### 4.1 Image Configuration

The deployment uses:

`docker.n8n.io/n8nio/n8n:latest`

The `latest` tag retrieves the latest image when an image pull is performed. It is not a fixed version identifier.

For reproducible deployments, a verified version tag or image digest should be used.

### 4.2 Container Configuration

| Setting | Purpose |
|---|---|
| `container_name` | Assigns a predictable container name |
| `restart: unless-stopped` | Restarts the container unless explicitly stopped |
| `mem_limit` | Limits container memory to 1536 MB |
| `cpus` | Limits CPU usage to 1.5 CPUs |
| `pids_limit` | Limits the number of processes |
| `TZ` | Sets the container timezone |
| `GENERIC_TIMEZONE` | Sets the timezone used by n8n |

### 4.3 Port Mapping

```yaml
ports:
  - "127.0.0.1:5678:5678"
```

This maps port 5678 on the host-side Docker environment to port 5678 inside the n8n container.

The binding to `127.0.0.1` restricts the published service to the local loopback interface.

### 4.4 Persistent Storage

```yaml
volumes:
  - n8n_data:/home/node/.n8n
```

The named Docker volume stores n8n application data outside the container's writable layer.

This allows application data to survive ordinary container replacement and restart operations.

The volume should not be deleted during routine maintenance.

## 5. Starting the n8n Instance

Open Ubuntu WSL2 and navigate to the repository root:

```bash
cd ~/projects/agent-deployment-microdemos
```

Start the deployment:

```bash
sudo docker compose -f demos/n8n/compose.yaml up -d
```

The `-d` option runs the container in detached mode.

Verify that the container is running:

```bash
sudo docker ps --filter name=project4-n8n
```

Expected container name:

`project4-n8n`

## 6. Accessing the n8n Interface

Open Firefox in Windows and navigate to:

`http://localhost:5678`

The browser communicates with the n8n service through the local port mapping and WSL2 localhost forwarding.

The request path is:

```text
Firefox (Windows)
       |
       v
localhost:5678
       |
       v
WSL2 localhost forwarding
       |
       v
Docker published port
       |
       v
n8n container:5678
```

## 7. Health Verification

n8n exposes a health endpoint:

`http://localhost:5678/healthz`

Run:

```bash
curl -i http://localhost:5678/healthz
```

The expected healthy response is:

- HTTP status: 200
- Response body:

```json
{
  "status": "ok"
}
```

This verifies that the n8n health endpoint is responding.

It does not, by itself, verify that every workflow is functioning correctly. Workflow functionality is checked separately using the incident test scripts.

## 8. Container Resource Monitoring

Inspect current resource usage:

```bash
sudo docker stats project4-n8n --no-stream
```

This reports container resource metrics, including:

- CPU usage
- Memory usage
- Memory limit
- Network I/O
- Block I/O
- Process count

A supporting script is also available:

`demos/n8n/docker_stats.sh`

Run it from the repository root:

```bash
bash demos/n8n/docker_stats.sh
```

## 9. Restarting the Container

To restart the n8n container:

```bash
sudo docker restart project4-n8n
```

Verify the container state:

```bash
sudo docker ps --filter name=project4-n8n
```

Check application health:

```bash
curl -i http://localhost:5678/healthz
```

After restart, execute the five production webhook test scripts to verify that the workflow remains operational.

## 10. Stopping the Deployment

From the repository root:

```bash
sudo docker compose -f demos/n8n/compose.yaml down
```

This stops and removes the Compose-managed container and network.

The named volume is retained by default.

**Important:** Do not use the `-v` option unless you intentionally want to remove the associated named volume and its stored application data.

## 11. Workflow Import and Export

The exported workflow is maintained at:

`demos/n8n/p4-incident-intake-routing.json`

To import it into n8n:

1. Open the n8n interface.
2. Navigate to the workflow area.
3. Select the workflow import option.
4. Import `p4-incident-intake-routing.json`.
5. Review the imported workflow and its node connections.
6. Confirm the webhook configuration.
7. Save and activate the workflow.

The repository export can also be used as a backup and as a reproducible workflow artifact.

The exported workflow should be reviewed before importing it into another environment, particularly if webhook paths, credentials, or application versions differ.

## 12. Webhook Endpoint

The workflow accepts HTTP POST requests at:

`http://localhost:5678/webhook/incident-intake`

The production webhook is used by the test scripts.

The workflow must be active for the production webhook endpoint to process requests.

## 13. Operational Verification Checklist

Use the following checklist when bringing the environment online.

- [ ] Ubuntu WSL2 is available.
- [ ] Docker Engine is running.
- [ ] The project repository is accessible.
- [ ] Docker Compose configuration is present.
- [ ] The n8n container is running.
- [ ] The n8n health endpoint returns HTTP 200.
- [ ] The n8n interface opens in Firefox.
- [ ] The incident workflow is present and active.
- [ ] The production webhook responds.
- [ ] The five incident test cases execute successfully.

## 14. Security Considerations

This deployment is intended for local development and demonstration.

Current security boundaries:

- The webhook has no authentication configured.
- The application uses HTTP rather than HTTPS.
- The published Docker port is bound to loopback.
- No external production-facing access is configured.
- No external ITSM credentials are required by the current workflow.

The local webhook should not be exposed directly to an untrusted network.

Any future external integration should introduce appropriate authentication, secret management, transport security, and access controls.

## 15. Known Deployment Limitations

1. The image currently uses the mutable `latest` tag.
2. The application is deployed as a single local container.
3. No high-availability configuration is implemented.
4. No external monitoring platform is connected.
5. The local deployment is not intended for production workloads.

These limitations are deliberate boundaries of the current portfolio demonstration.

## 16. Related Documentation

- `docs/n8n/README.md`
- `docs/n8n/architecture.md`
- `docs/n8n/workflow-logic.md`
- `docs/n8n/test-strategy.md`

## 17. Related Implementation Artifacts

- `demos/n8n/compose.yaml`
- `demos/n8n/p4-incident-intake-routing.json`
- `demos/n8n/n8n_local_instance_verification.sh`
- `demos/n8n/docker_stats.sh`
- `demos/n8n/test_TC_*.sh`
