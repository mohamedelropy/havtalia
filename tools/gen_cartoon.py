# python3 gen_cartoon.py specs/<name>.json out/<name>
# Builds a 1080x1920 cartoon motion-graphic short: an original animated "contractor" character talks
# (mouth is lip-synced to the real voice-over loudness), big hook, pop-in bullets, moving captions, BOOK CTA.
# Spec: {"slug","dur_pad","scenes":[{"vo","head","bullets":[..],"icon","theme"}]}  scene 0 = hook, last = CTA.
# Needs kokoro (tts), node+playwright (render_video.js), ffmpeg, mix.py.
import json, sys, os, subprocess, re, wave, struct, math
import soundfile as sf
from kokoro_onnx import Kokoro

spec = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
HERE = os.path.dirname(os.path.abspath(__file__))
M = os.environ.get("KOKORO_DIR", os.path.expanduser("~/kokoro"))
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
FPS = 30
voice = spec.get("voice", "am_michael")

# 1) voice-over per scene + loudness envelope
auds, env, starts, durs = [], [], [], []
t = 0.3
for i, s in enumerate(spec["scenes"]):
    a, sr = k.create(s["vo"], voice=voice, speed=spec.get("speed", 1.08), lang="en-us")
    sf.write(f"{out}/a{i}.wav", a, sr)
    d = len(a) / sr
    starts.append(t); durs.append(d)
    n = int(d * FPS) + 1
    for f in range(n):
        seg = a[int(f / FPS * sr): int((f + 1) / FPS * sr)]
        env.append((t * FPS + f, float(math.sqrt((seg ** 2).mean())) if len(seg) else 0.0))
    t += d + 0.45
DUR = round(t + 0.6, 2)
E = [0.0] * (int(DUR * FPS) + 5)
for f, v in env:
    if int(f) < len(E): E[int(f)] = round(v, 3)
mx = max(E) or 1
E = [round(min(1, v / (mx * 0.6)), 2) for v in E]

# scene windows: from its vo start-0.25 to next start-0.2
S = []
for i in range(len(starts)):
    a = 0 if i == 0 else starts[i] - 0.2
    b = DUR if i == len(starts) - 1 else starts[i + 1] - 0.2
    S.append([round(a, 2), round(b, 2)])

THEMES = {
    "ink": ("#121815", "#F4F1EA", "#FF6B1A"), "forest": ("#1D4A37", "#F4F1EA", "#C9E27A"),
    "sand": ("#F4F1EA", "#121815", "#FF6B1A"), "orange": ("#FF6B1A", "#121815", "#FFFFFF"),
    "lime": ("#C9E27A", "#121815", "#1D4A37")}

scenes_html = ""
for i, s in enumerate(spec["scenes"]):
    bg, fg, hi = THEMES[s.get("theme", "ink")]
    head = re.sub(r"\*(.+?)\*", r'<em style="color:%s;font-style:italic">\1</em>' % hi, s["head"])
    last = i == len(spec["scenes"]) - 1
    bl = "".join(f'<div class="bul p" data-a="{0.5+0.45*j:.2f}"><span class="ico">{b[0]}</span><b>{b[1]}</b></div>' for j, b in enumerate(s.get("bullets", [])))
    cta = ""
    if last:
        cta = ('<div class="cta p" data-a="0.4">Comment <span>BOOK</span> 👇</div>'
               '<div class="sub p" data-a="0.9">Book a free call → app.havtalia.com</div>')
    size = 150 if i == 0 else (118 if last else 104)
    scenes_html += (f'<div class="sc th{i}" id="s{i}" style="background:{bg};color:{fg}">'
        f'<div class="grain"></div>'
        f'<div class="big p" data-a="0" style="font-size:{size}px;top:{250 if i else 300}px">{head}</div>'
        f'<div class="bl" style="top:{560 if not last else 520}px">{bl}{cta}</div>'
        f'<div class="burst p" data-a="0.2">{s.get("icon","")}</div></div>')

# captions
CH = []
for i, s in enumerate(spec["scenes"]):
    w = s["vo"].split(" "); L = len(s["vo"]); tt = starts[i]
    for j in range(0, len(w), 4):
        c = w[j:j + 4]; d = durs[i] * (len(" ".join(c)) + 1) / (L + 1)
        CH.append([round(tt, 2), round(tt + d, 2), c]); tt += d
key = spec.get("keys", "BOOK")

html = f'''<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:"Fraunces";src:url(../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-full-normal.woff2) format("woff2");font-weight:100 900}}
@font-face{{font-family:"Fraunces";src:url(../node_modules/@fontsource-variable/fraunces/files/fraunces-latin-full-italic.woff2) format("woff2");font-weight:100 900;font-style:italic}}
@font-face{{font-family:"Sch";src:url(../node_modules/@fontsource/schibsted-grotesk/files/schibsted-grotesk-latin-600-normal.woff2);font-weight:600}}
@font-face{{font-family:"Sch";src:url(../node_modules/@fontsource/schibsted-grotesk/files/schibsted-grotesk-latin-800-normal.woff2);font-weight:800}}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#121815}}
#v{{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Sch,sans-serif}}
.sc{{position:absolute;inset:0;opacity:0}}
.grain{{position:absolute;inset:0;background:radial-gradient(circle at 15% 8%,rgba(255,255,255,.12),transparent 50%),radial-gradient(circle at 92% 92%,rgba(255,107,26,.16),transparent 45%)}}
.big{{position:absolute;left:70px;right:70px;font-family:Fraunces,serif;font-weight:700;letter-spacing:-.015em;line-height:1.0;text-align:center}}
.bl{{position:absolute;left:70px;right:70px;display:grid;gap:22px}}
.bul{{display:flex;gap:24px;align-items:center;background:rgba(255,255,255,.92);color:#121815;border-radius:32px;padding:26px 32px;box-shadow:0 18px 40px -12px rgba(0,0,0,.35)}}
.bul .ico{{font-size:62px;flex:none}} .bul b{{font:800 46px/1.15 Sch}}
.burst{{position:absolute;right:70px;top:150px;font-size:120px}}
.cta{{background:#FF6B1A;color:#fff;text-align:center;font:800 78px Sch;padding:34px;border-radius:999px;box-shadow:0 20px 50px -10px rgba(255,107,26,.6)}}
.cta span{{background:#fff;color:#FF6B1A;border-radius:20px;padding:0 20px}}
.sub{{text-align:center;font:800 40px Sch;margin-top:18px}}
#ch{{position:absolute;left:300px;bottom:110px;width:480px;height:672px;z-index:10}}
#cap{{position:absolute;left:50px;right:50px;bottom:135px;text-align:center;z-index:20;display:none}}
#cap span{{display:inline-block;background:rgba(0,0,0,.85);color:#fff;font:800 54px/1.22 Sch;padding:14px 26px;border-radius:18px}}
#cap b{{color:#C9E27A}}
#bar{{position:absolute;left:0;top:0;height:12px;background:#FF6B1A;z-index:30}}
#tag{{position:absolute;top:60px;left:70px;z-index:25;display:flex;gap:16px;align-items:center;color:inherit;font:800 32px Sch;mix-blend-mode:normal;background:rgba(0,0,0,.55);color:#fff;border-radius:999px;padding:8px 24px 8px 10px}}
#tag img{{width:56px;height:56px;border-radius:50%;background:#fff;object-fit:contain;padding:5px}}
.tagline{{position:absolute;bottom:60px;left:0;right:0;text-align:center;font:800 30px Sch;letter-spacing:.12em;text-transform:uppercase;color:#fff;opacity:.85;z-index:25;text-shadow:0 2px 8px rgba(0,0,0,.6)}}
</style></head><body><div id="v">
{scenes_html}
<svg id="ch" viewBox="0 0 400 560" xmlns="http://www.w3.org/2000/svg">
 <g id="body"><ellipse cx="200" cy="545" rx="150" ry="14" fill="rgba(0,0,0,.25)"/>
  <path d="M70 560 C70 430 110 390 200 390 C290 390 330 430 330 560Z" fill="#C9E27A"/>
  <path d="M150 395 L200 470 L250 395Z" fill="#F4F1EA"/><rect x="60" y="470" width="280" height="22" fill="#FF6B1A" opacity=".85"/>
  <rect x="165" y="345" width="70" height="60" rx="26" fill="#E8B48A"/>
  <g id="head"><ellipse cx="200" cy="235" rx="118" ry="125" fill="#F2C29B"/>
   <ellipse cx="82" cy="245" rx="20" ry="30" fill="#E8B48A"/><ellipse cx="318" cy="245" rx="20" ry="30" fill="#E8B48A"/>
   <path d="M82 190 C82 70 318 70 318 190Z" fill="#FF6B1A"/><rect x="62" y="178" width="276" height="26" rx="13" fill="#E55A0E"/><rect x="170" y="86" width="60" height="96" rx="20" fill="#FF8A44"/>
   <g id="eyes"><ellipse id="eL" cx="152" cy="238" rx="17" ry="22" fill="#fff"/><ellipse id="eR" cx="248" cy="238" rx="17" ry="22" fill="#fff"/>
    <circle id="pL" cx="154" cy="240" r="9" fill="#121815"/><circle id="pR" cx="250" cy="240" r="9" fill="#121815"/></g>
   <path d="M120 205 Q152 190 182 208" stroke="#4a2f1a" stroke-width="11" stroke-linecap="round" fill="none" id="bL"/>
   <path d="M218 208 Q248 190 280 205" stroke="#4a2f1a" stroke-width="11" stroke-linecap="round" fill="none" id="bR"/>
   <path d="M130 290 Q200 262 270 290 Q250 318 200 312 Q150 318 130 290Z" fill="#4a2f1a"/>
   <ellipse id="mo" cx="200" cy="320" rx="30" ry="4" fill="#7a1d1d"/>
   <ellipse id="to" cx="200" cy="326" rx="16" ry="0" fill="#ff7a7a"/></g></g>
</svg>
<div id="cap"><span></span></div><div id="bar"></div>
<div id="tag"><img src="../assets/logo.webp">@havtaliallc</div><div class="tagline">Estimates for home service</div>
</div>
<script>
var DUR={DUR},S={json.dumps(S)},CH={json.dumps(CH)},E={json.dumps(E)},KEY=/({key})/;
var SH={json.dumps([bool(s.get("shake")) for s in spec["scenes"]])};
function cl(x){{return x<0?0:x>1?1:x}}
function e(t,a,b){{var x=cl((t-a)/(b-a));return 1-Math.pow(1-x,3)}}
function back(t,a,b){{var x=cl((t-a)/(b-a)),c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}}
function render(t){{
 document.getElementById("bar").style.width=(t/DUR*100)+"%";
 S.forEach(function(s,i){{var el=document.getElementById("s"+i),on=t>=s[0]&&t<s[1];el.style.opacity=on?1:0;if(!on)return;
  el.querySelectorAll(".p").forEach(function(p){{var a=s[0]+parseFloat(p.dataset.a),x=back(t,a,a+.5);p.style.opacity=cl((t-a)/.15);
   var sc=.6+.4*x,sh=(p.classList.contains("big")&&SH[i]&&t-s[0]<.6)?Math.sin(t*90)*8*(1-(t-s[0])/.6):0;
   if(p.classList.contains("cta")){{sc*=1+.04*Math.sin(t*8)}}
   p.style.transform="translate("+sh+"px,"+((1-x)*70)+"px) scale("+sc+")";}});
  var big=el.querySelector(".big");if(i==0){{var z=1+.05*cl((t-s[0])/1.5);big.style.transform="scale("+z*(.7+.3*back(t,0,.45))+")"}}
 }});
 // character: lip-sync, bob, blink, brows
 var f=Math.floor(t*30),v=E[f]||0,mo=document.getElementById("mo"),to=document.getElementById("to");
 var open=v>.08?4+v*30:4;mo.setAttribute("ry",open);mo.setAttribute("rx",30-v*6);to.setAttribute("ry",open>14?open*.35:0);
 var bob=Math.sin(t*5)*5+(v>.1?-v*6:0);document.getElementById("body").setAttribute("transform","translate(0,"+bob+")");
 document.getElementById("head").setAttribute("transform","rotate("+Math.sin(t*2.2)*3+" 200 330)");
 var bl=(t%3.1)<.12?.1:1;["eL","eR"].forEach(function(id){{document.getElementById(id).setAttribute("ry",22*bl)}});
 var br=v>.5?-8:0;document.getElementById("bL").setAttribute("transform","translate(0,"+br+")");document.getElementById("bR").setAttribute("transform","translate(0,"+br+")");
 var cw=document.getElementById("ch");cw.style.transform="translateY("+(S.length&&t<S[0][1]?(1-back(t,0,.5))*300:0)+"px)";
 var c=CH.filter(function(c){{return t>=c[0]&&t<c[1]}})[0],sp=document.querySelector("#cap span"),cp=document.getElementById("cap");
 if(c){{cp.style.display="block";sp.innerHTML=c[2].map(function(w){{return KEY.test(w)?"<b>"+w+"</b>":w}}).join(" ");}}else cp.style.display="none";
}}
render(0);
</script></body></html>'''
open(f"{out}/{spec['slug']}.html", "w").write(html.replace("../node_modules", os.path.join(HERE, "node_modules")).replace("../assets", os.path.join(HERE, "assets")))
json.dump({"dur": DUR, "starts": starts}, open(f"{out}/meta.json", "w"))
print("DUR", DUR, "starts", [round(x, 2) for x in starts])
