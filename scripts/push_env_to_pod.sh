#!/usr/bin/env bash
# Usage: scripts/push_env_to_pod.sh root@<ip> <port>
# Copies the secrets file to the pod (chmod 600) so `source ~/ca_env` works there. Terminate the pod when done.
set -euo pipefail
f="${CA_ENV_FILE:-$HOME/.config/contemplative-alignment/env}"
key="${RUNPOD_SSH_KEY:-$HOME/.ssh/id_ed25519}"
scp -P "$2" -i "$key" "$f" "$1:~/ca_env"
ssh -p "$2" -i "$key" "$1" 'chmod 600 ~/ca_env'
echo "copied; on pod run: source ~/ca_env"
