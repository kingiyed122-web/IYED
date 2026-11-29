from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import secrets, datetime, json, os

DB = "db.json"
def load():
    d = str(datetime.date.today())
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            if x.get("d") != d: x["d"], x["c"] = d, 0
            return x
        except Exception: pass
    return {"d": d, "c": 0, "k": [], "l": []}

def save(x): json.dump(x, open(DB, "w", encoding="utf-8"))
def log(ip, ua, a, s):
    x = load()
    dev = next((k for k in ("Android","iPhone","Windows","Linux") if k in ua), "Other")
    x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": str(ip), "d": dev, "a": a, "s": s})
    x["l"] = x["l"][:20]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma}body{background:#0f172a;color:#fff;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:22px;width:100%;max-width:480px}input{width:100%;padding:11px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff;margin:8px 0}.b{width:100%;padding:11px;border:none;border-radius:8px;background:#0284c7;color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px}.g{background:#334155}.row{display:flex;justify-content:space-between;align-items:center;background:#0f172a;padding:8px;border-radius:8px;margin:5px 0;font-size:12px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:15px 0}.box{background:#0f172a;padding:14px;border-radius:10px;text-align:center}.v{font-size:22px;font-weight:bold;color:#38bdf8}"
JS = "<script>function cp(t,b){navigator.clipboard.writeText(t);b.innerText='✅';setTimeout(()=>b.innerText='نسخ',1200)}</script>"
wrap = lambda t, b: f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{t}</title><style>{CSS}</style>{JS}</head><body>{b}</body></html>"

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/guest":
            self.send(wrap("الزوار", "<div class='c'><h3>🔑 أدخل المفتاح</h3><form method='POST' action='/guest'><input name='k' placeholder='IYED-XXXX-XXXX' required><button class='b'>دخول</button></form><a href='/' class='b g'>رجوع</a></div>"))
        elif self.path.startswith("/ping"):
            self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"):
            self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            self.send(wrap("الدخول", "<div class='c'><h3>● بوابة الدخول</h3><form method='POST' action='/'><input name='u' placeholder='اسم المستخدم' required><input type='password' name='p' placeholder='كلمة المرور' required><button class='b'>دخول Admin</button></form><a href='/guest' class='b g'>دخول كمستخدم عادي</a></div>"))

    def do_POST(self):
        ip = self.headers.get('CF-Connecting-IP', self.headers.get('X-Forwarded-For', self.client_address[0]))
        ua = self.headers.get('User-Agent', '')
        d = parse_qs(self.rfile.read(int(self.headers.get('Content-Length',0))).decode())
        x = load()
        if self.path == "/":
            u, p = "".join(d.get("u",[])), "".join(d.get("p",[]))
            if u == "admin" and p == "iyed top": log(ip,ua,"دخول مدير","✅"); self.adm()
            else: log(ip,ua,f"فشل ({u})","❌"); self.send(wrap("خطأ","<div class='c'><p style='color:#f87171'>بيانات خاطئة!</p><a href='/' class='b'>رجوع</a></div>"))
        elif self.path == "/gen":
            if x["c"] < 100:
                k = "IYED-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper()
                x["k"].insert(0, k); x["c"] += 1; save(x); log(ip,ua,f"توليد {k}","🔑")
            self.adm()
        elif self.path == "/del":
            k = "".join(d.get("k",[]))
            if k in x["k"]: x["k"].remove(k); save(x); log(ip,ua,f"حذف {k}","🗑️")
            self.adm()
        elif self.path == "/guest":
            k = "".join(d.get("k",[])).strip()
            if k in x["k"]:
                log(ip,ua,f"دخول {k}","🟢")
                b = "<div class='c' style='text-align:center'><h3>⚡ فحص سرعة النت والـ Ping</h3><div class='grid'><div class='box'><div>Ping</div><div class='v' id='p'>--</div></div><div class='box'><div>التحميل</div><div class='v' id='s'>--</div></div></div><div id='st' style='color:#facc15;margin-bottom:10px'>جاهز</div><button onclick='run()' class='b' id='btn'>بدء الفحص</button><a href='/' class='b g'>خروج</a></div><script>async function run(){const b=document.getElementById('btn'),st=document.getElementById('st');b.disabled=true;st.innerText='جاري القياس...';let p=0;for(let i=0;i<3;i++){let t=performance.now();await fetch('/ping?t='+Date.now());p+=performance.now()-t}document.getElementById('p').innerText=Math.round(p/3)+' ms';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),sec=(performance.now()-t1)/1000;document.getElementById('s').innerText=((bl.size*8/sec)/1e6).toFixed(2)+' Mbps';st.innerText='تم الفحص بنجاح ✅';b.disabled=false}</script>"
                self.send(wrap("السرعة", b))
            else:
                log(ip,ua,f"مفتاح خاطئ","⛔"); self.send(wrap("خطأ","<div class='c'><p style='color:#f87171'>المفتاح غير صحيح!</p><a href='/guest' class='b'>رجوع</a></div>"))

    def adm(self):
        x = load()
        ks = "".join([f"<div class='row'><span>{k}</span><div><button onclick=\"cp('{k}',this)\" style='padding:4px 8px;background:#0ea5e9;border:none;color:#fff;border-radius:4px'>نسخ</button> <form method='POST' action='/del' style='display:inline'><input type='hidden' name='k' value='{k}'><button style='padding:4px 8px;background:#ef4444;border:none;color:#fff;border-radius:4px'>حذف</button></form></div></div>" for k in x["k"][:15]])
        ls = "".join([f"<div class='row'><span>{l['t']} | {l['ip']} ({l['d']})</span><span>{l['a']} {l['s']}</span></div>" for l in x["l"][:10]])
        self.send(wrap("الإدارة", f"<div class='c'><h3>🛡️ لوحة الإدارة ({x['c']}/100)</h3><form method='POST' action='/gen'><button class='b'>+ توليد مفتاح</button></form>{ks}<h4 style='margin-top:15px'>📋 السجل</h4>{ls}<a href='/' class='b g'>خروج</a></div>"))

    def send(self, c): self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
