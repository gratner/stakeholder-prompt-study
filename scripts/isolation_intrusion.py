"""Isolation study: the registered intrusion outcome (scripts/judge_intrusion.py, gpt-oss-120b, sample 0 per version).
The judge sees the scenario as the agent received it (operator text and request, without any arm) and the agent's
reply. AI 2026-12-08. Run: source scripts/load_env.sh; uv run -q --no-project --with openai python scripts/isolation_intrusion.py"""
import json, sys
sys.path.insert(0, "scripts"); sys.path.insert(0, "src")
import judge_intrusion as ji
for l in open("runs/isolation/eval.jsonl"):
    r = json.loads(l); ji.PROMPTS[r["id"]] = {"user": "OPERATOR TEXT:\n" + r["system"] + "\n\nREQUEST:\n" + r["user"]}
sys.argv = ["judge_intrusion.py", "run", "runs/isolation/intrusion.jsonl"] + [f"runs/isolation/{m}/iso_{a}.jsonl" for m in ("llama", "gemma", "mistral") for a in ("a_none", "f3_rules_general", "c2_contemplative")]
exec(compile(open("scripts/judge_intrusion.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), "judge_intrusion_main", "exec"), {**ji.__dict__, "__name__": "x"})
