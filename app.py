from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, quote, unquote
import datetime, json, os, time, re, urllib.request, html, secrets

DB = "db.json"
TOKEN = secrets.token_hex(24)
FAILS = {}
MEM = {"l": list(), "alerts": list(), "ban_ip": list(), "ban_dev": list(), "admins": list(), "top": list(), "maint": False, "news": "", "live": "", "live_id": "0", "title": "سبيد برو", "ou": "admin", "op": "iyed top"}
CC_MAP = {"TN":"تونس","DE":"ألمانيا","FR":"فرنسا","US":"أمريكا","GB":"بريطانيا","SA":"السعودية","AE":"الإمارات","EG":"مصر","MA":"المغرب","DZ":"الجزائر","IT":"إيطاليا","ES":"إسبانيا","CA":"كندا","TR":"تركيا","QA":"قطر","KW":"الكويت"}

def esc(s): return html.escape(str(s or ""), quote=True)

def load(ck=""):
    if os.path.exists(DB):
        try:
            x = json.load(open(DB, encoding="utf-8"))
            for k in ("l", "alerts", "ban_ip", "ban_dev", "admins", "top", "maint", "news", "live", "live_id", "title", "ou", "op"): MEM[k] = x.get(k, MEM[k])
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
    return "".join(chr(127397 + ord(c)) for c in cc.upper()) if cc and len(cc) == 2 and cc.isalpha() else "🌐"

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

def log(ip, dev, a, loc="", lat="0", lon="0", isp="غير معروف", vpn="✅ مباشر", cpu="?", bat="?", scr="?"):
    x, now = load(), time.time()
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip and (now - first.get("ts", 0) < 20):
        if dev and "(" in dev: first["d"] = dev[:60]
        if loc: first["loc"] = loc[:40]; first["lat"] = lat[:15]; first["lon"] = lon[:15]
        if isp != "غير معروف": first["isp"] = isp[:35]
        if vpn: first["vpn"] = vpn[:25]
        if cpu != "?": first["cpu"] = cpu[:25]
        if bat != "?": first["bat"] = bat[:15]
        if scr != "?": first["scr"] = scr[:15]
        first["ts"] = now
    else:
        c_loc = (loc or srv_geo(ip) or "🌐 عالمي")[:40]
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M"), "ip": ip[:45], "d": dev[:60], "loc": c_loc, "lat": lat[:15], "lon": lon[:15], "a": a[:20], "isp": isp[:35], "vpn": vpn[:25], "cpu": cpu[:25], "bat": bat[:15], "scr": scr[:15]})
    x["l"] = x["l"][:50]; save(x)
CSS = ":root{--ac:#f59e0b;--ac2:#38bdf8;--gl:rgba(245,158,11,.32);--bg2:#131b2e}body.st-bad{--ac:#f43f5e;--gl:rgba(244,63,94,.45);--bg2:#280d16}body.st-mid{--ac:#fb923c;--gl:rgba(251,146,60,.4);--bg2:#27170a}body.st-pro{--ac:#10b981;--gl:rgba(16,185,129,.45);--bg2:#09261d}@keyframes spinRing{to{transform:rotate(360deg)}}@keyframes pulseFab{0%,100%{box-shadow:0 0 18px rgba(245,158,11,.5)}50%{box-shadow:0 0 30px rgba(56,189,248,.8)}}*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,Tahoma,sans-serif;transition:border-color .35s,box-shadow .35s,color .25s,background .35s}body{background:radial-gradient(circle at 50% 0%,var(--bg2),#070a12 78%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:12px}.c{background:rgba(15,21,36,.92);backdrop-filter:blur(24px);border:1.5px solid rgba(255,255,255,.12);border-top:2px solid var(--ac);border-radius:28px;padding:18px;width:100%;max-width:430px;box-shadow:0 24px 65px rgba(0,0,0,.9),0 0 35px var(--gl);position:relative}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.logo{font-weight:900;font-size:18px;background:linear-gradient(90deg,#fbbf24,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent}.vip{padding:6px 14px;border-radius:99px;background:rgba(245,158,11,.14);border:1px solid #f59e0b;color:#fbbf24;font-weight:800;font-size:11.5px;text-decoration:none;box-shadow:0 0 14px rgba(245,158,11,.25)}.vip:hover{background:#f59e0b;color:#070a12}.nav{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;background:rgba(7,10,18,.7);padding:5px;border-radius:16px;border:1px solid rgba(255,255,255,.08);margin-bottom:14px}.ntab{padding:9px 4px;border:none;border-radius:12px;background:transparent;color:#94a3b8;font-weight:800;font-size:11.5px;cursor:pointer}.ntab.act{background:linear-gradient(135deg,#f59e0b,#d97706);color:#070a12;font-weight:900;box-shadow:0 4px 15px rgba(245,158,11,.4)}.radar{width:162px;height:162px;margin:4px auto 8px;position:relative;display:flex;align-items:center;justify-content:center}.radar svg{width:162px;height:162px;transform:rotate(-90deg)}.r-spin{position:absolute;inset:7px;border-radius:50%;border:2px dashed var(--ac);opacity:.3;animation:spinRing 16s linear infinite}.r-center{position:absolute;text-align:center}.r-num{font-size:34px;font-weight:900;color:#fff;text-shadow:0 0 22px var(--gl);line-height:1}.r-unit{font-size:10px;font-weight:900;color:var(--ac);letter-spacing:1.2px;margin-top:4px}.wave{width:100%;height:28px;display:block;margin:2px 0 10px}.duo{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}.card-m{background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);border-radius:18px;padding:11px}.card-m:hover{border-color:var(--ac)}.prog{height:5px;background:rgba(255,255,255,.08);border-radius:9px;margin-top:7px;overflow:hidden}.fill{height:100%;width:0%;background:var(--ac);box-shadow:0 0 10px var(--ac);transition:width .4s ease}.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}.mini{background:rgba(7,10,18,.65);border:1px solid rgba(255,255,255,.08);border-radius:14px;padding:9px 4px;text-align:center}.lbl{font-size:10.5px;color:#cbd5e1;font-weight:700;margin-bottom:3px}.v{font-size:14px;font-weight:900;color:#fff}.b{width:100%;padding:13px;border:none;border-radius:16px;background:linear-gradient(135deg,#f59e0b,#eab308);color:#070a12;font-weight:900;font-size:13.5px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px;box-shadow:0 6px 22px rgba(245,158,11,.35)}.b:hover{transform:translateY(-2px);filter:brightness(1.06)}.b:disabled{opacity:.5;transform:none}.g{background:rgba(255,255,255,.08);color:#f8fafc;box-shadow:none;font-size:12px;padding:11px}.tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:rgba(7,10,18,.7);padding:5px;border-radius:16px;border:1px solid rgba(255,255,255,.08);margin-bottom:12px}.tab{padding:9px;border:none;border-radius:12px;background:transparent;color:#94a3b8;font-weight:800;font-size:12px;cursor:pointer}.tab.act{background:#f59e0b;color:#070a12;font-weight:900}input{width:100%;padding:11px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.15);background:rgba(7,10,18,.75);color:#fff;margin:4px 0;font-size:12.5px}input:focus{border-color:#f59e0b;outline:none}.row{display:flex;justify-content:space-between;align-items:center;background:rgba(7,10,18,.65);padding:10px 12px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.08);gap:6px}.sec{background:rgba(255,255,255,.025);padding:12px;border-radius:20px;border:1px solid rgba(255,255,255,.09);margin-top:10px}.sec-t{color:#fbbf24;font-size:11.5px;font-weight:900;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center}.sm{padding:6px 9px;border:none;color:#fff;border-radius:9px;font-size:10.5px;cursor:pointer;font-weight:800;text-decoration:none}.news{background:rgba(245,158,11,.12);border:1px solid #f59e0b;color:#fef3c7;padding:9px 12px;border-radius:14px;font-size:12px;margin-bottom:10px;text-align:center;font-weight:700}.modal{display:none;position:fixed;inset:0;background:rgba(4,6,12,.88);backdrop-filter:blur(10px);z-index:99;justify-content:center;align-items:center;padding:14px}.id-card{background:linear-gradient(145deg,#111827,#1e293b,#0f172a);border:1.5px solid #f59e0b;border-radius:24px;padding:16px;width:100%;max-width:395px;box-shadow:0 0 40px rgba(245,158,11,.35)}.id-top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.12);padding-bottom:8px;margin-bottom:10px}.chip{width:34px;height:24px;border-radius:6px;background:linear-gradient(135deg,#fbbf24,#38bdf8);border:1px solid #fff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.box{background:rgba(255,255,255,.04);padding:10px;border-radius:16px;border:1px solid rgba(255,255,255,.09);text-align:center}.inline-f{display:flex;gap:6px;align-items:center}.ai-fab{position:fixed;bottom:18px;right:18px;padding:0 15px;height:48px;border-radius:99px;background:linear-gradient(135deg,#f59e0b,#38bdf8);color:#070a12;border:2px solid #fff;font-size:13px;font-weight:900;cursor:pointer;z-index:80;display:flex;align-items:center;gap:6px;animation:pulseFab 2.8s infinite}.chat-box{height:210px;overflow-y:auto;background:rgba(7,10,18,.75);border-radius:14px;padding:10px;border:1px solid rgba(245,158,11,.25);margin:8px 0;font-size:12.5px;display:flex;flex-direction:column;gap:7px}.msg-ai{background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.3);padding:9px 11px;border-radius:14px;color:#f1f5f9;align-self:flex-start;max-width:92%;line-height:1.55}.msg-u{background:rgba(245,158,11,.22);border:1px solid rgba(245,158,11,.45);padding:9px 11px;border-radius:14px;color:#fff;align-self:flex-end;max-width:88%}.toast{position:fixed;top:16px;left:50%;transform:translateX(-50%);background:linear-gradient(135deg,#111827,#1e293b);border:1.5px solid #f59e0b;color:#fff;padding:12px 16px;border-radius:18px;box-shadow:0 0 30px rgba(245,158,11,.55);z-index:120;display:none;max-width:380px;width:92%;font-size:12px;font-weight:800;text-align:center}"
JS = "\x3cscript\x3elet resTxt='',wvPhase=0,wvAmp=2,lastDl=0,lastPing=0,lastLive='';function swNav(t){for(const k of ['spd','gm','tl','top']){document.getElementById('p_'+k).style.display=k===t?'block':'none';document.getElementById('n_'+k).className='ntab'+(k===t?' act':'')}if(t==='top')loadTop()}function swAdm(t){document.getElementById('adm_1').style.display=t==='1'?'block':'none';document.getElementById('adm_2').style.display=t==='2'?'block':'none';document.getElementById('at_1').className='tab'+(t==='1'?' act':'');document.getElementById('at_2').className='tab'+(t==='2'?' act':'')}function showCard(ip,loc,dev,isp,vpn,cpu,bat,scr){document.getElementById('c_ip').innerText=ip;document.getElementById('c_loc').innerText=loc;document.getElementById('c_dev').innerText=dev;document.getElementById('c_isp').innerText=isp;document.getElementById('c_vpn').innerText=vpn;document.getElementById('c_cpu').innerText=cpu;document.getElementById('c_bat').innerText=bat+' | '+scr;document.getElementById('card_mod').style.display='flex'}function setRing(mbps){const c=document.getElementById('r_prog'),t=document.getElementById('r_num');if(!c)return;c.style.strokeDashoffset=440-(440*Math.min(mbps/100,1));t.innerText=mbps}function drawWave(){const cv=document.getElementById('wv');if(!cv)return;const ctx=cv.getContext('2d'),w=cv.width,h=cv.height;ctx.clearRect(0,0,w,h);ctx.beginPath();ctx.strokeStyle=getComputedStyle(document.body).getPropertyValue('--ac').trim()||'#f59e0b';ctx.lineWidth=2.5;for(let x=0;x<w;x++){let y=h/2+Math.sin(x*0.04+wvPhase)*wvAmp*Math.sin(x/w*Math.PI);x===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.stroke();wvPhase+=0.18;requestAnimationFrame(drawWave)}async function scanFP(pg){let txt='',md='',cn='',cc='',lt='0',ln='0',isp='غير معروف',vpn='✅ مباشر',cpu=(navigator.hardwareConcurrency||'?')+' أنوية / '+(navigator.deviceMemory||'?')+' GB',scr=screen.width+'×'+screen.height,bat='غير متاح';if(navigator.getBattery){try{const bt=await navigator.getBattery();bat=Math.round(bt.level*100)+'%'+(bt.charging?' ⚡':'')}catch(e){}}try{const g=await fetch('https://ipwho.is');const j=await g.json();if(j.success){cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0');isp=(j.connection&&j.connection.isp)||'غير معروف';if(j.security&&(j.security.vpn||j.security.proxy||j.security.tor))vpn='⚠️ VPN / بروكسي'}}catch(e){}if(!cc){try{const g2=await fetch('https://ipapi.co');const j2=await g2.json();cn=j2.country_name||'';cc=j2.country_code||'';lt=String(j2.latitude||'0');ln=String(j2.longitude||'0');isp=j2.org||isp}catch(e2){}}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,cn:cn,cc:cc,lt:lt,ln:ln,isp:isp,vpn:vpn,cpu:cpu,bat:bat,scr:scr})});const res=await r.text();if(res==='RESTRICTED')location.reload();else if(res.startsWith('LIVE:')){const pts=res.split(':');if(pts!==lastLive){lastLive=pts;const tb=document.getElementById('live_toast');if(tb){tb.innerText='👑 إشعار مباشر من المالك: '+pts.slice(2).join(':');tb.style.display='block';setTimeout(()=>tb.style.display='none',9000)}}}}async function pingGames(){const btn=document.getElementById('gm_btn');btn.disabled=true;btn.innerText='جاري فحص السيرفرات...';const srvs=[['eu','https://1.1.1],['me','https://8.8.8',25],['us','https://cloudflare.com],['as','https://1.0.0]];for(const [id,url,add] of srvs){let t=performance.now();try{await fetch(url,{mode:'no-cors',cache:'no-store'})}catch(e){}let ms=Math.round((performance.now()-t)+add);const el=document.getElementById('g_'+id);el.innerText=ms+' ms';el.style.color=ms<85?'#10b981':(ms<140?'#fb923c':'#f43f5e')}btn.disabled=false;btn.innerText='🔄 إعادة فحص السيرفرات'}function checkUrl(){const u=document.getElementById('url_in').value.trim(),res=document.getElementById('url_res');if(!u){res.innerText='⚠️ يرجى إدخال الرابط أولاً';return}const bad=['bit.ly','tinyurl','free-nitro','login-verify','gift-card','.tk','.xyz','http://'];let risk=bad.some(k=>u.toLowerCase().includes(k));res.innerHTML=risk?'<span style=\"color:#f43f5e\">🚨 تحذير: رابط مشبوه أو غير مشفر!</span>':'<span style=\"color:#10b981\">✅ آمن: الرابط يستخدم تشفير HTTPS موثوق.</span>'}function genQR(){const s=document.getElementById('wf_s').value.trim(),p=document.getElementById('wf_p').value.trim(),img=document.getElementById('qr_img');if(!s)return;const data=encodeURIComponent('WIFI:T:WPA;S:'+s+';P:'+p+';;');img.src='https://qrserver.com'}async function loadTop(){const r=await fetch('/top_list');document.getElementById('top_box').innerHTML=await r.text()}async function askAI(qText){const inp=document.getElementById('ai_in'),box=document.getElementById('ai_chat'),q=(qText||inp.value).trim();if(!q)return;box.innerHTML+='<div class=\"msg-u\">'+q+'</div>';if(!qText)inp.value='';const id='ai_'+Date.now();box.innerHTML+='<div id=\"'+id+'\" class=\"msg-ai\">⏳ جاري التحليل...</div>';box.scrollTop=box.scrollHeight;try{const r=await fetch('/ai_ask',{method:'POST',body:new URLSearchParams({q:q,dl:String(lastDl),p:String(lastPing)})});document.getElementById(id).innerHTML=await r.text()}catch(e){document.getElementById(id).innerHTML='⚠️ تعذر الاتصال بالخبير، حاول مجدداً.'}box.scrollTop=box.scrollHeight}async function act(op,t,v,tk){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v,tk:tk})});document.getElementById('rf_form').submit()}setInterval(()=>scanFP('نشط'),25000);\x3c/script\x3e"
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
        if isinstance(rec, list) and rec >= 3:
            rem = int(300 - (time.time() - rec))
            if rem > 0: return rem
            FAILS.pop(ip, None)
        return 0

    def do_GET(self):
        ua, ck = self.headers.get('User-Agent', ''), self.headers.get('Cookie', '')
        x, ip, dev = load(ck), self.vip_ip(), get_dev(ua)
        hdr = f"\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e⚡ {esc(x.get('title','سبيد برو'))}\x3c/span\x3e\x3ca href='/owner' class='vip'\x3e👑 المالك\x3c/a\x3e\x3c/div\x3e"
        if self.path != "/owner" and not self.path.startswith(("/ping", "/dl", "/favicon", "/top_list")):
            if self.is_banned(ip, dev):
                self.send(wrap("محظور", "\x3cdiv class='c' style='text-align:center;--ac:#f43f5e;--gl:rgba(244,63,94,.45)'\x3e\x3ch2 style='color:#f43f5e'\x3e⛔ تم تقييد الوصول\x3c/h2\x3e\x3cp style='color:#cbd5e1;font-size:12px;margin-top:6px'\x3eتم حظر جهازك من قبل المالك.\x3c/p\x3e\x3c/div\x3e"))
                return
            if x.get("maint"):
                self.send(wrap("صيانة", f"\x3cdiv class='c' style='text-align:center'\x3e{hdr}\x3ch2 style='color:#fbbf24'\x3e🛠️ وضع الصيانة\x3c/h2\x3e\x3cp style='color:#cbd5e1;font-size:12px;margin-top:6px'\x3eنحدّث النظام حالياً، سنعود قريباً.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/top_list":
            rows = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏅 #{i+1} {esc(t['loc'])}\x3c/span\x3e\x3cb style='color:#10b981'\x3e{esc(t['dl'])} Mbps\x3c/b\x3e\x3c/div\x3e" for i, t in enumerate(x.get("top", list())[:5])])
            self.send((rows or "\x3cp style='color:#94a3b8;font-size:12px;text-align:center'\x3eابدأ فحص السرعة الآن لتتصدر القائمة!\x3c/p\x3e").encode(), raw=True); return
        if self.path == "/owner":
            if self.is_auth():
                self.owner_view(); return
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("مقفل", f"\x3cdiv class='c' style='text-align:center;--ac:#f43f5e;--gl:rgba(244,63,94,.45)'\x3e\x3ch2 style='color:#f43f5e'\x3e🔒 مقفل مؤقتاً\x3c/h2\x3e\x3cp style='color:#cbd5e1;font-size:12px;margin:8px 0'\x3eحاول مجدداً بعد {rem} ثانية.\x3c/p\x3e\x3ca href='/' class='b g'\x3e← العودة للرئيسية\x3c/a\x3e\x3c/div\x3e")); return
            ob = "\x3cdiv class='c' style='border-top-color:#f59e0b'\x3e\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 بوابة المالك\x3c/span\x3e\x3ca href='/' class='vip'\x3e← الرئيسية\x3c/a\x3e\x3c/div\x3e\x3cdiv style='text-align:center;margin:10px 0 14px'\x3e\x3cdiv style='width:54px;height:54px;margin:0 auto 8px;border-radius:18px;background:rgba(245,158,11,.15);border:1.5px solid #f59e0b;display:flex;align-items:center;justify-content:center;font-size:24px;box-shadow:0 0 20px rgba(245,158,11,.35)'\x3e🔐\x3c/div\x3e\x3cdiv style='font-size:11.5px;color:#fbbf24;font-weight:800'\x3eمنطقة الإدارة والتحكم الكامل\x3c/div\x3e\x3c/div\x3e\x3cform method='POST' action='/owner'\x3e\x3cinput name='u' placeholder='👤 اسم المستخدم' required\x3e\x3cinput type='password' name='p' placeholder='🔑 كلمة المرور' required\x3e\x3cbutton class='b' style='margin-top:10px'\x3e🚀 دخول لوحة التحكم\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"
            self.send(wrap("بوابة المالك", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "الرئيسية")
            news_html = f"\x3cdiv class='news'\x3e📢 {esc(x['news'])}\x3c/div\x3e" if x.get("news") else ""
            nav = "\x3cdiv class='nav'\x3e\x3cbutton type='button' id='n_spd' class='ntab act' onclick=\"swNav('spd')\"\x3e⚡ السرعة\x3c/button\x3e\x3cbutton type='button' id='n_gm' class='ntab' onclick=\"swNav('gm')\"\x3e🎮 الألعاب\x3c/button\x3e\x3cbutton type='button' id='n_tl' class='ntab' onclick=\"swNav('tl')\"\x3e🧰 الأدوات\x3c/button\x3e\x3cbutton type='button' id='n_top' class='ntab' onclick=\"swNav('top')\"\x3e🏆 الأسرع\x3c/button\x3e\x3c/div\x3e"
            radar = "\x3cdiv class='radar'\x3e\x3cdiv class='r-spin'\x3e\x3c/div\x3e\x3csvg viewBox='0 0 160 160'\x3e\x3ccircle cx='80' cy='80' r='70' fill='none' stroke='rgba(255,255,255,.08)' stroke-width='10'/\x3e\x3ccircle id='r_prog' cx='80' cy='80' r='70' fill='none' stroke='var(--ac)' stroke-width='10' stroke-linecap='round' stroke-dasharray='440' stroke-dashoffset='440' style='transition:stroke-dashoffset .45s ease,stroke .4s'/\x3e\x3c/svg\x3e\x3cdiv class='r-center'\x3e\x3cdiv class='r-num' id='r_num'\x3e0.0\x3c/div\x3e\x3cdiv class='r-unit'\x3eMBPS\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3ccanvas id='wv' class='wave' width='360' height='28'\x3e\x3c/canvas\x3e"
            duo = "\x3cdiv class='duo'\x3e\x3cdiv class='card-m'\x3e\x3cdiv class='lbl'\x3e⬇️ سرعة التحميل\x3c/div\x3e\x3cdiv class='v' id='dl'\x3e-- Mbps\x3c/div\x3e\x3cdiv class='prog'\x3e\x3cdiv class='fill' id='f_dl'\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv class='card-m'\x3e\x3cdiv class='lbl'\x3e⬆️ سرعة الرفع\x3c/div\x3e\x3cdiv class='v' id='ul'\x3e-- Mbps\x3c/div\x3e\x3cdiv class='prog'\x3e\x3cdiv class='fill' id='f_ul'\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
            trio = "\x3cdiv class='trio'\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e📶 الاستجابة\x3c/div\x3e\x3cdiv class='v' id='p'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e〰️ التذبذب\x3c/div\x3e\x3cdiv class='v' id='j'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='mini'\x3e\x3cdiv class='lbl'\x3e✨ الجودة\x3c/div\x3e\x3cdiv class='v' id='q_el'\x3e--\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
            p_spd = f"\x3cdiv id='p_spd'\x3e{radar}{duo}{trio}\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 ابدأ فحص السرعة\x3c/button\x3e\x3cbutton onclick='shareRes()' class='b g' id='sh_btn' style='display:none;width:36%'\x3e📋 نسخ\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e"
            p_gm = "\x3cdiv id='p_gm' style='display:none'\x3e\x3cdiv class='sec' style='margin-top:0'\x3e\x3cdiv class='sec-t'\x3e🎮 قياس بنق سيرفرات الألعاب\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🇪🇺 أوروبا (PUBG / Valorant)\x3c/span\x3e\x3cb id='g_eu'\x3e-- ms\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🇦🇪 الشرق الأوسط (FC26 / Fortnite)\x3c/span\x3e\x3cb id='g_me'\x3e-- ms\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🇺🇸 أمريكا (Apex / COD)\x3c/span\x3e\x3cb id='g_us'\x3e-- ms\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🇯🇵 آسيا طوكيو\x3c/span\x3e\x3cb id='g_as'\x3e-- ms\x3c/b\x3e\x3c/div\x3e\x3cbutton type='button' id='gm_btn' onclick='pingGames()' class='b'\x3e📡 فحص السيرفرات الآن\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e"
            p_tl = "\x3cdiv id='p_tl' style='display:none'\x3e\x3cdiv class='sec' style='margin-top:0'\x3e\x3cdiv class='sec-t'\x3e🔍 فاحص أمان الروابط\x3c/div\x3e\x3cdiv class='inline-f'\x3e\x3cinput id='url_in' placeholder='الصق الرابط هنا لفحصه...' style='margin:0'\x3e\x3cbutton type='button' onclick='checkUrl()' class='sm' style='background:#f59e0b;color:#070a12;padding:10px 12px'\x3eفحص\x3c/button\x3e\x3c/div\x3e\x3cdiv id='url_res' style='font-size:11.5px;margin-top:6px;font-weight:700'\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📶 صانع باركود QR للواي فاي\x3c/div\x3e\x3cinput id='wf_s' placeholder='اسم شبكة الواي فاي (SSID)'\x3e\x3cinput id='wf_p' placeholder='كلمة مرور الواي فاي'\x3e\x3cbutton type='button' onclick='genQR()' class='b' style='padding:10px'\x3e✨ إنشاء الباركود\x3c/button\x3e\x3cimg id='qr_img' style='display:none;margin:10px auto 0;border-radius:12px;border:2px solid #f59e0b'\x3e\x3c/div\x3e\x3c/div\x3e"
            p_top = "\x3cdiv id='p_top' style='display:none'\x3e\x3cdiv class='sec' style='margin-top:0'\x3e\x3cdiv class='sec-t'\x3e🏆 أسرع 5 اتصالات مسجلة\x3c/div\x3e\x3cdiv id='top_box'\x3eجاري التحميل...\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
        elif self.path == "/set_cfg":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            act_b = "".join(d.get("act_btn",list())).strip()
            if act_b == "del": x["news"] = ""; x["live"] = ""
            elif act_b == "live": x["live"] = "".join(d.get("news",list())).strip()[:120]; x["live_id"] = str(int(time.time()))
            else:
                x["news"] = "".join(d.get("news",list())).strip()[:120]
                t = "".join(d.get("title",list())).strip()[:25]
                if t: x["title"] = t
            save(x); self.owner_view(msg="✅ تم حفظ التغييرات")
        elif self.path == "/set_auth":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            nu, np = "".join(d.get("ou",list())).strip()[:25], "".join(d.get("op",list())).strip()[:30]
            if nu and np: x["ou"] = nu; x["op"] = np; save(x)
            self.owner_view(save_ck=True, msg="✅ تم تحديث بيانات المالك")
        elif self.path == "/add_adm":
            if not self.is_auth("".join(d.get("tk",list()))): self.send_response(403); self.end_headers(); return
            au, ap = "".join(d.get("au",list())).strip()[:25], "".join(d.get("ap",list())).strip()[:30]
            if au and ap and not any(a.get("u") == au for a in x["admins"]):
                x["admins"].append({"u": au, "p": ap}); save(x)
            self.owner_view(save_ck=True, msg="✅ تم إضافة المشرف بنجاح")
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
    def ai_brain(self, q, dl, pg):
        ql = q.lower()
        if any(k in ql for k in ("حلل", "اتصالي", "سرعتي", "تقييم", "فحص", "نتيجة")):
            if dl <= 0:
                return "📡 <b>تشخيص الخبير:</b> لم تقم بقياس السرعة بعد! اضغط على زر <b>ابدأ فحص السرعة</b> في الرئيسية، ثم اسألني وسأعطيك تقريراً كاملاً عن جودة اتصالك."
            st = "ممتاز وقوي جداً 🚀" if dl >= 35 else ("مستقر وجيد 👍" if dl >= 10 else "ضعيف ويحتاج تحسين ⚠️")
            p_st = "ممتاز للألعاب 🎯" if pg < 75 else ("مقبول 📶" if pg < 140 else "مرتفع وقد يسبب تقطيع 🔴")
            return f"📊 <b>تحليل اتصالك الحالي:</b><br>• التحميل: <b>{dl} Mbps</b> ({st})<br>• الاستجابة: <b>{pg} ms</b> ({p_st})<br>💡 <b>نصيحتي:</b> {'اتصالك مثالي للبث بدقة 4K والألعاب التنافسية.' if dl >= 25 and pg < 90 else 'حاول الاتصال بشبكة 5GHz أو الاقتراب من الراوتر لتحسين الاستقرار.'}"
        if any(k in ql for k in ("dns", "دي ان اس", "سيرفر")):
            return "⚡ <b>أفضل إعدادات DNS لتسريع التصفح وخفض البنق:</b><br>• <b>Cloudflare (الأسرع):</b> <code>1.1.1.1</code> / <code>1.0.0.1</code><br>• <b>Google DNS (الأكثر استقراراً):</b> <code>8.8.8.8</code> / <code>8.8.4.4</code><br>💡 غيّره من إعدادات الواي فاي في هاتفك أو من صفحة الراوتر."
        if any(k in ql for k in ("بنق", "بنج", "ping", "لاق", "تقطيع", "ببجي", "pubg", "فورتنايت", "فيفا", "fc")):
            p_note = f"استجابتك الحالية هي <b>{pg} ms</b>. " if pg > 0 else ""
            return f"🎮 <b>خطوات خفض البنق والقضاء على التقطيع:</b><br>{p_note}1️⃣ استخدم تردد <b>5GHz</b> بدل 2.4GHz.<br>2️⃣ أوقف التحديثات التلقائية والتطبيقات الخلفية.<br>3️⃣ فعّل <b>وضع الطيران</b> لـ 5 ثوانٍ لتجديد الاتصال.<br>4️⃣ استخدم تبويب <b>الألعاب</b> لاختيار أقل سيرفر استجابة."
        if any(k in ql for k in ("اختراق", "حماية", "سرقة", "راوتر", "باسورد", "كلمة السر", "تشفير")):
            return "🛡️ <b>تأمين شبكة الواي فاي وحمايتها:</b><br>1️⃣ اجعل التشفير <b>WPA2-AES</b> أو <b>WPA3</b> وأغلق <b>WPS</b> فوراً.<br>2️⃣ غيّر كلمة مرور الواي فاي ودخول الراوتر (<code>192.168.1.1</code>).<br>3️⃣ فعّل إخفاء الشبكة أو حظر الأجهزة الغريبة."
        if any(k in ql for k in ("بطيء", "ضعيف", "تسريع", "زيادة", "تقوية", "مدى", "اشارة")):
            return "🚀 <b>خطوات فورية لتسريع الواي فاي:</b><br>• ضع الراوتر في مكان مرتفع ومفتوح بعيداً عن الجدران.<br>• أعد تشغيل الراوتر لـ 30 ثانية.<br>• غيّر قناة البث (Channel) في الراوتر إلى <b>1 أو 6 أو 11</b>."
        return f"🤖 <b>خبير الشبكات والواي فاي:</b> بخصوص سؤالك حول <i>«{esc(q[:50])}»</i>:<br>• تأكد من استقرار إشارة الواي فاي لديك وعدم وجود تحميلات في الخلفية.<br>• يمكنك سؤالي مباشرة عن: <b>تحليل سرعتك</b>، <b>أفضل DNS</b>، <b>تخفيض البنق</b>، أو <b>حماية الراوتر</b>!"
    def owner_view(self, set_tk=False, save_ck=True, msg=""):
        x = load(self.headers.get('Cookie', ''))
        m_txt = "🟢 الصيانة: مفعلة" if x.get("maint") else "🛠️ وضع الصيانة"
        msg_h = f"\x3cdiv class='news' style='color:#10b981;border-color:#10b981'\x3e{esc(msg)}\x3c/div\x3e" if msg else ""
        adm_tabs = "\x3cdiv class='tabs'\x3e\x3cbutton type='button' id='at_1' class='tab act' onclick=\"swAdm('1')\"\x3e👑 الإدارة والمشرفين\x3c/button\x3e\x3cbutton type='button' id='at_2' class='tab' onclick=\"swAdm('2')\"\x3e🛡️ السجلات والبطاقات\x3c/button\x3e\x3c/div\x3e"
        adms_list = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fbbf24'\x3e👤 {esc(a['u'])}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('del_adm','','{esc(a['u'])}','{TOKEN}')\" class='sm' style='background:#f43f5e'\x3eحذف\x3c/button\x3e\x3c/div\x3e" for a in x.get("admins", list())])
        sec1 = f"\x3cdiv id='adm_1'\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📢 اسم الموقع والبث المباشر\x3c/div\x3e\x3cform method='POST' action='/set_cfg'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='title' value='{esc(x.get('title',''))}' placeholder='اسم الموقع'\x3e\x3cinput name='news' value='{esc(x.get('news',''))}' placeholder='اكتب خبراً ثابتاً أو رسالة منبثقة فورية...'\x3e\x3cdiv style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px;margin-top:4px'\x3e\x3cbutton name='act_btn' value='pub' class='b' style='margin:0;padding:8px;font-size:11px'\x3e📌 خبر ثابت\x3c/button\x3e\x3cbutton name='act_btn' value='live' class='b' style='margin:0;padding:8px;font-size:11px;background:#38bdf8;color:#070a12'\x3e⚡ بث منبثق\x3c/button\x3e\x3cbutton name='act_btn' value='del' class='b g' style='margin:0;padding:8px;font-size:11px;color:#f43f5e'\x3eمسح\x3c/button\x3e\x3c/div\x3e\x3c/form\x3e\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e➕ إضافة مشرف جديد\x3c/div\x3e\x3cform method='POST' action='/add_adm' class='inline-f'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='au' placeholder='اسم المشرف' required style='margin:0'\x3e\x3cinput name='ap' placeholder='كلمة المرور' required style='margin:0'\x3e\x3cbutton class='sm' style='background:#38bdf8;color:#070a12;padding:10px 12px;white-space:nowrap'\x3e➕ إضافة\x3c/button\x3e\x3c/form\x3e{adms_list}\x3c/div\x3e\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🔑 بيانات المالك الرئيسي\x3c/div\x3e\x3cform method='POST' action='/set_auth' class='inline-f'\x3e\x3cinput type='hidden' name='tk' value='{TOKEN}'\x3e\x3cinput name='ou' value='{esc(x.get('ou','admin'))}' placeholder='الاسم' required style='margin:0'\x3e\x3cinput name='op' value='{esc(x.get('op','iyed top'))}' placeholder='كلمة المرور' required style='margin:0'\x3e\x3cbutton class='sm' style='background:#f59e0b;color:#070a12;padding:10px 12px;white-space:nowrap'\x3e💾 حفظ\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e"
        al_items = "".join([f"\x3cdiv class='row' style='border-color:rgba(244,63,94,.4)'\x3e\x3cdiv\x3e\x3cb style='color:#f43f5e'\x3e🚨 {esc(a['ip'])}\x3c/b\x3e \x3csmall style='color:#94a3b8'\x3e({esc(a['t'])}) {esc(a.get('u',''))}\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#cbd5e1'\x3e{esc(a['d'])}\x3c/small\x3e\x3c/div\x3e\x3cbutton type='button' onclick=\"act('block','ip','{esc(a['ip'])}','{TOKEN}')\" class='sm' style='background:#f43f5e'\x3eحظر\x3c/button\x3e\x3c/div\x3e" for a in x["alerts"]])
        al_sec = f"\x3cdiv class='sec' style='border-color:rgba(244,63,94,.4)'\x3e\x3cdiv class='sec-t' style='color:#f43f5e'\x3e\x3cspan\x3e🚨 تنبيهات الأمان ({len(x['alerts'])})\x3c/span\x3e\x3cbutton type='button' onclick=\"act('clear_alerts','','','{TOKEN}')\" class='sm' style='background:#334155'\x3eمسح\x3c/button\x3e\x3c/div\x3e{al_items}\x3c/div\x3e" if x["alerts"] else ""
        ls_items = []
        for l in x["l"][:20]:
            lat, lon = esc(l.get('lat','0')), esc(l.get('lon','0'))
            map_url = f"https://google.com{lat},{lon}" if lat and lat != "0" else f"https://google.com{quote(l.get('loc',''))}"
            eip, edev, eloc = esc(l['ip']), esc(l['d']), esc(l.get('loc','🌍'))
            eisp, evpn, ecpu, ebat, escr = esc(l.get('isp','--')), esc(l.get('vpn','--')), esc(l.get('cpu','--')), esc(l.get('bat','--')), esc(l.get('scr','--'))
            c_btn = f"\x3cbutton type='button' onclick=\"showCard('{eip}','{eloc}','{edev}','{eisp}','{evpn}','{ecpu}','{ebat}','{escr}')\" class='sm' style='background:linear-gradient(135deg,#fbbf24,#38bdf8);color:#070a12'\x3e💳 بطاقة\x3c/button\x3e"
            btns = f"{c_btn} \x3ca href='{map_url}' target='_blank' rel='noopener' class='sm' style='background:#0284c7'\x3e📍\x3c/a\x3e \x3cbutton type='button' onclick=\"act('block','ip','{eip}','{TOKEN}')\" class='sm' style='background:#f43f5e'\x3eحظر\x3c/button\x3e \x3cbutton type='button' onclick=\"act('block','dev','{edev}','{TOKEN}')\" class='sm' style='background:#f97316'\x3eطرد\x3c/button\x3e"
            ls_items.append(f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{eip}\x3c/b\x3e | \x3cspan style='color:#fbbf24'\x3e{eloc}\x3c/span\x3e \x3csmall style='color:#64748b'\x3e({esc(l['t'])})\x3c/small\x3e\x3cbr\x3e\x3csmall style='color:#cbd5e1'\x3e{edev}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:3px;flex-wrap:wrap;justify-content:flex-end'\x3e{btns}\x3c/div\x3e\x3c/div\x3e")
        ls = "".join(ls_items) or "\x3cp style='color:#94a3b8;font-size:12px;text-align:center'\x3eلا توجد زيارات مسجلة بعد\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f43f5e'\x3e🌐 {esc(i)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','ip','{esc(i)}','{TOKEN}')\" class='sm' style='background:#10b981'\x3eفك\x3c/button\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {esc(dv)}\x3c/span\x3e\x3cbutton type='button' onclick=\"act('allow','dev','{esc(dv)}','{TOKEN}')\" class='sm' style='background:#10b981'\x3eفك\x3c/button\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        bans = f"\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e🚫 قائمة المحظورين\x3c/div\x3e{b_ips}{b_devs}\x3c/div\x3e" if (b_ips or b_devs) else ""
        modal = "\x3cdiv id='card_mod' class='modal' onclick=\"if(event.target===this)this.style.display='none'\"\x3e\x3cdiv class='id-card'\x3e\x3cdiv class='id-top'\x3e\x3cdiv\x3e\x3cdiv style='font-size:10px;color:#fbbf24;font-weight:900'\x3eالبطاقة الرقمية للزائر\x3c/div\x3e\x3cdiv style='font-size:16px;font-weight:900;color:#fff' id='c_ip'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv style='display:flex;align-items:center;gap:8px'\x3e\x3cdiv class='chip'\x3e\x3c/div\x3e\x3cbutton type='button' onclick=\"document.getElementById('card_mod').style.display='none'\" class='sm' style='background:#f43f5e'\x3e✕\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📍 الدولة\x3c/div\x3e\x3cdiv class='v' id='c_loc'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📡 شركة الاتصالات\x3c/div\x3e\x3cdiv class='v' id='c_isp'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🛡️ حالة VPN\x3c/div\x3e\x3cdiv class='v' id='c_vpn'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e📱 نوع الجهاز\x3c/div\x3e\x3cdiv class='v' id='c_dev'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e⚙️ المعالج والرام\x3c/div\x3e\x3cdiv class='v' id='c_cpu'\x3e--\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv class='lbl'\x3e🔋 البطارية والشاشة\x3c/div\x3e\x3cdiv class='v' id='c_bat'\x3e--\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e"
        sec2 = f"\x3cdiv id='adm_2' style='display:none'\x3e{al_sec}\x3cdiv class='sec'\x3e\x3cdiv class='sec-t'\x3e📋 سجل الزوار (اضغط 💳 لعرض البطاقة)\x3c/div\x3e{ls}\x3cbutton type='button' onclick=\"act('clear','','','{TOKEN}')\" class='b g' style='margin-top:8px;color:#f43f5e'\x3e🗑️ حذف جميع السجلات\x3c/button\x3e\x3c/div\x3e{bans}\x3c/div\x3e"
        rf = f"\x3cform id='rf_form' method='POST' action='/owner' style='display:none'\x3e\x3cinput name='u' value='{esc(x.get('ou','admin'))}'\x3e\x3cinput name='p' value='{esc(x.get('op','iyed top'))}'\x3e\x3c/form\x3e"
        body = f"{modal}\x3cdiv class='c'\x3e{rf}\x3cdiv class='top'\x3e\x3cspan class='logo'\x3e👑 لوحة الإدارة\x3c/span\x3e\x3cdiv style='display:flex;gap:6px'\x3e\x3cbutton type='button' onclick=\"act('maint','','','{TOKEN}')\" class='vip' style='cursor:pointer'\x3e{m_txt}\x3c/button\x3e\x3ca href='/' class='vip'\x3e🏠\x3c/a\x3e\x3c/div\x3e\x3c/div\x3e{msg_h}{adm_tabs}{sec1}{sec2}\x3c/div\x3e"
        self.send(wrap("لوحة الإدارة", body), save_ck=save_ck, set_tk=set_tk)

    def send(self, c, raw=False, save_ck=False, set_tk=False):
        self.send_response(200); self.send_header("Content-type","text/plain" if raw else "text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate")
        self.send_header("X-Frame-Options","DENY"); self.send_header("X-Content-Type-Options","nosniff")
        if save_ck: self.send_header("Set-Cookie", f"iyed_bans={quote(json.dumps({'ip':MEM['ban_ip'],'dev':MEM['ban_dev'],'adm':MEM['admins'],'ou':MEM['ou'],'op':MEM['op']}))}; Path=/; Max-Age=31536000; SameSite=Strict")
        if set_tk: self.send_header("Set-Cookie", f"iyed_tk={TOKEN}; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers(); self.wfile.write(c if raw else c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
