#!/usr/bin/env bash
# Usage: source scripts/load_env.sh   (works in bash and zsh)
# Loads secrets from outside the repo and reports which are set (never prints values).
_f="${CA_ENV_FILE:-$HOME/.config/contemplative-alignment/env}"
if [ ! -f "$_f" ]; then echo "missing $_f" >&2; return 1 2>/dev/null || exit 1; fi
_perm=$(stat -f %Lp "$_f" 2>/dev/null || stat -c %a "$_f")
[ "$_perm" = "600" ] || echo "warning: $_f perms are $_perm, expected 600" >&2
# shellcheck disable=SC1090
. "$_f"
[ -n "$HF_TOKEN" ] && echo "HF_TOKEN: set" || echo "HF_TOKEN: EMPTY"
[ -n "$WANDB_API_KEY" ] && echo "WANDB_API_KEY: set" || echo "WANDB_API_KEY: EMPTY"
[ -n "$ANTHROPIC_API_KEY" ] && echo "ANTHROPIC_API_KEY: set" || echo "ANTHROPIC_API_KEY: EMPTY"
