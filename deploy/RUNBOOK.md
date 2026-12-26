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

## Ollama and Argo CD

The Ollama manifest is `deploy/k8s/ollama.yaml`. The internal Service is
`ollama:11434`. Model weights are stored in the `ollama-weights` PVC.

With Argo CD running, apply the Application definition to connect the
cluster to this repository. It tracks `zeina/gitops` at `deploy/k8s`.

```bash
kubectl --context=ai381-part2 apply -f deploy/argocd/application.yaml
kubectl --context=ai381-part2 -n argocd get application ai381-part2
kubectl --context=ai381-part2 -n ai381-part2 rollout status deployment/ollama
```

On a fresh volume, pull `qwen2.5:3b` after Ollama is ready.

```bash
kubectl --context=ai381-part2 -n ai381-part2 exec deployment/ollama -- ollama pull qwen2.5:3b
```

## Verified results

- The Minikube node reported `Ready`. The Ollama Deployment rolled out
  and the model pull succeeded.
- A request through `ollama:11434` returned a generated response.
  The arithmetic answer was incorrect. The check verified connectivity
  and generation only.
- Argo CD reported `Synced` and `Healthy` at revision
  `ed9a6dd9259c046e47ed290f076eed4bf732180d`. The live Ollama Service
  showed `ai381.io/gitops-demo: synced-from-git` after the Git push.
- The Agent image built locally from `f86659f5b3921b3e1d56b8361879b0fa06611cb9`.
  Dependency and import checks passed. The container returned HTTP 200
  and `{"status":"ok"}` at `127.0.0.1:8080/health`.
- The image check found no sensitive filenames or known credential
  patterns under `/app`. `GPG_KEY` matched the Python base image.

## Recovery and pending integration

For a bad GitOps change, revert the specific change on the tracked branch
and push the revert. Check the new Argo CD revision, sync, and health.
This rollback procedure has not been exercised.

The Agent manifest is staged in `deploy/agent-draft/agent.yaml` pending
the team's deployment review. Its Service port is 8001 and targets
container port 8080. The image reference and `PART1_API_BASE_URL` remain
configurable. Ahmad is handling GHCR publishing after the registry
rejected package creation from Zeina's account. Agent deployment and a
live `/chat` request that calls Part 1 `/predict` remain pending.
