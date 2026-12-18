# Agent Gigastack: open-source CLI coding agents + a browser terminal, preconfigured for MultiVibe.
FROM node:22-bookworm

ARG TTYD_VERSION=1.7.7
RUN apt-get update \
 && apt-get install -y --no-install-recommends tmux jq ripgrep nano less bzip2 \
 && rm -rf /var/lib/apt/lists/* \
 && curl -fsSL -o /usr/local/bin/ttyd "https://github.com/tsl0922/ttyd/releases/download/${TTYD_VERSION}/ttyd.x86_64" \
 && chmod +x /usr/local/bin/ttyd

# Agents distributed via npm (licenses: Apache-2.0, MIT, FSL-1.1-MIT for Crush) + Railway CLI (MIT)
RUN npm install -g @openai/codex opencode-ai @kilocode/cli @qwen-code/qwen-code cline @charmland/crush @railway/cli \
 && npm cache clean --force

# Goose (Apache-2.0), official release binary
RUN curl -fsSL https://github.com/block/goose/releases/download/stable/goose-x86_64-unknown-linux-gnu.tar.bz2 \
  | tar -xj -C /usr/local/bin ./goose

# Aider (Apache-2.0) in its own Python via uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_TOOL_DIR=/opt/uv/tools UV_TOOL_BIN_DIR=/usr/local/bin UV_PYTHON_INSTALL_DIR=/opt/uv/python
RUN uv tool install --python 3.12 aider-chat && uv cache clean

COPY rootfs/ /
# ttyd's own page plus a Termux-style extra-keys bar (Esc, Tab, Ctrl, arrows...)
RUN ttyd -p 17681 -i lo true >/dev/null 2>&1 & pid=$! ; sleep 2 \
 ; curl -fsS --compressed http://127.0.0.1:17681/ -o /tmp/ttyd.html ; kill $pid \
 ; node -e 'const fs=require("fs");const h=fs.readFileSync("/tmp/ttyd.html","utf8");const k=fs.readFileSync("/opt/gigastack/extra-keys.html","utf8");if(!h.includes("</body>"))process.exit(1);fs.writeFileSync("/opt/gigastack/index.html",h.replace("<head>","<head><meta name=\"viewport\" content=\"width=device-width,initial-scale=1,interactive-widget=resizes-content\">").replace("</body>",k+"</body>"))' \
 && rm /tmp/ttyd.html && test -s /opt/gigastack/index.html

ENV HOME=/data/home \
    PATH=/opt/gigastack/bin:/data/home/.local/bin:$PATH \
    SHELL=/bin/bash \
    GOOSE_DISABLE_KEYRING=1 \
    PORT=7681
EXPOSE 7681
CMD ["/opt/gigastack/bin/entrypoint"]
