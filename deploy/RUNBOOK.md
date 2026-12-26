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

## Part 1 and Agent deployment

Part 1 was applied separately from `deploy/part1-api.yaml` at commit
`49dda84` on `ahmad/agent`, with the image pinned to
`sha256:4123432b07765a2bfbf88382654f297ac197103be13424a8a57d8e4efc1416ab`.
The internal Service address is `http://part1-api:8000`.

The Agent manifest is `deploy/k8s/agent.yaml`. Argo CD applied it from
`zeina/gitops` at revision `366131a1e922eec8f065244ca0b3c3db760c1179`
and reported `Synced` and `Healthy`. The Agent Service exposes 8001
and targets container port 8080. The private images use the
`ghcr-secret` pull secret in `ai381-part2`, created separately from Git.

## End-to-end verification

- Both the Part 1 and Agent Deployments completed their rollouts.
- `GET http://part1-api:8000/health` and `GET http://agent:8001/health`
  returned HTTP 200 from inside the cluster.
- A direct `POST /predict` with synthetic inputs returned
  `{"predicted_grade":13.24}`. A `POST /chat` with the same inputs
  returned HTTP 200 and a prediction of 13.24 in 13.0 seconds.
  Part 1 logs showed a successful `POST /predict` from the Agent Pod.
- The first `/chat` attempt hit the 120-second client timeout. Ollama
  logged a completion that took 2m10s. A retry with a 240-second client
  timeout succeeded. The application configuration stayed the same.

## Recovery

For a bad GitOps change, revert the specific change on the tracked branch
and push the revert. Check the new Argo CD revision, sync, and health.
This rollback procedure has not been exercised.
