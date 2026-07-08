# Operations Runbook — Azure OpenAI Assistant

Operational guide for deploying, scaling, and troubleshooting the Azure OpenAI
Assistant service.

## Service summary

- **Service name:** `azure-openai-assistant`
- **Port:** `8000`
- **Health endpoints:** `GET /health` (liveness), `GET /ready` (readiness)
- **Primary dependency:** Azure OpenAI deployment

## Health checks

```bash
# Liveness — process is up
curl -fsS http://localhost:8000/health

# Readiness — Azure OpenAI is configured
curl -fsS http://localhost:8000/ready
```

`/ready` returns `{"status": "not-configured"}` when the API key is still the
placeholder value; check the `AZURE_OPENAI_API_KEY` environment variable / secret.

## Deploy

### Terraform (Azure Container Apps)

```bash
cd terraform
terraform init
terraform plan  -var-file=environments/dev/dev.tfvars
terraform apply -var-file=environments/dev/dev.tfvars
```

### Helm (Kubernetes)

```bash
helm upgrade --install azure-openai-assistant ./helm \
  --namespace assistant --create-namespace \
  --set image.tag=0.1.0 \
  --set secrets.AZURE_OPENAI_API_KEY=$AZURE_OPENAI_API_KEY
```

### Plain manifests

```bash
kubectl apply -f kubernetes/
```

## Scale

```bash
# Kubernetes: manual scale
kubectl scale deployment/azure-openai-assistant --replicas=4 -n assistant

# Autoscaling is handled by the HPA (helm/templates/hpa.yaml), default target
# 70% CPU, min 2 / max 10 replicas. Adjust via values.yaml.
```

For Container Apps, scaling is controlled by `min_replicas` / `max_replicas`
in the Terraform tfvars.

## Rollback

```bash
# Helm
helm rollback azure-openai-assistant 0 -n assistant   # previous revision
helm history azure-openai-assistant -n assistant

# Kubernetes deployment
kubectl rollout undo deployment/azure-openai-assistant -n assistant
kubectl rollout status deployment/azure-openai-assistant -n assistant
```

## Common incidents

| Symptom | Likely cause | Action |
| --- | --- | --- |
| `/ready` returns `not-configured` | Missing/placeholder API key | Set `AZURE_OPENAI_API_KEY` secret and restart pods. |
| HTTP 401 from Azure OpenAI | Invalid key or expired credential | Rotate the key in Key Vault; roll the deployment. |
| HTTP 429 responses | Azure OpenAI rate/quota limit | Increase deployment `capacity`; add client-side backoff. |
| Requests time out | Model latency > `REQUEST_TIMEOUT` | Raise `REQUEST_TIMEOUT`; verify region/network path. |
| Pods `CrashLoopBackOff` | Bad config / import error | Inspect logs: `kubectl logs deploy/azure-openai-assistant`. |
| Streaming hangs | Client not consuming SSE | Confirm client reads `text/event-stream` until `[DONE]`. |

## Logs

Structured JSON logs are written to stdout.

```bash
kubectl logs -f deploy/azure-openai-assistant -n assistant
```

In Azure, query the Log Analytics workspace (`ContainerAppConsoleLogs_CL`).

## Configuration

All runtime configuration is environment-driven. See `.env.example` and the
Configuration section of the README for the full variable list.
