from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
import datetime, json, os, time, re

DB = "db.json"
def load():
    now = time.time()
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            x.setdefault("lb", list()); x.setdefault("l", list()); x.setdefault("ban_ip", list()); x.setdefault("ban_dev", list())
            x["l"] = [i for i in x["l"] if now - i.get("ts", now) < 600]
            return x
        except Exception: pass
    return {"lb": list(), "l": list(), "ban_ip": list(), "ban_dev": list()}

def save(x): json.dump(x, open(DB, "w", encoding="utf-8"))

def get_dev(ua):
    if "iPhone" in ua: return "Apple iPhone (iOS)"
    if "iPad" in ua: return "Apple iPad"
    if "Windows" in ua: return "Windows PC"
    if "Macintosh" in ua: return "Apple Mac"
    m = re.search(r'\(([^)]+)\)', ua)
    if m and "Android" in ua:
        p = [i.strip() for i in m.group(1).split(';')]
        ver = next((i for i in p if 'Android' in i), 'Android')
        md = p[-1] if len(p) > 2 else ""
        if md and md != "K": return f"{ver} ({md})"
        return f"{ver} (Mobile)"
    return "متصفح ويب"

def log(ip, dev, a, s):
    x = load()
    now = time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and first.get("a") == a and (now - first.get("ts", 0) < 15):
        if dev and "Mobile" not in dev: first["d"] = dev
        first["ts"] = now
    else:
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M:%S"), "ip": ip, "d": dev, "a": a, "s": s})
    x["l"] = x["l"][:30]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:Tahoma}body{background:radial-gradient(circle at top,#1e1b4b,#090d16 70%);color:#fff;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(15,23,42,.92);border:1px solid #38bdf8;border-radius:18px;padding:20px;width:100%;max-width:500px}input{width:100%;padding:10px;border-radius:8px;border:1px solid #334155;background:#090d16;color:#fff;margin:6px 0}.b{width:100%;padding:11px;border:none;border-radius:8px;background:linear-gradient(90deg,#0284c7,#7c3aed);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:8px}.g{background:#1e293b;border:1px solid #334155;margin-top:0;margin-bottom:10px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:10px 0}.box{background:#090d16;padding:10px;border-radius:10px;text-align:center;border:1px solid #1e293b}.v{font-size:18px;font-weight:bold;color:#38bdf8}.row{display:flex;justify-content:space-between;align-items:center;background:#090d16;padding:8px 10px;border-radius:8px;margin:5px 0;font-size:12px;border:1px solid #1e293b;gap:6px}.tabs{display:flex;gap:6px;margin-bottom:12px}.tab{flex:1;padding:8px 4px;text-align:center;background:#090d16;border-radius:8px;color:#94a3b8;text-decoration:none;font-size:12px;border:1px solid #1e293b}.act{background:rgba(56,189,248,.15);color:#38bdf8;border-color:#38bdf8;font-weight:bold}.diag{background:#090d16;border:1px solid #38bdf8;border-radius:10px;padding:12px;margin-top:8px;font-size:12px;line-height:1.6}.sm{padding:4px 7px;border:none;color:#fff;border-radius:5px;font-size:11px;cursor:pointer;font-weight:bold}"
JS = "\x3cscript\x3easync function detectDev(pg){let txt='';if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';let m=u.model||'';txt='Android '+(v?v+' ':'')+(m?'('+m+')':'')}catch(e){}}const r=await fetch('/sync_dev?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,p:pg})});const j=await r.text();if(j==='BANNED')location.reload()}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
TABS = lambda a: f"\x3cdiv class='tabs'\x3e\x3ca href='/' class='tab {'act' if a==1 else ''}'\x3e⚡ قياس السرعة\x3c/a\x3e\x3ca href='/diag' class='tab {'act' if a==2 else ''}'\x3e📡 تشخيص الشبكة\x3c/a\x3e\x3ca href='/panel' class='tab {'act' if a==3 else ''}'\x3e🛡️ الإدارة\x3c/a\x3e\x3c/div\x3e"

class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load()
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def do_GET(self):
        x, ip, dev = load(), self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        if self.path not in ("/panel",) and not self.path.startswith(("/ping", "/dl", "/favicon")):
            if self.is_banned(ip, dev):
                self.send(wrap("تنبيه", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444;margin-bottom:10px'\x3e⛔ تم تقييد وصول جهازك\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eتم حظر عنوان IP أو نوع جهازك من قبل مسؤول النظام.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/diag":
            log(ip, dev, "تشخيص الشبكة", "📡")
            fb = f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(2)}\x3ch3 style='color:#38bdf8'\x3e📡 فحص استقرار الحزم والمسار الحقيقي\x3c/h3\x3e\x3cp style='color:#94a3b8;font-size:12px;margin-bottom:10px'\x3eيقوم هذا الفحص بإرسال 12 حزمة بيانات فعلية لقياس استجابة خطك وتصفية ذاكرة الاتصال.\x3c/p\x3e\x3cbutton onclick='fix()' class='b' id='fb'\x3e🚀 بدء الفحص الحقيقي وتنشيط المسار\x3c/button\x3e\x3cdiv id='dg' class='diag' style='display:none'\x3e\x3c/div\x3e\x3c/div\x3e\x3cscript\x3easync function fix(){{const btn=document.getElementById('fb'),box=document.getElementById('dg');btn.disabled=true;box.style.display='block';box.innerHTML='⏳ جاري قياس 12 حزمة حقيقية وتصفية الكاش...';if('caches' in window){{const ns=await caches.keys();for(let n of ns)await caches.delete(n)}}let ps=Array();for(let i=0;i<12;i++){{let t=performance.now();await fetch('/ping?c='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/12),jit=Math.round(Math.max(...ps)-Math.min(...ps)),loss=ps.filter(x=>x>avg*2.2).length;box.innerHTML='\x3cb style=\"color:#38bdf8\"\x3e📊 نتائج القياس الفعلي (12 حزمة):\x3c/b\x3e\x3cbr\x3e• متوسط الاستجابة: '+avg+'ms | التذبذب: '+jit+'ms | حزم متأخرة: '+loss+'/12\x3cbr\x3e\x3cbr\x3e'+(loss>0||jit>45?'⚠️ التشخيص الفعلي: يوجد تذبذب/فقدان في الحزم ('+loss+' حزم)، ناتج عن تداخل إشارة الواي فاي أو استهلاك بالخلفية. تم مسح كاش المتصفح؛ يُنصح بتفعيل وضع الطيران 5 ثوانٍ لتجديد الإشارة.':(avg>180?'⚠️ التشخيص الفعلي: زمن الاستجابة مرتفع ('+avg+'ms) من بوابة مزود الخدمة. يُنصح بتغيير DNS الهاتف إلى 1.1.1.1.':'✅ التشخيص الفعلي: مسار اتصالك سليم ومستقر 100%!'));btn.disabled=false;btn.innerText='🔄 إعادة الفحص الحقيقي'}}\x3c/script\x3e"
            self.send(wrap("تشخيص الشبكة", fb, "onload=\"detectDev('تشخيص الشبكة')\""))
        elif self.path == "/panel":
            self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(3)}\x3ch3\x3e🛡️ لوحة الإدارة\x3c/h3\x3e\x3cform method='POST' action='/panel'\x3e\x3cinput name='u' placeholder='اسم المدير' required\x3e\x3cinput type='password' name='p' placeholder='رمز المرور' required\x3e\x3cbutton class='b'\x3eدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "الرئيسية", "👁️")
            lb = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد نتائج بعد\x3c/p\x3e"
            b = f"\x3cdiv class='c'\x3e{TABS(1)}\x3cdiv style='text-align:center;margin-bottom:8px'\x3e\x3ch2 style='color:#38bdf8;font-size:19px'\x3e⚡ مختبر قياس سرعة الإنترنت\x3c/h2\x3e\x3c/div\x3e\x3cdiv id='ad' class='diag'\x3e⏳ جاري قياس استقرار الاتصال الحقيقي...\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 قياس التحميل والرفع الحقيقي\x3c/button\x3e\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:10px'\x3e\x3cinput name='n' placeholder='اسمك للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ نتيجتي\x3c/button\x3e\x3c/form\x3e\x3ch4 style='margin:12px 0 6px;color:#c084fc'\x3e🏆 لوحة الشرف\x3c/h4\x3e{lb}\x3c/div\x3e\x3cscript\x3easync function auto(){{detectDev('الرئيسية');let ps=Array();for(let i=0;i<5;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/5),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avg+' ms';document.getElementById('j').innerText=jit+' ms';document.getElementById('ad').innerHTML=jit>45?'⚠️ تذبذب عالي ('+jit+'ms): إشارة الواي فاي غير مستقرة.':(avg>180?'⚠️ استجابة بطيئة ('+avg+'ms) من مزود الخدمة.':'✅ اتصالك مستقر تماماً ('+avg+'ms)!')}}async function run(){{const b=document.getElementById('btn');b.disabled=true;b.innerText='⏳ قياس التحميل الفعلي (2MB)...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),dl=((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2);document.getElementById('dl').innerText=dl+' Mbps';b.innerText='⏳ قياس الرفع الفعلي (512KB)...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});document.getElementById('ul').innerText=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2)+' Mbps';document.getElementById('hdl').value=dl;document.getElementById('hp').value=parseInt(document.getElementById('p').innerText);document.getElementById('sf').style.display='block';b.disabled=false;b.innerText='🔄 إعادة القياس الحقيقي'}}\x3c/script\x3e"
            self.send(wrap("مختبر الشبكة", b, "onload='auto()'"))

    def do_POST(self):
        ip, dev = self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load()
        if self.path.startswith("/sync_dev"):
            nd, pg = "".join(d.get("d",list())).strip(), "".join(d.get("p",list())).strip()
            final_dev = nd if nd else dev
            log(ip, final_dev, pg or "زيارة", "👁️")
            res = b"BANNED" if self.is_banned(ip, final_dev) else b"ok"
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/score":
            n, dl, p = "".join(d.get("n",list())).strip()[:15], float("".join(d.get("dl",["0"]))), int("".join(d.get("p",["0"])))
            if n and dl > 0: x["lb"] = sorted(x["lb"] + [{"n": n, "dl": dl, "p": p}], key=lambda i: i["dl"], reverse=True)[:10]; save(x); log(ip, dev, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/panel":
            u, p = "".join(d.get("u",list())), "".join(d.get("p",list()))
            if u == "admin" and p == "iyed top": log(ip, dev, "دخول مدير", "✅"); self.adm()
            else: log(ip, dev, "فشل دخول", "❌"); self.send(wrap("خطأ", "\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3cp style='color:#f87171'\x3eبيانات خاطئة!\x3c/p\x3e\x3c/div\x3e"))
        elif self.path == "/ban":
            t, val = "".join(d.get("t",list())), "".join(d.get("v",list())).strip()
            if t == "ip" and val and val not in x["ban_ip"]: x["ban_ip"].append(val)
            elif t == "dev" and val and val not in x["ban_dev"]: x["ban_dev"].append(val)
            save(x); self.adm()
        elif self.path == "/unban":
            t, val = "".join(d.get("t",list())), "".join(d.get("v",list())).strip()
            if t == "ip" and val in x["ban_ip"]: x["ban_ip"].remove(val)
            elif t == "dev" and val in x["ban_dev"]: x["ban_dev"].remove(val)
            save(x); self.adm()
        elif self.path == "/clear_logs":
            x["l"] = list(); save(x); self.adm()
    def adm(self):
        x = load()
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e ({l['t']}) {l['a']}\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px'\x3e\x3cform method='POST' action='/ban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='ip'\x3e\x3cinput type='hidden' name='v' value='{l['ip']}'\x3e\x3cbutton class='sm' style='background:#ef4444'\x3eحظر IP\x3c/button\x3e\x3c/form\x3e\x3cform method='POST' action='/ban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='dev'\x3e\x3cinput type='hidden' name='v' value='{l['d']}'\x3e\x3cbutton class='sm' style='background:#f97316'\x3eطرد جهاز\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e" for l in x["l"][:15]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا توجد سجلات (تُحذف تلقائياً كل 10 دقائق)\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {i}\x3c/span\x3e\x3cform method='POST' action='/unban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='ip'\x3e\x3cinput type='hidden' name='v' value='{i}'\x3e\x3cbutton class='sm' style='background:#22c55e'\x3eفك الحظر\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {dv}\x3c/span\x3e\x3cform method='POST' action='/unban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='dev'\x3e\x3cinput type='hidden' name='v' value='{dv}'\x3e\x3cbutton class='sm' style='background:#22c55e'\x3eفك الطرد\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3\x3e🛡️ لوحة التحكم والحظر\x3c/h3\x3e\x3cform method='POST' action='/clear_logs'\x3e\x3cbutton class='b g' style='color:#f87171'\x3e🗑️ مسح السجلات الآن\x3c/button\x3e\x3c/form\x3e\x3ch3\x3e📋 سجل الزوار (حذف تلقائي كل 10 دقائق)\x3c/h3\x3e{ls}\x3ch3\x3e🚫 المحظورون والمطرودون\x3c/h3\x3e{b_ips}{b_devs}\x3c/div\x3e"))

    def send(self, c):
        self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
