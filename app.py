from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote, unquote
import datetime, json, os, time, re, urllib.request, html, secrets

DB = "db.json"
TOKEN = secrets.token_hex(24)
FAILS = {}
MEM = {"l": list(), "alerts": list(), "ban_ip": list(), "ban_dev": list(), "admins": list(), "maint": False, "news": "", "title": "PLASMA SPEED", "ou": "admin", "op": "iyed top"}
CC_MAP = {"TN":"Tunisia","DE":"Germany","FR":"France","US":"USA","GB":"UK","SA":"Saudi Arabia","AE":"UAE","EG":"Egypt","MA":"Morocco","DZ":"Algeria","IT":"Italy","ES":"Spain","CA":"Canada","TR":"Turkey","QA":"Qatar","KW":"Kuwait"}

def esc(s): return html.escape(str(s or ""), quote=True)

def load(ck=""):
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            for k in ("l", "alerts", "ban_ip", "ban_dev", "admins", "maint", "news", "title", "ou", "op"): MEM[k] = x.get(k, MEM[k])
        except Exception: pass
    if ck:
        m = re.search(r'iyed_bans=([^;]+)', ck)
        if m:
            try:
                b = json.loads(unquote(m.group(1)))
                if not MEM["ban_ip"]: MEM["ban_ip"] = b.get("ip", list())
                if not MEM["ban_dev"]: MEM["ban_dev"] = b.get("dev", list())
                if not MEM["admins"]: MEM["admins"] = b.get("adm", list())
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
    return "Web Browser"

def log(ip, dev, a, loc="", lat="0", lon="0", isp="Unknown", vpn="✅ Direct", cpu="?", bat="?", scr="?"):
    x, now = load(), time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and (now - first.get("ts", 0) < 20):
        if dev and "(" in dev: first["d"] = dev[:60]
        if loc: first["loc"] = loc[:40]; first["lat"] = lat[:15]; first["lon"] = lon[:15]
        if isp != "Unknown": first["isp"] = isp[:35]
        if vpn: first["vpn"] = vpn[:25]
        if cpu != "?": first["cpu"] = cpu[:25]
        if bat != "?": first["bat"] = bat[:15]
        if scr != "?": first["scr"] = scr[:15]
        first["ts"] = now
    else:
        c_loc = (loc or srv_geo(ip) or "🌍 Global")[:40]
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M"), "ip": ip[:45], "d": dev[:60], "loc": c_loc, "lat": lat[:15], "lon": lon[:15], "a": a[:20], "isp": isp[:35], "vpn": vpn[:25], "cpu": cpu[:25], "bat": bat[:15], "scr": scr[:15]})
    x["l"] = x["l"][:50]; save(x)
CSS = ":root{--ac:#38bdf8;--gl:rgba(56,189,248,.35);--bg2:#0c192c}body.st-bad{--ac:#ff2a5f;--gl:rgba(255,42,95,.55);--bg2:#2a0814}body.st-mid{--ac:#ff9e00;--gl:rgba(255,158,0,.45);--bg2:#261705}body.st-pro{--ac:#00ff9d;--gl:rgba(0,255,157,.5);--bg2:#042419}@keyframes spinRing{to{transform:rotate(360deg)}}@keyframes ownerGlow{0%,100%{box-shadow:0 0 12px rgba(251,191,36,.45),0 0 22px var(--gl)}50%{box-shadow:0 0 24px rgba(251,191,36,.9),0 0 34px var(--gl)}}*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;transition:border-color .5s,box-shadow .5s,color .4s,background .5s}body{background:radial-gradient(circle at 50% 0%,var(--bg2),#05060a 72%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:12px}.c{background:rgba(11,14,23,.86);backdrop-filter:blur(28px);border:1.5px solid var(--ac);border-radius:32px;padding:18px;width:100%;max-width:430px;box-shadow:0 25px 70px rgba(0,0,0,.95),0 0 38px var(--gl)}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.logo{font-weight:900;font-size:17px;letter-spacing:1px;color:var(--ac);text-shadow:0 0 18px var(--gl)}.vip{padding:7px 15px;border-radius:99px;background:linear-gradient(135deg,#fbbf24,#f59e0b);color:#05060a;font-weight:900;font-size:11px;letter-spacing:.8px;text-decoration:none;animation:ownerGlow 2.4s infinite}.vip:hover{transform:scale(1.07)}.badge{display:inline-block;margin:0 auto 8px;padding:6px 14px;border-radius:99px;background:rgba(0,0,0,.6);border:1px solid var(--ac);font-size:11px;font-weight:800;color:var(--ac);box-shadow:0 0 16px var(--gl);letter-spacing:.4px}.radar{width:168px;height:168px;margin:2px auto 8px;position:relative;display:flex;align-items:center;justify-content:center}.radar svg{width:168px;height:168px;transform:rotate(-90deg)}.r-spin{position:absolute;inset:8px;border-radius:50%;border:2px dashed var(--ac);opacity:.35;animation:spinRing 14s linear infinite}.r-center{position:absolute;text-align:center}.r-num{font-size:34px;font-weight:900;color:#fff;text-shadow:0 0 24px var(--gl);line-height:1}.r-unit{font-size:10px;font-weight:900;color:var(--ac);letter-spacing:1.8px;margin-top:3px}.wave{width:100%;height:32px;display:block;margin:2px 0 8px}.duo{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}.card-m{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.09);border-radius:18px;padding:10px;position:relative;overflow:hidden}.card-m:hover{border-color:var(--ac);box-shadow:0 0 18px var(--gl)}.prog{height:4px;background:rgba(255,255,255,.08);border-radius:9px;margin-top:6px;overflow:hidden}.fill{height:100%;width:0%;background:var(--ac);box-shadow:0 0 10px var(--ac);transition:width .4s ease}.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}.mini{background:rgba(0,0,0,.5);border:1px solid rgba(255,255,255,.08);border-radius:14px;padding:8px 4px;text-align:center}.lbl{font-size:10px;color:#94a3b8;font-weight:700;margin-bottom:2px;letter-spacing:.4px}.v{font-size:14px;font-weight:900;color:#fff}.b{width:100%;padding:13px;border:none;border-radius:16px;background:var(--ac);color:#05060a;font-weight:900;font-size:13px;letter-spacing:.6px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px;box-shadow:0 0 24px var(--gl)}.b:hover{transform:translateY(-2px);filter:brightness(1.1)}.b:disabled{opacity:.5;transform:none}.g{background:rgba(255,255,255,.07);color:#f8fafc;box-shadow:none;font-size:12px;padding:11px}.tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:rgba(0,0,0,.55);padding:5px;border-radius:16px;border:1px solid rgba(255,255,255,.1);margin-bottom:12px}.tab{padding:9px;border:none;border-radius:12px;background:transparent;color:#94a3b8;font-weight:800;font-size:11px;cursor:pointer}.tab.act{background:var(--ac);color:#05060a;font-weight:900;box-shadow:0 0 16px var(--gl)}input{width:100%;padding:10px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(0,0,0,.6);color:#fff;margin:4px 0;font-size:12px}input:focus{border-color:var(--ac);outline:none}.row{display:flex;justify-content:space-between;align-items:center;background:rgba(0,0,0,.55);padding:9px 11px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.09);gap:6px}.sec{background:rgba(255,255,255,.02);padding:12px;border-radius:20px;border:1px solid rgba(255,255,255,.1);margin-top:10px}.sec-t{color:var(--ac);font-size:11px;font-weight:900;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center}.sm{padding:5px 8px;border:none;color:#fff;border-radius:9px;font-size:10px;cursor:pointer;font-weight:800;text-decoration:none}.news{background:rgba(255,255,255,.05);border:1px solid var(--ac);color:#fff;padding:8px 12px;border-radius:14px;font-size:12px;margin-bottom:10px;text-align:center;font-weight:700}.modal{display:none;position:fixed;inset:0;background:rgba(2,6,23,.88);backdrop-filter:blur(12px);z-index:99;justify-content:center;align-items:center;padding:14px}.id-card{background:linear-gradient(135deg,#09192f,#1b1035,#061826);border:1.5px solid #00ff9d;border-radius:24px;padding:16px;width:100%;max-width:390px;box-shadow:0 0 45px rgba(0,255,157,.4)}.id-top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(0,255,157,.25);padding-bottom:8px;margin-bottom:10px}.chip{width:34px;height:24px;border-radius:6px;background:linear-gradient(135deg,#00ff9d,#38bdf8);border:1px solid #fff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.box{background:rgba(255,255,255,.04);padding:10px;border-radius:16px;border:1px solid rgba(255,255,255,.1);text-align:center}.inline-f{display:flex;gap:6px;align-items:center}"
JS = "\x3cscript\x3elet resTxt='',wvPhase=0,wvAmp=2;function swAdm(t){document.getElementById('adm_1').style.display=t==='1'?'block':'none';document.getElementById('adm_2').style.display=t==='2'?'block':'none';document.getElementById('at_1').className='tab'+(t==='1'?' act':'');document.getElementById('at_2').className='tab'+(t==='2'?' act':'')}function showCard(ip,loc,dev,isp,vpn,cpu,bat,scr){document.getElementById('c_ip').innerText=ip;document.getElementById('c_loc').innerText=loc;document.getElementById('c_dev').innerText=dev;document.getElementById('c_isp').innerText=isp;document.getElementById('c_vpn').innerText=vpn;document.getElementById('c_cpu').innerText=cpu;document.getElementById('c_bat').innerText=bat+' | '+scr;document.getElementById('card_mod').style.display='flex'}function setRing(mbps){const c=document.getElementById('r_prog'),t=document.getElementById('r_num');if(!c)return;c.style.strokeDashoffset=440-(440*Math.min(mbps/100,1));t.innerText=mbps}function drawWave(){const cv=document.getElementById('wv');if(!cv)return;const ctx=cv.getContext('2d'),w=cv.width,h=cv.height;ctx.clearRect(0,0,w,h);ctx.beginPath();ctx.strokeStyle=getComputedStyle(document.body).getPropertyValue('--ac').trim()||'#38bdf8';ctx.lineWidth=2.5;for(let x=0;x<w;x++){let y=h/2+Math.sin(x*0.04+wvPhase)*wvAmp*Math.sin(x/w*Math.PI);x===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.stroke();wvPhase+=0.18;requestAnimationFrame(drawWave)}async function scanFP(pg){let txt='',md='',cn='',cc='',lt='0',ln='0',isp='Unknown',vpn='✅ Direct',cpu=(navigator.hardwareConcurrency||'?')+' Cores / '+(navigator.deviceMemory||'?')+' GB',scr=screen.width+'×'+screen.height,bat='N/A';if(navigator.getBattery){try{const bt=await navigator.getBattery();bat=Math.round(bt.level*100)+'%'+(bt.charging?' ⚡':'')}catch(e){}}try{const g=await fetch('https://ipwho.is');const j=await g.json();if(j.success){cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0');isp=(j.connection&&j.connection.isp)||'Unknown';if(j.security&&(j.security.vpn||j.security.proxy||j.security.tor))vpn='⚠️ VPN / Proxy'}}catch(e){}if(!cc){try{const g2=await fetch('https://ipapi.co');const j2=await g2.json();cn=j2.country_name||'';cc=j2.country_code||'';lt=String(j2.latitude||'0');ln=String(j2.longitude||'0');isp=j2.org||isp}catch(e2){}}if(!cc){try{const g3=await fetch('https://country.is');const j3=await g3.json();cc=j3.country||''}catch(e3){}}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,cn:cn,cc:cc,lt:lt,ln:ln,isp:isp,vpn:vpn,cpu:cpu,bat:bat,scr:scr})});if((await r.text())==='RESTRICTED')location.reload()}async function act(op,t,v,tk){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v,tk:tk})});document.getElementById('rf_form').submit()}\x3c/script\x3e"
wrap = lambda t, b, ex="": f"\x3c!DOCTYPE html\x3e\x3chtml lang='en' dir='ltr'\x3e\x3chead\x3e\x3cmeta charset='UTF-8'\x3e\x3cmeta name='viewport' content='width=device-width,initial-scale=1'\x3e\x3cmeta http-equiv='Cache-Control' content='no-store'\x3e\x3ctitle\x3e{esc(t)}\x3c/title\x3e\x3cstyle\x3e{CSS}\x3c/style\x3e{JS}\x3c/head\x3e\x3cbody {ex}\x3e{b}\x3c/body\x3e\x3c/html\x3e"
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
        if isinstance(rec, list) and rec >= 3:
            rem = int(300 - (time.time() - rec))
            if rem > 0: return rem
            FAILS.pop(ip, None)
        return 0

    def do_GET(self):
        ua, ck = self.headers.get('User-Agent', ''), self.headers.get('Cookie', '')
        x, ip, dev = load(ck), self.vip_ip(), get_dev(ua)
        hdr = f"\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e⚡ {esc(x.get('title','PLASMA SPEED'))}\x3c/span\x3e\x3ca href='/owner' class='vip'\x3e👑 OWNER\x3c/a\x3e\x3c/div\x3e"
        if self.path != "/owner" and not self.path.startswith(("/ping", "/dl", "/favicon")):
            if self.is_banned(ip, dev):
                self.send(wrap("Access Denied", "\x3cdiv class='c' style='text-align:center;--ac:#ff2a5f;--gl:rgba(255,42,95,.5)'\x3e\x3ch2 style='color:#ff2a5f'\x3e⛔ ACCESS RESTRICTED\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin-top:6px'\x3eYour device has been blocked by the owner.\x3c/p\x3e\x3c/div\x3e"))
                return
            if x.get("maint"):
                self.send(wrap("Maintenance", f"\x3cdiv class='c' style='text-align:center'\x3e{hdr}\x3ch2 style='color:var(--ac)'\x3e🚧 MAINTENANCE MODE\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin-top:6px'\x3eUpgrading system, back shortly.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/owner":
            if self.is_auth():
                self.owner_view(); return
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("Locked", f"\x3cdiv class='c' style='text-align:center;--ac:#ff2a5f;--gl:rgba(255,42,95,.5)'\x3e\x3ch2 style='color:#ff2a5f'\x3e🔒 TEMPORARILY LOCKED\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3eTry again in {rem}s.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 HOME\x3c/a\x3e\x3c/div\x3e")); return
            ob = "\x3cdiv class='c'\x3e\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 OWNER PORTAL\x3c/span\x3e\x3ca href='/' class='vip'\x3e← BACK\x3c/a\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='Owner or Admin Username' required\x3e\x3cinput type='password' name='p' placeholder='Password' required\x3e\x3cbutton class='b'\x3e🔓 UNLOCK PANEL\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("Owner Portal", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "Home")
            news_html = f"\x3cdiv class='news'\x3e📢 {esc(x['news'])}\x3c/div\x3e" if x.get("news") else ""
            radar = "\x3cdiv class='radar'\x3e\x3cdiv class='r-spin'\x3e\x3c/div\x3e\x3csvg viewBox='0 0 160 160'\x3e\x3ccircle cx='80' cy='80' r='70' fill='none' stroke='rgba(255,255,255,.07)' stroke-width='10'/\x3e\x3ccircle id='r_prog' cx='80' cy='80' r='70' fill='none' stroke='var(--ac)' stroke-width='10' stroke-linecap='round' stroke-dasharray='440' stroke-dashoffset='440' style='transition:stroke-dashoffset .45s ease,stroke .5s'/\x3e\x3c/svg\x3e\x3cdiv class='r-center'\x3e\x3cdiv class='r-num' id='r_num'\x3e0.0\x3c/div\x3e\x3cdiv class='r-unit'\x3eMBPS\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv style='text-align:center'\x3e\x3cspan class='badge' id='st_txt'\x3e💠 SYSTEM READY • TAP TO TEST\x3c/span\x3e\x3c/div\x3e\x3ccanvas id='wv' class='wave' width='360' height='32'\x3e\x3c/canvas\x3e"
            duo = "\x3cdiv class='duo'\x3e\x3cdiv class='card-m'\x3e\x3cdiv class='lbl'\x3e⬇️ DOWNLOAD\x3c/div\x3e\x3cdiv class='v' id='dl'\x3e-- Mbps\x3c/div\x3e\x3cdiv class='prog'\x3e\x3cdiv class='fill' id='f_dl'\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv class='card-m'\x3e\x3cdiv class='lbl'\x3e⬆️ UPLOAD\x3c/div\x3e\x3cdiv class='v' id='ul'\x3e-- Mbps\x3c/div\x3e\x3cdiv class='prog'\x3e\x3cdiv class='fill' id='f_ul'\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
            trio = "\x3cdiv class='trio'\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e📶 PING\x3c/div\x3e\x3cdiv class='v' id='p'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e〰️ JITTER\x3c/div\x3e\x3cdiv class='v' id='j'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e🎯 STATUS\x3c/div\x3e\x3cdiv class='v' id='q_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
            btns = "\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e⚡ START SPEED TEST\x3c/button\x3e\x3cbutton onclick='shareRes()' class='b g' id='sh_btn' style='display:none;width:36%'\x3e📋 COPY\x3c/button\x3e\x3c/div\x3e"
            sc = f"\x3cscript\x3easync function run(){{const b=document.getElementById('btn'),sb=document.getElementById('sh_btn'),st=document.getElementById('st_txt');document.body.className='';b.disabled=true;sb.style.display='none';wvAmp=12;st.innerText='📡 MEASURING LATENCY...';b.innerText='TESTING PING...';let ps=Array();for(let i=0;i<6;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}let avgP=Math.round(ps.reduce((a,b)=>a+b)/6),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avgP+' ms';document.getElementById('j').innerText=jit+' ms';st.innerText='⬇️ TESTING DOWNLOAD SPEED...';b.innerText='DOWNLOADING...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob();let dl=parseFloat(((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(1));document.getElementById('dl').innerText=dl+' Mbps';document.getElementById('f_dl').style.width=Math.min(dl,100)+'%';setRing(dl);st.innerText='⬆️ TESTING UPLOAD SPEED...';b.innerText='UPLOADING...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});let ul=parseFloat(((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(1));document.getElementById('ul').innerText=ul+' Mbps';document.getElementById('f_ul').style.width=Math.min(ul*2,100)+'%';wvAmp=2;let q='ULTRA';if(dl<10||avgP>160){{document.body.className='st-bad';st.innerText='🔴 WEAK SIGNAL • MOVE CLOSER TO ROUTER 📶';q='WEAK'}}else if(dl<35){{document.body.className='st-mid';st.innerText='🟠 STABLE CONNECTION • GOOD FOR STREAMING 👍';q='STABLE'}}else{{document.body.className='st-pro';st.innerText='🟢 ULTRA FAST • READY FOR 4K & PRO GAMING 🚀';q='ULTRA'}}document.getElementById('q_el').innerText=q;resTxt='⚡ {esc(x.get('title','PLASMA SPEED'))}\\n⬇️ Download: '+dl+' Mbps\\n⬆️ Upload: '+ul+' Mbps\\n📶 Ping: '+avgP+' ms ('+q+')';sb.style.display='block';b.disabled=false;b.innerText='🔄 TEST AGAIN'}}function shareRes(){{navigator.clipboard.writeText(resTxt);const sb=document.getElementById('sh_btn');sb.innerText='✅ COPIED';setTimeout(()=>sb.innerText='📋 COPY',2000)}}\x3c/script\x3e"
            self.send(wrap(x.get('title','PLASMA SPEED'), f"\x3cdiv class='c'\x3e{hdr}{news_html}{radar}{duo}{trio}{btns}\x3c/div\x3e{sc}", "onload=\"drawWave();scanFP('Home')\""))
    def do_POST(self):
        ip, dev, ck = self.vip_ip(), get_dev(self.headers.get('User-Agent', '')), self.headers.get('Cookie', '')
        clen = int(self.headers.get('Content-Length', 0))
        if clen > 600000: self.send_response(413); self.end_headers(); return
        raw = self.rfile.read(clen)
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load(ck)
        if self.path.startswith("/sync"):
            nd, md, pg = "".join(d.get("d",list())).strip(), "".join(d.get("m",list())).strip(), "".join(d.get("p",list())).strip()
            cn, cc, lt, ln = "".join(d.get("cn",list())).strip(), "".join(d.get("cc",list())).strip(), "".join(d.get("lt",["0"])).strip(), "".join(d.get("ln",["0"])).strip()
            isp, vpn, cpu, bat, scr = "".join(d.get("isp",["Unknown"])).strip(), "".join(d.get("vpn",["✅ Direct"])).strip(), "".join(d.get("cpu",["?"])).strip(), "".join(d.get("bat",["?"])).strip(), "".join(d.get("scr",["?"])).strip()
            final_dev = f"{get_brand(md)} | {nd}" if nd and md else dev
            c_name = cn if cn else CC_MAP.get(cc.upper(), cc)
            loc_str = f"{get_flag(cc)} {c_name}" if c_name else ""
            log(ip, final_dev, pg or "Visit", loc_str, lt, ln, isp, vpn, cpu, bat, scr)
            res = b"RESTRICTED" if self.is_banned(ip, final_dev) else b"ok"
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/owner":
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("Locked", f"\x3cdiv class='c' style='text-align:center;--ac:#ff2a5f;--gl:rgba(255,42,95,.5)'\x3e\x3ch2 style='color:#ff2a5f'\x3e🔒 LOCKED\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3eTry again in {rem}s.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 HOME\x3c/a\x3e\x3c/div\x3e")); return
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            valid_adm = any(a.get("u") == u and a.get("p") == p for a in x.get("admins", list()))
            if (u == x.get("ou", "admin") and p == x.get("op", "iyed top")) or valid_adm:
                FAILS.pop(ip, None)
                self.owner_view(set_tk=True)
            else:
                prev = FAILS.get(ip)
                cnt = (prev if isinstance(prev, list) else 0) + 1
                FAILS[ip] = [cnt, time.time()]
                if cnt >= 3:
                    x["alerts"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev, "u": u[:20]})
                    x["alerts"] = x["alerts"][:20]; save(x)
                    self.send(wrap("Locked", "\x3cdiv class='c' style='text-align:center;--ac:#ff2a5f;--gl:rgba(255,42,95,.5)'\x3e\x3ch2 style='color:#ff2a5f'\x3e🔒 BLOCKED 5 MIN\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:12px;margin:8px 0'\x3e3 failed login attempts.\x3c/p\x3e\x3ca href='/' class='b g'\x3e🏠 HOME\x3c/a\x3e\x3c/div\x3e"))
                else:
                    self.send(wrap("Error", f"\x3cdiv class='c' style='text-align:center'\x3e\x3cp style='color:#ff2a5f;margin-bottom:10px'\x3eInvalid credentials ({3-cnt} attempts left)\x3c/p\x3e\x3ca href='/owner' class='b g'\x3eTRY AGAIN\x3c/a\x3e\x3c/div\x3e"))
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
            self.owner_view(save_ck=True, msg="✅ Owner credentials updated")
        elif self.path == "/add_adm":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            au, ap = "".join(d.get("au",list())).strip()[:25], "".join(d.get("ap",list())).strip()[:30]
            if au and ap and not any(a.get("u") == au for a in x["admins"]):
                x["admins"].append({"u": au, "p": ap}); save(x)
            self.owner_view(save_ck=True, msg="✅ Admin added successfully")
        elif self.path == "/manage":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            op, t, val = "".join(d.get("op",list())), "".join(d.get("t",list())), "".join(d.get("v",list())).strip()[:60]
            if op == "block":
                if t == "ip" and val and val not in x["ban_ip"]: x["ban_ip"].append(val)
                elif t == "dev" and val and val not in x["ban_dev"]: x["ban_dev"].append(val)
            elif op == "allow":
                if t == "ip" and val in x["ban_ip"]: x["ban_ip"].remove(val)
                elif t == "dev" and val in x["ban_dev"]: x["ban_dev"].remove(val)
            elif op == "del_adm": x["admins"] = [a for a in x["admins"] if a.get("u") != val]
            elif op == "clear": x["l"] = list()
            elif op == "clear_alerts": x["alerts"] = list()
            elif op == "maint": x["maint"] = not x.get("maint", False)
            save(x); self.send(b"ok", raw=True, save_ck=True)
    def owner_view(self, set_tk=False, save_ck=True, msg=""):
        x = load(self.headers.get('Cookie', ''))
        m_txt = "🟢 MAINT: ON" if x.get("maint") else "🚧 MAINT: OFF"
        msg_h = f"\x3cdiv class='news' style='color:#00ff9d;border-color:#00ff9d'\x3e{esc(msg)}\x3c/div\x3e" if msg else ""
        adm_tabs = "\x3cdiv class='tabs'\x3e\x3cbutton type='button' id='at_1' class='tab act' onclick=\"swAdm('1')\"\x3e👑 SYSTEM & ADMINS\x3c/button\x3e\x3cbutton type='button' id='at_2' class='tab' onclick=\"swAdm('2')\"\x3e🛡️ LOGS & PASSES\x3c/button\x3e\x3c/div\x3e"
        adms_list = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:var(--ac)'\x3e👤 {esc(a['u'])}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('del_adm','','{esc(a['u'])}','{TOKEN}')\" class='sm' style='background:#ef4444'\x3eDEL\x3c/button\x3e\x3c/div\x3e" for a in x.get("admins", list())])
        sec1 = f"\x3cdiv id='adm_1'\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📢 SITE TITLE & BROADCAST\x3c/div\x3e\x3cform method='POST' action='/set_cfg'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='title' value='{esc(x.get('title',''))}' placeholder='Site Title'\x3e\x3cinput name='news' value='{esc(x.get('news',''))}' placeholder='Breaking News...'\x3e\x3cdiv style='display:flex;gap:6px;margin-top:4px'\x3e\x3cbutton name='act_btn' value='pub' class='b' style='margin:0;padding:9px;font-size:12px'\x3ePUBLISH\x3c/button\x3e\x3cbutton name='act_btn' value='del' class='b g' style='margin:0;color:#ff2a5f'\x3eCLEAR NEWS\x3c/button\x3e\x3c/div\x3e\x3c/form\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e➕ ADD NEW ADMIN\x3c/div\x3e\x3cform method='POST' action='/add_adm' class='inline-f'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='au' placeholder='Admin User' required style='margin:0'\x3e\x3cinput name='ap' placeholder='Password' required style='margin:0'\x3e\x3cbutton class='sm' style='background:#8b5cf6;padding:10px 12px;white-space:nowrap'\x3e➕ ADD\x3c/button\x3e\x3c/form\x3e{adms_list}\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🔑 OWNER CREDENTIALS\x3c/div\x3e\x3cform method='POST' action='/set_auth' class='inline-f'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='ou' value='{esc(x.get('ou','admin'))}' placeholder='Owner User' required style='margin:0'\x3e\x3cinput name='op' value='{esc(x.get('op','iyed top'))}' placeholder='Password' required style='margin:0'\x3e\x3cbutton class='sm' style='background:var(--ac);color:#05060a;padding:10px 12px;white-space:nowrap'\x3e💾 SAVE\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e"
        al_items = "".join([f"\x3cdiv class='row' style='border-color:rgba(255,42,95,.4)'\x3e\x3cdiv\x3e\x3cb style='color:#ff2a5f'\x3e🚨 {esc(a['ip'])}\x3c/b\x3e \x3csmall style='color:#94a3b8'\x3e({esc(a['t'])}) {esc(a.get('u',''))}\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#cbd5e1'\x3e{esc(a['d'])}\x3c/small\x3e\x3c/div\x3e\x3cbutton type='button' onclick=\"act('block','ip','{esc(a['ip'])}','{TOKEN}')\" class='sm' style='background:#ef4444'\x3eBAN\x3c/button\x3e\x3c/div\x3e" for a in x["alerts"]])
        al_sec = f"\x3cdiv class='sec' style='border-color:rgba(255,42,95,.4)'\x3e\x3cdiv class='sec-t' style='color:#ff2a5f'\x3e\x3cspan\x3e🚨 SECURITY ALERTS ({len(x['alerts'])})\x3c/span\x3e\x3cbutton type='button' onclick=\"act('clear_alerts','','','{TOKEN}')\" class='sm' style='background:#334155'\x3eCLEAR\x3c/button\x3e\x3c/div\x3e{al_items}\x3c/div\x3e" if x["alerts"] else ""
        ls_items = []
        for l in x["l"][:20]:
            lat, lon = esc(l.get('lat','0')), esc(l.get('lon','0'))
            map_url = f"https://google.com{lat},{lon}" if lat and lat != "0" else f"https://google.com{quote(l.get('loc',''))}"
            eip, edev, eloc = esc(l['ip']), esc(l['d']), esc(l.get('loc','🌍'))
            eisp, evpn, ecpu, ebat, escr = esc(l.get('isp','--')), esc(l.get('vpn','--')), esc(l.get('cpu','--')), esc(l.get('bat','--')), esc(l.get('scr','--'))
            c_btn = f"\x3cbutton type='button' onclick=\"showCard('{eip}','{eloc}','{edev}','{eisp}','{evpn}','{ecpu}','{ebat}','{escr}')\" class='sm' style='background:linear-gradient(135deg,#00ff9d,#38bdf8);color:#05060a'\x3e💳 PASS\x3c/button\x3e"
            btns = f"{c_btn} \x3ca href='{map_url}' target='_blank' rel='noopener' class='sm' style='background:#0284c7'\x3e📍\x3c/a\x3e \x3cbutton type='button' onclick=\"act('block','ip','{eip}','{TOKEN}')\" class='sm' style='background:#ef4444'\x3eBAN\x3c/button\x3e \x3cbutton type='button' onclick=\"act('block','dev','{edev}','{TOKEN}')\" class='sm' style='background:#f97316'\x3eKICK\x3c/button\x3e"
            ls_items.append(f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{eip}\x3c/b\x3e | \x3cspan style='color:var(--ac)'\x3e{eloc}\x3c/span\x3e \x3csmall style='color:#64748b'\x3e({esc(l['t'])})\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#94a3b8'\x3e{edev}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:3px;flex-wrap:wrap;justify-content:flex-end'\x3e{btns}\x3c/div\x3e\x3c/div\x3e")
        ls = "".join(ls_items) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eNo visitor logs yet\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#ff2a5f'\x3e🌐 {esc(i)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{esc(i)}','{TOKEN}')\" class='sm' style='background:#22c55e'\x3eUNBAN\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {esc(dv)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{esc(dv)}','{TOKEN}')\" class='sm' style='background:#22c55e'\x3eUNBAN\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        bans = f"\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🚫 RESTRICTED LIST\x3c/div\x3e{b_ips}{b_devs}\x3c/div\x3e" if (b_ips or b_devs) else ""
        modal = "\x3cdiv id='card_mod' class='modal' onclick=\"if(event.target===this)this.style.display='none'\"\x3e\x3cdiv class='id-card'\x3e\x3cdiv class='id-top'\x3e\x3cdiv\x3e\x3cdiv style='font-size:10px;color:#00ff9d;font-weight:900'\x3ePLASMA DIGITAL ID\x3c/div\x3e\x3cdiv style='font-size:16px;font-weight:900;color:#fff' id='c_ip'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv style='display:flex;align-items:center;gap:8px'\x3e\x3cdiv class='chip'\x3e\x3c/div\x3e\x3cbutton type='button' onclick=\"document.getElementById('card_mod').style.display='none'\" class='sm' style='background:#ef4444'\x3e✕\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📍 LOCATION\x3c/div\x3e\x3cdiv class='v' id='c_loc'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📡 ISP\x3c/div\x3e\x3cdiv class='v' id='c_isp'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🛡️ VPN / LEAK\x3c/div\x3e\x3cdiv class='v' id='c_vpn'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📱 DEVICE\x3c/div\x3e\x3cdiv class='v' id='c_dev'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e⚙️ CPU & RAM\x3c/div\x3e\x3cdiv class='v' id='c_cpu'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🔋 BATTERY & SCREEN\x3c/div\x3e\x3cdiv class='v' id='c_bat'\x3e--\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
        sec2 = f"\x3cdiv id='adm_2' style='display:none'\x3e{al_sec}\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📋 VISITOR LOGS (TAP 💳 FOR DIGITAL PASS)\x3c/div\x3e{ls}\x3cbutton type='button' onclick=\"act('clear','','','{TOKEN}')\" class='b g' style='margin-top:8px;color:#ff2a5f'\x3e🗑️ CLEAR ALL LOGS\x3c/button\x3e\x3c/div\x3e{bans}\x3c/div\x3e"
        rf = f"\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='{esc(x.get('ou','admin'))}'\x3e\x3cinput name='p' value='{esc(x.get('op','iyed top'))}'\x3e\x3c/form\x3e"
        body = f"{modal}\x3cdiv class='c'\x3e{rf}\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 OWNER CONSOLE\x3c/span\x3e\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton type='button' onclick=\"act('maint','','','{TOKEN}')\" class='vip' style='cursor:pointer'\x3e{m_txt}\x3c/button\x3e\x3ca href='/' class='vip'\x3e🏠\x3c/a\x3e\x3c/div\x3e\x3c/div\x3e{msg_h}{adm_tabs}{sec1}{sec2}\x3c/div\x3e"
        self.send(wrap("OWNER CONSOLE", body), save_ck=save_ck, set_tk=set_tk)

    def send(self, c, raw=False, save_ck=False, set_tk=False):
        self.send_response(200); self.send_header("Content-type","text/plain" if raw else "text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate")
        self.send_header("X-Frame-Options","DENY"); self.send_header("X-Content-Type-Options","nosniff")
        if save_ck: self.send_header("Set-Cookie", f"iyed_bans={quote(json.dumps({'ip':MEM['ban_ip'],'dev':MEM['ban_dev'],'adm':MEM['admins'],'ou':MEM['ou'],'op':MEM['op']}))}; Path=/; Max-Age=31536000; SameSite=Strict")
        if set_tk: self.send_header("Set-Cookie", f"iyed_tk={TOKEN}; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers(); self.wfile.write(c if raw else c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
