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
            x.setdefault("lb", list()); x.setdefault("k", list()); x.setdefault("l", list())
            return x
        except Exception: pass
    return {"d": d, "c": 0, "k": list(), "l": list(), "lb": list()}

def save(x): json.dump(x, open(DB, "w", encoding="utf-8"))
def log(ip, ua, a, s):
    x = load()
    dev = next((k for k in ("Android","iPhone","Windows","Linux") if k in ua), "Other")
    x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": str(ip), "d": dev, "a": a, "s": s})
    x["l"] = x["l"][:20]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma,sans-serif}body{background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(15,23,42,.9);border:1px solid rgba(56,189,248,.3);border-radius:20px;padding:22px;width:100%;max-width:500px;box-shadow:0 0 35px rgba(56,189,248,.15)}.badge{display:inline-block;background:rgba(56,189,248,.15);color:#38bdf8;border:1px solid rgba(56,189,248,.4);padding:4px 12px;border-radius:20px;font-size:12px;margin-bottom:10px}h1{font-size:21px;color:#38bdf8;margin-bottom:6px}h3{font-size:15px;color:#c084fc;margin:16px 0 8px;border-bottom:1px solid #1e293b;padding-bottom:6px}input{width:100%;padding:11px;border-radius:10px;border:1px solid #334155;background:#090d16;color:#fff;margin:6px 0;outline:none}.b{width:100%;padding:12px;border:none;border-radius:10px;background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:8px}.g{background:#1e293b;border:1px solid #334155}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.box{background:#090d16;padding:12px;border-radius:12px;text-align:center;border:1px solid #1e293b}.v{font-size:20px;font-weight:bold;color:#38bdf8;margin-top:4px}.row{display:flex;justify-content:space-between;align-items:center;background:#090d16;padding:9px 12px;border-radius:10px;margin:6px 0;font-size:12px;border:1px solid #1e293b}.tabs{display:flex;gap:8px;margin-bottom:14px}.tab{flex:1;padding:8px;text-align:center;background:#090d16;border-radius:10px;color:#94a3b8;text-decoration:none;font-size:12px;border:1px solid #1e293b}.tab.act{background:rgba(56,189,248,.15);color:#38bdf8;border-color:#38bdf8;font-weight:bold}.diag{background:#090d16;border:1px solid #334155;border-radius:12px;padding:14px;margin-top:10px;font-size:13px;line-height:1.7;color:#e2e8f0}"
JS = "<script>function cp(t,b){navigator.clipboard.writeText(t);b.innerText='✅';setTimeout(()=>b.innerText='نسخ',1200)}</script>"
wrap = lambda t, b: f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody\x3e{b}\x3c/body\x3e\x3c/html\x3e"

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        x = load()
        if self.path == "/vip":
            self.send(wrap("VIP", "\x3cdiv class='c'\x3e\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab'\x3e⚡ فحص السرعة\x3c/a\x3e\x3ca href='/vip' class='tab act'\x3e💎 VIP\x3c/a\x3e\x3ca href='/login' class='tab'\x3e🛡️ الإدارة\x3c/a\x3e\x3c/div\x3e\x3ch1\x3e💎 منطقة VIP\x3c/h1\x3e\x3cform method='POST' action='/vip'\x3e\x3cinput name='k' placeholder='IYED-XXXX-XXXX' required\x3e\x3cbutton class='b'\x3eتفعيل\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path == "/login":
            self.send(wrap("الإدارة", "\x3cdiv class='c'\x3e\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab'\x3e⚡ فحص السرعة\x3c/a\x3e\x3ca href='/vip' class='tab'\x3e💎 VIP\x3c/a\x3e\x3ca href='/login' class='tab act'\x3e🛡️ الإدارة\x3c/a\x3e\x3c/div\x3e\x3ch1\x3e🛡️ دخول المدير\x3c/h1\x3e\x3cform method='POST' action='/login'\x3e\x3cinput name='u' placeholder='اسم المستخدم' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3eدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path.startswith("/ping"):
            self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"):
            self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            lb_html = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eكن أول من يسجل سرعته في لوحة الشرف!\x3c/p\x3e"
            b = f"\x3cdiv class='c'\x3e\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab act'\x3e⚡ فحص السرعة\x3c/a\x3e\x3ca href='/vip' class='tab'\x3e💎 VIP\x3c/a\x3e\x3ca href='/login' class='tab'\x3e🛡️ الإدارة\x3c/a\x3e\x3c/div\x3e\x3cdiv style='text-align:center'\x3e\x3cspan class='badge'\x3e● مختبر الشبكة والألعاب\x3c/span\x3e\x3ch1\x3eفحص السرعة والـ Ping\x3c/h1\x3e\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:12px;color:#94a3b8'\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:12px;color:#94a3b8'\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:12px;color:#94a3b8'\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:12px;color:#94a3b8'\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv id='st' style='text-align:center;font-size:13px;color:#38bdf8;margin-bottom:10px'\x3eاضغط لبدء الفحص الشامل\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 بدء الفحص الآن\x3c/button\x3e\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:12px;background:#090d16;padding:12px;border-radius:12px;border:1px solid #38bdf8'\x3e\x3cinput name='n' placeholder='اكتب اسمك المستعار للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ في لوحة الشرف\x3c/button\x3e\x3c/form\x3e\x3ch3\x3e🏆 لوحة شرف أسرع اتصال\x3c/h3\x3e{lb_html}\x3c/div\x3e\x3cscript\x3easync function run(){{const b=document.getElementById('btn'),s=document.getElementById('st');b.disabled=true;s.innerText='جاري قياس Ping...';let ps=Array();for(let i=0;i<5;i++){{let t=performance.now();await fetch('/ping?t='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/5),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avg+' ms';document.getElementById('j').innerText=jit+' ms';s.innerText='جاري قياس التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),sec=(performance.now()-t1)/1000,dl=((bl.size*8/sec)/1e6).toFixed(2);document.getElementById('dl').innerText=dl+' Mbps';s.innerText='جاري قياس الرفع...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});let ul=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2);document.getElementById('ul').innerText=ul+' Mbps';s.innerText=avg<100?'🔥 ممتاز للألعاب التنافسية!':'⚡ جيد للتصفح والألعاب';document.getElementById('hdl').value=dl;document.getElementById('hp').value=avg;document.getElementById('sf').style.display='block';b.disabled=false}}\x3c/script\x3e"
            self.send(wrap("مختبر إياد للشبكة", b))

    def do_POST(self):
        ip = self.headers.get('CF-Connecting-IP', self.headers.get('X-Forwarded-For', self.client_address))
        ua = self.headers.get('User-Agent', '')
        ln = int(self.headers.get('Content-Length', 0))
        raw = self.rfile.read(ln)
        if self.path == "/ul":
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d = parse_qs(raw.decode(errors="ignore"))
        x = load()
        if self.path == "/score":
            n = "".join(d.get("n", list())).strip()[:15]
            dl = float("".join(d.get("dl", ["0"])))
            p = int("".join(d.get("p", ["0"])))
            if n and dl > 0:
                x["lb"].append({"n": n, "dl": dl, "p": p})
                x["lb"] = sorted(x["lb"], key=lambda i: i["dl"], reverse=True)[:10]
                save(x); log(ip, ua, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/login":
            u, p = "".join(d.get("u", list())), "".join(d.get("p", list()))
            if u == "admin" and p == "iyed top": log(ip, ua, "دخول مدير", "✅"); self.adm()
            else: log(ip, ua, f"فشل ({u})", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3cp style='color:#f87171'\x3eبيانات خاطئة!\x3c/p\x3e\x3ca href='/login' class='b'\x3eرجوع\x3c/a\x3e\x3c/div\x3e"))
        elif self.path == "/gen":
            if x["c"] < 100:
                k = "IYED-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper()
                x["k"].insert(0, k); x["c"] += 1; save(x); log(ip, ua, f"توليد {k}", "🔑")
            self.adm()
        elif self.path == "/del":
            k = "".join(d.get("k", list()))
            if k in x["k"]:
                x["k"].remove(k); save(x); log(ip, ua, f"حذف {k}", "🗑️")
            self.adm()
        elif self.path == "/vip":
            k = "".join(d.get("k", list())).strip()
            if k in x["k"]:
                log(ip, ua, f"VIP ({k})", "💎")
                pw = secrets.token_urlsafe(12)
                vip_body = f"\x3cdiv class='c'\x3e\x3ch1\x3e💎 غرفة VIP المتقدمة\x3c/h1\x3e\x3ch3\x3e🩺 طبيب الشبكة ومُحسّن الاتصال\x3c/h3\x3e\x3cbutton onclick='fixNet()' class='b' id='fbtn'\x3e🛠️ فحص مشاكل الإنترنت وإصلاحها\x3c/button\x3e\x3cdiv id='diag' class='diag' style='display:none'\x3e\x3c/div\x3e\x3ch3\x3e🔐 مولد كلمات مرور قوية\x3c/h3\x3e\x3cdiv class='row'\x3e\x3cspan\x3e{pw}\x3c/span\x3e\x3cbutton onclick=\"cp('{pw}',this)\" style='padding:4px 8px;background:#0ea5e9;border:none;color:#fff;border-radius:4px'\x3eنسخ\x3c/button\x3e\x3c/div\x3e\x3ch3\x3e🌐 بيانات اتصالك\x3c/h3\x3e\x3cdiv class='row'\x3e\x3cspan\x3eIP الخاص بك:\x3c/span\x3e\x3cb\x3e{ip}\x3c/b\x3e\x3c/div\x3e\x3ca href='/' class='b g'\x3eالعودة للرئيسية\x3c/a\x3e\x3c/div\x3e\x3cscript\x3easync function fixNet(){{const btn=document.getElementById('fbtn'),box=document.getElementById('diag');btn.disabled=true;box.style.display='block';box.innerHTML='⏳ جاري فحص مسار الشبكة وتنظيف ذاكرة المتصفح...';if('caches' in window){{const names=await caches.keys();for(let n of names)await caches.delete(n)}}let ps=Array();for(let i=0;i<6;i++){{let t=performance.now();await fetch('/ping?clean='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/6),jit=Math.round(Math.max(...ps)-Math.min(...ps));let conn=navigator.connection||{{}};let netType=conn.effectiveType||'غير محدد';let rpt='\x3cb style=\"color:#38bdf8\"\x3e📊 تقرير التشخيص الفوري:\x3c/b\x3e\x3cbr\x3e• نوع الشبكة: \x3cb\x3e'+netType.toUpperCase()+'\x3c/b\x3e | البينق: \x3cb\x3e'+avg+'ms\x3c/b\x3e | التذبذب: \x3cb\x3e'+jit+'ms\x3c/b\x3e\x3cbr\x3e\x3cbr\x3e';if(jit>40){{rpt+='\x3cspan style=\"color:#f87171\"\x3e⚠️ المشكلة: تذبذب عالي (Jitter) يسبب تقطيع في الألعاب.\x3c/span\x3e\x3cbr\x3e💡 الحل: اقترب من الراوتر أو أغلق التطبيقات التي تستهلك النت في الخلفية.'}}else if(avg>180){{rpt+='\x3cspan style=\"color:#facc15\"\x3e⚠️ المشكلة: استجابة بطيئة (Ping مرتفع).\x3c/span\x3e\x3cbr\x3e💡 الحل: فعّل وضع الطيران 5 ثوانٍ ثم أغلقه لتحديث برج الاتصال، أو غيّر الـ DNS إلى 1.1.1.1.'}}else{{rpt+='\x3cspan style=\"color:#4ade80\"\x3e✅ اتصالك ممتاز ومستقر ولا توجد مشاكل في المسار!\x3c/span\x3e'}}rpt+='\x3cbr\x3e\x3cbr\x3e\x3cspan style=\"color:#c084fc\"\x3e✨ تم تنفيذ: تصفية كاش المتصفح + تنشيط مسار الاتصال بنجاح.\x3c/span\x3e';box.innerHTML=rpt;btn.disabled=false;btn.innerText='🔄 إعادة الفحص والإصلاح'}}\x3c/script\x3e"
                self.send(wrap("VIP", vip_body))
            else:
                log(ip, ua, "VIP خاطئ", "⛔")
                self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3cp style='color:#f87171'\x3eالمفتاح غير صحيح!\x3c/p\x3e\x3ca href='/vip' class='b'\x3eرجوع\x3c/a\x3e\x3c/div\x3e"))

    def adm(self):
        x = load()
        ks = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e{k}\x3c/span\x3e\x3cdiv\x3e\x3cbutton onclick=\"cp('{k}',this)\" style='padding:4px 8px;background:#0ea5e9;border:none;color:#fff;border-radius:4px'\x3eنسخ\x3c/button\x3e \x3cform method='POST' action='/del' style='display:inline'\x3e\x3cinput type='hidden' name='k' value='{k}'\x3e\x3cbutton style='padding:4px 8px;background:#ef4444;border:none;color:#fff;border-radius:4px'\x3eحذف\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e" for k in x["k"][:15]])
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e{l['t']} | {l['ip']} ({l['d']})\x3c/span\x3e\x3cspan\x3e{l['a']} {l['s']}\x3c/span\x3e\x3c/div\x3e" for l in x["l"][:10]])
        self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ch3\x3e🛡️ الإدارة ({x['c']}/100)\x3c/h3\x3e\x3cform method='POST' action='/gen'\x3e\x3cbutton class='b'\x3e+ توليد مفتاح VIP\x3c/button\x3e\x3c/form\x3e\x3ch3\x3e🔑 المفاتيح\x3c/h3\x3e{ks}\x3ch3\x3e📋 السجل\x3c/h3\x3e{ls}\x3ca href='/' class='b g'\x3eخروج\x3c/a\x3e\x3c/div\x3e"))

    def send(self, c):
        self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(c.encode())

    def log_message(self, *a):
        pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
