from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import datetime, json, os, time, re, urllib.request

DB = "db.json"

def load():
    now = time.time()
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            for k in ("lb", "l", "ban_ip", "ban_dev", "admins"): x.setdefault(k, list())
            x.setdefault("maint", False); x.setdefault("news", "")
            x["l"] = [i for i in x["l"] if now - i.get("ts", now) < 600]
            return x
        except Exception: pass
    return {"lb": list(), "l": list(), "ban_ip": list(), "ban_dev": list(), "admins": list(), "maint": False, "news": ""}

def save(x): json.dump(x, open(DB, "w", encoding="utf-8"))

def get_flag(cc):
    if not cc or len(cc) != 2: return "🌍"
    return "".join(chr(127397 + ord(c)) for c in cc.upper())

def get_country(ip):
    try:
        req = urllib.request.Request(f"http://ip-api.com{ip}?fields=country,countryCode", headers={"User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=2).read().decode())
        if d.get("countryCode"): return f"{get_flag(d['countryCode'])} {d.get('country', '')}"
    except Exception: pass
    return "🌍 دولة غير محددة"

def get_brand(md):
    u = md.upper()
    if "SM-" in u or "SAMSUNG" in u: return "Samsung"
    if "IPHONE" in u or "IPAD" in u: return "Apple"
    if "REDMI" in u or "POCO" in u or "MI " in u or u.startswith(("22", "23", "24", "M2")): return "Xiaomi"
    if "CPH" in u or "OPPO" in u: return "OPPO"
    if "RMX" in u or "REALME" in u: return "Realme"
    if "V2" in u or "VIVO" in u: return "Vivo"
    if "HUAWEI" in u or "ANA-" in u or "ELS-" in u: return "Huawei"
    if "HONOR" in u: return "Honor"
    if "INFINIX" in u or "X6" in u: return "Infinix"
    return "Android"

def get_dev(ua):
    if "iPhone" in ua: return "Apple iPhone"
    if "iPad" in ua: return "Apple iPad"
    if "Windows" in ua: return "Windows PC"
    if "Macintosh" in ua: return "Apple Mac"
    m = re.search(r'\(([^)]+)\)', ua)
    if m and "Android" in ua:
        p = [i.strip() for i in m.group(1).split(';')]
        ver = next((i for i in p if 'Android' in i), 'Android')
        md = p[-1] if len(p) > 2 else ""
        if md and md != "K": return f"{get_brand(md)} | {ver} ({md})"
        return ver
    return "متصفح ويب"

def log(ip, dev, a, s, loc=""):
    x = load()
    now = time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and first.get("a") == a and (now - first.get("ts", 0) < 15):
        if dev and "(" in dev: first["d"] = dev
        if loc: first["loc"] = loc
        first["ts"] = now
    else:
        c_info = loc if loc else get_country(ip)
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M:%S"), "ip": ip, "d": dev, "loc": c_info, "a": a, "s": s})
    x["l"] = x["l"][:30]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma}body{background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#fff;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(15,23,42,.92);border:1px solid #38bdf8;border-radius:18px;padding:20px;width:100%;max-width:500px;box-shadow:0 0 30px rgba(56,189,248,.15)}input,select{width:100%;padding:11px;border-radius:10px;border:1px solid #334155;background:#090d16;color:#fff;margin:6px 0;transition:.3s}input:focus{border-color:#38bdf8;outline:none;box-shadow:0 0 12px rgba(56,189,248,.3)}.b{width:100%;padding:11px;border:none;border-radius:10px;background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:8px;transition:.3s}.b:hover{transform:translateY(-2px);box-shadow:0 5px 15px rgba(124,58,237,.4)}.g{background:#1e293b;border:1px solid #334155;margin-top:0;margin-bottom:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.box{background:#090d16;padding:10px;border-radius:10px;text-align:center;border:1px solid #1e293b}.v{font-size:18px;font-weight:bold;color:#38bdf8}.row{display:flex;justify-content:space-between;align-items:center;background:#090d16;padding:8px 10px;border-radius:8px;margin:5px 0;font-size:12px;border:1px solid #1e293b;gap:6px}.tabs{display:flex;gap:6px;margin-bottom:14px}.tab{flex:1;padding:9px 4px;text-align:center;background:#090d16;border-radius:9px;color:#94a3b8;text-decoration:none;font-size:12px;border:1px solid #1e293b;transition:.3s}.act{background:rgba(56,189,248,.15);color:#38bdf8;border-color:#38bdf8;font-weight:bold}@keyframes pulseGold{0%{box-shadow:0 0 5px rgba(250,204,21,.2)}50%{box-shadow:0 0 18px rgba(250,204,21,.6)}100%{box-shadow:0 0 5px rgba(250,204,21,.2)}}.vip-tab{color:#facc15;border-color:rgba(250,204,21,.5);background:linear-gradient(135deg,rgba(250,204,21,.1),rgba(234,88,12,.1));animation:pulseGold 2.5s infinite}.royal-box{border:1px solid #facc15;box-shadow:0 0 35px rgba(250,204,21,.25);background:linear-gradient(180deg,rgba(30,27,75,.95),rgba(15,23,42,.98))}.royal-btn{background:linear-gradient(90deg,#d97706,#facc15,#d97706);color:#090d16;font-weight:bold;box-shadow:0 4px 15px rgba(250,204,21,.3)}.diag{background:#090d16;border:1px solid #38bdf8;border-radius:10px;padding:12px;margin-top:8px;font-size:12px;line-height:1.6}.sm{padding:5px 8px;border:none;color:#fff;border-radius:5px;font-size:11px;cursor:pointer;font-weight:bold}.news{background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.4);color:#38bdf8;padding:7px 10px;border-radius:8px;font-size:12px;margin-bottom:10px;text-align:center}canvas{width:100%;height:65px;background:#090d16;border-radius:10px;border:1px solid #1e293b;margin-top:8px}"
JS = "\x3cscript\x3easync function detectDev(pg){let txt='',cip='',md='';try{const g=await fetch('https://ipify.org');const j=await g.json();cip=j.ip||''}catch(e){}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,ip:cip})});const res=await r.text();if(res==='RESTRICTED')location.reload()}async function act(op,t,v){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v})});document.getElementById('rf_form').submit()}function drawChart(pts){const cv=document.getElementById('cv');if(!cv)return;const ctx=cv.getContext('2d'),w=cv.width=cv.offsetWidth,h=cv.height=65;ctx.clearRect(0,0,w,h);ctx.strokeStyle='#38bdf8';ctx.lineWidth=2.5;ctx.beginPath();const max=Math.max(...pts,100);pts.forEach((v,i)=>{const x=(i/(pts.length-1||1))*w,y=h-(v/max)*(h-14)-7;if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y)});ctx.stroke()}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
TABS = lambda a: f"\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab {'act' if a==1 else ''}'\x3e⚡ الفحص والتحسين\x3c/a\x3e\x3ca href='/staff' class='tab {'act' if a==2 else ''}'\x3e🛡️ Admin\x3c/a\x3e\x3ca href='/owner' class='tab vip-tab {'act' if a==3 else ''}'\x3e👑 الإدارة\x3c/a\x3e\x3c/div\x3e"

class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load()
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def do_GET(self):
        ua = self.headers.get('User-Agent', '')
        x, ip, dev = load(), self.vip_ip(), get_dev(ua)
        if self.path not in ("/staff", "/owner") and not self.path.startswith(("/ping", "/dl", "/favicon")):
            if self.is_banned(ip, dev):
                self.send(wrap("تنبيه", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444;margin-bottom:10px'\x3e⛔ تم تقييد وصول جهازك\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eتم تقييد وصول هذا الجهاز من قبل الإدارة.\x3c/p\x3e\x3c/div\x3e"))
                return
            if x.get("maint"):
                self.send(wrap("صيانة", f"\x3cdiv class='c' style='text-align:center;border-color:#facc15'\x3e{TABS(1)}\x3ch2 style='color:#facc15;margin:10px 0'\x3e🚧 الموقع في وضع الصيانة\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eنقوم حالياً بتحديث الخوادم، سنعود للعمل خلال دقائق.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/staff":
            self.send(wrap("دخول Admin", f"\x3cdiv class='c'\x3e{TABS(2)}\x3ch3 style='color:#38bdf8'\x3e🛡️ بوابة المشرفين (Admin)\x3c/h3\x3e\x3cform method='POST' action='/staff'\x3e\x3cinput name='u' placeholder='اسم المشرف' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3eتسجيل الدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path == "/owner":
            ob = f"\x3cdiv class='c royal-box'\x3e{TABS(3)}\x3cdiv style='text-align:center;margin-bottom:12px'\x3e\x3cdiv style='font-size:32px;margin-bottom:4px'\x3e👑\x3c/div\x3e\x3ch2 style='color:#facc15;font-size:20px;text-shadow:0 0 12px rgba(250,204,21,.5)'\x3eبوابة القيادة والإدارة العليا\x3c/h2\x3e\x3cp style='color:#cbd5e1;font-size:12px'\x3eمنطقة محمية — خاصة بالمدير العام فقط\x3c/p\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='اسم المدير العام' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور الملكية' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cbutton class='b royal-btn'\x3e🔓 فتح لوحة التحكم الكاملة\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("الإدارة العليا", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "الرئيسية", "👁️")
            news_html = f"\x3cdiv class='news'\x3e📢 {x['news']}\x3c/div\x3e" if x.get("news") else ""
            lb = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد نتائج بعد\x3c/p\x3e"
            b = f"\x3cdiv class='c'\x3e{TABS(1)}{news_html}\x3cdiv style='text-align:center;margin-bottom:6px'\x3e\x3ch2 style='color:#38bdf8;font-size:19px'\x3e⚡ مختبر السرعة والمُحسّن التلقائي\x3c/h2\x3e\x3c/div\x3e\x3ccanvas id='cv'\x3e\x3c/canvas\x3e\x3cdiv id='ad' class='diag'\x3e⏳ جاري فحص استقرار خطك وتحسين المسار...\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 قياس السرعة الكاملة والتحسين\x3c/button\x3e\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:10px'\x3e\x3cinput name='n' placeholder='اسمك للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ نتيجتي\x3c/button\x3e\x3c/form\x3e\x3ch4 style='margin:12px 0 6px;color:#c084fc'\x3e🏆 لوحة الشرف\x3c/h4\x3e{lb}\x3c/div\x3e\x3cscript\x3easync function auto(){{detectDev('الرئيسية');let ps=Array();for(let i=0;i<8;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(Math.round(performance.now()-t));drawChart(ps)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/8),jit=Math.round(Math.max(...ps)-Math.min(...ps)),loss=ps.filter(x=>x>avg*2.2).length;document.getElementById('p').innerText=avg+' ms';document.getElementById('j').innerText=jit+' ms';let box=document.getElementById('ad');if(loss>0||jit>45||avg>160){{if('caches' in window){{const ns=await caches.keys();for(let n of ns)await caches.delete(n)}}let prob=(loss>0||jit>45)?'تذبذب عالي ('+jit+'ms) وفقدان حزم بسبب تداخل الواي فاي':'استجابة بطيئة ('+avg+'ms) من مزود الخدمة';box.innerHTML='\x3cspan style=\"color:#f87171\"\x3e⚠️ المشكلة المكتشفة: '+prob+'\x3c/span\x3e\x3cbr\x3e\x3cspan style=\"color:#4ade80\"\x3e🛠️ التحسين التلقائي: تم تنظيف ذاكرة الاتصال وتنشيط المسار؛ يُنصح بتفعيل وضع الطيران 5 ثوانٍ لتجديد الإشارة.\x3c/span\x3e'}}else{{box.innerHTML='\x3cspan style=\"color:#4ade80\"\x3e✅ اتصالك سريع ومستقر ('+avg+'ms) ولا توجد أي مشاكل!\x3c/span\x3e'}}}}async function run(){{const b=document.getElementById('btn');b.disabled=true;b.innerText='⏳ جاري قياس التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),dl=((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2);document.getElementById('dl').innerText=dl+' Mbps';b.innerText='⏳ جاري قياس الرفع...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});document.getElementById('ul').innerText=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2)+' Mbps';document.getElementById('hdl').value=dl;document.getElementById('hp').value=parseInt(document.getElementById('p').innerText);document.getElementById('sf').style.display='block';b.disabled=false;b.innerText='🔄 إعادة الفحص والتحسين'}}\x3c/script\x3e"
            self.send(wrap("مختبر الشبكة", b, "onload='auto()'"))

    def do_POST(self):
        ip, dev = self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load()
        if self.path.startswith("/sync"):
            nd, md, pg, cip = "".join(d.get("d",list())).strip(), "".join(d.get("m",list())).strip(), "".join(d.get("p",list())).strip(), "".join(d.get("ip",list())).strip()
            real_ip = cip if cip else ip
            brand = get_brand(md) if md else ""
            final_dev = f"{brand} | {nd}" if nd else dev
            log(real_ip, final_dev, pg or "زيارة", "👁️")
            res = b"RESTRICTED" if self.is_banned(real_ip, final_dev) else b"ok"
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/score":
            n, dl, p = "".join(d.get("n",list())).strip()[:15], float("".join(d.get("dl",["0"]))), int("".join(d.get("p",["0"])))
            if n and dl > 0: x["lb"] = sorted(x["lb"] + [{"n": n, "dl": dl, "p": p}], key=lambda i: i["dl"], reverse=True)[:10]; save(x); log(ip, dev, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/owner":
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            if u == "admin" and p == "iyed top": log(ip, dev, "دخول الإدارة العليا", "👑"); self.owner_view()
            else: log(ip, dev, f"محاولة إدارة ({u})", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c royal-box'\x3e\x3ca href='/owner' class='b g'\x3eرجوع\x3c/a\x3e\x3cp style='color:#f87171;text-align:center'\x3eبيانات الإدارة غير صحيحة!\x3c/p\x3e\x3c/div\x3e"))
        elif self.path == "/staff":
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            adm = next((a for a in x["admins"] if a["u"] == u and a["p"] == p), None)
            if adm: log(ip, dev, f"دخول مشرف ({u})", "✅"); self.staff_view(adm)
            else: log(ip, dev, f"فشل مشرف ({u})", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3ca href='/staff' class='b g'\x3eرجوع\x3c/a\x3e\x3cp style='color:#f87171;text-align:center'\x3eبيانات المشرف غير صحيحة!\x3c/p\x3e\x3c/div\x3e"))
        elif self.path == "/add_admin":
            u, p, perm = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip(), "".join(d.get("perm",list())).strip()
            if u and p: x["admins"] = [a for a in x["admins"] if a["u"] != u] + [{"u": u, "p": p, "perm": perm}]; save(x)
            self.owner_view()
        elif self.path == "/del_admin":
            u = "".join(d.get("u",list())).strip()
            x["admins"] = [a for a in x["admins"] if a["u"] != u]; save(x); self.owner_view()
        elif self.path == "/set_news":
            x["news"] = "".join(d.get("news",list())).strip(); save(x); self.owner_view()
        elif self.path == "/manage":
            op, t, val = "".join(d.get("op",list())), "".join(d.get("t",list())), "".join(d.get("v",list())).strip()
            if op == "block":
                if t == "ip" and val and val not in x["ban_ip"]: x["ban_ip"].append(val)
                elif t == "dev" and val and val not in x["ban_dev"]: x["ban_dev"].append(val)
            elif op == "allow":
                if t == "ip" and val in x["ban_ip"]: x["ban_ip"].remove(val)
                elif t == "dev" and val in x["ban_dev"]: x["ban_dev"].remove(val)
            elif op == "clear": x["l"] = list()
            elif op == "clear_lb": x["lb"] = list()
            elif op == "maint": x["maint"] = not x.get("maint", False)
            save(x); self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

    def staff_view(self, adm):
        x, perm = load(), adm["perm"]
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e ({l.get('loc','')}) ({l['t']})\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e" + (f"\x3cbutton type='button' onclick=\"act('block','ip','{l['ip']}')\" class='sm' style='background:#ef4444'\x3eحظر\x3c/button\x3e" if perm=='full' else "") + "\x3c/div\x3e" for l in x["l"][:15]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا توجد سجلات\x3c/p\x3e"
        rf = f"\x3cform id='rf_form' method='POST' action='/staff' style='display:none'\x3e\x3cinput name='u' value='{adm['u']}'\x3e\x3cinput name='p' value='{adm['p']}'\x3e\x3c/form\x3e"
        self.send(wrap("لوحة المشرف", f"\x3cdiv class='c'\x3e{rf}\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3\x3e🛡️ المشرف: {adm['u']}\x3c/h3\x3e\x3cp style='color:#38bdf8;font-size:12px'\x3eصلاحيتك: {'كاملة (حظر ومراقبة)' if perm=='full' else 'مراقبة السجلات فقط'}\x3c/p\x3e\x3ch3\x3e📋 سجل الزوار\x3c/h3\x3e{ls}\x3c/div\x3e"))

    def owner_view(self):
        x = load()
        m_txt = "🟢 إيقاف وضع الصيانة" if x.get("maint") else "🚧 تفعيل وضع الصيانة"
        adms = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e👤 \x3cb\x3e{a['u']}\x3c/b\x3e ({'صلاحية كاملة' if a['perm']=='full' else 'مراقبة فقط'})\x3c/span\x3e\x3cform method='POST' action='/del_admin' style='margin:0'\x3e\x3cinput type='hidden' name='u' value='{a['u']}'\x3e\x3cbutton class='sm' style='background:#ef4444'\x3eحذف\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for a in x["admins"]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا يوجد مشرفون بعد\x3c/p\x3e"
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e | {l.get('loc','')} ({l['t']})\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px'\x3e\x3cbutton type='button' onclick=\"act('block','ip','{l['ip']}')\" class='sm' style='background:#ef4444'\x3eحظر IP\x3c/button\x3e\x3cbutton type='button' onclick=\"act('block','dev','{l['d']}')\" class='sm' style='background:#f97316'\x3eطرد جهاز\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e" for l in x["l"][:15]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا توجد سجلات\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {i}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{i}')\" class='sm' style='background:#22c55e'\x3eفك الحظر\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {dv}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{dv}')\" class='sm' style='background:#22c55e'\x3eفك الطرد\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        rf = "\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='admin'\x3e\x3cinput name='p' value='iyed top'\x3e\x3c/form\x3e"
        self.send(wrap("لوحة الإدارة العليا", f"\x3cdiv class='c royal-box'\x3e{rf}\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3 style='color:#facc15'\x3e👑 لوحة الإدارة العليا (إياد)\x3c/h3\x3e\x3cdiv style='display:flex;gap:6px;margin-bottom:8px'\x3e\x3cbutton type='button' onclick=\"act('maint','','')\" class='b g' style='margin:0;color:#facc15'\x3e{m_txt}\x3c/button\x3e\x3cbutton type='button' onclick=\"act('clear_lb','','')\" class='b g' style='margin:0;color:#38bdf8'\x3e🏆 تصفير الشرف\x3c/button\x3e\x3c/div\x3e\x3cform method='POST' action='/set_news' style='display:flex;gap:5px;margin-bottom:10px'\x3e\x3cinput name='news' value='{x.get('news','')}' placeholder='اكتب خبر عاجل يظهر للجميع...' style='margin:0'\x3e\x3cbutton class='sm' style='background:#0284c7;padding:0 12px'\x3eنشر\x3c/button\x3e\x3c/form\x3e\x3cform method='POST' action='/add_admin' style='background:#090d16;padding:10px;border-radius:10px;border:1px solid rgba(250,204,21,.3);margin-bottom:10px'\x3e\x3cinput name='u' placeholder='اسم المشرف الجديد' required\x3e\x3cinput name='p' placeholder='كلمة مرور المشرف' required\x3e\x3cselect name='perm'\x3e\x3coption value='view'\x3eصلاحية: مراقبة السجلات فقط\x3c/option\x3e\x3coption value='full'\x3eصلاحية: كاملة (حظر ومراقبة)\x3c/option\x3e\x3c/select\x3e\x3cbutton class='b royal-btn'\x3e+ إضافة مشرف (Admin)\x3c/button\x3e\x3c/form\x3e{adms}\x3ch3 style='color:#facc15'\x3e📋 سجل الزوار والدول\x3c/h3\x3e\x3cbutton type='button' onclick=\"act('clear','','')\" class='b g' style='color:#f87171'\x3e🗑️ مسح السجلات\x3c/button\x3e{ls}\x3ch3 style='color:#facc15'\x3e🚫 المحظورون\x3c/h3\x3e{b_ips}{b_devs}\x3c/div\x3e"))

    def send(self, c):
        self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
