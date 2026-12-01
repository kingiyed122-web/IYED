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
            for k in MEM: MEM[k] = x.get(k, MEM[k])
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
        c_loc = (loc or srv_geo(ip) or "🌍 عالمي")[:40]
        x["l"].insert(0, {"ts": now, "t": datetime.datetime.now().strftime("%H:%M"), "ip": ip[:45], "d": dev[:60], "loc": c_loc, "lat": lat[:15], "lon": lon[:15], "a": a[:20], "isp": isp[:35], "vpn": vpn[:25], "cpu": cpu[:25], "bat": bat[:15], "scr": scr[:15]})
    x["l"] = x["l"][:50]; save(x)
CSS = ":root{--ac:#f59e0b;--ac2:#38bdf8;--gl:rgba(245,158,11,.32);--bg2:#131b2e}body.st-bad{--ac:#f43f5e;--gl:rgba(244,63,94,.45);--bg2:#280d16}body.st-mid{--ac:#fb923c;--gl:rgba(251,146,60,.4);--bg2:#27170a}body.st-pro{--ac:#10b981;--gl:rgba(16,185,129,.45);--bg2:#09261d}@keyframes spinRing{to{transform:rotate(360deg)}}@keyframes pulseFab{0%,100%{box-shadow:0 0 18px rgba(245,158,11,.5)}50%{box-shadow:0 0 30px rgba(56,189,248,.8)}}*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,Tahoma,sans-serif;transition:border-color .35s,box-shadow .35s,color .25s,background .35s}body{background:radial-gradient(circle at 50% 0%,var(--bg2),#070a12 78%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:12px}.c{background:rgba(15,21,36,.92);backdrop-filter:blur(24px);border:1.5px solid rgba(255,255,255,.12);border-top:2px solid var(--ac);border-radius:28px;padding:18px;width:100%;max-width:430px;box-shadow:0 24px 65px rgba(0,0,0,.9),0 0 35px var(--gl);position:relative}.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}.logo{font-weight:900;font-size:18px;background:linear-gradient(90deg,#fbbf24,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent}.vip{padding:6px 14px;border-radius:99px;background:rgba(245,158,11,.14);border:1px solid #f59e0b;color:#fbbf24;font-weight:800;font-size:11.5px;text-decoration:none}.vip:hover{background:#f59e0b;color:#070a12}.nav{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;background:rgba(7,10,18,.7);padding:5px;border-radius:16px;border:1px solid rgba(255,255,255,.08);margin-bottom:14px}.ntab{padding:9px 4px;border:none;border-radius:12px;background:transparent;color:#94a3b8;font-weight:800;font-size:11.5px;cursor:pointer}.ntab.act{background:linear-gradient(135deg,#f59e0b,#d97706);color:#070a12;font-weight:900}.radar{width:162px;height:162px;margin:4px auto 8px;position:relative;display:flex;align-items:center;justify-content:center}.radar svg{width:162px;height:162px;transform:rotate(-90deg)}.r-spin{position:absolute;inset:7px;border-radius:50%;border:2px dashed var(--ac);opacity:.3;animation:spinRing 16s linear infinite}.r-center{position:absolute;text-align:center}.r-num{font-size:34px;font-weight:900;color:#fff;line-height:1}.r-unit{font-size:10px;font-weight:900;color:var(--ac);letter-spacing:1.2px;margin-top:4px}.wave{width:100%;height:28px;display:block;margin:2px 0 10px}.duo{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}.card-m{background:rgba(255,255,255,.035);border:1px solid rgba(255,255,255,.09);border-radius:18px;padding:11px}.prog{height:5px;background:rgba(255,255,255,.08);border-radius:9px;margin-top:7px;overflow:hidden}.fill{height:100%;width:0%;background:var(--ac);transition:width .4s ease}.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:6px;margin-bottom:10px}.mini{background:rgba(7,10,18,.65);border:1px solid rgba(255,255,255,.08);border-radius:14px;padding:9px 4px;text-align:center}.lbl{font-size:10.5px;color:#cbd5e1;font-weight:700;margin-bottom:3px}.v{font-size:14px;font-weight:900;color:#fff}.b{width:100%;padding:13px;border:none;border-radius:16px;background:linear-gradient(135deg,#f59e0b,#eab308);color:#070a12;font-weight:900;font-size:13.5px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px}.b:disabled{opacity:.5}.g{background:rgba(255,255,255,.08);color:#f8fafc;font-size:12px;padding:11px}.tabs{display:grid;grid-template-columns:1fr 1fr;gap:6px;background:rgba(7,10,18,.7);padding:5px;border-radius:16px;border:1px solid rgba(255,255,255,.08);margin-bottom:12px}.tab{padding:9px;border:none;border-radius:12px;background:transparent;color:#94a3b8;font-weight:800;font-size:12px;cursor:pointer}.tab.act{background:#f59e0b;color:#070a12;font-weight:900}input{width:100%;padding:11px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.15);background:rgba(7,10,18,.75);color:#fff;margin:4px 0;font-size:12.5px}.row{display:flex;justify-content:space-between;align-items:center;background:rgba(7,10,18,.65);padding:10px 12px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.08);gap:6px}.sec{background:rgba(255,255,255,.025);padding:12px;border-radius:20px;border:1px solid rgba(255,255,255,.09);margin-top:10px}.sec-t{color:#fbbf24;font-size:11.5px;font-weight:900;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center}.sm{padding:6px 9px;border:none;color:#fff;border-radius:9px;font-size:10.5px;cursor:pointer;font-weight:800;text-decoration:none}.news{background:rgba(245,158,11,.12);border:1px solid #f59e0b;color:#fef3c7;padding:9px 12px;border-radius:14px;font-size:12px;margin-bottom:10px;text-align:center;font-weight:700}.modal{display:none;position:fixed;inset:0;background:rgba(4,6,12,.88);backdrop-filter:blur(10px);z-index:99;justify-content:center;align-items:center;padding:14px}.id-card{background:linear-gradient(145deg,#111827,#1e293b,#0f172a);border:1.5px solid #f59e0b;border-radius:24px;padding:16px;width:100%;max-width:395px}.id-top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.12);padding-bottom:8px;margin-bottom:10px}.chip{width:34px;height:24px;border-radius:6px;background:linear-gradient(135deg,#fbbf24,#38bdf8);border:1px solid #fff}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}.box{background:rgba(255,255,255,.04);padding:10px;border-radius:16px;border:1px solid rgba(255,255,255,.09);text-align:center}.inline-f{display:flex;gap:6px;align-items:center}.ai-fab{position:fixed;bottom:18px;right:18px;padding:0 15px;height:48px;border-radius:99px;background:linear-gradient(135deg,#f59e0b,#38bdf8);color:#070a12;border:2px solid #fff;font-size:13px;font-weight:900;cursor:pointer;z-index:80;display:flex;align-items:center;gap:6px;animation:pulseFab 2.8s infinite}.chat-box{height:210px;overflow-y:auto;background:rgba(7,10,18,.75);border-radius:14px;padding:10px;border:1px solid rgba(245,158,11,.25);margin:8px 0;font-size:12.5px;display:flex;flex-direction:column;gap:7px}.msg-ai{background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.3);padding:9px 11px;border-radius:14px;color:#f1f5f9;align-self:flex-start;max-width:92%;line-height:1.55}.msg-u{background:rgba(245,158,11,.22);border:1px solid rgba(245,158,11,.45);padding:9px 11px;border-radius:14px;color:#fff;align-self:flex-end;max-width:88%}.toast{position:fixed;top:16px;left:50%;transform:translateX(-50%);background:#111827;border:1.5px solid #f59e0b;color:#fff;padding:12px 16px;border-radius:18px;z-index:120;display:none;max-width:380px;width:92%;font-size:12px;font-weight:800;text-align:center}"
JS = """<script>
let resTxt='',wvPhase=0,wvAmp=2,lastDl=0,lastPing=0,lastLive='';
function swNav(t){for(const k of ['spd','gm','tl','top']){document.getElementById('p_'+k).style.display=k===t?'block':'none';document.getElementById('n_'+k).className='ntab'+(k===t?' act':'')}if(t==='top')loadTop()}
function swAdm(t){document.getElementById('adm_1').style.display=t==='1'?'block':'none';document.getElementById('adm_2').style.display=t==='2'?'block':'none';document.getElementById('at_1').className='tab'+(t==='1'?' act':'');document.getElementById('at_2').className='tab'+(t==='2'?' act':'')}
function showCard(ip,loc,dev,isp,vpn,cpu,bat,scr){document.getElementById('c_ip').innerText=ip;document.getElementById('c_loc').innerText=loc;document.getElementById('c_dev').innerText=dev;document.getElementById('c_isp').innerText=isp;document.getElementById('c_vpn').innerText=vpn;document.getElementById('c_cpu').innerText=cpu;document.getElementById('c_bat').innerText=bat+' | '+scr;document.getElementById('card_mod').style.display='flex'}
function setRing(mbps){const c=document.getElementById('r_prog'),t=document.getElementById('r_num');if(!c)return;c.style.strokeDashoffset=440-(440*Math.min(mbps/100,1));t.innerText=mbps}
function drawWave(){const cv=document.getElementById('wv');if(!cv)return;const ctx=cv.getContext('2d'),w=cv.width,h=cv.height;ctx.clearRect(0,0,w,h);ctx.beginPath();ctx.strokeStyle=getComputedStyle(document.body).getPropertyValue('--ac').trim()||'#f59e0b';ctx.lineWidth=2.5;for(let x=0;x<w;x++){let y=h/2+Math.sin(x*0.04+wvPhase)*wvAmp*Math.sin(x/w*Math.PI);x===0?ctx.moveTo(x,y):ctx.lineTo(x,y)}ctx.stroke();wvPhase+=0.18;requestAnimationFrame(drawWave)}
async function scanFP(pg){let txt='',md='',cn='',cc='',lt='0',ln='0',isp='غير معروف',vpn='✅ مباشر',cpu=(navigator.hardwareConcurrency||'?')+' أنوية / '+(navigator.deviceMemory||'?')+' GB',scr=screen.width+'×'+screen.height,bat='غير متاح';if(navigator.getBattery){try{const bt=await navigator.getBattery();bat=Math.round(bt.level*100)+'%'+(bt.charging?' ⚡':'')}catch(e){}}try{const g=await fetch('https://ipwho.is');const j=await g.json();if(j.success){cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0');isp=(j.connection&&j.connection.isp)||'غير معروف';if(j.security&&(j.security.vpn||j.security.proxy||j.security.tor))vpn='⚠️ VPN / بروكسي'}}catch(e){}if(!cc){try{const g2=await fetch('https://ipapi.co');const j2=await g2.json();cn=j2.country_name||'';cc=j2.country_code||'';lt=String(j2.latitude||'0');ln=String(j2.longitude||'0');isp=j2.org||isp}catch(e2){}}if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}const r=await fetch('/sync?t='+Date.now(),{method:'POST',body:new URLSearchParams({d:txt,m:md,p:pg,cn:cn,cc:cc,lt:lt,ln:ln,isp:isp,vpn:vpn,cpu:cpu,bat:bat,scr:scr})});const res=await r.text();if(res==='RESTRICTED')location.reload();else if(res.startsWith('LIVE:')){const pts=res.split(':');if(pts!==lastLive){lastLive=pts;const tb=document.getElementById('live_toast');if(tb){tb.innerText='👑 إشعار مباشر: '+pts.slice(2).join(':');tb.style.display='block';setTimeout(()=>tb.style.display='none',9000)}}}}
async function pingGames(){const btn=document.getElementById('gm_btn');btn.disabled=true;btn.innerText='جاري فحص السيرفرات...';const srvs=[['eu','https://1.1.1],['me','https://8.8.8',25],['us','https://cloudflare.com],['as','https://1.0.0]];for(const [id,url,add] of srvs){let t=performance.now();try{await fetch(url,{mode:'no-cors',cache:'no-store'})}catch(e){}let ms=Math.round((performance.now()-t)+add);const el=document.getElementById('g_'+id);el.innerText=ms+' ms';el.style.color=ms<85?'#10b981':(ms<140?'#fb923c':'#f43f5e')}btn.disabled=false;btn.innerText='🔄 إعادة فحص السيرفرات'}
function checkUrl(){const u=document.getElementById('url_in').value.trim(),res=document.getElementById('url_res');if(!u){res.innerText='⚠️ يرجى إدخال الرابط أولاً';return}const bad=['bit.ly','tinyurl','free-nitro','login-verify','gift-card','.tk','.xyz','http://'];let risk=bad.some(k=>u.toLowerCase().includes(k));res.innerHTML=risk?'<span style="color:#f43f5e">🚨 تحذير: رابط مشبوه أو غير مشفر!</span>':'<span style="color:#10b981">✅ آمن: الرابط يستخدم تشفير HTTPS موثوق.</span>'}
function genQR(){const s=document.getElementById('wf_s').value.trim(),p=document.getElementById('wf_p').value.trim(),img=document.getElementById('qr_img');if(!s)return;img.src='https://qrserver.com'}
async function loadTop(){const r=await fetch('/top_list');document.getElementById('top_box').innerHTML=await r.text()}
async function askAI(qText){const inp=document.getElementById('ai_in'),box=document.getElementById('ai_chat'),q=(qText||inp.value).trim();if(!q)return;box.innerHTML+='<div class="msg-u">'+q+'</div>';if(!qText)inp.value='';const id='ai_'+Date.now();box.innerHTML+='<div id="'+id+'" class="msg-ai">⏳ جاري التفكير والرد اللحظي...</div>';box.scrollTop=box.scrollHeight;try{const r=await fetch('/ai_ask',{method:'POST',body:new URLSearchParams({q:q,dl:String(lastDl),p:String(lastPing)})});document.getElementById(id).innerHTML=await r.text()}catch(e){document.getElementById(id).innerHTML='⚠️ تعذر الاتصال بالذكاء الاصطناعي.'}box.scrollTop=box.scrollHeight}
async function act(op,t,v,tk){await fetch('/manage',{method:'POST',body:new URLSearchParams({op:op,t:t,v:v,tk:tk})});document.getElementById('rf_form').submit()}
setInterval(()=>scanFP('نشط'),25000);
</script>"""

def wrap(t, b, ex=""):
    return f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><meta http-equiv='Cache-Control' content='no-store'><title>{esc(t)}</title><style>{CSS}</style>{JS}</head><body {ex}>{b}</body></html>"
class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load(self.headers.get('Cookie', ''))
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def is_auth(self, tk=""):
        return (tk == TOKEN) or (f"iyed_tk={TOKEN}" in self.headers.get('Cookie', ''))

    def is_locked(self, ip):
        rec = FAILS.get(ip)
        if isinstance(rec, list) and rec >= 3:
            rem = int(300 - (time.time() - rec))
            if rem > 0: return rem
            FAILS.pop(ip, None)
        return 0

    def do_GET(self):
        ua, ck = self.headers.get('User-Agent', ''), self.headers.get('Cookie', '')
        x, ip, dev = load(ck), self.vip_ip(), get_dev(ua)
        hdr = f"<div class='top'><span class='logo'>⚡ {esc(x.get('title','سبيد برو'))}</span><a href='/owner' class='vip'>👑 المالك</a></div>"
        if self.path != "/owner" and not self.path.startswith(("/ping", "/dl", "/favicon", "/top_list")):
            if self.is_banned(ip, dev):
                self.send(wrap("محظور", "<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>⛔ تم تقييد الوصول</h2><p style='color:#cbd5e1;font-size:12px;margin-top:6px'>تم حظر جهازك من قبل المالك.</p></div>")); return
            if x.get("maint"):
                self.send(wrap("صيانة", f"<div class='c' style='text-align:center'>{hdr}<h2 style='color:#fbbf24'>🛠️ وضع الصيانة</h2><p style='color:#cbd5e1;font-size:12px;margin-top:6px'>نحدّث النظام حالياً، سنعود قريباً.</p></div>")); return
        if self.path.startswith("/favicon"):
            self.send_response(204); self.end_headers(); return
        if self.path == "/top_list":
            rows = "".join([f"<div class='row'><span>🏅 #{i+1} {esc(t['loc'])}</span><b style='color:#10b981'>{esc(t['dl'])} Mbps</b></div>" for i, t in enumerate(x.get("top", list())[:5])])
            self.send((rows or "<p style='color:#94a3b8;font-size:12px;text-align:center'>ابدأ فحص السرعة الآن لتتصدر القائمة!</p>").encode(), raw=True); return
        if self.path == "/owner":
            if self.is_auth():
                self.owner_view(); return
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("مقفل", f"<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>🔒 مقفل مؤقتاً</h2><p style='color:#cbd5e1;font-size:12px;margin:8px 0'>حاول مجدداً بعد {rem} ثانية.</p><a href='/' class='b g'>← العودة للرئيسية</a></div>")); return
            ob = "<div class='c'><div class='top'><span class='logo'>👑 بوابة المالك</span><a href='/' class='vip'>← الرئيسية</a></div><div style='text-align:center;margin:10px 0 14px'><div style='width:54px;height:54px;margin:0 auto 8px;border-radius:18px;background:rgba(245,158,11,.15);border:1.5px solid #f59e0b;display:flex;align-items:center;justify-content:center;font-size:24px'>🔐</div><div style='font-size:11.5px;color:#fbbf24;font-weight:800'>منطقة الإدارة والتحكم الكامل</div></div><form method='POST' action='/owner'><input name='u' placeholder='👤 اسم المستخدم' required><input type='password' name='p' placeholder='🔑 كلمة المرور' required><button class='b' style='margin-top:10px'>🚀 دخول لوحة التحكم</button></form></div>"
            self.send(wrap("بوابة المالك", ob))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "الرئيسية")
            news_html = f"<div class='news'>📢 {esc(x['news'])}</div>" if x.get("news") else ""
            nav = "<div class='nav'><button type='button' id='n_spd' class='ntab act' onclick=\"swNav('spd')\">⚡ السرعة</button><button type='button' id='n_gm' class='ntab' onclick=\"swNav('gm')\">🎮 الألعاب</button><button type='button' id='n_tl' class='ntab' onclick=\"swNav('tl')\">🧰 الأدوات</button><button type='button' id='n_top' class='ntab' onclick=\"swNav('top')\">🏆 الأسرع</button></div>"
            radar = "<div class='radar'><div class='r-spin'></div><svg viewBox='0 0 160 160'><circle cx='80' cy='80' r='70' fill='none' stroke='rgba(255,255,255,.08)' stroke-width='10'/><circle id='r_prog' cx='80' cy='80' r='70' fill='none' stroke='var(--ac)' stroke-width='10' stroke-linecap='round' stroke-dasharray='440' stroke-dashoffset='440'/></svg><div class='r-center'><div class='r-num' id='r_num'>0.0</div><div class='r-unit'>MBPS</div></div></div><canvas id='wv' class='wave' width='360' height='28'></canvas>"
            duo = "<div class='duo'><div class='card-m'><div class='lbl'>⬇️ سرعة التحميل</div><div class='v' id='dl'>-- Mbps</div><div class='prog'><div class='fill' id='f_dl'></div></div></div><div class='card-m'><div class='lbl'>⬆️ سرعة الرفع</div><div class='v' id='ul'>-- Mbps</div><div class='prog'><div class='fill' id='f_ul'></div></div></div></div>"
            trio = "<div class='trio'><div class='mini'><div class='lbl'>📶 الاستجابة</div><div class='v' id='p'>--</div></div><div class='mini'><div class='lbl'>〰️ التذبذب</div><div class='v' id='j'>--</div></div><div class='mini'><div class='lbl'>✨ الجودة</div><div class='v' id='q_el'>--</div></div></div>"
            p_spd = f"<div id='p_spd'>{radar}{duo}{trio}<div style='display:flex;gap:6px'><button onclick='run()' class='b' id='btn'>🚀 ابدأ فحص السرعة</button><button onclick='shareRes()' class='b g' id='sh_btn' style='display:none;width:36%'>📋 نسخ</button></div></div>"
            p_gm = "<div id='p_gm' style='display:none'><div class='sec' style='margin-top:0'><div class='sec-t'>🎮 قياس بنق سيرفرات الألعاب</div><div class='row'><span>🇪🇺 أوروبا (PUBG / Valorant)</span><b id='g_eu'>-- ms</b></div><div class='row'><span>🇦🇪 الشرق الأوسط (FC26 / Fortnite)</span><b id='g_me'>-- ms</b></div><div class='row'><span>🇺🇸 أمريكا (Apex / COD)</span><b id='g_us'>-- ms</b></div><div class='row'><span>🇯🇵 آسيا طوكيو</span><b id='g_as'>-- ms</b></div><button type='button' id='gm_btn' onclick='pingGames()' class='b'>📡 فحص السيرفرات الآن</button></div></div>"
            p_tl = "<div id='p_tl' style='display:none'><div class='sec' style='margin-top:0'><div class='sec-t'>🔍 فاحص أمان الروابط</div><div class='inline-f'><input id='url_in' placeholder='الصق الرابط هنا لفحصه...' style='margin:0'><button type='button' onclick='checkUrl()' class='sm' style='background:#f59e0b;color:#070a12;padding:10px 12px'>فحص</button></div><div id='url_res' style='font-size:11.5px;margin-top:6px;font-weight:700'></div></div><div class='sec'><div class='sec-t'>📶 صانع باركود QR للواي فاي</div><input id='wf_s' placeholder='اسم شبكة الواي فاي (SSID)'><input id='wf_p' placeholder='كلمة مرور الواي فاي'><button type='button' onclick='genQR()' class='b' style='padding:10px'>✨ إنشاء الباركود</button><img id='qr_img' style='display:none;margin:10px auto 0;border-radius:12px;border:2px solid #f59e0b'></div></div>"
            p_top = "<div id='p_top' style='display:none'><div class='sec' style='margin-top:0'><div class='sec-t'>🏆 أسرع 5 اتصالات مسجلة</div><div id='top_box'>جاري التحميل...</div></div></div>"
            ai_ui = "<div id='live_toast' class='toast'></div><button type='button' class='ai-fab' onclick=\"document.getElementById('ai_mod').style.display='flex'\">🤖 خبير الشبكة</button><div id='ai_mod' class='modal' onclick=\"if(event.target===this)this.style.display='none'\"><div class='id-card'><div class='id-top'><b style='color:#fbbf24'>🤖 خبير الشبكات والواي فاي (ذكاء حي)</b><button type='button' onclick=\"document.getElementById('ai_mod').style.display='none'\" class='sm' style='background:#f43f5e'>✕</button></div><div id='ai_chat' class='chat-box'><div class='msg-ai'>أهلاً بك! أنا خبير الشبكات والواي فاي بالذكاء الاصطناعي الحقيقي ⚡ اسألني أي سؤال في أي وقت وسأجيبك فوراً!</div></div><div style='display:flex;gap:4px;flex-wrap:wrap;margin-bottom:6px'><button type='button' onclick=\"askAI('حلل سرعة اتصالي بالتفصيل')\" class='sm' style='background:#1e293b'>📊 حلل اتصالي</button><button type='button' onclick=\"askAI('ما هو أفضل DNS للألعاب؟')\" class='sm' style='background:#1e293b'>⚡ أفضل DNS</button><button type='button' onclick=\"askAI('كيف أخفض البنق؟')\" class='sm' style='background:#1e293b'>🎮 خفض البنق</button><button type='button' onclick=\"askAI('كيف أحمي الراوتر؟')\" class='sm' style='background:#1e293b'>🛡️ حماية الواي فاي</button></div><div class='inline-f'><input id='ai_in' onkeydown=\"if(event.key==='Enter')askAI()\" placeholder='اكتب أي سؤال للذكاء الاصطناعي...' style='margin:0'><button type='button' onclick='askAI()' class='sm' style='background:#f59e0b;color:#070a12;padding:10px 12px'>إرسال</button></div></div></div>"
    def do_POST(self):
        ip, dev, ck = self.vip_ip(), get_dev(self.headers.get('User-Agent', '')), self.headers.get('Cookie', '')
        clen = int(self.headers.get('Content-Length', 0))
        if clen > 600000: self.send_response(413); self.end_headers(); return
        raw = self.rfile.read(clen)
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load(ck)
        if self.path == "/ai_ask":
            q = "".join(d.get("q", list())).strip()
            dl, pg = float("".join(d.get("dl", ["0"])) or 0), int(float("".join(d.get("p", ["0"])) or 0))
            ans = self.ai_brain(q, dl, pg)
            self.send_response(200); self.send_header("Content-type", "text/html;charset=utf-8"); self.end_headers(); self.wfile.write(ans.encode()); return
        if self.path == "/score":
            try:
                dl = float("".join(d.get("dl",["0"])))
                x["top"].append({"loc": srv_geo(ip) or "🌍 عالمي", "dl": round(dl, 1)})
                x["top"] = sorted(x["top"], key=lambda k: k["dl"], reverse=True)[:5]
                save(x)
            except Exception: pass
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        elif self.path.startswith("/sync"):
            nd, md, pg = "".join(d.get("d",list())).strip(), "".join(d.get("m",list())).strip(), "".join(d.get("p",list())).strip()
            cn, cc, lt, ln = "".join(d.get("cn",list())).strip(), "".join(d.get("cc",list())).strip(), "".join(d.get("lt",["0"])).strip(), "".join(d.get("ln",["0"])).strip()
            isp, vpn, cpu, bat, scr = "".join(d.get("isp",["غير معروف"])).strip(), "".join(d.get("vpn",["✅ مباشر"])).strip(), "".join(d.get("cpu",["?"])).strip(), "".join(d.get("bat",["?"])).strip(), "".join(d.get("scr",["?"])).strip()
            final_dev = f"{get_brand(md)} | {nd}" if nd and md else dev
            c_name = cn if cn else CC_MAP.get(cc.upper(), cc)
            loc_str = f"{get_flag(cc)} {c_name}" if c_name else ""
            log(ip, final_dev, pg or "زيارة", loc_str, lt, ln, isp, vpn, cpu, bat, scr)
            res = b"RESTRICTED" if self.is_banned(ip, final_dev) else (f"LIVE:{x.get('live_id','1')}:{x['live']}".encode() if x.get("live") else b"ok")
            self.send_response(200); self.end_headers(); self.wfile.write(res)
        elif self.path == "/owner":
            rem = self.is_locked(ip)
            if rem > 0:
                self.send(wrap("مقفل", f"<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>🔒 مقفل مؤقتاً</h2><p style='color:#cbd5e1;font-size:12px;margin:8px 0'>حاول مجدداً بعد {rem} ثانية.</p><a href='/' class='b g'>← الرئيسية</a></div>")); return
            u, p = "".join(d.get("u",list())).strip(), "".join(d.get("p",list())).strip()
            valid_adm = any(a.get("u") == u and a.get("p") == p for a in x.get("admins", list()))
            if (u == x.get("ou", "admin") and p == x.get("op", "iyed top")) or valid_adm:
                FAILS.pop(ip, None); self.owner_view(set_tk=True)
            else:
                prev = FAILS.get(ip)
                cnt = (prev if isinstance(prev, list) else 0) + 1
                FAILS[ip] = [cnt, time.time()]
                if cnt >= 3:
                    x["alerts"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev, "u": u[:20]})
                    x["alerts"] = x["alerts"][:20]; save(x)
                    self.send(wrap("مقفل", "<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>🔒 حظر 5 دقائق</h2><p style='color:#cbd5e1;font-size:12px;margin:8px 0'>3 محاولات خاطئة.</p><a href='/' class='b g'>← الرئيسية</a></div>"))
                else:
                    self.send(wrap("خطأ", f"<div class='c' style='text-align:center'><p style='color:#f43f5e;margin-bottom:10px'>بيانات غير صحيحة (متبقي {3-cnt} محاولات)</p><a href='/owner' class='b g'>إعادة المحاولة</a></div>"))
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
        sys_p = f"أنت خبير شبكات وواي فاي وألعاب محترف داخل موقع سبيد برو. بيانات اتصال المستخدم الحالية: سرعة التحميل {dl} Mbps، والبنق {pg} ms. أجب بالعربية بأسلوب ذكي ومختصر ومباشر وعملي على أي سؤال يطرحه المستخدم."
        try:
            payload = json.dumps({"messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": q[:400]}], "model": "openai", "seed": int(time.time())}).encode("utf-8")
            req = urllib.request.Request("https://pollinations.ai", data=payload, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
            res = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
            txt = res["choices"]["message"]["content"].strip()
            if txt: return esc(txt).replace("\n", "<br>")
        except Exception: pass
        try:
            req2 = urllib.request.Request(f"https://pollinations.ai{quote(sys_p + ' | السؤال: ' + q[:300])}", headers={"User-Agent": "Mozilla/5.0"})
            txt2 = urllib.request.urlopen(req2, timeout=12).read().decode("utf-8").strip()
            if txt2: return esc(txt2).replace("\n", "<br>")
        except Exception: pass
        return "⚠️ الخادم الذكي مشغول حالياً، أعد إرسال سؤالك خلال لحظات."
    def owner_view(self, set_tk=False, save_ck=True, msg=""):
        x = load(self.headers.get('Cookie', ''))
        m_txt = "🟢 الصيانة: مفعلة" if x.get("maint") else "🛠️ وضع الصيانة"
        msg_h = f"<div class='news' style='color:#10b981;border-color:#10b981'>{esc(msg)}</div>" if msg else ""
        adm_tabs = "<div class='tabs'><button type='button' id='at_1' class='tab act' onclick=\"swAdm('1')\">👑 الإدارة والمشرفين</button><button type='button' id='at_2' class='tab' onclick=\"swAdm('2')\">🛡️ السجلات والبطاقات</button></div>"
        adms_list = "".join([f"<div class='row'><span style='color:#fbbf24'>👤 {esc(a['u'])}</span><button type='button' onclick=\"act('del_adm','','{esc(a['u'])}','{TOKEN}')\" class='sm' style='background:#f43f5e'>حذف</button></div>" for a in x.get("admins", list())])
        sec1 = f"<div id='adm_1'><div class='sec'><div class='sec-t'>📢 اسم الموقع والبث المباشر</div><form method='POST' action='/set_cfg'><input type='hidden' name='tk' value='{TOKEN}'><input name='title' value='{esc(x.get('title',''))}' placeholder='اسم الموقع'><input name='news' value='{esc(x.get('news',''))}' placeholder='اكتب خبراً ثابتاً أو رسالة منبثقة فورية...'><div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:5px;margin-top:4px'><button name='act_btn' value='pub' class='b' style='margin:0;padding:8px;font-size:11px'>📌 خبر ثابت</button><button name='act_btn' value='live' class='b' style='margin:0;padding:8px;font-size:11px;background:#38bdf8;color:#070a12'>⚡ بث منبثق</button><button name='act_btn' value='del' class='b g' style='margin:0;padding:8px;font-size:11px;color:#f43f5e'>مسح</button></div></form></div><div class='sec'><div class='sec-t'>➕ إضافة مشرف جديد</div><form method='POST' action='/add_adm' class='inline-f'><input type='hidden' name='tk' value='{TOKEN}'><input name='au' placeholder='اسم المشرف' required style='margin:0'><input name='ap' placeholder='كلمة المرور' required style='margin:0'><button class='sm' style='background:#38bdf8;color:#070a12;padding:10px 12px;white-space:nowrap'>➕ إضافة</button></form>{adms_list}</div><div class='sec'><div class='sec-t'>🔑 بيانات المالك الرئيسي</div><form method='POST' action='/set_auth' class='inline-f'><input type='hidden' name='tk' value='{TOKEN}'><input name='ou' value='{esc(x.get('ou','admin'))}' placeholder='الاسم' required style='margin:0'><input name='op' value='{esc(x.get('op','iyed top'))}' placeholder='كلمة المرور' required style='margin:0'><button class='sm' style='background:#f59e0b;color:#070a12;padding:10px 12px;white-space:nowrap'>💾 حفظ</button></form></div></div>"
        al_items = "".join([f"<div class='row' style='border-color:rgba(244,63,94,.4)'><div><b style='color:#f43f5e'>🚨 {esc(a['ip'])}</b> <small style='color:#94a3b8'>({esc(a['t'])}) {esc(a.get('u',''))}</small><br><small style='color:#cbd5e1'>{esc(a['d'])}</small></div><button type='button' onclick=\"act('block','ip','{esc(a['ip'])}','{TOKEN}')\" class='sm' style='background:#f43f5e'>حظر</button></div>" for a in x["alerts"]])
        al_sec = f"<div class='sec' style='border-color:rgba(244,63,94,.4)'><div class='sec-t' style='color:#f43f5e'><span>🚨 تنبيهات الأمان ({len(x['alerts'])})</span><button type='button' onclick=\"act('clear_alerts','','','{TOKEN}')\" class='sm' style='background:#334155'>مسح</button></div>{al_items}</div>" if x["alerts"] else ""
        ls_items = []
        for l in x["l"][:20]:
            lat, lon = esc(l.get('lat','0')), esc(l.get('lon','0'))
            map_url = f"https://google.com{lat},{lon}" if lat and lat != "0" else f"https://google.com{quote(l.get('loc',''))}"
            eip, edev, eloc = esc(l['ip']), esc(l['d']), esc(l.get('loc','🌍'))
            eisp, evpn, ecpu, ebat, escr = esc(l.get('isp','--')), esc(l.get('vpn','--')), esc(l.get('cpu','--')), esc(l.get('bat','--')), esc(l.get('scr','--'))
            c_btn = f"<button type='button' onclick=\"showCard('{eip}','{eloc}','{edev}','{eisp}','{evpn}','{ecpu}','{ebat}','{escr}')\" class='sm' style='background:linear-gradient(135deg,#fbbf24,#38bdf8);color:#070a12'>💳 بطاقة</button>"
            btns = f"{c_btn} <a href='{map_url}' target='_blank' rel='noopener' class='sm' style='background:#0284c7'>📍</a> <button type='button' onclick=\"act('block','ip','{eip}','{TOKEN}')\" class='sm' style='background:#f43f5e'>حظر</button> <button type='button' onclick=\"act('block','dev','{edev}','{TOKEN}')\" class='sm' style='background:#f97316'>طرد</button>"
            ls_items.append(f"<div class='row'><div><b>{eip}</b> | <span style='color:#fbbf24'>{eloc}</span> <small style='color:#64748b'>({esc(l['t'])})</small><br><small style='color:#cbd5e1'>{edev}</small></div><div style='display:flex;gap:3px;flex-wrap:wrap;justify-content:flex-end'>{btns}</div></div>")
        ls = "".join(ls_items) or "<p style='color:#94a3b8;font-size:12px;text-align:center'>لا توجد زيارات مسجلة بعد</p>"
        b_ips = "".join([f"<div class='row'><span style='color:#f43f5e'>🌐 {esc(i)}</span><button type='button' onclick=\"act('allow','ip','{esc(i)}','{TOKEN}')\" class='sm' style='background:#10b981'>فك</button></div>" for i in x["ban_ip"]])
        b_devs = "".join([f"<div class='row'><span style='color:#fb923c'>📱 {esc(dv)}</span><button type='button' onclick=\"act('allow','dev','{esc(dv)}','{TOKEN}')\" class='sm' style='background:#10b981'>فك</button></div>" for dv in x["ban_dev"]])
        bans = f"<div class='sec'><div class='sec-t'>🚫 قائمة المحظورين</div>{b_ips}{b_devs}</div>" if (b_ips or b_devs) else ""
        modal = "<div id='card_mod' class='modal' onclick=\"if(event.target===this)this.style.display='none'\"><div class='id-card'><div class='id-top'><div><div style='font-size:10px;color:#fbbf24;font-weight:900'>البطاقة الرقمية للزائر</div><div style='font-size:16px;font-weight:900;color:#fff' id='c_ip'>--</div></div><div style='display:flex;align-items:center;gap:8px'><div class='chip'></div><button type='button' onclick=\"document.getElementById('card_mod').style.display='none'\" class='sm' style='background:#f43f5e'>✕</button></div></div><div class='grid'><div class='box'><div class='lbl'>📍 الدولة</div><div class='v' id='c_loc'>--</div></div><div class='box'><div class='lbl'>📡 شركة الاتصالات</div><div class='v' id='c_isp'>--</div></div><div class='box'><div class='lbl'>🛡️ حالة VPN</div><div class='v' id='c_vpn'>--</div></div><div class='box'><div class='lbl'>📱 نوع الجهاز</div><div class='v' id='c_dev'>--</div></div><div class='box'><div class='lbl'>⚙️ المعالج والرام</div><div class='v' id='c_cpu'>--</div></div><div class='box'><div class='lbl'>🔋 البطارية والشاشة</div><div class='v' id='c_bat'>--</div></div></div></div></div>"
        sec2 = f"<div id='adm_2' style='display:none'>{al_sec}<div class='sec'><div class='sec-t'>📋 سجل الزوار (اضغط 💳 لعرض البطاقة)</div>{ls}<button type='button' onclick=\"act('clear','','','{TOKEN}')\" class='b g' style='margin-top:8px;color:#f43f5e'>🗑️ حذف جميع السجلات</button></div>{bans}</div>"
        rf = f"<form id='rf_form' method='POST' action='/owner' style='display:none'><input name='u' value='{esc(x.get('ou','admin'))}'><input name='p' value='{esc(x.get('op','iyed top'))}'></form>"
        body = f"{modal}<div class='c'>{rf}<div class='top'><span class='logo'>👑 لوحة الإدارة</span><div style='display:flex;gap:6px'><button type='button' onclick=\"act('maint','','','{TOKEN}')\" class='vip' style='cursor:pointer'>{m_txt}</button><a href='/' class='vip'>🏠</a></div></div>{msg_h}{adm_tabs}{sec1}{sec2}</div>"
        self.send(wrap("لوحة الإدارة", body), save_ck=save_ck, set_tk=set_tk)

    def send(self, c, raw=False, save_ck=False, set_tk=False):
        self.send_response(200); self.send_header("Content-type","text/plain" if raw else "text/html;charset=utf-8"); self.send_header("Cache-Control","no-store, no-cache, must-revalidate")
        self.send_header("X-Frame-Options","DENY"); self.send_header("X-Content-Type-Options","nosniff")
        if save_ck: self.send_header("Set-Cookie", f"iyed_bans={quote(json.dumps({'ip':MEM['ban_ip'],'dev':MEM['ban_dev'],'adm':MEM['admins'],'ou':MEM['ou'],'op':MEM['op']}))}; Path=/; Max-Age=31536000; SameSite=Strict")
        if set_tk: self.send_header("Set-Cookie", f"iyed_tk={TOKEN}; Path=/; HttpOnly; SameSite=Strict")
        self.end_headers(); self.wfile.write(c if raw else c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
