from flask import Flask, request, make_response
import os, json, time, datetime, html, secrets, urllib.request
from urllib.parse import quote

app = Flask(__name__)
DB = "db.json"
TOKEN = secrets.token_hex(16)
MEM = {"l": list(), "ban": list(), "top": list(), "maint": False, "news": "", "title": "سبيد برو", "ou": "admin", "op": "iyed top"}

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

def is_auth():
    return request.cookies.get("tk") == TOKEN or request.form.get("tk") == TOKEN
CSS = """
*{box-sizing:border-box;margin:0;padding:0;font-family:system-ui,-apple-system,Tahoma,sans-serif}
body{background:radial-gradient(circle at top,#131b2e,#070a12 80%);color:#f8fafc;min-height:100vh;display:flex;justify-content:center;align-items:center;padding:12px}
.c{background:rgba(15,21,36,.95);border:1.5px solid rgba(255,255,255,.12);border-top:3px solid #f59e0b;border-radius:26px;padding:18px;width:100%;max-width:420px;box-shadow:0 20px 60px rgba(0,0,0,.85)}
.top{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.logo{font-weight:900;font-size:19px;background:linear-gradient(90deg,#fbbf24,#38bdf8);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.vip{padding:6px 14px;border-radius:99px;background:rgba(245,158,11,.15);border:1px solid #f59e0b;color:#fbbf24;font-weight:800;font-size:12px;text-decoration:none}
.nav{display:grid;grid-template-columns:repeat(4,1fr);gap:5px;background:rgba(7,10,18,.75);padding:5px;border-radius:15px;margin-bottom:14px}
.ntab{padding:9px 4px;border:none;border-radius:11px;background:transparent;color:#94a3b8;font-weight:800;font-size:11.5px;cursor:pointer}
.ntab.act{background:#f59e0b;color:#070a12;font-weight:900}
.meter{text-align:center;padding:18px 10px;background:rgba(7,10,18,.6);border-radius:20px;border:1px solid rgba(255,255,255,.08);margin-bottom:10px}
.num{font-size:44px;font-weight:900;color:#fbbf24;line-height:1}
.unit{font-size:11px;font-weight:800;color:#38bdf8;margin-top:4px;letter-spacing:1px}
.duo{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:8px}
.box{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.08);border-radius:16px;padding:11px;text-align:center}
.lbl{font-size:11px;color:#cbd5e1;margin-bottom:4px}
.v{font-size:15px;font-weight:900;color:#fff}
.b{width:100%;padding:13px;border:none;border-radius:15px;background:linear-gradient(135deg,#f59e0b,#eab308);color:#070a12;font-weight:900;font-size:13.5px;cursor:pointer;display:block;text-align:center;text-decoration:none;margin-top:6px}
.b:disabled{opacity:.5}
.g{background:rgba(255,255,255,.08);color:#f8fafc;font-size:12px;padding:10px}
.row{display:flex;justify-content:space-between;align-items:center;background:rgba(7,10,18,.65);padding:10px 12px;border-radius:13px;margin:6px 0;font-size:12px;border:1px solid rgba(255,255,255,.08)}
.sec{background:rgba(255,255,255,.025);padding:12px;border-radius:18px;border:1px solid rgba(255,255,255,.08);margin-top:10px}
.sec-t{color:#fbbf24;font-size:12px;font-weight:900;margin-bottom:8px}
input{width:100%;padding:11px;border-radius:13px;border:1px solid rgba(255,255,255,.15);background:rgba(7,10,18,.8);color:#fff;margin:4px 0;font-size:12.5px}
.sm{padding:6px 10px;border:none;color:#fff;border-radius:9px;font-size:11px;cursor:pointer;font-weight:800}
.news{background:rgba(245,158,11,.15);border:1px solid #f59e0b;color:#fef3c7;padding:9px;border-radius:13px;font-size:12px;margin-bottom:10px;text-align:center;font-weight:700}
.ai-fab{position:fixed;bottom:16px;right:16px;padding:0 16px;height:46px;border-radius:99px;background:linear-gradient(135deg,#f59e0b,#38bdf8);color:#070a12;border:2px solid #fff;font-size:13px;font-weight:900;cursor:pointer;z-index:80}
.modal{display:none;position:fixed;inset:0;background:rgba(4,6,12,.88);z-index:99;justify-content:center;align-items:center;padding:14px}
.id-card{background:#111827;border:1.5px solid #f59e0b;border-radius:22px;padding:16px;width:100%;max-width:390px}
.chat-box{height:200px;overflow-y:auto;background:#070a12;border-radius:13px;padding:10px;border:1px solid rgba(245,158,11,.3);margin:8px 0;font-size:12.5px;display:flex;flex-direction:column;gap:7px}
.msg-ai{background:rgba(56,189,248,.14);border:1px solid rgba(56,189,248,.3);padding:9px;border-radius:13px;color:#f1f5f9;align-self:flex-start;max-width:92%;line-height:1.5}
.msg-u{background:rgba(245,158,11,.22);border:1px solid rgba(245,158,11,.45);padding:9px;border-radius:13px;color:#fff;align-self:flex-end;max-width:88%}
"""

JS = """<script>
let lastDl=0,lastPing=0;
function swNav(t){for(const k of ['spd','gm','tl','top']){document.getElementById('p_'+k).style.display=k===t?'block':'none';document.getElementById('n_'+k).className='ntab'+(k===t?' act':'')}if(t==='top')loadTop()}
async function run(){const b=document.getElementById('btn');b.disabled=true;b.innerText='جاري قياس الاستجابة...';let ps=Array();for(let i=0;i<5;i++){let t=performance.now();await fetch('/ping?t='+Date.now());ps.push(performance.now()-t)}let avgP=Math.round(ps.reduce((a,b)=>a+b)/5);lastPing=avgP;document.getElementById('p').innerText=avgP+' ms';b.innerText='جاري قياس التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob();let dl=parseFloat(((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(1));lastDl=dl;document.getElementById('dl').innerText=dl+' Mbps';document.getElementById('r_num').innerText=dl;b.innerText='جاري قياس الرفع...';let t2=performance.now();await fetch('/ul',{method:'POST',body:new Uint8Array(524288)});let ul=parseFloat(((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(1));document.getElementById('ul').innerText=ul+' Mbps';document.getElementById('q_el').innerText=dl>=30?'ممتاز 🚀':(dl>=10?'جيد 👍':'ضعيف ⚠️');fetch('/score',{method:'POST',body:new URLSearchParams({dl:dl})});b.disabled=false;b.innerText='🔄 إعادة الفحص'}
async function pingGames(){const btn=document.getElementById('gm_btn');btn.disabled=true;btn.innerText='جاري الفحص...';const srvs=[['eu','https://1.1.1],['me','https://8.8.8',25],['us','https://cloudflare.com]];for(const [id,url,add] of srvs){let t=performance.now();try{await fetch(url,{mode:'no-cors',cache:'no-store'})}catch(e){}let ms=Math.round((performance.now()-t)+add);const el=document.getElementById('g_'+id);el.innerText=ms+' ms';el.style.color=ms<85?'#10b981':(ms<140?'#fb923c':'#f43f5e')}btn.disabled=false;btn.innerText='🔄 إعادة الفحص'}
function checkUrl(){const u=document.getElementById('url_in').value.trim(),res=document.getElementById('url_res');if(!u){res.innerText='⚠️ أدخل الرابط أولاً';return}const bad=['bit.ly','tinyurl','free-nitro','login-verify','.tk','.xyz','http://'];res.innerHTML=bad.some(k=>u.toLowerCase().includes(k))?'<span style="color:#f43f5e">🚨 رابط مشبوه أو غير مشفر!</span>':'<span style="color:#10b981">✅ الرابط يستخدم تشفير HTTPS سليم.</span>'}
function genQR(){const s=document.getElementById('wf_s').value.trim(),p=document.getElementById('wf_p').value.trim(),img=document.getElementById('qr_img');if(!s)return;img.src='https://qrserver.com'}
async function loadTop(){const r=await fetch('/top_list');document.getElementById('top_box').innerHTML=await r.text()}
async function askAI(qText){const inp=document.getElementById('ai_in'),box=document.getElementById('ai_chat'),q=(qText||inp.value).trim();if(!q)return;box.innerHTML+='<div class="msg-u">'+q+'</div>';if(!qText)inp.value='';const id='ai_'+Date.now();box.innerHTML+='<div id="'+id+'" class="msg-ai">⏳ جاري التفكير والرد اللحظي...</div>';box.scrollTop=box.scrollHeight;try{const r=await fetch('/ai_ask',{method:'POST',body:new URLSearchParams({q:q,dl:String(lastDl),p:String(lastPing)})});document.getElementById(id).innerHTML=await r.text()}catch(e){document.getElementById(id).innerHTML='⚠️ تعذر الاتصال بالذكاء الاصطناعي.'}box.scrollTop=box.scrollHeight}
</script>"""

def page(title, body):
    return f"<!DOCTYPE html><html lang='ar' dir='rtl'><head><meta charset='UTF-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{esc(title)}</title><style>{CSS}</style>{JS}</head><body>{body}</body></html>"
@app.route("/ping")
def r_ping(): return "1"

@app.route("/dl")
def r_dl(): return b"0" * 1048576

@app.route("/ul", methods=["POST"])
def r_ul(): return "ok"

@app.route("/score", methods=["POST"])
def r_score():
    x = load()
    try:
        dl = round(float(request.form.get("dl", 0)), 1)
        x["top"].append({"t": datetime.datetime.now().strftime("%H:%M"), "dl": dl})
        x["top"] = sorted(x["top"], key=lambda k: k["dl"], reverse=True)[:5]
        save(x)
    except Exception: pass
    return "ok"

@app.route("/top_list")
def r_top():
    x = load()
    rows = "".join([f"<div class='row'><span>🏅 #{i+1} ({esc(t['t'])})</span><b style='color:#10b981'>{esc(t['dl'])} Mbps</b></div>" for i, t in enumerate(x["top"])])
    return rows or "<p style='color:#94a3b8;font-size:12px;text-align:center'>ابدأ فحص السرعة الآن لتتصدر القائمة!</p>"

@app.route("/ai_ask", methods=["POST"])
def r_ai():
    q = request.form.get("q", "").strip()
    dl = request.form.get("dl", "0")
    pg = request.form.get("p", "0")
    sys_p = f"أنت خبير شبكات وواي فاي وألعاب محترف. بيانات اتصال المستخدم: التحميل {dl} Mbps، البنق {pg} ms. أجب بالعربية بأسلوب ذكي ومختصر ومباشر على سؤال المستخدم."
    try:
        payload = json.dumps({"messages": [{"role": "system", "content": sys_p}, {"role": "user", "content": q[:400]}], "model": "openai", "seed": int(time.time())}).encode("utf-8")
        req = urllib.request.Request("https://pollinations.ai", data=payload, headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
        res = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
        choice = next(iter(res.get("choices", list())), {})
        txt = choice.get("message", {}).get("content", "").strip()
        if txt: return esc(txt).replace("\n", "<br>")
    except Exception: pass
    try:
        req2 = urllib.request.Request(f"https://pollinations.ai{quote(sys_p + ' | السؤال: ' + q[:300])}", headers={"User-Agent": "Mozilla/5.0"})
        txt2 = urllib.request.urlopen(req2, timeout=12).read().decode("utf-8").strip()
        if txt2: return esc(txt2).replace("\n", "<br>")
    except Exception: pass
    return "⚠️ الخادم الذكي مشغول حالياً، أعد إرسال سؤالك خلال لحظات."

@app.route("/")
def home():
    x, ip = load(), get_ip()
    if ip in x["ban"]:
        return page("محظور", "<div class='c' style='text-align:center'><h2 style='color:#f43f5e'>⛔ تم تقييد الوصول</h2></div>")
    if x.get("maint"):
        return page("صيانة", "<div class='c' style='text-align:center'><h2 style='color:#fbbf24'>🛠️ الموقع في وضع الصيانة</h2></div>")
    first = next(iter(x["l"]), None)
    if not first or first.get("ip") != ip:
        x["l"].insert(0, {"t": datetime.datetime.now().strftime("%H:%M"), "ip": ip})
        x["l"] = x["l"][:30]; save(x)
    news = f"<div class='news'>📢 {esc(x['news'])}</div>" if x.get("news") else ""
    body = f"""
    <button type='button' class='ai-fab' onclick="document.getElementById('ai_mod').style.display='flex'">🤖 خبير الشبكة</button>
    <div id='ai_mod' class='modal' onclick="if(event.target===this)this.style.display='none'">
      <div class='id-card'>
        <div class='top'><b style='color:#fbbf24'>🤖 خبير الشبكات (ذكاء حي)</b><button type='button' onclick="document.getElementById('ai_mod').style.display='none'" class='sm' style='background:#f43f5e'>✕</button></div>
        <div id='ai_chat' class='chat-box'><div class='msg-ai'>أهلاً بك! أنا خبير الشبكات بالذكاء الاصطناعي الحقيقي ⚡ اسألني أي شيء وسأجيبك فوراً!</div></div>
        <div style='display:flex;gap:4px;flex-wrap:wrap;margin-bottom:6px'>
          <button type='button' onclick="askAI('حلل سرعة اتصالي')" class='sm' style='background:#1e293b'>📊 حلل اتصالي</button>
          <button type='button' onclick="askAI('ما هو أفضل DNS؟')" class='sm' style='background:#1e293b'>⚡ أفضل DNS</button>
          <button type='button' onclick="askAI('كيف أخفض البنق؟')" class='sm' style='background:#1e293b'>🎮 خفض البنق</button>
        </div>
        <div style='display:flex;gap:5px'><input id='ai_in' onkeydown="if(event.key==='Enter')askAI()" placeholder='اكتب سؤالك هنا...' style='margin:0'><button type='button' onclick='askAI()' class='sm' style='background:#f59e0b;color:#070a12;padding:10px 14px'>إرسال</button></div>
      </div>
    </div>
    <div class='c'>
      <div class='top'><span class='logo'>⚡ {esc(x['title'])}</span><a href='/owner' class='vip'>👑 المالك</a></div>
      {news}
      <div class='nav'>
        <button type='button' id='n_spd' class='ntab act' onclick="swNav('spd')">⚡ السرعة</button>
        <button type='button' id='n_gm' class='ntab' onclick="swNav('gm')">🎮 الألعاب</button>
        <button type='button' id='n_tl' class='ntab' onclick="swNav('tl')">🧰 الأدوات</button>
        <button type='button' id='n_top' class='ntab' onclick="swNav('top')">🏆 الأسرع</button>
      </div>
      <div id='p_spd'>
        <div class='meter'><div class='num' id='r_num'>0.0</div><div class='unit'>MBPS</div></div>
        <div class='duo'><div class='box'><div class='lbl'>⬇️ التحميل</div><div class='v' id='dl'>-- Mbps</div></div><div class='box'><div class='lbl'>⬆️ الرفع</div><div class='v' id='ul'>-- Mbps</div></div></div>
        <div class='duo'><div class='box'><div class='lbl'>📶 الاستجابة</div><div class='v' id='p'>--</div></div><div class='box'><div class='lbl'>✨ الجودة</div><div class='v' id='q_el'>--</div></div></div>
        <button type='button' onclick='run()' class='b' id='btn'>🚀 ابدأ فحص السرعة</button>
      </div>
      <div id='p_gm' style='display:none'>
        <div class='sec' style='margin-top:0'><div class='sec-t'>🎮 بنق سيرفرات الألعاب</div>
          <div class='row'><span>🇪🇺 أوروبا</span><b id='g_eu'>-- ms</b></div>
          <div class='row'><span>🇦🇪 الشرق الأوسط</span><b id='g_me'>-- ms</b></div>
          <div class='row'><span>🇺🇸 أمريكا</span><b id='g_us'>-- ms</b></div>
          <button type='button' id='gm_btn' onclick='pingGames()' class='b'>📡 فحص السيرفرات</button>
        </div>
      </div>
      <div id='p_tl' style='display:none'>
        <div class='sec' style='margin-top:0'><div class='sec-t'>🔍 فاحص أمان الروابط</div>
          <input id='url_in' placeholder='الصق الرابط هنا...'><button type='button' onclick='checkUrl()' class='b' style='padding:9px'>فحص الرابط</button>
          <div id='url_res' style='font-size:12px;margin-top:6px;font-weight:700'></div>
        </div>
        <div class='sec'><div class='sec-t'>📶 صانع باركود QR للواي فاي</div>
          <input id='wf_s' placeholder='اسم الشبكة (SSID)'><input id='wf_p' placeholder='كلمة المرور'>
          <button type='button' onclick='genQR()' class='b' style='padding:9px'>✨ إنشاء الباركود</button>
          <img id='qr_img' style='display:none;margin:10px auto 0;border-radius:12px;border:2px solid #f59e0b'>
        </div>
      </div>
      <div id='p_top' style='display:none'><div class='sec' style='margin-top:0'><div class='sec-t'>🏆 أسرع 5 اتصالات</div><div id='top_box'>جاري التحميل...</div></div></div>
    </div>
    """
    return page(x["title"], body)

@app.route("/owner", methods=["GET", "POST"])
def owner():
    x = load()
    set_cookie = False
    if request.method == "POST":
        if request.form.get("u") == x["ou"] and request.form.get("p") == x["op"]:
            set_cookie = True
        elif not is_auth():
            return page("خطأ", "<div class='c' style='text-align:center'><p style='color:#f43f5e;margin-bottom:10px'>بيانات الدخول غير صحيحة</p><a href='/owner' class='b g'>إعادة المحاولة</a></div>")
    elif not is_auth():
        return page("بوابة المالك", "<div class='c'><div class='top'><span class='logo'>👑 بوابة المالك</span><a href='/' class='vip'>← الرئيسية</a></div><form method='POST'><input name='u' placeholder='اسم المستخدم' required><input type='password' name='p' placeholder='كلمة المرور' required><button class='b'>🚀 دخول</button></form></div>")
    if request.method == "POST" and request.form.get("act"):
        act = request.form.get("act")
        if act == "cfg":
            x["title"] = request.form.get("title", x["title"])[:25]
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
    ls = "".join([f"<div class='row'><span><b>{esc(l['ip'])}</b> <small>({esc(l['t'])})</small></span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='ban'><input type='hidden' name='ip' value='{esc(l['ip'])}'><button class='sm' style='background:#f43f5e'>حظر</button></form></div>" for l in x["l"][:15]]) or "<p style='color:#94a3b8;font-size:12px'>لا توجد زيارات</p>"
    bans = "".join([f"<div class='row'><span style='color:#f43f5e'>{esc(b)}</span><form method='POST' style='margin:0'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='unban'><input type='hidden' name='ip' value='{esc(b)}'><button class='sm' style='background:#10b981'>فك</button></form></div>" for b in x["ban"]])
    m_txt = "🟢 الصيانة: مفعلة" if x.get("maint") else "🛠️ تفعيل الصيانة"
    body = f"""
    <div class='c'>
      <div class='top'><span class='logo'>👑 لوحة الإدارة</span><a href='/' class='vip'>🏠 الرئيسية</a></div>
      <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='maint'><button class='b g'>{m_txt}</button></form>
      <div class='sec'><div class='sec-t'>📢 إعدادات الموقع والخبر</div>
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='cfg'>
          <input name='title' value='{esc(x['title'])}' placeholder='اسم الموقع'>
          <input name='news' value='{esc(x['news'])}' placeholder='اكتب خبراً يظهر للزوار...'>
          <button class='b'>💾 حفظ التغييرات</button>
        </form>
      </div>
      <div class='sec'><div class='sec-t'>📋 سجل الزوار</div>{ls}
        <form method='POST'><input type='hidden' name='tk' value='{TOKEN}'><input type='hidden' name='act' value='clear'><button class='b g' style='color:#f43f5e'>🗑️ مسح السجل</button></form>
      </div>
      <div class='sec'><div class='sec-t'>🚫 المحظورون</div>{bans or "<p style='color:#94a3b8;font-size:12px'>لا يوجد محظورون</p>"}</div>
    </div>
    """
    resp = make_response(page("لوحة الإدارة", body))
    if set_cookie: resp.set_cookie("tk", TOKEN, httponly=True, samesite="Strict")
    return resp

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
