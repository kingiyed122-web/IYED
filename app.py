from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import secrets, datetime, json, os, urllib.request, time

DB_FILE = "db.json"

def load_db():
    today = str(datetime.date.today())
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                d = json.load(f)
                if d.get("date") != today:
                    d["date"] = today
                    d["count"] = 0
                return d
        except:
            pass
    return {"date": today, "count": 0, "keys": list(), "logs": list()}

def save_db(db):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, indent=2)

def get_dev(ua):
    for k in ("Android", "iPhone", "Windows", "Linux"):
        if k in ua:
            return k
    return "Other"

def log_event(ip, ua, act, st):
    db = load_db()
    now = datetime.datetime.now().strftime("%H:%M:%S")
    db["logs"].insert(0, {"t": now, "ip": str(ip), "d": get_dev(ua), "a": act, "s": st})
    db["logs"] = db["logs"][:25]
    save_db(db)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma,sans-serif}body{background:#0f172a;color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.card{background:#1e293b;border:1px solid #334155;border-radius:16px;padding:22px;width:100%;max-width:500px;box-shadow:0 10px 30px rgba(0,0,0,.5)}.badge{display:inline-block;background:rgba(56,189,248,.15);color:#38bdf8;padding:4px 12px;border-radius:20px;font-size:12px;margin-bottom:10px}h1{font-size:20px;margin-bottom:8px}h2{font-size:15px;margin:16px 0 8px;color:#38bdf8;border-bottom:1px solid #334155;padding-bottom:5px}p{color:#94a3b8;font-size:13px;margin-bottom:12px}input{width:100%;padding:11px;border-radius:8px;border:1px solid #334155;background:#0f172a;color:#fff;font-size:14px;margin-bottom:10px}.btn{width:100%;padding:11px;border:none;border-radius:8px;background:#0284c7;color:#fff;font-size:14px;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none}.btn-g{background:#334155;margin-top:8px}.btn-sm{padding:5px 10px;font-size:12px;border-radius:6px;border:none;cursor:pointer;font-weight:bold;color:#fff}.alert{padding:10px;border-radius:8px;font-size:13px;text-align:center;margin-top:10px;background:rgba(239,68,68,.2);color:#f87171}.krow{display:flex;justify-content:space-between;align-items:center;background:#0f172a;border:1px solid #334155;padding:8px 12px;border-radius:8px;margin-bottom:6px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:15px 0}.box{background:#0f172a;padding:14px;border-radius:10px;text-align:center;border:1px solid #334155}.val{font-size:22px;font-weight:bold;color:#38bdf8;margin-top:4px}.lrow{display:flex;justify-content:space-between;font-size:11px;padding:7px 4px;border-bottom:1px solid #334155}"

JS = "<script>function cp(t,b){let e=document.createElement('textarea');e.value=t;document.body.appendChild(e);e.select();document.execCommand('copy');document.body.removeChild(e);b.innerText='✅ تم';b.style.background='#22c55e';setTimeout(()=>{b.innerText='نسخ';b.style.background='#0ea5e9'},1500)}</script>"

def wrap(t, b):
    return f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{t}</title><style>{CSS}</style>{JS}</head><body>{b}</body></html>"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/guest":
            self.send(wrap("الزوار", "<div class='card' style='max-width:400px'><span class='badge'>🔑 دخول الزوار</span><h1>أدخل مفتاح الوصول</h1><form method='POST' action='/guest'><input name='k' placeholder='IYED-XXXX-XXXX' required><button class='btn'>دخول</button></form><a href='/' class='btn btn-g'>رجوع</a></div>"))
        elif self.path.startswith("/real_test"):
            try:
                ping_url = "https://" + "1.1.1.1"
                dl_url = "https://" + "://cloudflare.com" + "__down?bytes=2000000"
                t0 = time.time()
                urllib.request.urlopen(ping_url, timeout=5)
                ping = round((time.time() - t0) * 1000)
                t1 = time.time()
                data = urllib.request.urlopen(dl_url, timeout=10).read()
                mbps = round((len(data) * 8 / (time.time() - t1)) / 1e6, 2)
                res = json.dumps({"ok": True, "ping": ping, "mbps": mbps})
            except Exception as e:
                res = json.dumps({"ok": False, "err": str(e)})
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            self.wfile.write(res.encode())
        else:
            self.send(wrap("الدخول", "<div class='card' style='max-width:400px'><span class='badge'>● بوابة الدخول</span><h1>مرحباً بك</h1><form method='POST' action='/'><input name='u' placeholder='اسم المستخدم' required><input type='password' name='p' placeholder='كلمة المرور' required><button class='btn'>دخول كـ Admin</button></form><a href='/guest' class='btn btn-g'>دخول كمستخدم عادي</a></div>"))

    def do_POST(self):
        ip = self.headers.get('CF-Connecting-IP', self.headers.get('X-Forwarded-For', self.client_address[0]))
        ua = self.headers.get('User-Agent', 'Unknown')
        d = parse_qs(self.rfile.read(int(self.headers.get('Content-Length', 0))).decode())
        db = load_db()

        if self.path == "/":
            u = "".join(d.get("u", list()))
            p = "".join(d.get("p", list()))
            if u == "admin" and p == "iyed top":
                log_event(ip, ua, "دخول مدير", "✅")
                self.admin_view()
            else:
                log_event(ip, ua, f"فشل ({u})", "❌")
                self.send(wrap("الدخول", "<div class='card' style='max-width:400px'><span class='badge'>● بوابة الدخول</span><h1>مرحباً بك</h1><form method='POST' action='/'><input name='u' placeholder='اسم المستخدم' required><input type='password' name='p' placeholder='كلمة المرور' required><button class='btn'>دخول كـ Admin</button></form><a href='/guest' class='btn btn-g'>دخول كمستخدم عادي</a><div class='alert'>بيانات خاطئة!</div></div>"))

        elif self.path == "/gen":
            if db["count"] < 100:
                k = "IYED-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper()
                db["keys"].insert(0, k)
                db["count"] += 1
                save_db(db)
                log_event(ip, ua, f"توليد {k}", "🔑")
            self.admin_view()

        elif self.path == "/del":
            k = "".join(d.get("k", list()))
            if k in db["keys"]:
                db["keys"].remove(k)
                save_db(db)
                log_event(ip, ua, f"حذف {k}", "🗑️")
            self.admin_view()

        elif self.path == "/guest":
            k = "".join(d.get("k", list())).strip()
            if k in db["keys"]:
                log_event(ip, ua, f"دخول بمفتاح {k}", "🟢")
                b = "<div class='card' style='max-width:420px;text-align:center'><span class='badge'>🌐 فحص الإنترنت الحقيقي</span><h1>قياس سرعة النت والـ Ping</h1><div class='grid'><div class='box'><div>الـ Ping الفعلي</div><div class='val' id='ping'>-- ms</div></div><div class='box'><div>سرعة التحميل</div><div class='val' id='spd'>-- Mbps</div></div></div><div id='st' style='font-size:13px;color:#facc15;margin-bottom:12px'>اضغط لبدء الفحص الحقيقي</div><button onclick='run()' class='btn' id='btn'>بدء الفحص</button><a href='/' class='btn btn-g'>خروج</a></div><script>async function run(){const b=document.getElementById('btn'),s=document.getElementById('st');b.disabled=true;s.innerText='جاري الاتصال بسيرفرات الإنترنت...';try{const r=await fetch('/real_test');const j=await r.json();if(j.ok){document.getElementById('ping').innerText=j.ping+' ms';document.getElementById('spd').innerText=j.mbps+' Mbps';s.innerText='تم القياس الحقيقي بنجاح! ✅'}else{s.innerText='خطأ في الاتصال'}}catch(e){s.innerText='فشل الفحص'}b.disabled=false}</script>"
                self.send(wrap("فحص السرعة", b))
            else:
                log_event(ip, ua, f"مفتاح خاطئ ({k})", "⛔")
                self.send(wrap("الزوار", "<div class='card' style='max-width:400px'><span class='badge'>🔑 دخول الزوار</span><h1>أدخل مفتاح الوصول</h1><form method='POST' action='/guest'><input name='k' placeholder='IYED-XXXX-XXXX' required><button class='btn'>دخول</button></form><a href='/' class='btn btn-g'>رجوع</a><div class='alert'>المفتاح غير صحيح!</div></div>"))

    def admin_view(self):
        db = load_db()
        rem = 100 - db["count"]
        k_html = "".join([f"<div class='krow'><span style='font-family:monospace;color:#38bdf8'>{k}</span><div style='display:flex;gap:5px'><button type='button' class='btn-sm' style='background:#0ea5e9' onclick=\"cp('{k}',this)\">نسخ</button><form method='POST' action='/del' style='margin:0'><input type='hidden' name='k' value='{k}'><button class='btn-sm' style='background:#ef4444'>حذف</button></form></div></div>" for k in db["keys"][:15]]) or "<p>لا توجد مفاتيح</p>"
        l_html = "".join([f"<div class='lrow'><span>{l['t']} | {l['ip']} ({l['d']})</span><span>{l['a']} {l['s']}</span></div>" for l in db["logs"][:12]]) or "<p>لا توجد سجلات</p>"
        b = f"<div class='card'><span class='badge'>🛡️ لوحة الإدارة</span><h1>أهلاً بك يا Admin</h1><h2>🔑 مولد المفاتيح ({db['count']}/100 اليوم)</h2><p>المتبقي لليوم: <b>{rem}</b> مفتاح</p><form method='POST' action='/gen'><button class='btn'>+ توليد مفتاح جديد</button></form><div style='margin-top:10px'>{k_html}</div><h2>📋 سجل الدخول والـ IP</h2><div>{l_html}</div><a href='/' class='btn btn-g' style='margin-top:15px'>تسجيل خروج</a></div>"
        self.send(wrap("الإدارة", b))

    def send(self, c):
        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(c.encode())

    def log_message(self, f, *a):
        pass

port = int(os.environ.get("PORT", 8080))
print(f"Server Ready on port {port}")
HTTPServer(("0.0.0.0", port), Handler).serve_forever()
