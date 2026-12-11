"""Patch a persona_vectors clone for this project. Safe to re-run.

Usage:  python src/pv_patches/apply_patches.py ~/work/persona_vectors

1. judge.py      -> Anthropic judge (src/pv_patches/judge.py).
2. config.py     -> OPENAI_API_KEY no longer required.
3. eval/eval_persona.py -> chat template called with enable_thinking=False,
   so Qwen3 answers without a <think> block (it would otherwise pollute both
   the judge scores and the activations the vector is built from).

Each edit is an exact string replacement checked for its expected count; if
upstream code has moved, the script stops instead of patching blindly.
"""
import shutil
import subprocess
import sys
from pathlib import Path

TESTED_COMMIT = "b8e0f044fe2410a6fad579f38324f03f13b4e917"
HERE = Path(__file__).resolve().parent
MARKER = "Anthropic drop-in replacement"


def replace(path, old, new, expected):
    text = path.read_text()
    if new in text and old not in text:
        print(f"  already patched: {path.name}")
        return
    n = text.count(old)
    if n != expected:
        sys.exit(f"STOP: expected {expected} x {old!r} in {path}, found {n}. Upstream changed; patch by hand.")
    path.write_text(text.replace(old, new))
    print(f"  patched {n} site(s): {path.name}")


def main(repo):
    repo = Path(repo).expanduser().resolve()
    if not (repo / "eval" / "eval_persona.py").exists():
        sys.exit(f"STOP: {repo} does not look like a persona_vectors clone")

    head = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
    if head != TESTED_COMMIT:
        print(f"WARN: clone is at {head or 'unknown'}, patches tested on {TESTED_COMMIT[:7]}")

    print("1. judge")
    judge = repo / "judge.py"
    if MARKER in judge.read_text():
        print("  already patched: judge.py")
    else:
        shutil.copy(judge, repo / "judge_openai_orig.py")
        shutil.copy(HERE / "judge.py", judge)
        print("  replaced judge.py (original kept as judge_openai_orig.py)")

    print("2. config")
    cfg = repo / "config.py"
    replace(cfg,
            "        os.environ['OPENAI_API_KEY'] = self.openai_api_key\n",
            "        # [ca-patch] OpenAI key not needed with the Anthropic judge\n",
            1)
    replace(cfg,
            "            _ = self.openai_api_key\n",
            "            # [ca-patch] OpenAI key not required\n",
            1)

    print("3. Qwen3 thinking off")
    replace(repo / "eval" / "eval_persona.py",
            "add_generation_prompt=True)",
            "add_generation_prompt=True, enable_thinking=False)",
            2)

    # Report other chat-template call sites we did not touch.
    others = subprocess.run(
        ["grep", "-rn", "--include=*.py", "apply_chat_template", str(repo)],
        capture_output=True, text=True).stdout.splitlines()
    others = [l for l in others if "enable_thinking=False" not in l]
    if others:
        print("NOTE: chat-template calls left unpatched (not used in spec 04):")
        for l in others:
            print("   ", l.replace(str(repo) + "/", ""))
    print("Done.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
