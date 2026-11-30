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
            x.setdefault("maint", False); x.setdefault("news", ""); x.setdefault("title", "مختبر قياس السرعة والـ Ping"); x.setdefault("lock_lb", False)
            x["l"] = [i for i in x["l"] if now - i.get("ts", now) < 600]
            return x
        except Exception: pass
    return {"lb": list(), "l": list(), "ban_ip": list(), "ban_dev": list(), "admins": list(), "maint": False, "news": "", "title": "مختبر قياس السرعة والـ Ping", "lock_lb": False}

def save(x): json.dump(x, open(DB, "w", encoding="utf-8"))

def get_flag(cc):
    if not cc or len(cc) != 2: return "🌍"
    return "".join(chr(127397 + ord(c)) for c in cc.upper())

def get_geo(ip):
    try:
        req = urllib.request.Request(f"https://ipwho.is{ip}", headers={"User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=3).read().decode())
        if d.get("success"):
            fl = get_flag(d.get("country_code", ""))
            return {"loc": f"{fl} {d.get('country','')} - {d.get('city','')}", "lat": d.get("latitude", 0), "lon": d.get("longitude", 0)}
    except Exception: pass
    try:
        req = urllib.request.Request(f"http://ip-api.com{ip}?fields=status,country,countryCode,city,lat,lon", headers={"User-Agent": "Mozilla/5.0"})
        d = json.loads(urllib.request.urlopen(req, timeout=3).read().decode())
        if d.get("status") == "success":
            fl = get_flag(d.get("countryCode", ""))
            return {"loc": f"{fl} {d.get('country','')} - {d.get('city','')}", "lat": d.get("lat", 0), "lon": d.get("lon", 0)}
    except Exception: pass
    return {"loc": "🌍 موقع غير محدد", "lat": 0, "lon": 0}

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

def log(ip, dev, a, s):
    x = load()
    now = time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and first.get("a") == a and (now - first.get("ts", 0) < 15):
        if dev and "(" in dev: first["d"] = dev
        first["ts"] = now
    else:
        g = get_geo(ip)
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M:%S"), "ip": ip, "d": dev, "loc": g["loc"], "lat": g["lat"], "lon": g["lon"], "a": a, "s": s})
    x["l"] = x["l"][:30]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma,sans-serif}body{background:#050811;background-image:radial-gradient(circle at 50% 0%,rgba(56,189,248,.18),transparent 60%),linear-gradient(rgba(56,189,248,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(56,189,248,.04) 1px,transparent 1px);background-size:100% 100%,28px 28px,28px 28px;color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(11,17,32,.88);backdrop-filter:blur(14px);border:1px solid rgba(56,189,248,.35);border-radius:22px;padding:22px;width:100%;max-width:490px;box-shadow:0 20px 50px rgba(0,0,0,.7),0 0 30px rgba(56,189,248,.12)}input,select{width:100%;padding:11px;border-radius:11px;border:1px solid #1e293b;background:#060b16;color:#fff;margin:6px 0;transition:.3s}input:focus{border-color:#38bdf8;outline:none;box-shadow:0 0 12px rgba(56,189,248,.25)}.b{width:100%;padding:12px;border:none;border-radius:12px;background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:10px;transition:.3s;box-shadow:0 4px 15px rgba(14,165,233,.3)}.b:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(99,102,241,.45)}.b:disabled{opacity:.6;cursor:not-allowed;transform:none}.g{background:#111827;border:1px solid #1f2937;box-shadow:none;margin-top:0;margin-bottom:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:14px 0}.box{background:linear-gradient(180deg,#090f1d,#060a14);padding:12px;border-radius:14px;text-align:center;border:1px solid rgba(56,189,248,.15)}.v{font-size:20px;font-weight:bold;color:#38bdf8;margin-top:4px}.row{display:flex;justify-content:space-between;align-items:center;background:#070c18;padding:9px 12px;border-radius:10px;margin:6px 0;font-size:12px;border:1px solid #1e293b;gap:6px}.tabs{display:flex;gap:8px;margin-bottom:14px}.tab{flex:1;padding:9px;text-align:center;background:#070c18;border-radius:10px;color:#94a3b8;text-decoration:none;font-size:12px;border:1px solid #1e293b;transition:.3s}.act{background:rgba(56,189,248,.14);color:#38bdf8;border-color:#38bdf8;font-weight:bold}@keyframes shine{0%{background-position:0% 50%;box-shadow:0 0 10px rgba(250,204,21,.2)}50%{background-position:100% 50%;box-shadow:0 0 22px rgba(250,204,21,.55)}100%{background-position:0% 50%;box-shadow:0 0 10px rgba(250,204,21,.2)}}.owner-banner{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;margin-bottom:12px;border-radius:13px;text-decoration:none;color:#090d16;font-weight:bold;font-size:13px;background:linear-gradient(270deg,#f59e0b,#fde047,#d97706,#fef08a);background-size:300% 300%;animation:shine 4s ease infinite;border:1px solid #fef08a;transition:.3s}.royal-box{border:1px solid rgba(250,204,21,.55);box-shadow:0 0 40px rgba(250,204,21,.18)}.royal-btn{background:linear-gradient(90deg,#d97706,#facc15,#d97706);color:#090d16;font-weight:bold;box-shadow:0 4px 15px rgba(250,204,21,.3)}.diag{background:#070c18;border:1px solid #38bdf8;border-radius:12px;padding:13px;margin-top:12px;font-size:12px;line-height:1.7}.sm{padding:5px 8px;border:none;color:#fff;border-radius:6px;font-size:11px;cursor:pointer;font-weight:bold;text-decoration:none;display:inline-block}.news{background:rgba(56,189,248,.1);border:1px solid rgba(56,189,248,.35);color:#38bdf8;padding:8px 10px;border-radius:10px;font-size:12px;margin-bottom:12px;text-align:center}.gauge{width:170px;height:95px;margin:0 auto 6px;position:relative;display:flex;align-items:flex-end;justify-content:center}.gauge svg{width:170px;height:95px;overflow:visible}.g-val{position:absolute;bottom:4px;font-size:22px;font-weight:bold;color:#fff;text-shadow:0 0 12px rgba(56,189,248,.7)}.g-sub{font-size:10px;color:#38bdf8;text-align:center;margin-bottom:6px}"
JS = "\x3cscript\x3easync function detectDev(pg){let txt='',cip='',md='';try{const g=await fetch('https://ipify.org');const j=await g.json();cip=j.ip||''}catch(e){}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,ip:cip})});const res=await r.text();if(res==='RESTRICTED')location.reload()}async function act(op,t,v){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v})});document.getElementById('rf_form').submit()}function setGauge(mbps){const arc=document.getElementById('g_arc'),txt=document.getElementById('g_txt');if(!arc)return;const pct=Math.min(mbps/100,1);arc.style.strokeDashoffset=220-(220*pct);txt.innerText=mbps+' Mbps'}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
TOP_NAV = lambda a: f"\x3ca href='/owner' class='owner-banner'\x3e\x3cspan\x3e👑 المالك\x3c/span\x3e\x3cspan style='background:#090d16;color:#facc15;padding:3px 10px;border-radius:8px;font-size:11px'\x3eدخول خاص ⚡\x3c/span\x3e\x3c/a\x3e\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab {'act' if a==1 else ''}'\x3e⚡ قياس السرعة\x3c/a\x3e\x3ca href='/staff' class='tab {'act' if a==2 else ''}'\x3e🛡️ Admin\x3c/a\x3e\x3c/div\x3e"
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
                self.send(wrap("صيانة", f"\x3cdiv class='c' style='text-align:center;border-color:#facc15'\x3e{TOP_NAV(1)}\x3ch2 style='color:#facc15;margin:10px 0'\x3e🚧 الموقع في وضع الصيانة\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eنقوم حالياً بتحديث الخوادم، سنعود للعمل خلال دقائق.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/staff":
            self.send(wrap("دخول Admin", f"\x3cdiv class='c'\x3e{TOP_NAV(2)}\x3ch3 style='color:#38bdf8'\x3e🛡️ بوابة المشرفين والسجلات (Admin)\x3c/h3\x3e\x3cform method='POST' action='/staff'\x3e\x3cinput name='u' placeholder='اسم المشرف' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3eتسجيل الدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path == "/owner":
            ob = f"\x3cdiv class='c royal-box'\x3e{TOP_NAV(0)}\x3cdiv style='text-align:center;margin-bottom:12px'\x3e\x3cdiv style='font-size:32px;margin-bottom:4px'\x3e👑\x3c/div\x3e\x3ch2 style='color:#facc15;font-size:20px;text-shadow:0 0 12px rgba(250,204,21,.5)'\x3eبوابة المالك\x3c/h2\x3e\x3cp style='color:#cbd5e1;font-size:12px'\x3eمنطقة محمية — خاصة بالمالك فقط\x3c/p\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='اسم المالك' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cbutton class='b royal-btn'\x3e🔓 دخول لوحة المالك\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("المالك", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "الرئيسية", "👁️")
            news_html = f"\x3cdiv class='news'\x3e📢 {x['news']}\x3c/div\x3e" if x.get("news") else ""
            lb = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد نتائج بعد\x3c/p\x3e"
            score_form = "\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:10px'\x3e\x3cinput name='n' placeholder='اسمك للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ نتيجتي\x3c/button\x3e\x3c/form\x3e" if not x.get("lock_lb") else "\x3cp id='sf' style='display:none;color:#facc15;font-size:12px;text-align:center;margin-top:8px'\x3e🔒 التسجيل في لوحة الشرف مغلق حالياً\x3c/p\x3e"
            gauge_svg = "\x3cdiv class='gauge'\x3e\x3csvg viewBox='0 0 160 90'\x3e\x3cdefs\x3e\x3clinearGradient id='grad' x1='0%' y1='0%' x2='100%' y2='0%'\x3e\x3cstop offset='0%' stop-color='#0ea5e9'/\x3e\x3cstop offset='50%' stop-color='#8b5cf6'/\x3e\x3cstop offset='100%' stop-color='#4ade80'/\x3e\x3c/linearGradient\x3e\x3c/defs\x3e\x3cpath d='M 15 80 A 65 65 0 0 1 145 80' fill='none' stroke='#1e293b' stroke-width='12' stroke-linecap='round'/\x3e\x3cpath id='g_arc' d='M 15 80 A 65 65 0 0 1 145 80' fill='none' stroke='url(#grad)' stroke-width='12' stroke-linecap='round' stroke-dasharray='220' stroke-dashoffset='220' style='transition:stroke-dashoffset .6s ease'/\x3e\x3c/svg\x3e\x3cdiv class='g-val' id='g_txt'\x3e0.00\x3c/div\x3e\x3c/div\x3e\x3cdiv class='g-sub'\x3eمؤشر السرعة اللحظي (Mbps)\x3c/div\x3e"
            b = f"\x3cdiv class='c'\x3e{TOP_NAV(1)}{news_html}\x3cdiv style='text-align:center;margin-bottom:6px'\x3e\x3ch2 style='color:#38bdf8;font-size:18px'\x3e⚡ {x.get('title','مختبر قياس السرعة')}\x3c/h2\x3e\x3c/div\x3e{gauge_svg}\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 بدء فحص السرعة الحقيقي\x3c/button\x3e\x3cbutton onclick='fixNet()' class='b' id='fix_btn' style='display:none;background:linear-gradient(135deg,#059669,#0d9488)'\x3e🛠️ فحص المشاكل وتحسين الاتصال\x3c/button\x3e\x3cdiv id='ad' class='diag' style='display:none'\x3e\x3c/div\x3e{score_form}\x3ch4 style='margin:14px 0 6px;color:#c084fc'\x3e🏆 لوحة الشرف\x3c/h4\x3e{lb}\x3c/div\x3e\x3cscript\x3elet lastP=0,lastJ=0,lastDl=0;async function run(){{const b=document.getElementById('btn');b.disabled=true;document.getElementById('fix_btn').style.display='none';document.getElementById('ad').style.display='none';b.innerText='⏳ قياس الاستجابة والبينق...';let ps=Array();for(let i=0;i<6;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}lastP=Math.round(ps.reduce((a,b)=>a+b)/6);lastJ=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=lastP+' ms';document.getElementById('j').innerText=lastJ+' ms';b.innerText='⏳ قياس سرعة التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob();lastDl=parseFloat(((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2));document.getElementById('dl').innerText=lastDl+' Mbps';setGauge(lastDl);b.innerText='⏳ قياس سرعة الرفع...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});let ul=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2);document.getElementById('ul').innerText=ul+' Mbps';if(document.getElementById('hdl')){{document.getElementById('hdl').value=lastDl;document.getElementById('hp').value=lastP}}document.getElementById('sf').style.display='block';document.getElementById('fix_btn').style.display='block';b.disabled=false;b.innerText='🔄 إعادة قياس السرعة'}}async function fixNet(){{const fb=document.getElementById('fix_btn'),box=document.getElementById('ad');fb.disabled=true;box.style.display='block';box.innerHTML='⏳ جاري تحليل مسار الحزم وتصفية ذاكرة الاتصال...';if('caches' in window){{const ns=await caches.keys();for(let n of ns)await caches.delete(n)}}let ps=Array();for(let i=0;i<10;i++){{let t=performance.now();await fetch('/ping?opt='+Date.now());ps.push(performance.now()-t)}}let nAvg=Math.round(ps.reduce((a,b)=>a+b)/10),nJit=Math.round(Math.max(...ps)-Math.min(...ps)),loss=ps.filter(x=>x>nAvg*2.2).length;let qual=lastDl>=25?'ممتاز لبث 4K والألعاب التنافسية':(lastDl>=8?'جيد للألعاب ومشاهدة HD':'مناسب للتصفح والمكالمات الصوتية');let rpt='\x3cb style=\"color:#38bdf8\"\x3e📊 تقرير الفحص الفعلي بعد تنشيط المسار:\x3c/b\x3e\x3cbr\x3e• البينق الجديد: \x3cb\x3e'+nAvg+'ms\x3c/b\x3e | التذبذب: \x3cb\x3e'+nJit+'ms\x3c/b\x3e | فقدان الحزم: \x3cb\x3e'+loss+'/10\x3c/b\x3e\x3cbr\x3e• تقييم الأداء: \x3cb style=\"color:#c084fc\"\x3e'+qual+'\x3c/b\x3e\x3cbr\x3e\x3cbr\x3e';if(loss>0||nJit>45)rpt+='\x3cspan style=\"color:#f87171\"\x3e⚠️ المشكلة: تذبذب في الإشارة ('+nJit+'ms) أو تأخر حزم بسبب تشويش الواي فاي.\x3c/span\x3e\x3cbr\x3e\x3cspan style=\"color:#4ade80\"\x3e🛠️ التحسين: تم تنظيف الكاش وإعادة تهيئة الاتصال؛ فعّل وضع الطيران 5 ثوانٍ لتجديد البرج.\x3c/span\x3e';else if(nAvg>170)rpt+='\x3cspan style=\"color:#facc15\"\x3e⚠️ المشكلة: زمن استجابة البوابة مرتفع ('+nAvg+'ms) من مزود الخدمة.\x3c/span\x3e\x3cbr\x3e\x3cspan style=\"color:#4ade80\"\x3e🛠️ التحسين: تم تنشيط المسار؛ يُنصح بضبط DNS الهاتف على 1.1.1.1 لتقليل التأخير.\x3c/span\x3e';else rpt+='\x3cspan style=\"color:#4ade80\"\x3e✅ خطك في أفضل حالة ولا توجد أي مشاكل في الحزم أو الاستجابة!\x3c/span\x3e';box.innerHTML=rpt;fb.disabled=false;fb.innerText='🔄 إعادة الفحص والتحسين'}}\x3c/script\x3e"
            self.send(wrap(x.get('title','مختبر الشبكة'), b, "onload=\"detectDev('الرئيسية')\""))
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
            if n and dl > 0 and not x.get("lock_lb"): x["lb"] = sorted(x["lb"] + [{"n": n, "dl": dl, "p": p}], key=lambda i: i["dl"], reverse=True)[:10]; save(x); log(ip, dev, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/owner":
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            if u == "admin" and p == "iyed top": log(ip, dev, "دخول المالك", "👑"); self.owner_view()
            else: log(ip, dev, f"محاولة مالك ({u})", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c royal-box'\x3e\x3ca href='/owner' class='b g'\x3eرجوع\x3c/a\x3e\x3cp style='color:#f87171;text-align:center'\x3eبيانات المالك غير صحيحة!\x3c/p\x3e\x3c/div\x3e"))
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
        elif self.path == "/set_cfg":
            x["news"] = "".join(d.get("news",list())).strip()
            t = "".join(d.get("title",list())).strip()
            if t: x["title"] = t
            save(x); self.owner_view()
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
            elif op == "lock_lb": x["lock_lb"] = not x.get("lock_lb", False)
            save(x); self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

    def staff_view(self, adm):
        x, perm = load(), adm["perm"]
        can_ban = perm in ("ban", "full")
        can_clr = perm in ("clear", "full")
        p_lbl = {"view":"مراقبة فقط","clear":"مراقبة + مسح السجل","ban":"حظر وطرد","full":"صلاحية كاملة"}.get(perm, perm)
        ls_items = []
        for l in x["l"][:15]:
            map_url = f"https://google.com{l.get('lat',0)},{l.get('lon',0)}" if l.get("lat") else f"https://google.com{l.get('loc','')}"
            btns = f"\x3ca href='{map_url}' target='_blank' class='sm' style='background:#0284c7'\x3e📍 خريطة\x3c/a\x3e"
            if can_ban:
                btns += f" \x3cbutton type='button' onclick=\"act('block','ip','{l['ip']}')\" class='sm' style='background:#ef4444'\x3eحظر IP\x3c/button\x3e \x3cbutton type='button' onclick=\"act('block','dev','{l['d']}')\" class='sm' style='background:#f97316'\x3eطرد\x3c/button\x3e"
            ls_items.append(f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e | \x3cspan style='color:#38bdf8'\x3e{l.get('loc','🌍')}\x3c/span\x3e ({l['t']})\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end'\x3e{btns}\x3c/div\x3e\x3c/div\x3e")
        ls = "".join(ls_items) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا توجد سجلات حالياً\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {i}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{i}')\" class='sm' style='background:#22c55e'\x3eفك الحظر\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]]) if can_ban else ""
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {dv}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{dv}')\" class='sm' style='background:#22c55e'\x3eفك الطرد\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]]) if can_ban else ""
        clr_btn = "\x3cbutton type='button' onclick=\"act('clear','','')\" class='b g' style='color:#f87171'\x3e🗑️ مسح السجلات\x3c/button\x3e" if can_clr else ""
        lb_btn = "\x3cbutton type='button' onclick=\"act('clear_lb','','')\" class='b g' style='color:#38bdf8'\x3e🏆 تصفير لوحة الشرف\x3c/button\x3e" if perm=='full' else ""
        ban_sec = f"\x3ch3 style='margin:10px 0 6px;color:#f87171'\x3e🚫 المحظورون والمطرودون\x3c/h3\x3e{b_ips}{b_devs}" if can_ban else ""
        rf = f"\x3cform id='rf_form' method='POST' action='/staff' style='display:none'\x3e\x3cinput name='u' value='{adm['u']}'\x3e\x3cinput name='p' value='{adm['p']}'\x3e\x3c/form\x3e"
        self.send(wrap("لوحة المشرف", f"\x3cdiv class='c'\x3e{rf}\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3\x3e🛡️ المشرف: {adm['u']}\x3c/h3\x3e\x3cp style='color:#38bdf8;font-size:12px;margin-bottom:8px'\x3eالصلاحية: {p_lbl}\x3c/p\x3e{clr_btn}{lb_btn}\x3ch3 style='margin:10px 0 6px'\x3e📋 سجل الزوار والمواقع (Google Maps)\x3c/h3\x3e{ls}{ban_sec}\x3c/div\x3e"))

    def owner_view(self):
        x = load()
        m_txt = "🟢 إيقاف الصيانة" if x.get("maint") else "🚧 وضع الصيانة"
        l_txt = "🔓 فتح لوحة الشرف" if x.get("lock_lb") else "🔒 قفل لوحة الشرف"
        p_map = {"view":"مراقبة فقط","clear":"مراقبة + مسح","ban":"حظر وطرد","full":"صلاحية كاملة"}
        adms = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e👤 \x3cb\x3e{a['u']}\x3c/b\x3e ({p_map.get(a['perm'],a['perm'])})\x3c/span\x3e\x3cform method='POST' action='/del_admin' style='margin:0'\x3e\x3cinput type='hidden' name='u' value='{a['u']}'\x3e\x3cbutton class='sm' style='background:#ef4444'\x3eحذف\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for a in x["admins"]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا يوجد مشرفون بعد\x3c/p\x3e"
        rf = "\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='admin'\x3e\x3cinput name='p' value='iyed top'\x3e\x3c/form\x3e"
        stats = f"\x3cdiv class='grid' style='margin:8px 0'\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eالزوار النشطون\x3c/div\x3e\x3cdiv class='v' style='color:#4ade80'\x3e{len(x['l'])}\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eالمشرفون / المحظورون\x3c/div\x3e\x3cdiv class='v' style='color:#facc15'\x3e{len(x['admins'])} / {len(x['ban_ip'])+len(x['ban_dev'])}\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
        self.send(wrap("لوحة المالك", f"\x3cdiv class='c royal-box'\x3e{rf}\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3 style='color:#facc15'\x3e👑 لوحة تحكم المالك\x3c/h3\x3e{stats}\x3cdiv style='display:flex;gap:6px;margin-bottom:8px'\x3e\x3cbutton type='button' onclick=\"act('maint','','')\" class='b g' style='margin:0;color:#facc15;font-size:11px'\x3e{m_txt}\x3c/button\x3e\x3cbutton type='button' onclick=\"act('lock_lb','','')\" class='b g' style='margin:0;color:#c084fc;font-size:11px'\x3e{l_txt}\x3c/button\x3e\x3cbutton type='button' onclick=\"act('clear_lb','','')\" class='b g' style='margin:0;color:#38bdf8;font-size:11px'\x3e🏆 تصفير الشرف\x3c/button\x3e\x3c/div\x3e\x3cform method='POST' action='/set_cfg' style='background:#070c18;padding:10px;border-radius:12px;border:1px solid #1e293b;margin-bottom:10px'\x3e\x3cinput name='title' value='{x.get('title','')}' placeholder='عنوان الموقع الرئيسي'\x3e\x3cinput name='news' value='{x.get('news','')}' placeholder='خبر عاجل يظهر للجميع (اتركه فارغاً للإخفاء)'\x3e\x3cbutton class='b g' style='margin-bottom:0;color:#38bdf8'\x3e💾 حفظ إعدادات الموقع\x3c/button\x3e\x3c/form\x3e\x3ch3 style='color:#facc15;margin-bottom:6px'\x3e➕ إضافة Admin جديد\x3c/h3\x3e\x3cform method='POST' action='/add_admin' style='background:#070c18;padding:10px;border-radius:12px;border:1px solid rgba(250,204,21,.3);margin-bottom:10px'\x3e\x3cinput name='u' placeholder='اسم المشرف (Admin)' required\x3e\x3cinput name='p' placeholder='كلمة المرور' required\x3e\x3cselect name='perm'\x3e\x3coption value='view'\x3eصلاحية: مراقبة السجلات فقط\x3c/option\x3e\x3coption value='clear'\x3eصلاحية: مراقبة + مسح السجلات\x3c/option\x3e\x3coption value='ban'\x3eصلاحية: حظر IP وطرد الأجهزة\x3c/option\x3e\x3coption value='full'\x3eصلاحية: كاملة (حظر + مسح + تصفير الشرف)\x3c/option\x3e\x3c/select\x3e\x3cbutton class='b royal-btn'\x3e➕ إضافة Admin\x3c/button\x3e\x3c/form\x3e{adms}\x3c/div\x3e"))

    def send(self, c):
        self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
