"""Message Batches helper for the judges (50% of standard price; results usually within the hour, max 24 h).

run_batch(reqs, state_path) submits [(key, params)], polls until the batch ends, and returns {key: Message or
error string}. The batch id and key map are saved to state_path first, so a rerun after a crash or Ctrl-C resumes
the same batch instead of paying twice. The caller deletes state_path after writing the results (finish()).
Prompt caching still applies inside a batch (best effort).
"""
import json
import sys
import time
from pathlib import Path

import anthropic


def run_batch(reqs, state_path, poll=30):
    client = anthropic.Anthropic(max_retries=8)
    state_path = Path(state_path)
    if state_path.exists():
        st = json.loads(state_path.read_text())
        print(f"[batch] resuming {st['batch_id']} ({len(st['ids'])} requests)", file=sys.stderr)
    else:
        ids = {f"r{i}": k for i, (k, _) in enumerate(reqs)}  # custom_id must match ^[a-zA-Z0-9_-]{1,64}$
        b = client.messages.batches.create(
            requests=[{"custom_id": f"r{i}", "params": p} for i, (_, p) in enumerate(reqs)])
        st = {"batch_id": b.id, "ids": ids}
        state_path.write_text(json.dumps(st))
        print(f"[batch] submitted {b.id} ({len(reqs)} requests); state in {state_path}", file=sys.stderr)
    while True:
        b = client.messages.batches.retrieve(st["batch_id"])
        if b.processing_status == "ended":
            break
        c = b.request_counts
        print(f"[batch] {b.processing_status}: processing {c.processing}, succeeded {c.succeeded}, "
              f"errored {c.errored}", file=sys.stderr)
        time.sleep(poll)
    out = {}
    for r in client.messages.batches.results(st["batch_id"]):
        k = st["ids"].get(r.custom_id)
        if k is not None:
            out[k] = r.result.message if r.result.type == "succeeded" else f"batch_{r.result.type}"
    return out


def finish(state_path):
    Path(state_path).unlink(missing_ok=True)
