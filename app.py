class H(BaseHTTPRequestHandler):
    def vip_ip(self):
        f = self.headers.get('X-Forwarded-For', '')
        return next(iter(f.split(','))).strip() if f else "Unknown"

    def is_banned(self, ip, dev):
        x = load()
        return (ip in x["ban_ip"]) or any(b and b in dev for b in x["ban_dev"])

    def do_GET(self):
        x, ip, dev = load(), self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        if self.path not in ("/login",) and not self.path.startswith(("/ping", "/dl")):
            if self.is_banned(ip, dev):
                self.send(wrap("محظور", "\x3cdiv class='c' style='text-align:center;border-color:#ef4444'\x3e\x3ch2 style='color:#ef4444;margin-bottom:10px'\x3e⛔ تم حظرك وطردك من الموقع\x3c/h2\x3e\x3cp style='color:#94a3b8;font-size:13px'\x3eتم تقييد وصول جهازك أو عنوان IP الخاص بك من قبل الإدارة.\x3c/p\x3e\x3c/div\x3e"))
                return
        if self.path == "/fix":
            log(ip, dev, "صفحة إصلاح النت", "🛠️")
            pw = secrets.token_urlsafe(12)
            fb = f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(2)}\x3ch3 style='color:#38bdf8'\x3e🛠️ مركز تشخيص وإصلاح الإنترنت\x3c/h3\x3e\x3cdiv class='row'\x3e\x3cspan\x3e📱 جهازك:\x3c/span\x3e\x3cb style='color:#4ade80' id='dev_lbl'\x3e{dev}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🌐 IP جهازك:\x3c/span\x3e\x3cb style='color:#38bdf8'\x3e{ip}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🏢 المزود:\x3c/span\x3e\x3cb style='color:#c084fc'\x3e{get_geo(ip)}\x3c/b\x3e\x3c/div\x3e\x3cbutton onclick='fix()' class='b' id='fb'\x3e🚀 فحص مشاكل الإنترنت وإصلاحها الآن\x3c/button\x3e\x3cdiv id='dg' class='diag' style='display:none'\x3e\x3c/div\x3e\x3ch4 style='margin:14px 0 6px;color:#c084fc'\x3e🔐 أداة حماية (باسورد قوي)\x3c/h4\x3e\x3cdiv class='row'\x3e\x3cspan\x3e{pw}\x3c/span\x3e\x3cbutton onclick=\"cp('{pw}',this)\" class='sm' style='background:#0ea5e9'\x3eنسخ\x3c/button\x3e\x3c/div\x3e\x3c/div\x3e\x3cscript\x3easync function fix(){{const btn=document.getElementById('fb'),box=document.getElementById('dg');btn.disabled=true;box.style.display='block';box.innerHTML='⏳ جاري فحص 10 حزم حقيقية وتصفية الكاش...';if('caches' in window){{const ns=await caches.keys();for(let n of ns)await caches.delete(n)}}let ps=Array();for(let i=0;i<10;i++){{let t=performance.now();await fetch('/ping?c='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/10),jit=Math.round(Math.max(...ps)-Math.min(...ps)),loss=ps.filter(x=>x>avg*2).length;box.innerHTML='\x3cb style=\"color:#38bdf8\"\x3e📊 تقرير الفحص الحقيقي:\x3c/b\x3e\x3cbr\x3e• البينق: '+avg+'ms | التذبذب: '+jit+'ms | فقدان: '+loss+'/10\x3cbr\x3e\x3cbr\x3e'+(loss>0||jit>40?'⚠️ السبب: تذبذب/فقدان حزم بسبب ضعف إشارة الواي فاي أو تحميل بالخلفية. تم مسح الكاش؛ فعّل وضع الطيران 5 ثوانٍ لتجديد الإشارة.':(avg>180?'⚠️ السبب: استجابة بطيئة من مزود الخدمة. يُنصح بتغيير DNS الهاتف إلى 1.1.1.1.':'✅ اتصالك ممتاز ومستقر 100%!'));btn.disabled=false}}\x3c/script\x3e"
            self.send(wrap("إصلاح النت", fb, "onload=\"detectDev('إصلاح النت')\""))
        elif self.path == "/login":
            self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e{TABS(3)}\x3ch3\x3e🛡️ دخول المدير\x3c/h3\x3e\x3cform method='POST' action='/login'\x3e\x3cinput name='u' placeholder='المستخدم' required\x3e\x3cinput type='password' name='p' placeholder='كلمة المرور' required\x3e\x3cbutton class='b'\x3eدخول\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e"))
        elif self.path.startswith("/ping"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"1")
        elif self.path.startswith("/dl"): self.send_response(200); self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(b"0"*2097152)
        else:
            log(ip, dev, "زيارة الرئيسية", "👁️")
            lb = "".join([f"\x3cdiv class='row'\x3e\x3cspan\x3e🏆 #{i+1} \x3cb\x3e{r['n']}\x3c/b\x3e\x3c/span\x3e\x3cspan style='color:#4ade80'\x3e{r['dl']} Mbps | {r['p']}ms\x3c/span\x3e\x3c/div\x3e" for i, r in enumerate(x["lb"][:10])]) or "\x3cp style='color:#64748b;font-size:12px;text-align:center'\x3eلا توجد نتائج بعد\x3c/p\x3e"
            b = f"\x3cdiv class='c'\x3e{TABS(1)}\x3cdiv class='row'\x3e\x3cspan\x3e📱 جهازك:\x3c/span\x3e\x3cb style='color:#4ade80' id='dev_lbl'\x3e{dev}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🌐 IP جهازك:\x3c/span\x3e\x3cb style='color:#38bdf8'\x3e{ip}\x3c/b\x3e\x3c/div\x3e\x3cdiv class='row'\x3e\x3cspan\x3e🏢 المزود:\x3c/span\x3e\x3cb style='color:#c084fc'\x3e{get_geo(ip)}\x3c/b\x3e\x3c/div\x3e\x3cdiv id='ad' class='diag'\x3e⏳ جاري فحص استقرار خط جهازك...\x3c/div\x3e\x3cdiv class='grid'\x3e\x3cdiv class='box'\x3e\x3cdiv\x3ePing\x3c/div\x3e\x3cdiv class='v' id='p'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eJitter\x3c/div\x3e\x3cdiv class='v' id='j' style='color:#c084fc'\x3e-- ms\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eDownload\x3c/div\x3e\x3cdiv class='v' id='dl' style='color:#4ade80'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3cdiv class='box'\x3e\x3cdiv\x3eUpload\x3c/div\x3e\x3cdiv class='v' id='ul' style='color:#facc15'\x3e-- Mbps\x3c/div\x3e\x3c/div\x3e\x3c/div\x3e\x3cbutton onclick='run()' class='b' id='btn'\x3e🚀 قياس التحميل والرفع\x3c/button\x3e\x3cform method='POST' action='/score' id='sf' style='display:none;margin-top:10px'\x3e\x3cinput name='n' placeholder='اسمك للوحة الشرف' maxlength='15' required\x3e\x3cinput type='hidden' name='dl' id='hdl'\x3e\x3cinput type='hidden' name='p' id='hp'\x3e\x3cbutton class='b'\x3e🏆 حفظ نتيجتي\x3c/button\x3e\x3c/form\x3e\x3ch4 style='margin:12px 0 6px;color:#c084fc'\x3e🏆 لوحة الشرف\x3c/h4\x3e{lb}\x3c/div\x3e\x3cscript\x3easync function auto(){{detectDev('زيارة الرئيسية');let ps=Array();for(let i=0;i<5;i++){{let t=performance.now();await fetch('/ping?a='+Date.now());ps.push(performance.now()-t)}}let avg=Math.round(ps.reduce((a,b)=>a+b)/5),jit=Math.round(Math.max(...ps)-Math.min(...ps));document.getElementById('p').innerText=avg+' ms';document.getElementById('j').innerText=jit+' ms';document.getElementById('ad').innerHTML=jit>45?'⚠️ تذبذب عالي ('+jit+'ms): إشارة الواي فاي غير مستقرة.':(avg>180?'⚠️ استجابة بطيئة ('+avg+'ms) من مزود الخدمة.':'✅ خطك مستقر تماماً ('+avg+'ms)!')}}async function run(){{const b=document.getElementById('btn');b.disabled=true;b.innerText='⏳ قياس التحميل...';let t1=performance.now();const r=await fetch('/dl?t='+Date.now()),bl=await r.blob(),dl=((bl.size*8/((performance.now()-t1)/1000))/1e6).toFixed(2);document.getElementById('dl').innerText=dl+' Mbps';b.innerText='⏳ قياس الرفع...';let t2=performance.now();await fetch('/ul',{{method:'POST',body:new Uint8Array(524288)}});document.getElementById('ul').innerText=((524288*8/((performance.now()-t2)/1000))/1e6).toFixed(2)+' Mbps';document.getElementById('hdl').value=dl;document.getElementById('hp').value=parseInt(document.getElementById('p').innerText);document.getElementById('sf').style.display='block';b.disabled=false;b.innerText='🔄 إعادة القياس'}}\x3c/script\x3e"
            self.send(wrap("مختبر إياد", b, "onload='auto()'"))

    def do_POST(self):
        ip, dev = self.vip_ip(), get_dev(self.headers.get('User-Agent', ''))
        raw = self.rfile.read(int(self.headers.get('Content-Length', 0)))
        if self.path == "/ul": self.send_response(200); self.end_headers(); self.wfile.write(b"ok"); return
        d, x = parse_qs(raw.decode(errors="ignore")), load()
        if self.path == "/sync_dev":
            nd, pg = "".join(d.get("d",list())).strip(), "".join(d.get("p",list())).strip()
            if nd: log(ip, nd, pg, "👁️")
            if self.is_banned(ip, nd): pass
            self.send_response(200); self.end_headers(); self.wfile.write(b"ok")
        elif self.path == "/score":
            n, dl, p = "".join(d.get("n",list())).strip()[:15], float("".join(d.get("dl",["0"]))), int("".join(d.get("p",["0"])))
            if n and dl > 0: x["lb"] = sorted(x["lb"] + [{"n": n, "dl": dl, "p": p}], key=lambda i: i["dl"], reverse=True)[:10]; save(x); log(ip, dev, f"نتيجة ({n})", "🏆")
            self.send_response(302); self.send_header("Location", "/"); self.end_headers()
        elif self.path == "/login":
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
        ls = "".join([f"\x3cdiv class='row'\x3e\x3cdiv\x3e\x3cb\x3e{l['ip']}\x3c/b\x3e ({l['t']}) {l['a']}\x3cbr\x3e\x3csmall style='color:#4ade80'\x3e{l['d']}\x3c/small\x3e\x3c/div\x3e\x3cdiv style='display:flex;gap:4px'\x3e\x3cform method='POST' action='/ban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='ip'\x3e\x3cinput type='hidden' name='v' value='{l['ip']}'\x3e\x3cbutton class='sm' style='background:#ef4444'\x3eحظر IP\x3c/button\x3e\x3c/form\x3e\x3cform method='POST' action='/ban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='dev'\x3e\x3cinput type='hidden' name='v' value='{l['d']}'\x3e\x3cbutton class='sm' style='background:#f97316'\x3eطرد جهاز\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e\x3c/div\x3e" for l in x["l"][:15]]) or "\x3cp style='color:#64748b;font-size:12px'\x3eلا توجد سجلات\x3c/p\x3e"
        b_ips = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#f87171'\x3e🌐 {i}\x3c/span\x3e\x3cform method='POST' action='/unban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='ip'\x3e\x3cinput type='hidden' name='v' value='{i}'\x3e\x3cbutton class='sm' style='background:#22c55e'\x3eفك الحظر\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for i in x["ban_ip"]])
        b_devs = "".join([f"\x3cdiv class='row'\x3e\x3cspan style='color:#fb923c'\x3e📱 {dv}\x3c/span\x3e\x3cform method='POST' action='/unban' style='margin:0'\x3e\x3cinput type='hidden' name='t' value='dev'\x3e\x3cinput type='hidden' name='v' value='{dv}'\x3e\x3cbutton class='sm' style='background:#22c55e'\x3eفك الطرد\x3c/button\x3e\x3c/form\x3e\x3c/div\x3e" for dv in x["ban_dev"]])
        self.send(wrap("الإدارة", f"\x3cdiv class='c'\x3e\x3ca href='/' class='b g'\x3e🏠 الرئيسية\x3c/a\x3e\x3ch3\x3e🛡️ لوحة التحكم والحظر\x3c/h3\x3e\x3cform method='POST' action='/clear_logs'\x3e\x3cbutton class='b g' style='color:#f87171'\x3e🗑️ مسح السجلات\x3c/button\x3e\x3c/form\x3e\x3ch3\x3e📋 سجل الزوار وإصدارات الأندرويد\x3c/h3\x3e{ls}\x3ch3\x3e🚫 المحظورون والمطرودون\x3c/h3\x3e{b_ips}{b_devs}\x3c/div\x3e"))

    def send(self, c): self.send_response(200); self.send_header("Content-type","text/html;charset=utf-8"); self.end_headers(); self.wfile.write(c.encode())
    def log_message(self, *a): pass

HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 8080))), H).serve_forever()
