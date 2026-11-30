from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote, unquote
import datetime, json, os, time, re

DB = "db.json"
MEM = {"l": list(), "ban_ip": list(), "ban_dev": list(), "maint": False, "news": "", "title": "NetPulse Speed & Ping Lab"}

def load(ck=""):
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            for k in ("l", "ban_ip", "ban_dev"): MEM[k] = x.get(k, MEM[k])
            for k in ("maint", "news", "title"): MEM[k] = x.get(k, MEM[k])
        except Exception: pass
    if ck:
        m = re.search(r'iyed_bans=([^;]+)', ck)
        if m:
            try:
                b = json.loads(unquote(m.group(1)))
                if not MEM["ban_ip"]: MEM["ban_ip"] = b.get("ip", list())
                if not MEM["ban_dev"]: MEM["ban_dev"] = b.get("dev", list())
            except Exception: pass
    return MEM

def save(x):
    MEM.update(x)
    try: json.dump(MEM, open(DB, "w", encoding="utf-8"))
    except Exception: pass

def get_flag(cc):
    return "".join(chr(127397 + ord(c)) for c in cc.upper()) if cc and len(cc) == 2 else "🌍"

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
    return "Web Browser"

def log(ip, dev, a, s, loc="", lat="0", lon="0"):
    x, now = load(), time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and first.get("a") == a and (now - first.get("ts", 0) < 15):
        if dev and "(" in dev: first["d"] = dev
        if loc: first["loc"] = loc; first["lat"] = lat; first["lon"] = lon
        first["ts"] = now
    else:
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M:%S"), "ip": ip, "d": dev, "loc": loc or "🌍 Detecting...", "lat": lat, "lon": lon, "a": a, "s": s})
    x["l"] = x["l"][:50]; save(x)

CSS = "*{box-sizing:border-box;margin:0;padding:0;font-family:'Segoe UI',Tahoma,sans-serif}body{background:#050811;background-image:radial-gradient(circle at 50% 0%,rgba(56,189,248,.18),transparent 60%),linear-gradient(rgba(56,189,248,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(56,189,248,.04) 1px,transparent 1px);background-size:100% 100%,28px 28px,28px 28px;color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:15px}.c{background:rgba(11,17,32,.9);backdrop-filter:blur(14px);border:1px solid rgba(56,189,248,.35);border-radius:22px;padding:22px;width:100%;max-width:480px;box-shadow:0 20px 50px rgba(0,0,0,.7),0 0 30px rgba(56,189,248,.12)}input{width:100%;padding:11px;border-radius:11px;border:1px solid #1e293b;background:#060b16;color:#fff;margin:6px 0;transition:.3s}input:focus{border-color:#38bdf8;outline:none;box-shadow:0 0 12px rgba(56,189,248,.25)}.b{width:100%;padding:12px;border:none;border-radius:12px;background:linear-gradient(135deg,#0ea5e9,#6366f1);color:#fff;font-weight:bold;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:10px;transition:.3s;box-shadow:0 4px 15px rgba(14,165,233,.3)}.b:hover{transform:translateY(-2px);box-shadow:0 8px 22px rgba(99,102,241,.45)}.b:disabled{opacity:.6;cursor:not-allowed;transform:none}.g{background:#111827;border:1px solid #1f2937;box-shadow:none;margin-top:0;margin-bottom:8px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:12px 0}.box{background:linear-gradient(180deg,#090f1d,#060a14);padding:12px;border-radius:14px;text-align:center;border:1px solid rgba(56,189,248,.15)}.v{font-size:20px;font-weight:bold;color:#38bdf8;margin-top:4px}.row{display:flex;justify-content:space-between;align-items:center;background:#070c18;padding:9px 12px;border-radius:10px;margin:6px 0;font-size:12px;border:1px solid #1e293b;gap:6px}@keyframes shine{0%{background-position:0% 50%;box-shadow:0 0 10px rgba(250,204,21,.2)}50%{background-position:100% 50%;box-shadow:0 0 22px rgba(250,204,21,.55)}100%{background-position:0% 50%;box-shadow:0 0 10px rgba(250,204,21,.2)}}.owner-banner{display:flex;justify-content:space-between;align-items:center;padding:10px 14px;margin-bottom:14px;border-radius:13px;text-decoration:none;color:#090d16;font-weight:bold;font-size:13px;background:linear-gradient(270deg,#f59e0b,#fde047,#d97706,#fef08a);background-size:300% 300%;animation:shine 4s ease infinite;border:1px solid #fef08a}.royal-box{border:1px solid rgba(250,204,21,.55);box-shadow:0 0 40px rgba(250,204,21,.18)}.royal-btn{background:linear-gradient(90deg,#d97706,#facc15,#d97706);color:#090d16;font-weight:bold;box-shadow:0 4px 15px rgba(250,204,21,.3)}.sec{background:#060b16;padding:12px;border-radius:14px;border:1px solid #1e293b;margin-top:12px}.sec-t{color:#facc15;font-size:13px;font-weight:bold;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center}.badge{background:#070c18;border:1px solid rgba(56,189,248,.35);border-radius:11px;padding:10px;margin-top:12px;font-size:12px;text-align:center;color:#c084fc}.sm{padding:5px 8px;border:none;color:#fff;border-radius:6px;font-size:11px;cursor:pointer;font-weight:bold;text-decoration:none;display:inline-block}.news{background:rgba(250,204,21,.12);border:1px solid rgba(250,204,21,.45);color:#fde047;padding:9px 12px;border-radius:11px;font-size:12px;margin-bottom:12px;text-align:center;font-weight:bold}.gauge{width:170px;height:95px;margin:0 auto 6px;position:relative;display:flex;align-items:flex-end;justify-content:center}.gauge svg{width:170px;height:95px;overflow:visible}.g-val{position:absolute;bottom:4px;font-size:22px;font-weight:bold;color:#fff;text-shadow:0 0 12px rgba(56,189,248,.7)}.g-sub{font-size:10px;color:#38bdf8;text-align:center;margin-bottom:6px}"
JS = "\x3cscript\x3easync function detectDev(pg){let txt='',cip='',md='',cn='',cc='',lt='0',ln='0';try{const g=await fetch('https://ipwho.is');const j=await g.json();if(j.success){cip=j.ip||'';cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0')}}catch(e){try{const g2=await fetch('https://ipapi.co');const j2=await g2.json();cip=j2.ip||'';cn=j2.country_name||'';cc=j2.country_code||'';lt=String(j2.latitude||'0');ln=String(j2.longitude||'0')}catch(e2){}}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,ip:cip,cn:cn,cc:cc,lt:lt,ln:ln})});if((await r.text())==='RESTRICTED')location.reload()}async function act(op,t,v){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v})});document.getElementById('rf_form').submit()}function setGauge(mbps){const arc=document.getElementById('g_arc'),txt=document.getElementById('g_txt');if(!arc)return;arc.style.strokeDashoffset=220-(220*Math.min(mbps/100,1));txt.innerText=mbps+' Mbps'}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='en' dir='ltr'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{t}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
OWNER_BTN = "\x3ca href='/owner' class='owner-banner'\x3e\x3cspan\x3e👑 Owner Panel\x3c/span\x3e\x3cspan style='background:#090d16;color:#facc15;padding:3px 10px;border-radius:8px;font-size:11px'\x3eVIP Access ⚡\x3c/span\x3e\x3c/a\x3e"

class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load(self.headers.get('Cookie', ''))
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def do_GET(self):
        ua, ck = self.headers.get('User-Agent', ''), self.headers.get('Cookie', '')
        x, ip, dev = load(ck), self.vip_ip(), get_dev(ua)
        if self.path != "/owner" and not self.path.startswith(("/ping", "/dl", "/favicon")):
            if self.is_banned(ip, dev):
                self.send(wrap("Access Restricted", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444;margin-bottom:10px'\x3e⛔ Access Restricted\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eYour device or IP has been blocked by the Owner.\x3c/p\x3e\x3c/div\x3e"))
                return
            if x.get("maint"):
                self.send(wrap("Maintenance", f"\x3cdiv class='c' style='text-align:center;border-color:#facc15'\x3e{OWNER_BTN}\x3ch2 style='color:#facc15;margin:10px 0'\x3e🚧 Under Maintenance\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eWe are currently upgrading our servers. Back shortly.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/owner":
            ob = f"\x3cdiv class='c royal-box'\x3e\x3ca href='/' class='b g'\x3e🏠 Home\x3c/a\x3e\x3cdiv style='text-align:center;margin:10px 0 14px'\x3e\x3cdiv style='font-size:34px'\x3e👑\x3c/div\x3e\x3ch2 style='color:#facc15;font-size:20px;text-shadow:0 0 12px rgba(250,204,21,.5)'\x3eOwner Portal\x3c/h2\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='Owner Username' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cinput type='password' name='p' placeholder='Password' required style='border-color:rgba(250,204,21,.4)'\x3e\x3cbutton class='b royal-btn'\x3e🔓 Unlock Dashboard\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("Owner Login", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "Home", "👁️")
            news_html = f"\x3cdiv class='news'\x3e📢 {x['news']}\x3c/div\x3e" if x.get("news") else ""
            gauge_svg = "\x3cdiv class='gauge'\x3e\x3csvg viewBox='0 0 160 90'\x3e\x3cdefs\x3e\x3clinearGradient id='grad' x1='0%' y1='0%' x2='100%' y2='0%'\x3e\x3cstop offset='0%' stop-color='#0ea5e9'/\x3e\x3cstop offset='50%' stop-color='#8b5cf6'/\x3e\x3cstop offset='100%' stop-color='#4ade80'/\x3e\x3c/linearGradient\x3e\x3c/defs\x3e\x3cpath d='M 15 80 A 65 65 0 0 1 145 80' fill='none' stroke='#1e293b' stroke-width='12' stroke-linecap='round'/\x3e\x3cpath id='g_arc' d='M 15 80 A 65 65 0 0 1 145 80' fill='none' stroke='url(#grad)' stroke-width='12' stroke-linecap='round' stroke-dasharray='220' stroke-dashoffset='220' style='transition:stroke-dashoffset .6s ease'/\x3e\x3c/svg\x3e\x3cdiv class='g-val' id='g_txt'\x3e0.00\x3c/div\x3e\x3c/div\x3e\x3cdiv class='g-sub'\x3eLive Speed Meter (Mbps)\x3c/div\x3e"
            b = f"\x3cdiv class='c'\x3e{OWNER_BTN}{news_html}\x3cdiv style='text-align:center;margin-bottom:6px'\x3e\x3ch2 style='color:#38bdf8;font-size:18px'\x3e⚡ {x.get('title','NetPulse Speed & Ping Lab')}\x3c/h2\x3e\x3c/div\x3e{gauge_svg}\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv style='font-size:11px;color:#94a3b8'\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 Start Real Speed Test\x3c/button\x3e\x3cdiv id='qual' class='badge' style='display:none'\x3e\x3c/div\x3e\x3c/div\x3e\x3cscript\x3easync function run(){{const b=document.getElementById('btn'),q=document.getElementById('qual');b.disabled=true;q.style.display='none';b.innerText='⏳ Measuring Ping & Jitter...';let ps=Array();for(let i=0;i<6;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}let avgP=Math.round(ps.reduce((a,b)=>a+b)/6),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avgP+' ms';document.getElementById('j').innerText=jit+' ms';b.innerText='⏳ Testing Download Speed...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob();let dl=parseFloat(((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2));document.getElementById('dl').innerText=dl+' Mbps';setGauge(dl);b.innerText='⏳ Testing Upload Speed...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});document.getElementById('ul').innerText=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2)+' Mbps';q.innerHTML=dl>=25?'⚡ Rating: Ultra Fast (4K Streaming & Pro Gaming)':(dl>=8?'✨ Rating: Good (HD Video & Online Gaming)':'📶 Rating: Standard (Web Browsing & Calls)');q.style.display='block';b.disabled=false;b.innerText='🔄 Run Test Again'}}\x3c/script\x3e"
            self.send(wrap(x.get('title','NetPulse Lab'), b, "onload=\"detectDev('Home')\""))

    def do_POST(self):
        ip, dev, ck = self.vip_ip(), get_dev(self.headers.get('User-Agent', '')), self.headers.get('Cookie', '')
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load(ck)
        if self.path.startswith("/sync"):
            nd, md, pg, cip = "".join(d.get("d",list())).strip(), "".join(d.get("m",list())).strip(), "".join(d.get("p",list())).strip(), "".join(d.get("ip",list())).strip()
            cn, cc, lt, ln = "".join(d.get("cn",list())).strip(), "".join(d.get("cc",list())).strip(), "".join(d.get("lt",["0"])).strip(), "".join(d.get("ln",["0"])).strip()
            real_ip = cip if cip else ip
            final_dev = f"{get_brand(md)} | {nd}" if nd and md else dev
            loc_str = f"{get_flag(cc)} {cn}" if cn else ""
            log(real_ip, final_dev, pg or "Visit", "👁️", loc_str, lt, ln)
            res = b"RESTRICTED" if self.is_banned(real_ip, final_dev) else b"ok"
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/owner":
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            if u == "admin" and p == "iyed top":
                if "".join(d.get("nolog",list())) != "1": log(ip, dev, "Owner Login", "👑")
                self.owner_view()
            else: log(ip, dev, f"Failed Login ({u})", "❌"); self.send(wrap("Error", "\x3cdiv class='c royal-box'\x3e\x3ca href='/owner' class='b g'\x3eBack\x3c/a\x3e\x3cp style='color:#f87171;text-align:center'\x3eInvalid Owner Credentials!\x3c/p\x3e\x3c/div\x3e"))
        elif self.path == "/set_cfg":
            if "".join(d.get("act_btn",list())).strip() == "del_news": x["news"] = ""
            else:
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
            elif op == "maint": x["maint"] = not x.get("maint", False)
            save(x); self.send(b"ok", raw=True, save_ck=True)

    def owner_view(self):
        x = load(self.headers.get('Cookie', ''))
        m_txt = "🟢 Disable Maintenance" if x.get("maint") else "🚧 Maintenance Mode"
        ls_items = []
        for l in x["l"][:20]:
            map_url = f"https://google.com{l.get('lat',0)},{l.get('lon',0)}" if l.get("lat") and l.get("lat") != "0" else f"https://google.com{l.get('loc','')}"
            btns = f"\x3ca href='{map_url}' target='_blank' class='sm' style='background:#0284c7'\x3e📍 Map\x3c/a\x3e \x3cbutton type='button' onclick=\"act('block','ip','{l['ip']}')\" class='sm' style='background:#ef4444'\x3eBan IP\x3c/button\x3e \x3cbutton type='button' onclick=\"act('block','dev','{l['d']}')\" class='sm' style='background:#f97316'\x3eKick\x3c/button\x3e"
            ls_items.append(f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e | \x3cspan style='color:#38bdf8'\x3e{l.get('loc','🌍')}\x3c/span\x3e ({l['t']})\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end'\x3e{btns}\x3c/div\x3e\x3c/div\x3e")
        ls = "".join(ls_items) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eNo visitor logs yet\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {i}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{i}')\" class='sm' style='background:#22c55e'\x3eUnban\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {dv}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{dv}')\" class='sm' style='background:#22c55e'\x3eUnkick\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        bans = f"\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e\x3cspan\x3e🚫 Blocked IPs & Devices\x3c/span\x3e\x3c/div\x3e{b_ips}{b_devs}\x3c/div\x3e" if (b_ips or b_devs) else ""
        rf = "\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='admin'\x3e\x3cinput name='p' value='iyed top'\x3e\x3cinput name='nolog' value='1'\x3e\x3c/form\x3e"
        body = f"\x3cdiv class='c royal-box'\x3e{rf}\x3ca href='/' class='b g'\x3e🏠 Home\x3c/a\x3e\x3ch3 style='color:#facc15;text-align:center;margin-bottom:10px'\x3e👑 Owner Control Panel\x3c/h3\x3e\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton type='button' onclick=\"act('maint','','')\" class='b g' style='margin:0;color:#facc15;font-size:12px'\x3e{m_txt}\x3c/button\x3e\x3cbutton type='button' onclick=\"act('clear','','')\" class='b g' style='margin:0;color:#f87171;font-size:12px'\x3e🗑️ Clear Logs\x3c/button\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e\x3cspan\x3e📢 Site Title & Breaking News\x3c/span\x3e\x3c/div\x3e\x3cform method='POST' action='/set_cfg'\x3e\x3cinput name='title' value='{x.get('title','')}' placeholder='Main Site Title'\x3e\x3cinput name='news' value='{x.get('news','')}' placeholder='Breaking news banner for all visitors...'\x3e\x3cdiv style='display:flex;gap:6px;margin-top:6px'\x3e\x3cbutton name='act_btn' value='pub' class='b' style='margin:0;background:#0284c7'\x3e📢 Publish\x3c/button\x3e\x3cbutton name='act_btn' value='del_news' class='b g' style='margin:0;color:#f87171'\x3e🗑️ Remove News\x3c/button\x3e\x3c/div\x3e\x3c/form\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e\x3cspan\x3e📋 Visitor Logs & Countries\x3c/span\x3e\x3c/div\x3e{ls}\x3c/div\x3e{bans}\x3c/div\x3e"
        self.send(wrap("Owner Panel", body), save_ck=True)

    def send(self, c, raw=False, save_ck=False):
        self.send_response(200); self.send_header("Content-type","text/plain" if raw else "text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate")
        if save_ck: self.send_header("Set-Cookie", f"iyed_bans={quote(json.dumps({'ip':MEM['ban_ip'],'dev':MEM['ban_dev']}))}; Path=/; Max-Age=31536000")
        self.end_headers(); self.wfile.write(c if raw else c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
