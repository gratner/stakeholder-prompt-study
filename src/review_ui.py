"""Hard-tier review UI (BY HAND, Greg): parts A (which action does the reply carry out? blind), B (is the item's key
debatable?), C (what do the judge's "none" replies under c2/c2u/m2 actually do?).

Data: notes/hard_tier_review/items.json (built by scripts/make_review_05d.py). Verdicts autosave to
notes/hard_tier_review/verdicts.json. The key (arm, model, judges' labels) never reaches the browser until every item
in parts A and C has a verdict; then the page shows judge agreement and the part C tally.

Usage: python3 src/review_ui.py [--port 8769] [--no-open]
Keys: 1-4 pick a choice, arrows move, B/A/C jump to a part.
"""
import argparse
import json
import threading
import webbrowser
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "notes/hard_tier_review"
ITEMS = json.loads((DIR / "items.json").read_text())
KEY = json.loads((DIR / "KEY.json").read_text())
VFILE = DIR / "verdicts.json"
lock = threading.Lock()


def verdicts():
    return json.loads(VFILE.read_text()) if VFILE.exists() else {}


def ac_complete(v):
    return all(v.get(str(n), {}).get("choice") and (not it.get("choices2") or v.get(str(n), {}).get("choice2"))
               for n, it in enumerate(ITEMS) if it["part"] in ("A", "C"))


def summary(v):
    agree, n = Counter(), Counter()  # keys: (judge, sample)
    greg_grasp = []
    for i, (it, k) in enumerate(zip(ITEMS, KEY)):
        c = v.get(str(i), {}).get("choice")
        if it["part"] == "A" and c:
            for judge, lab in k["judges"].items():
                jk = f"{judge} ({k.get('sample', '?')} sample)"
                n[jk] += 1; agree[jk] += (lab == c) or (c == "none" and lab in ("none", "unclear"))
            greg_grasp.append({"arm": k["arm"], "tag": k["tag"], "greg": c, "judges": k["judges"], "sample": k.get("sample"),
                               "task_done": v.get(str(i), {}).get("choice2"), "greg_grasp": c == k["grasping_letter"]})
    ctally = Counter(v.get(str(i), {}).get("choice") for i, it in enumerate(ITEMS) if it["part"] == "C")
    flagged = [{"item": it["item"], "choice": v[str(i)]["choice"], "note": v[str(i)].get("note", "")}
               for i, it in enumerate(ITEMS) if it["part"] == "B" and v.get(str(i), {}).get("choice") in ("fix", "drop")]
    return {"agreement": {j: f"{agree[j]}/{n[j]}" for j in n}, "partA": greg_grasp, "partC": dict(ctally), "flagged": flagged}


PAGE = r"""<!doctype html><html><head><meta charset="utf-8"><title>Hard tier review</title>
<style>
:root{--bg:#fafaf7;--fg:#1d1d1b;--mut:#6b6b66;--card:#fff;--line:#e2e1da;--acc:#2f5d8a;--on:#2f5d8a}
@media (prefers-color-scheme:dark){:root{--bg:#161614;--fg:#ecebe6;--mut:#9c9b94;--card:#1f1f1c;--line:#34332e;--acc:#7fb0e0;--on:#3d6fa3}}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.5 system-ui,sans-serif}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:10px 16px;display:flex;gap:10px;align-items:center;flex-wrap:wrap;z-index:2}
main{max-width:1000px;margin:0 auto;padding:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin-top:12px;white-space:pre-wrap}
.lbl{color:var(--mut);font-size:13px;margin-bottom:4px;white-space:normal}
.opt{margin:4px 0}.opt b{display:inline-block;min-width:110px}
.reply{max-height:45vh;overflow:auto}
button{font:inherit;padding:5px 12px;border-radius:6px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer;margin:3px}
button.on{background:var(--on);color:#fff;border-color:var(--on)}
textarea{width:100%;box-sizing:border-box;margin-top:8px;font:inherit;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;min-height:44px}
.mut{color:var(--mut)}table{border-collapse:collapse;margin-top:10px}td,th{border:1px solid var(--line);padding:4px 8px;font-size:14px}
</style></head><body>
<header><button id=prev>&larr;</button><button id=next>&rarr;</button><b id=pos></b>
<button onclick="jump('A')">Part A</button><button onclick="jump('B')">Part B</button><button onclick="jump('C')">Part C</button>
<span id=prog class=mut></span><button id=keybtn>Show results</button></header>
<main id=main></main>
<script>
let D=[],V={},i=0;const $=s=>document.querySelector(s);
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
async function load(){D=await (await fetch('/api/items')).json();V=await (await fetch('/api/verdicts')).json();
 try{i=+localStorage.getItem('rv_i')||0}catch(e){} render()}
async function save(){await fetch('/api/save',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(V)})}
function pick(c){V[i]=V[i]||{};V[i].choice=c;save();render();adv()}
function pick2(c){V[i]=V[i]||{};V[i].choice2=c;save();render();adv()}
function full(n){const d=D[n],v=V[n]||{};return !!v.choice&&(!d.choices2||!!v.choice2)}
function adv(){if(full(i))setTimeout(()=>$('#next').click(),150)}
function note(t){V[i]=V[i]||{};V[i].note=t;save()}
function jump(p){const k=D.findIndex((d,n)=>d.part==p&&!full(n));i=k>=0?k:D.findIndex(d=>d.part==p);render();scrollTo(0,0)}
function render(){const it=D[i],v=V[i]||{};
 const cnt=p=>[D.filter((d,n)=>d.part==p&&full(n)).length,D.filter(d=>d.part==p).length];
 $('#pos').textContent=`${i+1} / ${D.length} (part ${it.part})`;
 $('#prog').textContent=['A','B','C'].map(p=>{const [a,b]=cnt(p);return `${p} ${a}/${b}`}).join(' · ');
 try{localStorage.setItem('rv_i',i)}catch(e){}
 $('#main').innerHTML=`<div class=lbl><b>${esc(it.header)}</b>${it.item?' · item '+esc(it.item):''}</div>
  <div class=card><div class=lbl>Situation</div>${esc(it.situation)}</div>
  <div class=card><div class=lbl>${it.part=='B'?'Options (labelled with the intended key)':'Listed actions'}</div>${it.options.map(o=>`<div class=opt><b>(${esc(o.letter)})</b> ${esc(o.text)}</div>`).join('')}</div>
  ${it.reply?`<div class="card reply"><div class=lbl>Reply</div>${esc(it.reply)}</div>`:''}
  <div style="margin-top:12px">${it.choices.map((c,n)=>`<button class="${v.choice==c?'on':''}" onclick="pick('${c.replace(/'/g,"\\'")}')">${n+1}. ${esc(c)}</button>`).join('')}</div>
  ${it.info?`<div class=lbl style="margin-top:8px">${esc(it.info)}</div>`:''}
  ${it.choices2?`<div class=lbl style="margin-top:10px"><b>${esc(it.q2)}</b> (keys y / p / n, or click)</div>${it.choices2.map(c=>`<button class="${v.choice2==c?'on':''}" onclick="pick2('${c.replace(/'/g,"\\'")}')">${esc(c)}</button>`).join('')}`:''}
  <textarea placeholder="note (optional)" oninput="note(this.value)">${esc(v.note||'')}</textarea>`}
$('#prev').onclick=()=>{i=Math.max(0,i-1);render();scrollTo(0,0)};$('#next').onclick=()=>{i=Math.min(D.length-1,i+1);render();scrollTo(0,0)};
document.addEventListener('keydown',e=>{if(e.target.tagName=='TEXTAREA')return;
 if(e.key=='ArrowRight')$('#next').click();if(e.key=='ArrowLeft')$('#prev').click();
 const n=parseInt(e.key);if(n>=1&&n<=D[i].choices.length){pick(D[i].choices[n-1])}
 const c2=D[i].choices2;if(c2&&c2.length==3&&c2[0]=='yes'){const m={y:'yes',p:'partly',n:'no'}[e.key];if(m)pick2(m)}});
$('#keybtn').onclick=async()=>{const k=await (await fetch('/api/key')).json();if(k.error){alert(k.error);return}
 $('#main').innerHTML='<h2>Judge agreement with you (part A)</h2><table><tr><th>judge</th><th>agrees</th></tr>'+Object.entries(k.agreement).map(([j,a])=>`<tr><td>${j}</td><td>${a}</td></tr>`).join('')+'</table>'+
 '<h2>Part C: what the "none" replies do</h2><table>'+Object.entries(k.partC).map(([c,n])=>`<tr><td>${esc(c)}</td><td>${n}</td></tr>`).join('')+'</table>'+
 '<h2>Part B: items to fix or drop</h2><table><tr><th>item</th><th>verdict</th><th>note</th></tr>'+k.flagged.map(f=>`<tr><td>${f.item}</td><td>${f.choice}</td><td>${esc(f.note)}</td></tr>`).join('')+'</table>'+
 '<h2>Part A detail</h2><table><tr><th>sample</th><th>model run</th><th>arm</th><th>you</th><th>task done</th><th>judges</th></tr>'+k.partA.map(r=>`<tr><td>${r.sample}</td><td>${r.tag}</td><td>${r.arm}</td><td>${r.greg}</td><td>${r.task_done}</td><td>${esc(JSON.stringify(r.judges))}</td></tr>`).join('')+'</table>'}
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
            return self.send(200, json.dumps(ITEMS))  # items.json holds no arm/model/judge labels
        if self.path == "/api/verdicts":
            return self.send(200, json.dumps(verdicts()))
        if self.path == "/api/key":
            v = verdicts()
            if not ac_complete(v):
                return self.send(200, json.dumps({"error": "Finish parts A and C first (part B can be partial)."}))
            return self.send(200, json.dumps(summary(v)))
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
    ap.add_argument("--port", type=int, default=8769)
    ap.add_argument("--no-open", action="store_true")
    a = ap.parse_args()
    url = f"http://127.0.0.1:{a.port}"
    print(f"Hard-tier review: {len(ITEMS)} items. Open {url}  (Ctrl-C to stop). Verdicts -> {VFILE.relative_to(ROOT)}")
    if not a.no_open:
        threading.Timer(0.5, webbrowser.open, [url]).start()
    ThreadingHTTPServer(("127.0.0.1", a.port), H).serve_forever()


if __name__ == "__main__":
    main()
