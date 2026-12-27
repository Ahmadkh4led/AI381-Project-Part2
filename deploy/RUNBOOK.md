# Kubernetes and GitOps runbook

## Demo environment

- Codespace: 4 cores, 16 GiB RAM.
- Minikube profile and Kubernetes context: `ai381-part2`.
- Initial cluster allocation: 3 CPUs and 10 GiB RAM.
- Workload namespace: `ai381-part2`.
- Argo CD namespace: `argocd`.

If the Codespace stopped, restart the existing cluster and check its node.

```bash
minikube start -p ai381-part2
kubectl --context=ai381-part2 get nodes
```

## Argo CD and GitOps

The Argo CD Application is `deploy/argocd/application.yaml`. On the
current `main` branch it tracks this repository's `main` branch and
the `deploy/k8s` directory. It deploys into namespace `ai381-part2`
and has automated sync with self-healing enabled.

Check the Application and its resources:

```bash
kubectl --context=ai381-part2 get applications -n argocd
kubectl --context=ai381-part2 -n argocd get application ai381-part2
kubectl --context=ai381-part2 -n ai381-part2 get deployments,pods,services
```

To connect or refresh the Application definition:

```bash
kubectl --context=ai381-part2 apply -f deploy/argocd/application.yaml
```

## Ollama

The Ollama manifest is `deploy/k8s/ollama.yaml`. The internal Service is
`ollama:11434`. Model weights are stored in the `ollama-weights` PVC.

Wait for Ollama and check that the model is available:

```bash
kubectl --context=ai381-part2 -n ai381-part2 rollout status deployment/ollama
kubectl --context=ai381-part2 -n ai381-part2 exec deployment/ollama -- ollama list
```

On a fresh volume, pull `qwen2.5:3b` after Ollama is ready:

```bash
kubectl --context=ai381-part2 -n ai381-part2 exec deployment/ollama -- ollama pull qwen2.5:3b
```

## Agent and Part 1 integration

The Agent manifest is `deploy/k8s/agent.yaml`. Its Service exposes port
8001 and targets container port 8080. Its configuration expects:
- Ollama at `http://ollama:11434/v1`.
- Part 1 at `http://part1-api:8000`.
- Tempo OTLP HTTP at
  `http://tempo.monitoring.svc.cluster.local:4318/v1/traces`.

The Part 1 API is deployed separately; its manifest is documented as
`deploy/part1-api.yaml` in the historical deployment procedure. Confirm
that the manifest and image are available to the current cluster before
attempting a fresh deployment. The Part 1 GHCR package has previously
required registry authorization. The Agent manifest references the
`ghcr-secret` image pull secret; verify the secret exists in namespace
`ai381-part2` if the image pull fails. Do not commit registry credentials
or Kubernetes Secret values to Git.

Check rollout and health:

```bash
kubectl --context=ai381-part2 -n ai381-part2 rollout status deployment/agent
kubectl --context=ai381-part2 -n ai381-part2 get pods
kubectl --context=ai381-part2 -n ai381-part2 get services
kubectl --context=ai381-part2 -n ai381-part2 describe deployment agent
```

For an end-to-end check, send a valid request to the Agent `/chat`
endpoint using the request schema documented by the Agent API. Confirm
that the response contains the Part 1 prediction and that the Part 1
service logs show a corresponding `POST /predict`. Allow a sufficiently
long client timeout because CPU-only LLM responses can take over two
minutes.

## Observability

Observability manifests and setup notes are under `observability/`.
The monitoring stack must be installed in namespace `monitoring`,
including Prometheus, Grafana and Tempo, before checking the configured
Agent OTLP endpoint.

The repository documentation records previous successful checks for
Prometheus metrics, Grafana panels and Tempo spans. These are historical
verification results, not proof that the Codespace cluster is currently
running. Recheck the dashboards and recent traces after restarting or
redeploying the cluster.

## Previously recorded verification

The following results were recorded during earlier deployment sessions:

- Minikube node reported `Ready`; Ollama rolled out and the model pull
  succeeded.
- Argo CD reported `Synced` and `Healthy` at earlier revisions.
- Part 1 and Agent health endpoints returned HTTP 200.
- A direct `POST /predict` returned
  `{"predicted_grade":13.24}`; a `POST /chat` returned HTTP 200
  with the same prediction.
- A later local Minikube end-to-end run returned HTTP 200 and a
  prediction of 13.59; the recorded trace included Agent, LLM, tool and
  Part 1 spans.

These are historical results. After the latest GitHub merges, verify
the current cluster revision, pod status, live prediction and monitoring
before reporting the deployment as currently healthy.

## Recovery

For a bad GitOps change, revert the specific change on the tracked
`main` branch and push the revert. Check the new Argo CD revision,
sync status and health. The rollback procedure has not been exercised.
