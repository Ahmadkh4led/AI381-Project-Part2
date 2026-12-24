# Part 1 API integration (Ahmad)

This folder will contain the client that calls the real Part 1 FastAPI service.

Before implementing the client:
1. Inspect the actual Part 1 repository and confirm the `/predict` request and response schema.
2. Configure the base URL with `PART1_API_BASE_URL`.
3. Add connection timeouts, clear error handling and tests using a mocked HTTP server.
4. Do not copy the Part 1 model or fabricate its prediction schema in this repository.
