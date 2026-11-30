from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import secrets, datetime, json, os, urllib.request, re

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

def get_dev(ua):
    if "iPhone" in ua: return "Apple iPhone"
    if "Windows" in ua: return "Windows PC"
    m = re.search(r'\(([^)]+)\)', ua)
    if m and "Android" in ua:
        p = [i.strip() for i in m.group(1).split(';')]
        md = p[-1] if len(p) > 2 else ""
        if md and md != "K": return f"{next((i for i in p if 'Android' in i), 'Android')} ({md})"
        return "Android (جاري كشف الموديل...)"
    return "جهاز غير معروف"

def log(ip, ua, a, s, custom_dev=""):
    x = load()
    dev = custom_dev if custom_dev else get_dev(ua)
    x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev, "a": a, "s": s})
    x["l"] = x["l"][:20]; save(x)

def get_geo(ip):
    try:
        req = urllib.request.Request(f"http://ip-api.com{ip}?fields=isp,country", headers={"User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=3).read().decode())
        if d.get("isp"): return f"{d['isp']} ({d.get('country', '')})"
    except Exception: pass
    return "شبكة الزائر"

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma}body{background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#fff;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(15,23,42,.92);border:1px solid #38bdf8;border-radius:18px;padding:20px;width:100%;max-width:480px}input{width:100%;padding:10px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;margin:6px 0}.b{width:100%;padding:11px;border:none;border-radius:8px;background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:8px}.g{background:#1e293b;border:1px solid #334155;margin-top:0;margin-bottom:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.box{background:#090d16;padding:10px;border-radius:10px;text-align:center;border:1px solid #1e293b}.v{font-size:18px;font-weight:bold;color:#38bdf8}.row{display:flex;justify-content:space-between;align-items:center;background:#090d16;padding:8px 10px;border-radius:8px;margin:5px 0;font-size:12px;border:1px solid #1e293b}.tabs{display:flex;gap:6px;margin-bottom:12px}.tab{flex:1;padding:7px;text-align:center;background:#090d16;border-radius:8px;color:#94a3b8;text-decoration:none;font-size:12px;border:1px solid #1e293b}.act{background:rgba(56,189,248,.15);color:#38bdf8;border-color:#38bdf8;font-weight:bold}.diag{background:#090d16;border:1px solid #38bdf8;border-radius:10px;padding:12px;margin-top:8px;font-size:12px;line-height:1.6}"
JS = "\x3cscript\x3efunction cp(t,b){navigator.clipboard.writeText(t);b.innerText='✅';setTimeout(()=>b.innerText='نسخ',1200)}async function detectDev(){if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?u.platformVersion.split('.')[0]:'';let m=u.model||'';let txt='Android '+(v?v+' ':'')+(m?'('+m+')':'');if(document.getElementById('dev_lbl'))document.getElementById('dev_lbl').innerText=txt;if(document.getElementById('hdev'))document.getElementById('hdev').value=txt}catch(e){}}}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
TABS = lambda a: f"\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab {'act' if a==1 else ''}'\x3e⚡ السرعة\x3c/a\x3e\x3ca href='/vip' class='tab {'act' if a==2 else ''}'\x3e💎 VIP\x3c/a\x3e\x3ca href='/login' class='tab {'act' if a==3 else ''}'\x3e🛡️ الإدارة\x3c/a\x3e\x3c/div\x3e"
class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def do_GET(self):
        x, ip, dev = load(), self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        if self.path == "/vip":
            self.send(wrap("VIP", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(2)}\x3ch3\x3e💎 منطقة VIP\x3c/h3\x3e\x3cform method='POST' action='/vip'\x3e\x3cinput name='k' placeholder='IYED-XXXX-XXXX' required\x3e\x3cinput type='hidden' name='dev' id='hdev'\x3e\x3cbutton class='b'\x3eتفعيل\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e", "onload='detectDev()'"))
        elif self.path == "/login":
            self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(3)}\x3ch3\x3e🛡️ دخول المدير\x3c/h3\x3e\x3cform method='POST' action='/login'\x3e\x3cinput name='u' placeholder='المستخدم' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3eدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            lb = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد نتائج بعد\x3c/p\x3e"
            b = f"\x3cdiv class='c'\x3e{TABS(1)}\x3cdiv class='row'\x3e\x3cspan\x3e📱 جهازك:\x3c/span\x3e\x3cb style='color:#4ade80' id='dev_lbl'\x3e{dev}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🌐 IP جهازك:\x3c/span\x3e\x3cb style='color:#38bdf8'\x3e{ip}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🏢 المزود:\x3c/span\x3e\x3cb style='color:#c084fc'\x3e{get_geo(ip)}\x3c/b\x3e\x3c/div\x3e\x3cdiv id='ad' class='diag'\x3e⏳ جاري فحص استقرار خط جهازك...\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 قياس التحميل والرفع\x3c/button\x3e\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:10px'\x3e\x3cinput name='n' placeholder='اسمك للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ نتيجتي\x3c/button\x3e\x3c/form\x3e\x3ch4 style='margin:12px 0 6px;color:#c084fc'\x3e🏆 لوحة الشرف\x3c/h4\x3e{lb}\x3c/div\x3e\x3cscript\x3easync function auto(){{detectDev();let ps=Array();for(let i=0;i<5;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/5),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avg+' ms';document.getElementById('j').innerText=jit+' ms';document.getElementById('ad').innerHTML=jit>45?'⚠️ تذبذب عالي ('+jit+'ms): إشارة الواي فاي غير مستقرة.':(avg>180?'⚠️ استجابة بطيئة ('+avg+'ms) من مزود الخدمة.':'✅ خطك مستقر تماماً ('+avg+'ms)!')}}async function run(){{const b=document.getElementById('btn');b.disabled=true;b.innerText='⏳ قياس التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),dl=((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2);document.getElementById('dl').innerText=dl+' Mbps';b.innerText='⏳ قياس الرفع...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});document.getElementById('ul').innerText=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2)+' Mbps';document.getElementById('hdl').value=dl;document.getElementById('hp').value=parseInt(document.getElementById('p').innerText);document.getElementById('sf').style.display='block';b.disabled=false;b.innerText='🔄 إعادة القياس'}}\x3c/script\x3e"
            self.send(wrap("مختبر إياد", b, "onload='auto()'"))

    def do_POST(self):
        ip, ua = self.vip_ip(), self.headers.get('User-Agent', '')
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load()
        if self.path == "/score":
            n, dl, p = "".join(d.get("n",list())).strip()[:15], float("".join(d.get("dl",["0"]))), int("".join(d.get("p",["0"])))
            if n and dl > 0: x["lb"] = sorted(x["lb"] + [{"n": n, "dl": dl, "p": p}], key=lambda i: i["dl"], reverse=True)[:10]; save(x); log(ip, ua, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/login":
            u, p = "".join(d.get("u",list())), "".join(d.get("p",list()))
            if u == "admin" and p == "iyed top": log(ip, ua, "دخول مدير", "✅"); self.adm()
            else: log(ip, ua, "فشل دخول", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3cp style='color:#f87171'\x3eبيانات خاطئة!\x3c/p\x3e\x3c/div\x3e"))
        elif self.path == "/gen":
            if x["c"] < 100: k = "IYED-" + secrets.token_hex(2).upper() + "-" + secrets.token_hex(2).upper(); x["k"].insert(0, k); x["c"] += 1; save(x); log(ip, ua, f"توليد {k}", "🔑")
            self.adm()
        elif self.path == "/del":
            k = "".join(d.get("k",list()))
            if k in x["k"]: x["k"].remove(k); save(x); log(ip, ua, f"حذف {k}", "🗑️")
            self.adm()
        elif self.path == "/vip":
            k = "".join(d.get("k",list())).strip()
            cdev = "".join(d.get("dev",list())).strip() or get_dev(ua)
            if k in x["k"]:
                log(ip, ua, f"VIP ({k})", "💎", cdev); pw = secrets.token_urlsafe(12)
                vb = f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 العودة للرئيسية\x3c/a\x3e\x3ch3\x3e💎 غرفة VIP\x3c/h3\x3e\x3cdiv class='row'\x3e\x3cspan\x3e📱 جهازك:\x3c/span\x3e\x3cb style='color:#4ade80'\x3e{cdev}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🌐 IP جهازك:\x3c/span\x3e\x3cb style='color:#38bdf8'\x3e{ip}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🔐 باسورد قوي:\x3c/span\x3e\x3cb\x3e{pw}\x3c/b\x3e\x3cbutton onclick=\"cp('{pw}',this)\" style='padding:3px 8px;background:#0ea5e9;border:none;color:#fff;border-radius:4px'\x3eنسخ\x3c/button\x3e\x3c/div\x3e\x3ch3 style='margin-top:12px'\x3e🩺 طبيب الشبكة\x3c/h3\x3e\x3cbutton onclick='fix()' class='b' id='fb'\x3e🛠️ فحص المشاكل وإصلاح المسار\x3c/button\x3e\x3cdiv id='dg' class='diag' style='display:none'\x3e\x3c/div\x3e\x3c/div\x3e\x3cscript\x3easync function fix(){{const btn=document.getElementById('fb'),box=document.getElementById('dg');btn.disabled=true;box.style.display='block';box.innerHTML='⏳ فحص 10 حزم وتصفية الكاش...';if('caches' in window){{const ns=await caches.keys();for(let n of ns)await caches.delete(n)}}let ps=Array();for(let i=0;i<10;i++){{let t=performance.now();await fetch('/ping?c='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/10),jit=Math.round(Math.max(...ps)-Math.min(...ps)),loss=ps.filter(x=>x>avg*2).length;box.innerHTML='\x3cb\x3e📊 البينق: '+avg+'ms | التذبذب: '+jit+'ms | فقدان: '+loss+'/10\x3c/b\x3e\x3cbr\x3e'+(loss>0||jit>40?'⚠️ السبب: تذبذب/فقدان حزم بسبب ضعف الواي فاي. تم مسح الكاش؛ فعّل وضع الطيران 5 ثوانٍ لتجديد الإشارة.':(avg>180?'⚠️ السبب: بطء من مزود الخدمة. يُنصح بتغيير DNS إلى 1.1.1.1.':'✅ اتصالك سليم ومستقر 100%!'));btn.disabled=false}}\x3c/script\x3e"
                self.send(wrap("VIP", vb))
            else: log(ip, ua, "VIP خاطئ", "⛔", cdev); self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3cp style='color:#f87171'\x3eالمفتاح غير صحيح!\x3c/p\x3e\x3c/div\x3e"))

    def adm(self):
        x = load()
        ks = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e{k}\x3c/span\x3e\x3cdiv\x3e\x3cbutton onclick=\"cp('{k}',this)\" style='padding:3px 7px;background:#0ea5e9;border:none;color:#fff;border-radius:4px'\x3eنسخ\x3c/button\x3e \x3cform method='POST' action='/del' style='display:inline'\x3e\x3cinput type='hidden' name='k' value='{k}'\x3e\x3cbutton style='padding:3px 7px;background:#ef4444;border:none;color:#fff;border-radius:4px'\x3eحذف\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e" for k in x["k"][:15]])
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e{l['t']} | {l['ip']}\x3cbr\x3e\x3csmall style='color:#38bdf8'\x3e{l['d']}\x3c/small\x3e\x3c/span\x3e\x3cspan\x3e{l['a']} {l['s']}\x3c/span\x3e\x3c/div\x3e" for l in x["l"][:10]])
        self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3\x3e🛡️ الإدارة ({x['c']}/100)\x3c/h3\x3e\x3cform method='POST' action='/gen'\x3e\x3cbutton class='b'\x3e+ توليد مفتاح VIP\x3c/button\x3e\x3c/form\x3e{ks}\x3ch3\x3e📋 السجل\x3c/h3\x3e{ls}\x3c/div\x3e"))

    def send(self, c): self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
