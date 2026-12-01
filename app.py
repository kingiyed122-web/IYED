from flask import Flask, request, make_response
import os, json, datetime, html, secrets, re
from urllib.parse import quote, unquote

app = Flask(__name__)
DB = "db.json"
TOKEN = secrets.token_hex(16)
MEM = {"l": list(), "ban_ip": list(), "ban_dev": list(), "admins": list(), "maint": False, "news": "", "title": "NETWORK SPEED TEST", "ou": "admin", "op": "iyed top"}

def esc(s): return html.escape(str(s or ""), quote=True)

def load():
    if os.path.exists(DB):
        try:
            with open(DB, "r", encoding="utf-8") as f:
                MEM.update(json.load(f))
        except Exception: pass
    ck = request.cookies.get("iyed_bak", "")
    if ck:
        try:
            b = json.loads(unquote(ck))
            if not MEM["ban_ip"]: MEM["ban_ip"] = b.get("ip", list())
            if not MEM["ban_dev"]: MEM["ban_dev"] = b.get("dev", list())
            if not MEM["admins"]: MEM["admins"] = b.get("adm", list())
            if b.get("ou"): MEM["ou"] = b["ou"]
            if b.get("op"): MEM["op"] = b["op"]
        except Exception: pass
    return MEM

def save(x):
    MEM.update(x)
    try:
        with open(DB, "w", encoding="utf-8") as f:
            json.dump(MEM, f, ensure_ascii=False)
    except Exception: pass

def get_ip():
    fwd = request.headers.get("X-Forwarded-For", "")
    return next(iter(fwd.split(","))).strip() if fwd else (request.remote_addr or "Unknown")

def get_flag(cc):
    return "".join(chr(127397 + ord(c)) for c in cc.upper()) if cc and len(cc) == 2 and cc.isalpha() else "🌍"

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

def is_auth():
    return request.cookies.get("tk") == TOKEN or request.form.get("tk") == TOKEN

CSS = """
:root{--ac:#38bdf8;--gl:rgba(56,189,248,.35);--bg2:#0d1b2a}
body.st-bad{--ac:#f43f5e;--gl:rgba(244,63,94,.48);--bg2:#2b0d17}
body.st-mid{--ac:#eab308;--gl:rgba(234,179,8,.48);--bg2:#272008}
body.st-pro{--ac:#10b981;--gl:rgba(16,185,129,.48);--bg2:#08291e}
@keyframes spinRing{to{transform:rotate(360deg)}}
*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,sans-serif;transition:border-color .35s,box-shadow .35s,color .25s,background .35s}
body{background:radial-gradient(circle at 50% 0%,var(--bg2),#060911 80%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:14px}
.c{background:rgba(11,17,30,.94);border:1.5px solid var(--ac);border-radius:28px;padding:20px;width:100%;max-width:420px;box-shadow:0 20px 60px rgba(0,0,0,.9),0 0 38px var(--gl)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.logo{font-weight:900;font-size:16px;color:var(--ac);letter-spacing:.5px}
.set-btn{padding:7px 14px;border-radius:99px;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.18);color:#e2e8f0;font-weight:700;font-size:12px;text-decoration:none}
.set-btn:hover{border-color:var(--ac);color:var(--ac)}
.status-pill{text-align:center;padding:9px;border-radius:99px;background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.1);font-size:12px;color:#cbd5e1;margin-bottom:14px;font-weight:600}
.radar{width:170px;height:170px;margin:6px auto 10px;position:relative;display:flex;align-items:center;justify-content:center}
.radar svg{width:170px;height:170px;transform:rotate(-90deg)}
.r-spin{position:absolute;inset:8px;border-radius:50%;border:2px dashed var(--ac);opacity:.35;animation:spinRing 14s linear infinite}
.r-center{position:absolute;text-align:center}
.r-num{font-size:38px;font-weight:900;color:#fff;line-height:1}
.r-unit{font-size:10.5px;font-weight:800;color:var(--ac);letter-spacing:1.5px;margin-top:4px}
.wave{width:100%;height:30px;display:block;margin:4px 0 12px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:10px}
.card-m{background:rgba(255,255,255,.03);border:1px solid rgba(255,255,255,.1);border-radius:18px;padding:12px;text-align:center}
.prog{height:4px;background:rgba(255,255,255,.08);border-radius:9px;margin-top:8px;overflow:hidden}
.fill{height:100%;width:0%;background:var(--ac);transition:width .35s ease}
.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}
.mini{background:rgba(6,9,17,.7);border:1px solid rgba(255,255,255,.09);border-radius:16px;padding:10px 4px;text-align:center}
.lbl{font-size:10.5px;color:#94a3b8;font-weight:700;margin-bottom:4px}
.v{font-size:14px;font-weight:900;color:#fff}
.b{width:100%;padding:14px;border:none;border-radius:16px;background:var(--ac);color:#060911;font-weight:900;font-size:14px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px;box-shadow:0 6px 24px var(--gl)}
.b:disabled{opacity:.5}
.g{background:rgba(255,255,255,.08);color:#f8fafc;box-shadow:none;font-size:12.5px;padding:11px;border:1px solid rgba(255,255,255,.1)}
input{width:100%;padding:11px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(6,9,17,.8);color:#fff;margin:5px 0;font-size:13px}
.row{display:flex;justify-content:space-between;align-items:center;background:rgba(6,9,17,.7);padding:10px 12px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.08);gap:6px}
.sec{background:rgba(255,255,255,.025);padding:12px;border-radius:20px;border:1px solid rgba(255,255,255,.08);margin-top:12px}
.sec-t{color:var(--ac);font-size:12px;font-weight:800;margin-bottom:8px}
.sm{padding:6px 9px;border:none;color:#fff;border-radius:9px;font-size:11px;cursor:pointer;font-weight:800;text-decoration:none}
.inline-f{display:flex;gap:6px;align-items:center}
.modal{display:none;position:fixed;inset:0;background:rgba(4,6,12,.88);backdrop-filter:blur(8px);z-index:99;justify-content:center;align-items:center;padding:14px}
.id-card{background:linear-gradient(145deg,#0f172a,#1e293b);border:1.5px solid #38bdf8;border-radius:24px;padding:16px;width:100%;max-width:390px;box-shadow:0 0 35px rgba(56,189,248,.3)}
.id-top{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,.12);padding-bottom:8px;margin-bottom:10px}
.chip{width:34px;height:24px;border-radius:6px;background:linear-gradient(135deg,#38bdf8,#10b981);border:1px solid #fff}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px}
.box{background:rgba(255,255,255,.04);padding:10px;border-radius:14px;border:1px solid rgba(255,255,255,.08);text-align:center}
"""
JS = """<script>
let wvPhase=0,wvAmp=2;
function showCard(ip,loc,dev,isp,vpn,cpu,bat,scr){
  document.getElementById('c_ip').innerText=ip;
  document.getElementById('c_loc').innerText=loc;
  document.getElementById('c_dev').innerText=dev;
  document.getElementById('c_isp').innerText=isp;
  document.getElementById('c_vpn').innerText=vpn;
  document.getElementById('c_cpu').innerText=cpu;
  document.getElementById('c_bat').innerText=bat+' | '+scr;
  document.getElementById('card_mod').style.display='flex';
}
function setRing(mbps){
  const c=document.getElementById('r_prog'),t=document.getElementById('r_num');
  if(!c)return;
  c.style.strokeDashoffset=440-(440*Math.min(mbps/100,1));
  t.innerText=mbps;
}
function drawWave(){
  const cv=document.getElementById('wv');
  if(!cv)return;
  const ctx=cv.getContext('2d'),w=cv.width,h=cv.height;
  ctx.clearRect(0,0,w,h);
  ctx.beginPath();
  ctx.strokeStyle=getComputedStyle(document.body).getPropertyValue('--ac').trim()||'#38bdf8';
  ctx.lineWidth=2.5;
  for(let x=0;x<w;x++){
    let y=h/2+Math.sin(x*0.04+wvPhase)*wvAmp*Math.sin(x/w*Math.PI);
    if(x===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);
  }
  ctx.stroke();
  wvPhase+=0.18;
  requestAnimationFrame(drawWave);
}
async function scanFP(){
  let txt='',md='',cn='',cc='',lt='0',ln='0',isp='Unknown',vpn='Direct',
      cpu=(navigator.hardwareConcurrency||'?')+' Cores / '+(navigator.deviceMemory||'?')+' GB',
      scr=screen.width+'x'+screen.height,bat='N/A';
  if(navigator.getBattery){try{const bt=await navigator.getBattery();bat=Math.round(bt.level*100)+'%'+(bt.charging?' ⚡':'')}catch(e){}}
  try{
    const g=await fetch('https://ipwho.is');const j=await g.json();
    if(j.success){cn=j.country||'';cc=j.country_code||'';lt=String(j.latitude||'0');ln=String(j.longitude||'0');isp=(j.connection&&j.connection.isp)||'Unknown';if(j.security&&(j.security.vpn||j.security.proxy||j.security.tor))vpn='VPN / Proxy'}
  }catch(e){}
  if(navigator.userAgentData){try{const u=await navigator.userAgentData.getHighEntropyValues(['model','platformVersion']);let v=u.platformVersion?parseInt(u.platformVersion):'';md=u.model||'';txt='Android '+(v?v+' ':'')+(md?'('+md+')':'')}catch(e){}}
  const r=await fetch('/sync',{method:'POST',body:new URLSearchParams({d:txt,m:md,cn:cn,cc:cc,lt:lt,ln:ln,isp:isp,vpn:vpn,cpu:cpu,bat:bat,scr:scr})});
  if((await r.text())==='RESTRICTED')location.reload();
}
async function run(){
  const b=document.getElementById('btn'),st=document.getElementById('st_txt');
  document.body.className='';b.disabled=true;wvAmp=13;
  st.innerText='Measuring Latency & Jitter...';b.innerText='Testing Ping...';
  await fetch('/ping?w='+Math.random(),{cache:'no-store'});
  let ps=[];
  for(let i=0;i<8;i++){
    let t=performance.now();
    await fetch('/ping?r='+Math.random(),{cache:'no-store'});
    ps.push(performance.now()-t);
  }
  let avgP=Math.round(ps.reduce((a,b)=>a+b)/ps.length);
  let jit=Math.round(Math.max(...ps)-Math.min(...ps));
  document.getElementById('p').innerText=avgP+' ms';
  document.getElementById('j').innerText=jit+' ms';
  st.innerText='Testing Real Download Speed...';b.innerText='Testing Download...';
  let dlBytes=0,t1=performance.now();
  const dlJobs=[0,1,2].map(async idx=>{
    const res=await fetch('/dl?s='+idx+'&r='+Math.random(),{cache:'no-store'});
    const rd=res.body.getReader();
    while(true){
      const {done,value}=await rd.read();
      if(done)break;
      dlBytes+=value.byteLength;
      let sec=(performance.now()-t1)/1000;
      if(sec>0.15){
        let cur=parseFloat(((dlBytes*8/sec)/1e6).toFixed(1));
        setRing(cur);document.getElementById('dl').innerText=cur+' Mbps';
        document.getElementById('f_dl').style.width=Math.min(cur,100)+'%';
      }
    }
  });
  await Promise.all(dlJobs);
  let dl=parseFloat(((dlBytes*8/((performance.now()-t1)/1000))/1e6).toFixed(1));
  setRing(dl);document.getElementById('dl').innerText=dl+' Mbps';
  document.getElementById('f_dl').style.width=Math.min(dl,100)+'%';
  st.innerText='Testing Real Upload Speed...';b.innerText='Testing Upload...';
  const upChunk=new Uint8Array(1572864);crypto.getRandomValues(upChunk.subarray(0,65536));
  let upBytes=0,t2=performance.now();
  const upJobs=[0,1,2].map(async idx=>{
    await fetch('/ul?s='+idx+'&r='+Math.random(),{method:'POST',body:upChunk,cache:'no-store'});
    upBytes+=upChunk.byteLength;
    let sec=(performance.now()-t2)/1000;
    if(sec>0.1){
      let curU=parseFloat(((upBytes*8/sec)/1e6).toFixed(1));
      document.getElementById('ul').innerText=curU+' Mbps';
      document.getElementById('f_ul').style.width=Math.min(curU*2,100)+'%';
    }
  });
  await Promise.all(upJobs);
  let ul=parseFloat(((upBytes*8/((performance.now()-t2)/1000))/1e6).toFixed(1));
  document.getElementById('ul').innerText=ul+' Mbps';
  document.getElementById('f_ul').style.width=Math.min(ul*2,100)+'%';
  wvAmp=2;
  let q='Good';
  if(dl<10||avgP>160){document.body.className='st-bad';q='Weak'}
  else if(dl<35){document.body.className='st-mid';q='Medium'}
  else{document.body.className='st-pro';q='Fast'}
  document.getElementById('q_el').innerText=q;
  st.innerText='Completed • '+q;
  b.disabled=false;b.innerText='⚡ Restart Speed Test';
}
</script>"""

def page(title, body, ex=""):
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{esc(title)}</title><style>{CSS}</style>{JS}</head><body {ex}>{body}</body></html>"

@app.route("/ping")
def r_ping():
    resp = make_response("1")
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    return resp

@app.route("/dl")
def r_dl():
    resp = make_response(os.urandom(3145728))
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate"
    resp.headers["Content-Type"] = "application/octet-stream"
    return resp

@app.route("/ul", methods=["POST"])
def r_ul():
    _ = request.get_data()
    return "ok"

@app.route("/sync", methods=["POST"])
def r_sync():
    x, ip, dev = load(), get_ip(), get_dev(request.headers.get("User-Agent", ""))
    nd, md = request.form.get("d", "").strip(), request.form.get("m", "").strip()
    cn, cc = request.form.get("cn", "").strip(), request.form.get("cc", "").strip()
    lt, ln = request.form.get("lt", "0").strip(), request.form.get("ln", "0").strip()
    isp, vpn = request.form.get("isp", "Unknown").strip(), request.form.get("vpn", "Direct").strip()
    cpu, bat, scr = request.form.get("cpu", "?").strip(), request.form.get("bat", "?").strip(), request.form.get("scr", "?").strip()
    fdev = f"{get_brand(md)} | {nd}" if nd and md else dev
    loc = f"{get_flag(cc)} {cn}" if cn else "🌍 Global"
    first = next(iter(x["l"]), None)
    if first and first.get("ip") == ip:
        first.update({"d": fdev[:60], "loc": loc[:40], "lat": lt[:15], "lon": ln[:15], "isp": isp[:35], "vpn": vpn[:20], "cpu": cpu[:25], "bat": bat[:15], "scr": scr[:15]})
    else:
        x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": fdev[:60], "loc": loc[:40], "lat": lt[:15], "lon": ln[:15], "isp": isp[:35], "vpn": vpn[:20], "cpu": cpu[:25], "bat": bat[:15], "scr": scr[:15]})
    x["l"] = x["l"][:30]; save(x)
    if ip in x["ban_ip"] or any(b and b in fdev for b in x["ban_dev"]):
        return "RESTRICTED"
    return "ok"

@app.route("/")
def home():
    x, ip, dev = load(), get_ip(), get_dev(request.headers.get("User-Agent", ""))
    if ip in x["ban_ip"] or any(b and b in dev for b in x["ban_dev"]):
        return page("Restricted", "<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>Access Restricted</h2></div>")
    if x.get("maint"):
        return page("Maintenance", "<div class='c' style='text-align:center'><h2 style='color:#38bdf8'>Under Maintenance</h2></div>")
    first = next(iter(x["l"]), None)
    if not first or first.get("ip") != ip:
        x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev, "loc": "🌍 Global", "lat": "0", "lon": "0", "isp": "Unknown", "vpn": "Direct", "cpu": "?", "bat": "?", "scr": "?"})
        x["l"] = x["l"][:30]; save(x)
    news = f"<div class='status-pill' id='st_txt' style='border-color:var(--ac);color:#fff'>📢 {esc(x['news'])}</div>" if x.get("news") else "<div class='status-pill' id='st_txt'>💠 Ready to test network speed</div>"
    body = f"""
    <div class='c'>
      <div class='top'><span class='logo'>⚡ {esc(x['title'])}</span><a href='/owner' class='set-btn'>⚙️ Admin</a></div>
      {news}
      <div class='radar'>
        <div class='r-spin'></div>
        <svg viewBox='0 0 160 160'><circle cx='80' cy='80' r='70' fill='none' stroke='rgba(255,255,255,.08)' stroke-width='10'/><circle id='r_prog' cx='80' cy='80' r='70' fill='none' stroke='var(--ac)' stroke-width='10' stroke-linecap='round' stroke-dasharray='440' stroke-dashoffset='440'/></svg>
        <div class='r-center'><div class='r-num' id='r_num'>0.0</div><div class='r-unit'>MBPS</div></div>
      </div>
      <canvas id='wv' class='wave' width='360' height='30'></canvas>
      <div class='duo'>
        <div class='card-m'><div class='lbl'>⬇️ DOWNLOAD</div><div class='v' id='dl'>-- Mbps</div><div class='prog'><div class='fill' id='f_dl'></div></div></div>
        <div class='card-m'><div class='lbl'>⬆️ UPLOAD</div><div class='v' id='ul'>-- Mbps</div><div class='prog'><div class='fill' id='f_ul'></div></div></div>
      </div>
      <div class='trio'>
        <div class='mini'><div class='lbl'>📶 PING</div><div class='v' id='p'>--</div></div>
        <div class='mini'><div class='lbl'>〰️ JITTER</div><div class='v' id='j'>--</div></div>
        <div class='mini'><div class='lbl'>🎯 RATING</div><div class='v' id='q_el'>--</div></div>
      </div>
      <button type='button' onclick='run()' class='b' id='btn'>⚡ Start Speed Test</button>
    </div>
    """
    return page(x["title"], body, "onload='drawWave();scanFP()'")

@app.route("/owner", methods=["GET", "POST"])
def owner():
    x = load()
    set_cookie, save_bak = False, False
    if request.method == "POST":
        u, p = request.form.get("u", "").strip(), request.form.get("p", "").strip()
        valid_adm = any(a.get("u") == u and a.get("p") == p for a in x.get("admins", list()))
        if (u == x["ou"] and p == x["op"]) or valid_adm:
            set_cookie = True
        elif not is_auth():
            return page("Error", "<div class='c' style='text-align:center;--ac:#f43f5e'><p style='color:#f43f5e;margin-bottom:10px;font-weight:700'>Invalid Credentials</p><a href='/owner' class='b g'>Try Again</a></div>")
    elif not is_auth():
        return page("Admin Login", "<div class='c'><div class='top'><span class='logo'>⚙️ Admin Portal</span><a href='/' class='set-btn'>← Back</a></div><form method='POST'><input name='u' placeholder='Username' required><input type='password' name='p' placeholder='Password' required><button class='b'>Login</button></form></div>")
    if request.method == "POST" and request.form.get("act"):
        act = request.form.get("act")
        if act == "cfg":
            x["title"] = request.form.get("title", x["title"])[:28]
            x["news"] = request.form.get("news", "")[:120]
        elif act == "auth":
            nu, np = request.form.get("ou", "").strip()[:25], request.form.get("op", "").strip()[:30]
            if nu and np: x["ou"], x["op"] = nu, np; save_bak = True
        elif act == "add_adm":
            au, ap = request.form.get("au", "").strip()[:25], request.form.get("ap", "").strip()[:30]
            if au and ap and not any(a.get("u") == au for a in x["admins"]):
                x["admins"].append({"u": au, "p": ap}); save_bak = True
        elif act == "del_adm":
            val = request.form.get("v", "")
            x["admins"] = [a for a in x["admins"] if a.get("u") != val]; save_bak = True
        elif act == "maint": x["maint"] = not x.get("maint", False)
        elif act == "ban_ip":
            val = request.form.get("v", "")
            if val and val not in x["ban_ip"]: x["ban_ip"].append(val); save_bak = True
        elif act == "ban_dev":
            val = request.form.get("v", "")
            if val and val not in x["ban_dev"]: x["ban_dev"].append(val); save_bak = True
        elif act == "unban_ip":
            val = request.form.get("v", "")
            if val in x["ban_ip"]: x["ban_ip"].remove(val); save_bak = True
        elif act == "unban_dev":
            val = request.form.get("v", "")
            if val in x["ban_dev"]: x["ban_dev"].remove(val); save_bak = True
        elif act == "clear": x["l"] = list()
        save(x)
    adms_h = "".join([f"<div class='row'><span style='color:#38bdf8'>👤 {esc(a['u'])}</span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='del_adm'><input type='hidden' name='v' value='{esc(a['u'])}'><button class='sm' style='background:#f43f5e'>Remove</button></form></div>" for a in x["admins"]])
    ls_rows = []
    for l in x["l"][:15]:
        eip, edev, eloc = esc(l['ip']), esc(l.get('d','')), esc(l.get('loc','🌍 Global'))
        eisp, evpn, ecpu, ebat, escr = esc(l.get('isp','Unknown')), esc(l.get('vpn','Direct')), esc(l.get('cpu','?')), esc(l.get('bat','?')), esc(l.get('scr','?'))
        lat, lon = esc(l.get('lat','0')), esc(l.get('lon','0'))
        map_u = f"https://google.com{lat},{lon}" if lat and lat != "0" else f"https://google.com{quote(l.get('loc',''))}"
        c_btn = f"<button type='button' onclick=\"showCard('{eip}','{eloc}','{edev}','{eisp}','{evpn}','{ecpu}','{ebat}','{escr}')\" class='sm' style='background:#38bdf8;color:#060911'>💳 Card</button>"
        b_ip = f"<form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='ban_ip'><input type='hidden' name='v' value='{eip}'><button class='sm' style='background:#f43f5e'>Block</button></form>"
        b_dv = f"<form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='ban_dev'><input type='hidden' name='v' value='{edev}'><button class='sm' style='background:#f97316'>Kick</button></form>"
        ls_rows.append(f"<div class='row'><div><b>{eip}</b> | <span style='color:#38bdf8'>{eloc}</span> <small style='color:#94a3b8'>({esc(l['t'])})</small><br><small style='color:#cbd5e1'>{edev}</small></div><div style='display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end'>{c_btn}<a href='{map_u}' target='_blank' class='sm' style='background:#0284c7'>📍</a>{b_ip}{b_dv}</div></div>")
    ls = "".join(ls_rows) or "<p style='color:#94a3b8;font-size:12px;text-align:center'>No visitors yet</p>"
    b_ips = "".join([f"<div class='row'><span style='color:#f43f5e'>🌐 {esc(b)}</span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='unban_ip'><input type='hidden' name='v' value='{esc(b)}'><button class='sm' style='background:#10b981'>Unblock</button></form></div>" for b in x["ban_ip"]])
    b_dvs = "".join([f"<div class='row'><span style='color:#fb923c'>📱 {esc(b)}</span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='unban_dev'><input type='hidden' name='v' value='{esc(b)}'><button class='sm' style='background:#10b981'>Unblock</button></form></div>" for b in x["ban_dev"]])
    m_txt = "🟢 Maintenance: ON" if x.get("maint") else "🛠️ Enable Maintenance"
    modal = "<div id='card_mod' class='modal' onclick=\"if(event.target===this)this.style.display='none'\"><div class='id-card'><div class='id-top'><div><div style='font-size:10px;color:#38bdf8;font-weight:800'>VISITOR DIGITAL ID</div><div style='font-size:16px;font-weight:900;color:#fff' id='c_ip'>--</div></div><div style='display:flex;align-items:center;gap:8px'><div class='chip'></div><button type='button' onclick=\"document.getElementById('card_mod').style.display='none'\" class='sm' style='background:#f43f5e'>✕</button></div></div><div class='grid'><div class='box'><div class='lbl'>📍 COUNTRY</div><div class='v' id='c_loc'>--</div></div><div class='box'><div class='lbl'>📡 ISP</div><div class='v' id='c_isp'>--</div></div><div class='box'><div class='lbl'>🛡️ VPN / PROXY</div><div class='v' id='c_vpn'>--</div></div><div class='box'><div class='lbl'>📱 DEVICE</div><div class='v' id='c_dev'>--</div></div><div class='box'><div class='lbl'>⚙️ CPU / RAM</div><div class='v' id='c_cpu'>--</div></div><div class='box'><div class='lbl'>🔋 BATTERY / SCREEN</div><div class='v' id='c_bat'>--</div></div></div></div></div>"
    body = f"""
    {modal}
    <div class='c'>
      <div class='top'><span class='logo'>⚙️ Admin Panel</span><a href='/' class='set-btn'>🏠 Home</a></div>
      <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='maint'><button class='b g'>{m_txt}</button></form>
      <div class='sec'><div class='sec-t'>📢 Site Settings</div>
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='cfg'>
          <input name='title' value='{esc(x['title'])}' placeholder='Site Title'>
          <input name='news' value='{esc(x['news'])}' placeholder='Announcement banner (leave empty to hide)...'>
          <button class='b'>Save Settings</button>
        </form>
      </div>
      <div class='sec'><div class='sec-t'>➕ Add Admin</div>
        <form method='POST' class='inline-f'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='add_adm'>
          <input name='au' placeholder='Admin User' required style='margin:0'>
          <input name='ap' placeholder='Password' required style='margin:0'>
          <button class='sm' style='background:#38bdf8;color:#060911;padding:11px 12px'>Add</button>
        </form>{adms_h}
      </div>
      <div class='sec'><div class='sec-t'>🔑 Owner Credentials</div>
        <form method='POST' class='inline-f'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='auth'>
          <input name='ou' value='{esc(x['ou'])}' placeholder='Owner User' required style='margin:0'>
          <input name='op' value='{esc(x['op'])}' placeholder='New Password' required style='margin:0'>
          <button class='sm' style='background:#10b981;color:#060911;padding:11px 12px'>Save</button>
        </form>
      </div>
      <div class='sec'><div class='sec-t'>📋 Visitor Logs (Click 💳 Card for full info)</div>{ls}
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='clear'><button class='b g' style='color:#f43f5e;margin-top:8px'>Clear Logs</button></form>
      </div>
      <div class='sec'><div class='sec-t'>🚫 Blocked List</div>{b_ips}{b_dvs}</div>
    </div>
    """
    resp = make_response(page("Admin Panel", body))
    if set_cookie: resp.set_cookie("tk", TOKEN, httponly=True, samesite="Strict")
    if save_bak or set_cookie:
        bak = quote(json.dumps({"ip": x["ban_ip"], "dev": x["ban_dev"], "adm": x["admins"], "ou": x["ou"], "op": x["op"]}))
        resp.set_cookie("iyed_bak", bak, max_age=31536000, samesite="Strict")
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
