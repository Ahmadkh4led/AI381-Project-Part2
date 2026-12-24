# GitOps and deployment workstream (Zeina)

Implement Kubernetes deployment and Argo CD GitOps delivery.

## Scope
- Valid Kubernetes manifests for the agent and Ollama (or documented Compose exception with reason).
- Argo CD Application referencing the repository and intended path.
- Service names, ports, probes, resource requests/limits and configuration.
- Sync, health verification and rollback instructions.

## First tasks
1. Create a deployment plan and namespace/service naming contract.
2. Prepare manifests with placeholders for images, ports and resources; do not guess final values.
3. Coordinate with Saly and Ahmad before finalizing service connections.
4. Demonstrate a real Argo CD sync from Git.
