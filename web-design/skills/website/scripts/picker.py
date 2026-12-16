#!/usr/bin/env python3
"""
Inspiration picker: a local page with candidate images where the person
clicks what they like and what they don't; their picks come back as JSON.

  python3 picker.py candidates.json [--out picks.json] [--port 8765] [--lang sr|en]

candidates.json - a list of objects:
  {"id": "a1", "url": "https://..."  or  "path": "/abs/or/relative/file.jpg",
   "direction": "Emerald quiet luxury", "source": "pinterest", "note": "hotel lobby"}

Click an image once = like (gold), twice = don't like (red), three times = clear.
"Send" writes picks.json (likes, dislikes, comment per image, general comment)
and the server stops. Claude then reads picks.json.
"""
import argparse, html, json, mimetypes, os, sys, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

T = {
    "en": {"title": "Pick your inspiration", "sub": "Click once = I like it · twice = not for me · three times = clear",
           "send": "Send my picks", "sent": "Sent. You can close this tab and go back to the chat.",
           "general": "Anything else you want to say about the look? (optional)", "note": "comment (optional)",
           "like": "like", "no": "no"},
    "sr": {"title": "Izaberi inspiraciju", "sub": "Klik jednom = sviđa mi se · dva puta = ne sviđa mi se · tri puta = poništi",
           "send": "Pošalji izbor", "sent": "Poslato. Zatvori ovaj tab i vrati se u chat.",
           "general": "Još nešto o izgledu što želiš da kažeš? (nije obavezno)", "note": "komentar (nije obavezno)",
           "like": "sviđa mi se", "no": "ne"},
}

def page(items, t):
    cards = []
    for i, it in enumerate(items):
        src = it.get("url") or f"/f/{i}"
        cap = " · ".join(x for x in (it.get("direction"), it.get("note")) if x)
        cards.append(f'''<div class="c" data-i="{i}"><img src="{html.escape(src)}" loading="lazy" referrerpolicy="no-referrer" onerror="this.closest('.c').remove()">
<span class="b"></span><div class="cap">{html.escape(cap)}</div><input placeholder="{t['note']}"></div>''')
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title>
<style>
body{{margin:0;background:#0d0d0d;color:#eee;font:15px/1.5 -apple-system,Segoe UI,sans-serif}}
header{{position:sticky;top:0;z-index:5;background:rgba(13,13,13,.92);backdrop-filter:blur(8px);padding:18px 28px;display:flex;gap:20px;align-items:center;border-bottom:1px solid #222}}
h1{{margin:0;font-size:22px;font-weight:600}} header p{{margin:0;color:#999;font-size:13px;flex:1}}
#n{{color:#e6cf98;font-size:13px}}
button{{background:#e6cf98;color:#111;border:0;border-radius:8px;padding:11px 18px;font-weight:600;cursor:pointer}}
.g{{columns:4 260px;column-gap:14px;padding:22px 28px}}
.c{{break-inside:avoid;margin:0 0 14px;position:relative;border-radius:10px;overflow:hidden;background:#1a1a1a;cursor:pointer;outline:3px solid transparent;transition:outline-color .15s,opacity .15s}}
.c img{{width:100%;display:block}}
.c.like{{outline-color:#e6cf98}} .c.no{{outline-color:#d0453b;opacity:.45}}
.b{{position:absolute;top:10px;right:10px;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:600;display:none}}
.c.like .b{{display:block;background:#e6cf98;color:#111}} .c.like .b::after{{content:"{t['like']}"}}
.c.no .b{{display:block;background:#d0453b;color:#fff}} .c.no .b::after{{content:"{t['no']}"}}
.cap{{padding:8px 10px 0;font-size:12px;color:#aaa}} .cap:empty{{display:none}}
.c input{{display:none;width:calc(100% - 20px);margin:8px 10px 10px;background:#111;border:1px solid #333;border-radius:6px;color:#eee;padding:6px 8px;font-size:12px}}
.c.like input,.c.no input{{display:block}}
footer{{padding:10px 28px 40px}} textarea{{width:100%;min-height:80px;background:#111;border:1px solid #333;border-radius:8px;color:#eee;padding:10px;font:inherit}}
#done{{display:none;position:fixed;inset:0;background:#0d0d0d;place-items:center;font-size:20px;z-index:9}}
</style></head><body>
<header><h1>{t['title']}</h1><p>{t['sub']}</p><span id="n"></span><button onclick="send()">{t['send']}</button></header>
<div class="g">{''.join(cards)}</div>
<footer><label>{t['general']}</label><textarea id="gen"></textarea><p><button onclick="send()">{t['send']}</button></p></footer>
<div id="done">{t['sent']}</div>
<script>
const S=['','like','no'];
function cnt(){{const l=document.querySelectorAll('.c.like').length,n=document.querySelectorAll('.c.no').length;document.getElementById('n').textContent=`♥ ${{l}} · ✕ ${{n}}`}}
document.querySelectorAll('.c').forEach(c=>c.addEventListener('click',e=>{{if(e.target.tagName==='INPUT')return;
 const k=S.indexOf(c.classList.contains('like')?'like':c.classList.contains('no')?'no':'');c.classList.remove('like','no');const nx=S[(k+1)%3];if(nx)c.classList.add(nx);cnt()}}));
cnt();
async function send(){{const r={{likes:[],dislikes:[],general:document.getElementById('gen').value}};
 document.querySelectorAll('.c').forEach(c=>{{const o={{i:+c.dataset.i,comment:c.querySelector('input').value}};if(c.classList.contains('like'))r.likes.push(o);if(c.classList.contains('no'))r.dislikes.push(o)}});
 await fetch('/save',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(r)}});
 document.getElementById('done').style.display='grid'}}
</script></body></html>'''

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates"); ap.add_argument("--out", default="picks.json")
    ap.add_argument("--port", type=int, default=8765); ap.add_argument("--lang", default="en", choices=list(T))
    a = ap.parse_args()
    base = os.path.dirname(os.path.abspath(a.candidates))
    items = json.load(open(a.candidates, encoding="utf-8"))
    body = page(items, T[a.lang]).encode()

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x): pass
        def do_GET(self):
            if self.path.startswith("/f/"):
                try:
                    it = items[int(self.path[3:])]
                    p = it["path"] if os.path.isabs(it["path"]) else os.path.join(base, it["path"])
                    data = open(p, "rb").read()
                except Exception:
                    self.send_error(404); return
                self.send_response(200); self.send_header("Content-Type", mimetypes.guess_type(p)[0] or "image/jpeg")
                self.end_headers(); self.wfile.write(data); return
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers(); self.wfile.write(body)
        def do_POST(self):
            r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            for k in ("likes", "dislikes"):
                for o in r[k]: o.update({x: items[o["i"]].get(x) for x in ("id", "url", "path", "direction", "source", "note")})
            json.dump(r, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
            print(f"saved {a.out}: {len(r['likes'])} likes, {len(r['dislikes'])} dislikes", flush=True)
            threading.Thread(target=srv.shutdown).start()

    srv = ThreadingHTTPServer(("127.0.0.1", a.port), H)
    url = f"http://127.0.0.1:{a.port}/"
    print("picker open at", url, flush=True)
    try: webbrowser.open(url)
    except Exception: pass
    srv.serve_forever()

if __name__ == "__main__":
    main()
