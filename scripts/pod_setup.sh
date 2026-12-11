#!/usr/bin/env bash
# Pod setup for the Contemplative Alignment project (RunPod, 1x A100 80GB, PyTorch template, Ubuntu).
#
# Prereq: secrets are on the pod. From your laptop run:
#   scripts/push_env_to_pod.sh root@<ip> <port>
# then on the pod:
#   source ~/ca_env
#   tmux new -s work          # run inside tmux so an SSH drop doesn't kill the install
#   bash scripts/pod_setup.sh
# When piping to tee, use `set -o pipefail` first or a failure here is hidden.
#
# Safe to re-run: every step is idempotent.
set -euo pipefail

# --- 0. Check secrets are exported in THIS shell (the #1 cause of 401s on the pod) ---
for v in HF_TOKEN WANDB_API_KEY; do
  if [ -z "${!v:-}" ]; then echo "ERROR: $v is not set. Run: source ~/ca_env" >&2; exit 1; fi
done
# ANTHROPIC_API_KEY is only needed later (judges); warn but continue.
[ -n "${ANTHROPIC_API_KEY:-}" ] || echo "WARN: ANTHROPIC_API_KEY not set (needed from Day 3)"

# --- 1. Show the GPU and driver, so CUDA mismatches are obvious early ---
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
python -c "import torch; print('torch', torch.__version__, 'cuda', torch.version.cuda, 'available', torch.cuda.is_available())"

# --- 2. Basic tools (tmux for long jobs, git for the repo) ---
apt-get update -qq && apt-get install -y -qq tmux git >/dev/null

# --- 3. Python libraries in the template's own Python (keeps the template's tested torch).
#        vllm is deliberately NOT here: it pins its own torch and would replace the template's. ---
pip install -q --upgrade pip
pip install -q transformers accelerate peft trl wandb sentence-transformers lm-eval \
  numpy scipy matplotlib pandas huggingface_hub anthropic

# --- 4. vLLM in its own venv (so its torch pin can't break step 3) ---
# SKIP_VLLM_VENV=1 skips this (spec 04 uses persona_vectors' own venv; saves ~10GB disk).
if [ "${SKIP_VLLM_VENV:-0}" = "1" ]; then
  echo "Skipping vLLM venv (SKIP_VLLM_VENV=1)"
elif [ ! -d "$HOME/venvs/vllm" ]; then
  python -m venv "$HOME/venvs/vllm"
  "$HOME/venvs/vllm/bin/pip" install -q --upgrade pip
  "$HOME/venvs/vllm/bin/pip" install -q vllm
fi
echo "vLLM venv: $HOME/venvs/vllm (use: $HOME/venvs/vllm/bin/python)"

# --- 5. Log in to Hugging Face and W&B non-interactively using the env vars ---
# (`huggingface-cli` was removed from huggingface_hub; the command is now `hf`)
hf auth login --token "$HF_TOKEN" --add-to-git-credential >/dev/null
hf auth whoami
wandb login "$WANDB_API_KEY" >/dev/null && echo "wandb: logged in"

# --- 6. Clone persona_vectors and install its requirements in a venv ---
mkdir -p "$HOME/work" && cd "$HOME/work"
[ -d persona_vectors ] || git clone https://github.com/safety-research/persona_vectors.git
if [ ! -d persona_vectors/.venv ]; then
  # --system-site-packages reuses the template's torch/CUDA instead of reinstalling ~GBs
  python -m venv --system-site-packages persona_vectors/.venv
fi
persona_vectors/.venv/bin/pip install -q --upgrade pip
if [ -f persona_vectors/requirements.txt ]; then
  persona_vectors/.venv/bin/pip install -q -r persona_vectors/requirements.txt
else
  echo "WARN: no requirements.txt in persona_vectors; read its README for install steps"
fi

# --- 7. Done. Next: run the first generation ---
echo
echo "Setup complete. Next:  python src/gen_test.py"
