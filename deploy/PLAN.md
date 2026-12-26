# Part 2 deployment plan

## Kubernetes

- Demo cluster: Minikube profile `ai381-part2` in Zeina's Codespace.
- Proposed namespace: `ai381-part2`.
- Proposed Service `ollama`: internal port `11434`. The Agent will use
  `OLLAMA_BASE_URL=http://ollama:11434/v1` in the same namespace.
- Initial model: `qwen2.5:3b`. Verify that Ollama has loaded the model
  before testing Agent requests.
- Proposed Service `agent`: internal port `8001`, targeting container port `8080`. Use `GET /health`
  for the Agent health probe and `POST /chat` for integration testing.
- Keep the Agent image configurable. Coordinate the image build with
  Ahmad using Agent commit `f86659f` as the current source reference.
- Keep `PART1_API_BASE_URL` configurable. Confirm the Part 1 Service
  name, namespace, and Service port before testing `/predict`.
- Put non-sensitive settings in a ConfigMap. Reference an existing
  Kubernetes Secret if the agreed deployment requires credentials.

## Argo CD

- Repository: `https://github.com/Ahmadkh4led/AI381-Project-Part2.git`.
- Demo revision: `zeina/gitops`.
- Proposed manifest path: `deploy/k8s`.
- Verify sync and health, then demonstrate a Git commit changing a
  Kubernetes resource through Argo CD.
