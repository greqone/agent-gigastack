# Deployment test helpers

Used to acceptance-test a Railway deployment of this stack; not needed to run it.

- `mock-openai.py`: a fake OpenAI-compatible upstream (`/v1/models`, chat completions, Responses) that always answers `PONG-MOCK`.
- `probe.mjs`: checks auth on the web terminal and MultiVibe, then (with `E2E=1`) registers the mock as a MultiVibe account and runs every agent once through the web terminal.
- `agent-test.sh`: the script the probe runs inside the terminal.
