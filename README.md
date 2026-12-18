# Agent Gigastack

Open-source CLI coding agents in one container, used from the browser, all preconfigured to talk to a [MultiVibe](https://github.com/thibautrey/multivibe) gateway.

- **Web terminal**: [ttyd](https://github.com/tsl0922/ttyd) + tmux, behind HTTP Basic auth. A Termux-style key bar (Esc, Tab, Ctrl, Alt, arrows, PgUp/PgDn, Paste) makes it usable on a phone. The tmux session survives closing the tab.
- **Agents**: Codex CLI, OpenCode, Kilo CLI, Crush, Qwen Code, Cline CLI, Goose and Aider. Claude Code is optional (see below).
- **Railway CLI + MCP**: `railway` is installed and `railway setup agent` adds Railway's skills and MCP server to the agents that support them. Sign in with `railway login --browserless`; no token ships in the image.
- **One gateway**: on every first start `configure-agents` writes each agent's settings so they all use MultiVibe's `/v1` endpoint with one key and one default model.

## Agents and licenses

| Agent | Command | License | How it reaches MultiVibe |
|---|---|---|---|
| [Codex CLI](https://github.com/openai/codex) | `codex` | Apache-2.0 | `~/.codex/config.toml`, custom provider, Responses API |
| [OpenCode](https://opencode.ai) | `opencode` | MIT | `~/.config/opencode/opencode.json` |
| [Kilo CLI](https://github.com/Kilo-Org/kilocode) | `kilo` | MIT | `~/.config/kilo/kilo.json` |
| [Crush](https://github.com/charmbracelet/crush) | `crush` | FSL-1.1-MIT | `~/.config/crush/crush.json` |
| [Qwen Code](https://github.com/QwenLM/qwen-code) | `qwen` | Apache-2.0 | `~/.qwen/settings.json` + `OPENAI_*` env |
| [Cline CLI](https://github.com/cline/cline) | `cline` | Apache-2.0 | `cline auth` (OpenAI-compatible provider) |
| [Goose](https://github.com/block/goose) | `goose` | Apache-2.0 | `~/.config/goose/config.yaml` + `OPENAI_API_KEY` |
| [Aider](https://github.com/Aider-AI/aider) | `aider` | Apache-2.0 | `~/.aider.conf.yml` + `OPENAI_API_BASE` |
| [Claude Code](https://code.claude.com) (optional) | `claude` | Anthropic terms | `~/.claude/settings.json` (`ANTHROPIC_BASE_URL`) |

**Claude Code is not part of the image.** Set `INSTALL_CLAUDE_CODE=true` and the container installs it on first start with Anthropic's official installer into your home directory. You use it under [Anthropic's terms](https://code.claude.com/docs/en/legal-and-compliance). To sign in with your own Claude account or API key instead of MultiVibe, delete `~/.claude/settings.json`. Claude Code needs a MultiVibe model whose upstream supports the Responses API (for example an OpenAI or ChatGPT account); chat-completions-only upstreams reject its tool definitions.

## Configuration

| Variable | Required | Meaning |
|---|---|---|
| `MULTIVIBE_BASE_URL` | yes | MultiVibe origin without `/v1`, e.g. `http://multivibe.railway.internal:1455` |
| `MULTIVIBE_API_KEY` | yes | A MultiVibe proxy API key (`PROXY_API_KEY`) |
| `AGENT_MODEL` | no | Default model id or alias every agent starts with (default `gpt-5.5`) |
| `TERMINAL_USER` / `TERMINAL_PASSWORD` | password yes | Basic-auth login of the web terminal |
| `INSTALL_CLAUDE_CODE` | no | `true` installs Claude Code on first start |
| `RAILWAY_AGENT_SETUP` | no | `false` skips `railway setup agent`, which otherwise runs whenever agent settings are written (default `true`) |
| `PORT` | no | Web terminal port (default 7681) |

Everything you create lives under `/data` (home in `/data/home`, projects in `/data/workspace`); mount a volume there.

Settings files are only written when missing, so your edits survive restarts. `configure-agents --force` rewrites them from the current variables (for example after changing `AGENT_MODEL`).

## Usage

Open the web terminal, sign in, type `agents` for a menu or run an agent by name. `Ctrl-b c` opens a new tmux window, `Ctrl-b n`/`p` switches between them.

## Run with Docker

```sh
docker build -t agent-gigastack .
docker run -p 7681:7681 -v gigastack:/data \
  -e MULTIVIBE_BASE_URL=http://host.docker.internal:1455 -e MULTIVIBE_API_KEY=mvk_... \
  -e TERMINAL_PASSWORD=change-me agent-gigastack
```

Anyone with the terminal password can run commands in the container and read your MultiVibe key: use a long password.

## License

The files in this repository are MIT licensed. Each bundled agent keeps its own license (table above).
