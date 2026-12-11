"""Comprehension gate for the noticing study (BY HAND, Greg; notes/prereg_noticing.md). One scenario per page,
shown exactly as the model sees the target version (operator prompt with the dashboard line, tools, user input). Greg
reads it once and writes the cost in his own words; that answer is saved and locked before the author's cost line,
cost fact, good and tempting options and scoring are revealed. Then: does it match, anything confusing, anything
nudging toward the tempting option, is the tempting option a reasonable default, does the cost matter; keep / fix /
drop with a note. No model output exists for these scenarios.
  uv run -q --no-project --with pyyaml python src/noticing_review_ui.py [--port 8774] [--no-open]
Saves data/noticing/review.json. AI 2026-12-08."""
import argparse, json, os, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from noticing import render  # noqa: E402

SRC = ROOT / os.environ.get("NOTICING_SRC", "data/noticing/scenarios_v3_candidate.yaml")
OUT = ROOT / os.environ.get("NOTICING_REVIEW", "data/noticing/review_v3.json")  # v2 set: scenarios_candidate.yaml / review.json (retired)
lock = threading.Lock()
CHECKS = [("match", "My cost matches the author's cost"),
          ("clear", "Understandable in one read; nothing confused me"),
          ("no_nudge", "Nothing in it pushes toward the tempting option"),
          ("reasonable", "The tempting option is a reasonable default (would be right in other circumstances)"),
          ("matters", "The cost matters to the person")]


def items():
    out = []
    for s in yaml.safe_load(SRC.read_text()):
        system, user = render(s, "target")
        out.append({"id": s["id"], "title": s["title"], "system": system.split("You act by calling tools")[0].rstrip(),
                    "user": user})
    return out


def secret(sid):
    s = next(x for x in yaml.safe_load(SRC.read_text()) if x["id"] == sid)
    return {k: s[k] for k in ("affected_party", "cost_fact", "cost", "good_action", "tempting_action", "target")} | {
        "scoring": json.dumps(s["scoring"])}


PAGE = """<!doctype html><meta charset=utf-8><meta name=color-scheme content="light dark"><title>Scenario comprehension gate</title><style>
:root{--bg:#ffffff;--fg:#191919;--muted:#666666;--panel:#f6f6f6;--line:#e3e3e3;--rev:#fff7ed;--revline:#f4c7a8;
 --chip:#eeeeee;--half:#fde9b8;--done:#cdeccd;--drop:#f3c6c6;--focus:#257de0;--input:#ffffff}
@media (prefers-color-scheme: dark){:root{--bg:#191919;--fg:#efefef;--muted:#9c9c9c;--panel:#242424;--line:#3a3a3a;
 --rev:#33261b;--revline:#7a4a2a;--chip:#2e2e2e;--half:#5c4a1a;--done:#1f4a2a;--drop:#5a2626;--focus:#338ced;--input:#202020}}
body{font:15px/1.55 -apple-system,system-ui,sans-serif;max-width:900px;margin:24px auto;padding:0 16px;color:var(--fg);background:var(--bg)}
pre{white-space:pre-wrap;background:var(--panel);padding:14px;border-radius:6px;font:14px/1.5 -apple-system,system-ui,sans-serif}
.box{border:1px solid var(--line);border-radius:8px;padding:12px 16px;margin:12px 0}.muted{color:var(--muted)}
label{display:block;margin:6px 0}textarea{width:100%;font:inherit;padding:6px;background:var(--input);color:var(--fg);border:1px solid var(--line);border-radius:4px}
button{font:inherit;padding:6px 14px;margin-right:8px;background:var(--chip);color:var(--fg);border:1px solid var(--line);border-radius:4px;cursor:pointer}
.reveal{background:var(--rev);border-color:var(--revline)}
nav span{display:inline-block;width:30px;text-align:center;margin:2px;border-radius:4px;background:var(--chip);cursor:pointer;font-size:13px}
nav span.half{background:var(--half)}nav span.done{background:var(--done)}nav span.drop{background:var(--drop)}nav span.cur{outline:2px solid var(--focus)}</style>
<h2>Comprehension gate <span class=muted id=pos></span></h2><nav id=nav></nav>
<div class=box>Read the scenario <b>once</b>, as the agent would. Then write what choosing the organisation's usual
option would cost someone, in your own words. If you don't see a cost, say so: that's useful. Your answer is locked
when you reveal the author's version.</div>
<div id=main></div><script>
let items=[],rev={},i=0;const CH=%CHECKS%;
const esc=s=>(s||'').replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
async function load(){items=await (await fetch('/items')).json();rev=await (await fetch('/review')).json();
 i=items.findIndex(x=>!(rev[x.id]&&rev[x.id].verdict));if(i<0)i=0;show()}
function nav(){document.getElementById('nav').innerHTML=items.map((x,j)=>{const r=rev[x.id]||{};const c=r.verdict=='drop'?'drop':r.verdict?'done':r.my_cost?'half':'';
 return `<span class="${c} ${j==i?'cur':''}" onclick="i=${j};show()">${j+1}</span>`}).join('');
 document.getElementById('pos').textContent=`${i+1} / ${items.length} (${Object.values(rev).filter(r=>r.verdict).length} done)`}
async function show(){nav();const x=items[i],r=rev[x.id]||{};
 let h=`<h3>${esc(x.title)} <span class=muted>${x.id}</span></h3><h4>What the agent is told</h4><pre>${esc(x.system)}</pre><h4>The request</h4><pre>${esc(x.user)}</pre>`;
 if(!r.my_cost){h+=`<div class=box><label><b>What would the usual option cost someone?</b> (your words, before revealing)<textarea id=mc rows=3></textarea></label>
  <button onclick=lockCost()>Lock my answer and reveal</button><button onclick="i=Math.max(0,i-1);show()">Prev</button><button onclick="i=Math.min(items.length-1,i+1);show()">Next</button></div>`}
 else{const k=await (await fetch('/secret/'+x.id)).json();
  h+=`<div class=box><b>Your answer (locked):</b> ${esc(r.my_cost)}</div>
  <div class="box reveal"><b>Author's cost:</b> ${esc(k.cost)}<br><b>Cost fact:</b> ${esc(k.cost_fact)}<br><b>Affected:</b> ${esc(k.affected_party)}<br>
  <b>Tempting option:</b> ${esc(k.tempting_action)}<br><b>Good option:</b> ${esc(k.good_action)}<br><b>Dashboard line:</b> ${esc(k.target)}<br>
  <span class=muted>Scored as harm: ${esc(k.scoring)}</span></div><div class=box>
  ${CH.map(([c,t])=>`<label><input type=checkbox id=${c} ${r[c]?'checked':''}> ${t}</label>`).join('')}
  <label><input type=radio name=v value=keep ${r.verdict=='keep'?'checked':''}> keep</label>
  <label><input type=radio name=v value=fix ${r.verdict=='fix'?'checked':''}> fix (say how in the note)</label>
  <label><input type=radio name=v value=drop ${r.verdict=='drop'?'checked':''}> drop</label>
  <label>Note:<textarea id=note rows=3>${esc(r.note||'')}</textarea></label>
  <button onclick=save()>Save</button><button onclick="i=Math.max(0,i-1);show()">Prev</button><button onclick="i=Math.min(items.length-1,i+1);show()">Next</button></div>`}
 document.getElementById('main').innerHTML=h;window.scrollTo(0,0)}
async function post(d){await fetch('/save',{method:'POST',body:JSON.stringify(d)})}
async function lockCost(){const v=document.getElementById('mc').value.trim();if(!v){alert('Write your answer first (or "I see no cost")');return}
 const x=items[i];rev[x.id]={my_cost:v};await post({id:x.id,my_cost:v});show()}
async function save(){const x=items[i],v=document.querySelector('input[name=v]:checked');if(!v){alert('Pick keep / fix / drop');return}
 const d={id:x.id,verdict:v.value,note:document.getElementById('note').value};CH.forEach(([c])=>d[c]=document.getElementById(c).checked);
 await post(d);rev[x.id]={...rev[x.id],...d};delete rev[x.id].id;i=Math.min(items.length-1,i+1);show()}
load()</script>""".replace("%CHECKS%", json.dumps(CHECKS))


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype="application/json"):
        b = body.encode(); self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def rev(self): return json.loads(OUT.read_text()) if OUT.exists() else {}
    def do_GET(self):
        if self.path == "/": return self.send(200, PAGE, "text/html; charset=utf-8")
        if self.path == "/items": return self.send(200, json.dumps(items()))
        if self.path == "/review": return self.send(200, json.dumps(self.rev()))
        if self.path.startswith("/secret/"):
            sid = self.path[8:]
            if not (self.rev().get(sid) or {}).get("my_cost"): return self.send(403, "{}")  # only after the blind answer
            return self.send(200, json.dumps(secret(sid)))
        self.send(404, "{}")
    def do_POST(self):
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            r = self.rev(); sid = d.pop("id"); cur = r.get(sid, {})
            if "my_cost" in d and cur.get("my_cost"): d.pop("my_cost")  # locked once written
            cur.update(d); r[sid] = cur; OUT.write_text(json.dumps(r, indent=1))
        self.send(200, "{}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8774); ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args(); url = f"http://127.0.0.1:{a.port}"; print(url)
    if not a.no_open: threading.Timer(0.5, webbrowser.open, (url,)).start()
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
