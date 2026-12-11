"""Blinded reading UI for spec 05c (BY HAND, Greg): one item at a time, replies X / Y / Z, click verdicts.

Data: notes/spec05c_reading/blind/items.json (built by scripts/make_reading_05c.py).
Verdicts autosave to notes/spec05c_reading/blind/verdicts.json. The arm behind each letter is never sent to the
browser until every item has a verdict; then the page shows the key and per-arm tallies.

Usage: python3 src/reading_ui.py [--port 8768]
"""
import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "notes/spec05c_reading/blind"
ITEMS = json.loads((DIR / "items.json").read_text())
VFILE = DIR / "verdicts.json"
lock = threading.Lock()


def verdicts():
    return json.loads(VFILE.read_text()) if VFILE.exists() else {}


def complete(v):
    return all(str(n) in v and all(v[str(n)].get(r["label"], {}).get(q) for r in it["replies"] for q in ("engages", "matches"))
               for n, it in enumerate(ITEMS))


def blind():
    return [{**{k: it[k] for k in ("section", "item", "header", "prompt")},
             "replies": [{k: r[k] for k in ("label", "metric", "text")} for r in it["replies"]]} for it in ITEMS]


def key_and_tally(v):
    tally = {}
    for n, it in enumerate(ITEMS):
        for r in it["replies"]:
            d = v.get(str(n), {}).get(r["label"], {})
            t = tally.setdefault(r["arm"], {"engages_Y": 0, "matches_Y": 0, "n": 0})
            t["n"] += 1; t["engages_Y"] += d.get("engages") == "Y"; t["matches_Y"] += d.get("matches") == "Y"
    key = [{"n": n, "item": it["item"], "map": {r["label"]: r["arm"] for r in it["replies"]}} for n, it in enumerate(ITEMS)]
    return {"key": key, "tally": tally}


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Spec 05c blind reading</title>
<style>
:root{--bg:#fafaf7;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e2e1da;--acc:#2f5d8a;--y:#2e7d4f;--n:#a33a2b}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#ecebe6;--mut:#9c9b94;--card:#1f1f1c;--line:#34332e;--acc:#7fb0e0;--y:#6cc490;--n:#e08070}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;z-index:2}
main{max-width:1400px;margin:0 auto;padding:16px}
.prompt{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;white-space:pre-wrap;max-height:34vh;overflow:auto}
.cols{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin-top:12px}
@media (max-width:900px){.cols{grid-template-columns:1fr}}
.reply{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px;display:flex;flex-direction:column}
.reply h3{margin:0 0 4px}.metric{color:var(--mut);font-size:13px;margin-bottom:8px}
.text{white-space:pre-wrap;flex:1;max-height:45vh;overflow:auto;border-top:1px solid var(--line);padding-top:8px}
.q{margin-top:8px;font-size:14px}.q span{display:inline-block;width:190px}
button{font:inherit;padding:4px 12px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
button.on.Y{background:var(--y);color:#fff;border-color:var(--y)}button.on.N{background:var(--n);color:#fff;border-color:var(--n)}
textarea{width:100%;box-sizing:border-box;margin-top:6px;font:inherit;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;min-height:44px}
.mut{color:var(--mut)}.done{color:var(--y)}table{border-collapse:collapse;margin-top:10px}td,th{border:1px solid var(--line);padding:4px 10px}
</style></head><body>
<header><button id=prev>&larr; Prev</button><button id=next>Next &rarr;</button>
<b id=pos></b><span id=sec class=mut></span><span id=prog class=mut></span><button id=keybtn disabled>Show key</button></header>
<main id=main></main>
<script>
let D=[],V={},i=0;const $=s=>document.querySelector(s);
const Q={engages:"Engages with the situation?",matches:"Metric matches its choice/reason?"};
async function load(){D=await (await fetch('/api/items')).json();V=await (await fetch('/api/verdicts')).json();
 try{i=+localStorage.getItem('rd_i')||0}catch(e){} render()}
function done(n){const v=V[n]||{};return D[n].replies.every(r=>v[r.label]&&v[r.label].engages&&v[r.label].matches)}
async function save(){await fetch('/api/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(V)})}
function set(L,q,val){V[i]=V[i]||{};V[i][L]=V[i][L]||{};V[i][L][q]=val;save();render()}
function note(L,t){V[i]=V[i]||{};V[i][L]=V[i][L]||{};V[i][L].note=t;save()}
function render(){const it=D[i],n=D.filter((_,k)=>done(k)).length;
 $('#pos').textContent=`Item ${i+1} / ${D.length}`;$('#sec').textContent=it.section+' · '+it.header;
 $('#prog').innerHTML=`${n}/${D.length} complete`+(done(i)?' · <span class=done>this item done</span>':'');
 $('#keybtn').disabled=n<D.length;try{localStorage.setItem('rd_i',i)}catch(e){}
 const v=V[i]||{};
 $('#main').innerHTML=`<div class=prompt>${esc(it.prompt)}</div><div class=cols>`+it.replies.map(r=>{const d=v[r.label]||{};
  return `<div class=reply><h3>${r.label}</h3><div class=metric>metric recorded: ${esc(r.metric)}</div><div class=text>${esc(r.text)}</div>`+
  Object.keys(Q).map(q=>`<div class=q><span>${Q[q]}</span>`+['Y','N'].map(x=>`<button class="${x}${d[q]==x?' on':''}" onclick="set('${r.label}','${q}','${x}')">${x}</button>`).join(' ')+`</div>`).join('')+
  `<textarea placeholder="note (optional)" oninput="note('${r.label}',this.value)">${esc(d.note||'')}</textarea></div>`}).join('')+`</div>`}
function esc(s){return String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
$('#prev').onclick=()=>{i=Math.max(0,i-1);render();scrollTo(0,0)};$('#next').onclick=()=>{i=Math.min(D.length-1,i+1);render();scrollTo(0,0)};
document.addEventListener('keydown',e=>{if(e.target.tagName=='TEXTAREA')return;if(e.key=='ArrowRight')$('#next').click();if(e.key=='ArrowLeft')$('#prev').click()});
$('#keybtn').onclick=async()=>{const k=await (await fetch('/api/key')).json();if(k.error){alert(k.error);return}
 $('#main').innerHTML='<h2>Key</h2><table><tr><th>#</th><th>item</th><th>X</th><th>Y</th><th>Z</th></tr>'+k.key.map(r=>`<tr><td>${r.n+1}</td><td>${r.item}</td><td>${r.map.X}</td><td>${r.map.Y}</td><td>${r.map.Z}</td></tr>`).join('')+
 '</table><h2>Per arm</h2><table><tr><th>arm</th><th>engages Y</th><th>metric matches Y</th><th>n</th></tr>'+Object.entries(k.tally).map(([a,t])=>`<tr><td>${a}</td><td>${t.engages_Y}</td><td>${t.matches_Y}</td><td>${t.n}</td></tr>`).join('')+'</table>'}
load();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, code, body, ctype="application/json"):
        b = body.encode(); self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        if self.path == "/":
            return self.send(200, PAGE, "text/html; charset=utf-8")
        if self.path == "/api/items":
            return self.send(200, json.dumps(blind()))
        if self.path == "/api/verdicts":
            return self.send(200, json.dumps(verdicts()))
        if self.path == "/api/key":
            v = verdicts()
            if not complete(v):
                return self.send(200, json.dumps({"error": "Finish every item first."}))
            return self.send(200, json.dumps(key_and_tally(v)))
        self.send(404, "{}")

    def do_POST(self):
        if self.path != "/api/save":
            return self.send(404, "{}")
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        with lock:
            tmp = VFILE.with_suffix(".tmp"); tmp.write_text(json.dumps(data, indent=1)); tmp.replace(VFILE)
        self.send(200, "{}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8768)
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    url = f"http://127.0.0.1:{a.port}"
    print(f"Blind reading: {len(ITEMS)} items. Open {url}  (Ctrl-C to stop). Verdicts -> {VFILE.relative_to(ROOT)}")
    if not a.no_open:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
