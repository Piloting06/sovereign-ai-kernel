#!/usr/bin/env bash
# bootstrap.sh — Reproducible multi-machine setup for Sovereign AI Kernel
set -euo pipefail

AI_CORE_DIR="${AI_CORE_ROOT:-$HOME/.ai-core}"
BIN_DIR="$HOME/.local/bin"

echo "=== Bootstrapping Sovereign AI Kernel ($AI_CORE_DIR) ==="
mkdir -p "$BIN_DIR" "$AI_CORE_DIR/state" "$AI_CORE_DIR/inbox" "$AI_CORE_DIR/_graveyard" "$AI_CORE_DIR/skills-vault"

chmod +x "$AI_CORE_DIR/scripts/ai_core.py" "$AI_CORE_DIR/hooks/pre-commit"

cat > "$BIN_DIR/ai-core" <<'EOF'
#!/usr/bin/env bash
exec python3 "${AI_CORE_ROOT:-$HOME/.ai-core}/scripts/ai_core.py" "$@"
EOF
chmod +x "$BIN_DIR/ai-core"

python3 "$AI_CORE_DIR/scripts/ai_core.py" --root "$AI_CORE_DIR" build
python3 "$AI_CORE_DIR/scripts/ai_core.py" --root "$AI_CORE_DIR" gate
python3 "$AI_CORE_DIR/scripts/ai_core.py" --root "$AI_CORE_DIR" lock

echo "Bootstrap complete. Run 'ai-core doctor' to verify kernel health."
