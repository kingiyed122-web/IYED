from flask import Flask, request, make_response
import os, json, datetime, html, secrets, re

app = Flask(__name__)
DB = "db.json"
TOKEN = secrets.token_hex(16)
MEM = {"l": list(), "ban": list(), "maint": False, "news": "", "title": "NETWORK SPEED TEST", "ou": "admin", "op": "iyed top"}

def esc(s): return html.escape(str(s or ""), quote=True)

def load():
    if os.path.exists(DB):
        try:
            with open(DB, "r", encoding="utf-8") as f:
                MEM.update(json.load(f))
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
        return f"{ver} ({md})" if md and md != "K" else ver
    return "Web Browser"

def is_auth():
    return request.cookies.get("tk") == TOKEN or request.form.get("tk") == TOKEN

CSS = """
:root{--ac:#38bdf8;--gl:rgba(56,189,248,.35);--bg2:#0d1b2a}
body.st-bad{--ac:#f43f5e;--gl:rgba(244,63,94,.45);--bg2:#280d16}
body.st-mid{--ac:#fb923c;--gl:rgba(251,146,60,.45);--bg2:#27170a}
body.st-pro{--ac:#10b981;--gl:rgba(16,185,129,.45);--bg2:#09261d}
@keyframes spinRing{to{transform:rotate(360deg)}}
*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,sans-serif;transition:border-color .35s,box-shadow .35s,color .25s,background .35s}
body{background:radial-gradient(circle at 50% 0%,var(--bg2),#060911 80%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:14px}
.c{background:rgba(11,17,30,.94);border:1.5px solid var(--ac);border-radius:28px;padding:20px;width:100%;max-width:410px;box-shadow:0 20px 60px rgba(0,0,0,.9),0 0 35px var(--gl)}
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
.fill{height:100%;width:0%;background:var(--ac);transition:width .4s ease}
.trio{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:14px}
.mini{background:rgba(6,9,17,.7);border:1px solid rgba(255,255,255,.09);border-radius:16px;padding:10px 4px;text-align:center}
.lbl{font-size:10.5px;color:#94a3b8;font-weight:700;margin-bottom:4px}
.v{font-size:14px;font-weight:900;color:#fff}
.b{width:100%;padding:14px;border:none;border-radius:16px;background:var(--ac);color:#060911;font-weight:900;font-size:14px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px;box-shadow:0 6px 24px var(--gl)}
.b:disabled{opacity:.5}
.g{background:rgba(255,255,255,.08);color:#f8fafc;box-shadow:none;font-size:12.5px;padding:11px;border:1px solid rgba(255,255,255,.1)}
input{width:100%;padding:11px 12px;border-radius:14px;border:1px solid rgba(255,255,255,.16);background:rgba(6,9,17,.8);color:#fff;margin:5px 0;font-size:13px}
.row{display:flex;justify-content:space-between;align-items:center;background:rgba(6,9,17,.7);padding:10px 12px;border-radius:14px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.08)}
.sec{background:rgba(255,255,255,.025);padding:12px;border-radius:18px;border:1px solid rgba(255,255,255,.08);margin-top:12px}
.sec-t{color:var(--ac);font-size:12px;font-weight:800;margin-bottom:8px}
.sm{padding:6px 10px;border:none;color:#fff;border-radius:9px;font-size:11px;cursor:pointer;font-weight:800}
"""
JS = """<script>
let wvPhase=0,wvAmp=2;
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
async function run(){
  const b=document.getElementById('btn'),st=document.getElementById('st_txt');
  document.body.className='';b.disabled=true;wvAmp=12;
  st.innerText='Testing Ping...';b.innerText='Testing Ping...';
  let ps=[];
  for(let i=0;i<5;i++){let t=performance.now();await fetch('/ping?t='+Date.now());ps.push(performance.now()-t)}
  let avgP=Math.round(ps.reduce((a,b)=>a+b)/5);
  let jit=Math.round(Math.max(...ps)-Math.min(...ps));
  document.getElementById('p').innerText=avgP+' ms';
  document.getElementById('j').innerText=jit+' ms';
  st.innerText='Testing Download Speed...';b.innerText='Testing Download...';
  let t1=performance.now();
  const r=await fetch('/dl?t='+Date.now()),bl=await r.blob();
  let dl=parseFloat(((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(1));
  document.getElementById('dl').innerText=dl+' Mbps';
  document.getElementById('f_dl').style.width=Math.min(dl,100)+'%';
  setRing(dl);
  st.innerText='Testing Upload Speed...';b.innerText='Testing Upload...';
  let t2=performance.now();
  await fetch('/ul',{method:'POST',body:new Uint8Array(524288)});
  let ul=parseFloat(((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(1));
  document.getElementById('ul').innerText=ul+' Mbps';
  document.getElementById('f_ul').style.width=Math.min(ul*2,100)+'%';
  wvAmp=2;
  let q='Good';
  if(dl<10||avgP>160){document.body.className='st-bad';q='Weak'}
  else if(dl<35){document.body.className='st-mid';q='Stable'}
  else{document.body.className='st-pro';q='Excellent'}
  document.getElementById('q_el').innerText=q;
  st.innerText='Test Completed • '+q;
  b.disabled=false;b.innerText='⚡ Restart Speed Test';
}
</script>"""

def page(title, body, ex=""):
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{esc(title)}</title><style>{CSS}</style>{JS}</head><body {ex}>{body}</body></html>"

@app.route("/ping")
def r_ping(): return "1"

@app.route("/dl")
def r_dl(): return b"0" * 1048576

@app.route("/ul", methods=["POST"])
def r_ul(): return "ok"

@app.route("/")
def home():
    x, ip, dev = load(), get_ip(), get_dev(request.headers.get("User-Agent", ""))
    if ip in x["ban"]:
        return page("Restricted", "<div class='c' style='text-align:center;--ac:#f43f5e'><h2 style='color:#f43f5e'>Access Restricted</h2></div>")
    if x.get("maint"):
        return page("Maintenance", "<div class='c' style='text-align:center'><h2 style='color:#38bdf8'>Under Maintenance</h2></div>")
    first = next(iter(x["l"]), None)
    if not first or first.get("ip") != ip:
        x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip, "d": dev})
        x["l"] = x["l"][:30]; save(x)
    news = f"<div class='status-pill' style='border-color:var(--ac);color:#fff'>📢 {esc(x['news'])}</div>" if x.get("news") else "<div class='status-pill' id='st_txt'>💠 Ready to test network speed</div>"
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
    return page(x["title"], body, "onload='drawWave()'")

@app.route("/owner", methods=["GET", "POST"])
def owner():
    x = load()
    set_cookie = False
    if request.method == "POST":
        if request.form.get("u") == x["ou"] and request.form.get("p") == x["op"]:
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
        elif act == "maint": x["maint"] = not x.get("maint", False)
        elif act == "ban":
            ip = request.form.get("ip", "")
            if ip and ip not in x["ban"]: x["ban"].append(ip)
        elif act == "unban":
            ip = request.form.get("ip", "")
            if ip in x["ban"]: x["ban"].remove(ip)
        elif act == "clear": x["l"] = list()
        save(x)
    ls = "".join([f"<div class='row'><div><b>{esc(l['ip'])}</b> <small style='color:#94a3b8'>({esc(l['t'])})</small><br><small style='color:#38bdf8'>{esc(l.get('d',''))}</small></div><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='ban'><input type='hidden' name='ip' value='{esc(l['ip'])}'><button class='sm' style='background:#f43f5e'>Block</button></form></div>" for l in x["l"][:15]]) or "<p style='color:#94a3b8;font-size:12px;text-align:center'>No visitors yet</p>"
    bans = "".join([f"<div class='row'><span style='color:#f43f5e'>{esc(b)}</span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='unban'><input type='hidden' name='ip' value='{esc(b)}'><button class='sm' style='background:#10b981'>Unblock</button></form></div>" for b in x["ban"]])
    m_txt = "🟢 Maintenance: ON" if x.get("maint") else "🛠️ Enable Maintenance"
    body = f"""
    <div class='c'>
      <div class='top'><span class='logo'>⚙️ Admin Panel</span><a href='/' class='set-btn'>🏠 Home</a></div>
      <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='maint'><button class='b g'>{m_txt}</button></form>
      <div class='sec'><div class='sec-t'>📢 Site Settings</div>
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='cfg'>
          <input name='title' value='{esc(x['title'])}' placeholder='Site Title'>
          <input name='news' value='{esc(x['news'])}' placeholder='Announcement banner (leave empty to hide)...'>
          <button class='b'>Save Changes</button>
        </form>
      </div>
      <div class='sec'><div class='sec-t'>📋 Visitor Logs</div>{ls}
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='clear'><button class='b g' style='color:#f43f5e;margin-top:8px'>Clear Logs</button></form>
      </div>
      <div class='sec'><div class='sec-t'>🚫 Blocked IPs</div>{bans or "<p style='color:#94a3b8;font-size:12px;text-align:center'>None</p>"}</div>
    </div>
    """
    resp = make_response(page("Admin Panel", body))
    if set_cookie: resp.set_cookie("tk", TOKEN, httponly=True, samesite="Strict")
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
