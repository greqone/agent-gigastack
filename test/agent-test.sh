export AGENT_MODEL=mock-model OPENAI_MODEL=mock-model CLINE_TRUST_WORKSPACE=1
configure-agents --force >/dev/null 2>&1
echo "MCPCHECK codex: $(codex mcp list 2>&1 | grep -ci railway) opencode: $(grep -ci railway ~/.config/opencode/opencode.json)"
mkdir -p /tmp/w && cd /tmp/w
for a in "codex exec --skip-git-repo-check" "opencode run" "kilo run" "crush run" "qwen -p" "cline" "goose run -t" "aider --yes-always --no-git --message"; do
  n=$(timeout 90 $a "say hi" </dev/null 2>&1 | grep -c PONG-MOCK); echo "RESULT ${a%% *} $n"
done
AGENT_MODEL=gpt-5.5 configure-agents --force >/dev/null 2>&1
echo GS_DONE
