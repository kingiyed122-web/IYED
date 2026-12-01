from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote, unquote
import datetime, json, os, time, re, urllib.request, html, secrets

DB = "db.json"
TOKEN = secrets.token_hex(24)
FAILS = {}
MEM = {"l": list(), "alerts": list(), "ban_ip": list(), "ban_dev": list(), "maint": False, "news": "", "title": "كاشف الهوية الرقمية", "ou": "admin", "op": "iyed top"}
CC_MAP = {"TN":"تونس","DE":"ألمانيا","FR":"فرنسا","US":"أمريكا","GB":"بريطانيا","SA":"السعودية","AE":"الإمارات","EG":"مصر","MA":"المغرب","DZ":"الجزائر","IT":"إيطاليا","ES":"إسبانيا","CA":"كندا","TR":"تركيا","QA":"قطر","KW":"الكويت"}

def esc(s): return html.escape(str(s or ""), quote=True)

def load(ck=""):
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            for k in ("l", "alerts", "ban_ip", "ban_dev", "maint", "news", "title", "ou", "op"): MEM[k] = x.get(k, MEM[k])
        except Exception: pass
    if ck:
        m = re.search(r'iyed_bans=([^;]+)', ck)
        if m:
            try:
                b = json.loads(unquote(m.group(1)))
                if not MEM["ban_ip"]: MEM["ban_ip"] = b.get("ip", list())
                if not MEM["ban_dev"]: MEM["ban_dev"] = b.get("dev", list())
                if b.get("ou"): MEM["ou"] = b["ou"]
                if b.get("op"): MEM["op"] = b["op"]
            except Exception: pass
    return MEM

def save(x):
    MEM.update(x)
    try: json.dump(MEM, open(DB, "w", encoding="utf-8"))
    except Exception: pass
def get_flag(cc):
    return "".join(chr(127397 + ord(c)) for c in cc.upper()) if cc and len(cc) == 2 and cc.isalpha() else "🌍"

def srv_geo(ip):
    try:
        d = json.loads(urllib.request.urlopen(f"https://country.is{ip}", timeout=2).read().decode())
        cc = d.get("country", "")
        if cc: return f"{get_flag(cc)} {CC_MAP.get(cc, cc)}"
    except Exception: pass
    return ""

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
        return f"{get_brand(md)} | {ver} ({md})" if md and md != "K" else ver
    return "متصفح ويب"

def log(ip, dev, a, loc="", lat="0", lon="0"):
    x, now = load(), time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and first.get("a") == a and (now - first.get("ts", 0) < 15):
        if dev and "(" in dev: first["d"] = dev[:60]
        if loc: first["loc"] = loc[:40]; first["lat"] = lat[:15]; first["lon"] = lon[:15]
        first["ts"] = now
    else:
        c_loc = (loc or srv_geo(ip) or "🌍 عالمي")[:40]
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M"), "ip": ip[:45], "d": dev[:60], "loc": c_loc, "lat": lat[:15], "lon": lon[:15], "a": a[:20]})
    x["l"] = x["l"][:50]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,Tahoma,sans-serif}body{background:#04091a;background-image:radial-gradient(circle at 15% 15%,rgba(56,189,248,.2),transparent 45%),radial-gradient(circle at 85% 85%,rgba(99,102,241,.18),transparent 45%);color:#f0f9ff;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:12px}.c{background:rgba(12,22,45,.72);backdrop-filter:blur(26px);border:1px solid rgba(125,211,252,.22);border-radius:30px;padding:20px;width:100%;max-width:430px;box-shadow:0 30px 70px rgba(2,6,23,.85),inset 0 1px 0 rgba(255,255,255,.12)}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.logo{font-weight:900;font-size:17px;background:linear-gradient(90deg,#7dd3fc,#38bdf8,#818cf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent}.vip{padding:6px 14px;border-radius:99px;background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.4);color:#7dd3fc;font-weight:800;font-size:11px;text-decoration:none;transition:.2s}.vip:hover{background:#38bdf8;color:#04091a}.hero{background:linear-gradient(135deg,rgba(14,165,233,.14),rgba(99,102,241,.12));border:1px solid rgba(56,189,248,.25);border-radius:20px;padding:14px;text-align:center;margin-bottom:12px}.ip-v{font-size:19px;font-weight:900;color:#fff;letter-spacing:1px;margin:4px 0}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:10px 0}.box{background:rgba(4,9,26,.55);padding:11px;border-radius:18px;border:1px solid rgba(125,211,252,.1);transition:.3s}.box:hover{border-color:rgba(56,189,248,.45)}.lbl{font-size:10px;color:#7dd3fc;font-weight:700;margin-bottom:3px}.v{font-size:13px;font-weight:800;color:#fff;word-break:break-word}.b{width:100%;padding:12px;border:none;border-radius:16px;background:linear-gradient(135deg,#0284c7,#38bdf8);color:#04091a;font-weight:900;font-size:13px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:10px;transition:.3s;box-shadow:0 8px 25px rgba(56,189,248,.3)}.b:hover{transform:translateY(-2px)}input{width:100%;padding:10px 12px;border-radius:14px;border:1px solid rgba(125,211,252,.2);background:rgba(4,9,26,.65);color:#fff;margin:4px 0;font-size:12px}input:focus{border-color:#38bdf8;outline:none}.g{background:rgba(255,255,255,.06);color:#e0f2fe;box-shadow:none;font-size:12px;padding:10px}.row{display:flex;justify-content:space-between;align-items:center;background:rgba(4,9,26,.6);padding:9px 11px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(125,211,252,.1);gap:6px}.sec{background:rgba(4,9,26,.45);padding:12px;border-radius:20px;border:1px solid rgba(125,211,252,.12);margin-top:11px}.sec-t{color:#7dd3fc;font-size:11px;font-weight:900;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center}.sm{padding:5px 9px;border:none;color:#fff;border-radius:9px;font-size:11px;cursor:pointer;font-weight:800;text-decoration:none}.news{background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.35);color:#bae6fd;padding:8px 12px;border-radius:14px;font-size:12px;margin-bottom:10px;text-align:center;font-weight:700}.inline-f{display:flex;gap:6px;align-items:center}"
JS = "\x3cscript\x3elet rawIp='',hideIp=false;function toggleIp(){hideIp=!hideIp;document.getElementById('ip_el').innerText=hideIp?'•••.•••.•••.•••':(rawIp||'غير متاح')}async function scanFP(pg){let txt='',md='',cn='',cc='',lt='0',ln='0',isp='غير معروف',vpn='✅ اتصال مباشر';try{const g=await fetch('https://ipwho.is');const j=await g.json();if(j.success){rawIp=j.ip||'';cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0');isp=(j.connection&&j.connection.isp)||'غير معروف';if(j.security&&(j.security.vpn||j.security.proxy||j.security.tor))vpn='⚠️ VPN / بروكسي'}}catch(e){}if(!cc){try{const g2=await fetch('https://ipapi.co');const j2=await g2.json();rawIp=rawIp||j2.ip||'';cn=j2.country_name||'';cc=j2.country_code||'';lt=String(j2.latitude||'0');ln=String(j2.longitude||'0');isp=j2.org||isp}catch(e2){}}if(!cc){try{const g3=await fetch('https://country.is');const j3=await g3.json();rawIp=rawIp||j3.ip||'';cc=j3.country||''}catch(e3){}}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}if(document.getElementById('ip_el')){document.getElementById('ip_el').innerText=rawIp||'مخفي';document.getElementById('loc_el').innerText=(cc?cc+' - ':'')+(cn||'عالمي');document.getElementById('isp_el').innerText=isp;document.getElementById('vpn_el').innerText=vpn;document.getElementById('dev_el').innerText=md||navigator.platform||'جهاز ذكي';document.getElementById('cpu_el').innerText=(navigator.hardwareConcurrency||'?')+' أنوية / '+(navigator.deviceMemory||'?')+' GB';document.getElementById('scr_el').innerText=screen.width+'×'+screen.height;if(navigator.getBattery){try{const bt=await navigator.getBattery();document.getElementById('bat_el').innerText=Math.round(bt.level*100)+'%'+(bt.charging?' ⚡':'')}catch(e){document.getElementById('bat_el').innerText='غير متاح'}}else{document.getElementById('bat_el').innerText='غير متاح'}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,cn:cn,cc:cc,lt:lt,ln:ln})});if((await r.text())==='RESTRICTED')location.reload()}async function act(op,t,v,tk){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v,tk:tk})});document.getElementById('rf_form').submit()}function copyFP(){const t='🛡️ تقرير الهوية الرقمية\\n• IP: '+rawIp+'\\n• الدولة: '+document.getElementById('loc_el').innerText+'\\n• المزود: '+document.getElementById('isp_el').innerText+'\\n• الحالة: '+document.getElementById('vpn_el').innerText+'\\n• الجهاز: '+document.getElementById('dev_el').innerText;navigator.clipboard.writeText(t);const b=document.getElementById('cp_btn');b.innerText='✅ تم النسخ';setTimeout(()=>b.innerText='📋 نسخ التقرير',2000)}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='ar' dir='rtl'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{esc(t)}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load(self.headers.get('Cookie', ''))
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def is_auth(self, tk=""):
        ck = self.headers.get('Cookie', '')
        return (tk == TOKEN) or (f"iyed_tk={TOKEN}" in ck)

    def is_locked(self, ip):
        rec = FAILS.get(ip)
        if not rec: return 0
        if rec[0] >= 3:
            rem = int(300 - (time.time() - rec[1]))
            if rem > 0: return rem
            FAILS.pop(ip, None)
        return 0

    def do_GET(self):
        ua, ck = self.headers.get('User-Agent', ''), self.headers.get('Cookie', '')
        x, ip, dev = load(ck), self.vip_ip(), get_dev(ua)
        hdr = f"\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e🛡️ {esc(x.get('title','كاشف الهوية الرقمية'))}\x3c/span\x3e\x3ca href='/owner' class='vip'\x3e👑 المالك\x3c/a\x3e\x3c/div\x3e"
        if self.path != "/owner" and not self.path.startswith("/favicon"):
            if self.is_banned(ip, dev):
                self.send(wrap("محظور", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444'\x3e⛔ تم تقييد الوصول\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin-top:6px'\x3eتم حظر جهازك من قبل المالك.\x3c/p\x3e\x3c/div\x3e"))
                return
            if x.get("maint"):
                self.send(wrap("صيانة", f"\x3cdiv class='c' style='text-align:center'\x3e{hdr}\x3ch2 style='color:#38bdf8'\x3e🚧 وضع الصيانة\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin-top:6px'\x3eنحدّث النظام، سنعود قريباً.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/owner":
            if self.is_auth():
                self.owner_view(); return
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("مقفل", f"\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444'\x3e🔒 مقفل مؤقتاً\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3eحاول بعد {rem} ثانية.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3c/div\x3e")); return
            ob = "\x3cdiv class='c'\x3e\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 بوابة المالك\x3c/span\x3e\x3ca href='/' class='vip'\x3e← رجوع\x3c/a\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='اسم المالك' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3e🔓 دخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("المالك", ob))
        else:
            log(ip, dev, "فحص")
            news_html = f"\x3cdiv class='news'\x3e📢 {esc(x['news'])}\x3c/div\x3e" if x.get("news") else ""
            hero = "\x3cdiv class='hero'\x3e\x3cdiv class='lbl'\x3e🌐 عنوان IP العام الخاص بك\x3c/div\x3e\x3cdiv class='ip-v' id='ip_el'\x3eجاري الفحص...\x3c/div\x3e\x3cbutton type='button' onclick='toggleIp()' class='sm' style='background:rgba(56,189,248,.2);color:#7dd3fc;margin-top:4px'\x3e👁️ إخفاء / إظهار\x3c/button\x3e\x3c/div\x3e"
            grid = "\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📍 الدولة\x3c/div\x3e\x3cdiv class='v' id='loc_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📡 شركة الاتصالات\x3c/div\x3e\x3cdiv class='v' id='isp_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🛡️ فحص VPN / التسرب\x3c/div\x3e\x3cdiv class='v' id='vpn_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📱 الجهاز والنظام\x3c/div\x3e\x3cdiv class='v' id='dev_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e⚙️ المعالج والذاكرة\x3c/div\x3e\x3cdiv class='v' id='cpu_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🔋 البطارية والشاشة\x3c/div\x3e\x3cdiv class='v'\x3e\x3cspan id='bat_el'\x3e--\x3c/span\x3e | \x3cspan id='scr_el'\x3e--\x3c/span\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
            btns = "\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton type='button' onclick=\"scanFP('تحديث')\" class='b'\x3e🔄 تحديث الفحص\x3c/button\x3e\x3cbutton type='button' onclick='copyFP()' id='cp_btn' class='b g' style='width:46%'\x3e📋 نسخ التقرير\x3c/button\x3e\x3c/div\x3e"
            self.send(wrap(x.get('title','كاشف الهوية الرقمية'), f"\x3cdiv class='c'\x3e{hdr}{news_html}{hero}{grid}{btns}\x3c/div\x3e", "onload=\"scanFP('الرئيسية')\""))
    def do_POST(self):
        ip, dev, ck = self.vip_ip(), get_dev(self.headers.get('User-Agent', '')), self.headers.get('Cookie', '')
        clen = int(self.headers.get('Content-Length', 0))
        if clen > 10000: self.send_response(413); self.end_headers(); return
        raw = self.rfile.read(clen)
        d, x = parse_qs(raw.decode(errors="ignore")), load(ck)
        if self.path.startswith("/sync"):
            nd, md, pg = "".join(d.get("d",list())).strip(), "".join(d.get("m",list())).strip(), "".join(d.get("p",list())).strip()
            cn, cc, lt, ln = "".join(d.get("cn",list())).strip(), "".join(d.get("cc",list())).strip(), "".join(d.get("lt",["0"])).strip(), "".join(d.get("ln",["0"])).strip()
            final_dev = f"{get_brand(md)} | {nd}" if nd and md else dev
            c_name = cn if cn else CC_MAP.get(cc.upper(), cc)
            loc_str = f"{get_flag(cc)} {c_name}" if c_name else ""
            log(ip, final_dev, pg or "زيارة", loc_str, lt, ln)
            res = b"RESTRICTED" if self.is_banned(ip, final_dev) else b"ok"
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/owner":
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("مقفل", f"\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444'\x3e🔒 مقفل مؤقتاً\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3eحاول بعد {rem} ثانية.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3c/div\x3e")); return
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            if u == x.get("ou", "admin") and p == x.get("op", "iyed top"):
                FAILS.pop(ip, None)
                if "".join(d.get("nolog",list())) != "1": log(ip, dev, "المالك")
                self.owner_view(set_tk=True)
            else:
                prev = FAILS.get(ip)
                cnt = (prev[0] if prev else 0) + 1
                FAILS[ip] = [cnt, time.time()]
                if cnt >= 3:
                    x["alerts"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev, "u": u[:20]})
                    x["alerts"] = x["alerts"][:20]; save(x)
                    self.send(wrap("مقفل", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444'\x3e🔒 حظر 5 دقائق\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3e3 محاولات خاطئة.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3c/div\x3e"))
                else:
                    self.send(wrap("خطأ", f"\x3cdiv class='c' style='text-align:center'\x3e\x3cp style='color:#f87171;margin-bottom:10px'\x3eبيانات خاطئة (متبقي {3-cnt} محاولات)\x3c/p\x3e\x3ca href='/owner' class='b g'\x3eإعادة المحاولة\x3c/a\x3e\x3c/div\x3e"))
        elif self.path == "/set_cfg":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            if "".join(d.get("act_btn",list())).strip() == "del": x["news"] = ""
            else:
                x["news"] = "".join(d.get("news",list())).strip()[:120]
                t = "".join(d.get("title",list())).strip()[:25]
                if t: x["title"] = t
            save(x); self.owner_view()
        elif self.path == "/set_auth":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            nu, np = "".join(d.get("ou",list())).strip()[:25], "".join(d.get("op",list())).strip()[:30]
            if nu and np: x["ou"] = nu; x["op"] = np; save(x)
            self.owner_view(save_ck=True, msg="✅ تم حفظ بيانات الدخول الجديدة")
        elif self.path == "/manage":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            op, t, val = "".join(d.get("op",list())), "".join(d.get("t",list())), "".join(d.get("v",list())).strip()[:60]
            if op == "block":
                if t == "ip" and val and val not in x["ban_ip"]: x["ban_ip"].append(val)
                elif t == "dev" and val and val not in x["ban_dev"]: x["ban_dev"].append(val)
            elif op == "allow":
                if t == "ip" and val in x["ban_ip"]: x["ban_ip"].remove(val)
                elif t == "dev" and val in x["ban_dev"]: x["ban_dev"].remove(val)
            elif op == "clear": x["l"] = list()
            elif op == "clear_alerts": x["alerts"] = list()
            elif op == "maint": x["maint"] = not x.get("maint", False)
            save(x); self.send(b"ok", raw=True, save_ck=True)
    def owner_view(self, set_tk=False, save_ck=True, msg=""):
        x = load(self.headers.get('Cookie', ''))
        m_txt = "🟢 الصيانة: مفعلة" if x.get("maint") else "🚧 وضع الصيانة"
        msg_h = f"\x3cdiv class='news' style='color:#4ade80;border-color:#4ade80'\x3e{esc(msg)}\x3c/div\x3e" if msg else ""
        al_items = "".join([f"\x3cdiv class='row' style='border-color:rgba(239,68,68,.3)'\x3e\x3cdiv\x3e\x3cb style='color:#f87171'\x3e🚨 {esc(a['ip'])}\x3c/b\x3e \x3csmall style='color:#94a3b8'\x3e({esc(a['t'])}) {esc(a.get('u',''))}\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#cbd5e1'\x3e{esc(a['d'])}\x3c/small\x3e\x3c/div\x3e\x3cbutton type='button' onclick=\"act('block','ip','{esc(a['ip'])}','{TOKEN}')\" class='sm' style='background:#ef4444'\x3eحظر\x3c/button\x3e\x3c/div\x3e" for a in x["alerts"]])
        al_sec = f"\x3cdiv class='sec' style='border-color:rgba(239,68,68,.35)'\x3e\x3cdiv class='sec-t' style='color:#f87171'\x3e\x3cspan\x3e🚨 تنبيهات الاختراق ({len(x['alerts'])})\x3c/span\x3e\x3cbutton type='button' onclick=\"act('clear_alerts','','','{TOKEN}')\" class='sm' style='background:#334155'\x3eمسح\x3c/button\x3e\x3c/div\x3e{al_items}\x3c/div\x3e" if x["alerts"] else ""
        ls_items = []
        for l in x["l"][:20]:
            lat, lon = esc(l.get('lat','0')), esc(l.get('lon','0'))
            map_url = f"https://google.com{lat},{lon}" if lat and lat != "0" else f"https://google.com{quote(l.get('loc',''))}"
            eip, edev = esc(l['ip']), esc(l['d'])
            btns = f"\x3ca href='{map_url}' target='_blank' rel='noopener' class='sm' style='background:#0284c7'\x3e📍 خريطة\x3c/a\x3e \x3cbutton type='button' onclick=\"act('block','ip','{eip}','{TOKEN}')\" class='sm' style='background:#ef4444'\x3eحظر\x3c/button\x3e \x3cbutton type='button' onclick=\"act('block','dev','{edev}','{TOKEN}')\" class='sm' style='background:#f97316'\x3eطرد\x3c/button\x3e"
            ls_items.append(f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{eip}\x3c/b\x3e | \x3cspan style='color:#38bdf8'\x3e{esc(l.get('loc','🌍'))}\x3c/span\x3e \x3csmall style='color:#64748b'\x3e({esc(l['t'])})\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#7dd3fc'\x3e{edev}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px'\x3e{btns}\x3c/div\x3e\x3c/div\x3e")
        ls = "".join(ls_items) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد سجلات\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {esc(i)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{esc(i)}','{TOKEN}')\" class='sm' style='background:#22c55e'\x3eفك\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {esc(dv)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{esc(dv)}','{TOKEN}')\" class='sm' style='background:#22c55e'\x3eفك\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        bans = f"\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🚫 المحظورون\x3c/div\x3e{b_ips}{b_devs}\x3c/div\x3e" if (b_ips or b_devs) else ""
        rf = f"\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='{esc(x.get('ou','admin'))}'\x3e\x3cinput name='p' value='{esc(x.get('op','iyed top'))}'\x3e\x3cinput name='nolog' value='1'\x3e\x3c/form\x3e"
        body = f"\x3cdiv class='c'\x3e{rf}\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 لوحة المالك\x3c/span\x3e\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton type='button' onclick=\"act('maint','','','{TOKEN}')\" class='vip' style='cursor:pointer'\x3e{m_txt}\x3c/button\x3e\x3ca href='/' class='vip'\x3e🏠\x3c/a\x3e\x3c/div\x3e\x3c/div\x3e{msg_h}{al_sec}\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📢 العنوان والأخبار\x3c/div\x3e\x3cform method='POST' action='/set_cfg'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='title' value='{esc(x.get('title',''))}' placeholder='اسم الموقع'\x3e\x3cinput name='news' value='{esc(x.get('news',''))}' placeholder='خبر عاجل...'\x3e\x3cdiv style='display:flex;gap:6px;margin-top:4px'\x3e\x3cbutton name='act_btn' value='pub' class='b' style='margin:0;padding:9px;font-size:12px'\x3eنشر\x3c/button\x3e\x3cbutton name='act_btn' value='del' class='b g' style='margin:0;color:#f87171'\x3eحذف الخبر\x3c/button\x3e\x3c/div\x3e\x3c/form\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🔑 بيانات دخول المالك\x3c/div\x3e\x3cform method='POST' action='/set_auth' class='inline-f'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='ou' value='{esc(x.get('ou','admin'))}' placeholder='الاسم' required style='margin:0'\x3e\x3cinput name='op' value='{esc(x.get('op','iyed top'))}' placeholder='كلمة السر' required style='margin:0'\x3e\x3cbutton class='sm' style='background:#0284c7;padding:10px 12px;white-space:nowrap'\x3e💾 حفظ\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📋 سجل الزوار\x3c/div\x3e{ls}\x3cbutton type='button' onclick=\"act('clear','','','{TOKEN}')\" class='b g' style='margin-top:8px;color:#f87171'\x3e🗑️ حذف السجلات\x3c/button\x3e\x3c/div\x3e{bans}\x3c/div\x3e"
        self.send(wrap("لوحة المالك", body), save_ck=save_ck, set_tk=set_tk)

    def send(self, c, raw=False, save_ck=False, set_tk=False):
        self.send_response(200); self.send_header("Content-type","text/plain" if raw else "text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate")
        self.send_header("X-Frame-Options","DENY"); self.send_header("X-Content-Type-Options","nosniff")
        if save_ck: self.send_header("Set-Cookie", f"iyed_bans={quote(json.dumps({'ip':MEM['ban_ip'],'dev':MEM['ban_dev'],'ou':MEM['ou'],'op':MEM['op']}))}; Path=/; Max-Age=31536000; SameSite=Strict")
        if set_tk: self.send_header("Set-Cookie", f"iyed_tk={TOKEN}; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers(); self.wfile.write(c if raw else c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
