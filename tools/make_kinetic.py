# python3 make_kinetic.py spec.json out.html   -> text-motion short (no voiceover). Render with render_video.js, then music.sh
import json,sys
spec=json.load(open(sys.argv[1]))
head=open('templates/short-example.html').read().split('</style>')[0].split(':root')[0]
css='''
:root{--ink:#121815;--forest:#1D4A37;--hi:#FF6B1A;--sand:#F4F1EA;--lime:#C9E27A;--red:#E2462E}
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1920px;overflow:hidden;background:#121815}
#v{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Sch,sans-serif}
.sc{position:absolute;inset:0;opacity:0;padding:0 80px;display:flex;flex-direction:column;justify-content:center;gap:26px}
.sc.ink{background:#121815;color:#F4F1EA}.sc.forest{background:#1D4A37;color:#F4F1EA}.sc.orange{background:#FF6B1A;color:#121815}.sc.sand{background:#F4F1EA;color:#121815}
.glow{position:absolute;inset:0;pointer-events:none;background:radial-gradient(circle at 15% 8%,rgba(255,255,255,.07),transparent 50%),radial-gradient(circle at 90% 92%,rgba(255,107,26,.16),transparent 45%)}
.k{font:600 34px JBM;letter-spacing:.14em;text-transform:uppercase;color:#FF6B1A}.forest .k{color:#C9E27A}.orange .k{color:#121815}
.t{font:640 168px/.98 Fraunces;letter-spacing:-.02em}.t.m{font-size:122px}.t.s{font-size:96px}
.t em{color:#FF6B1A;font-style:italic}.forest .t em{color:#C9E27A}.orange .t em{color:#fff}.sand .t em{color:#FF6B1A}
.sub{font:700 48px/1.2 Sch;opacity:.9}
.row{display:flex;gap:28px;align-items:center;background:rgba(255,255,255,.09);border:2px solid rgba(255,255,255,.16);border-radius:34px;padding:34px}
.sand .row{background:#fff;border-color:rgba(0,0,0,.08)}
.row .n{width:96px;height:96px;border-radius:50%;background:#C9E27A;color:#1D4A37;display:grid;place-items:center;font:800 50px Sch;flex:none}
.row b{display:block;font:800 50px/1.12 Sch}.row p{font:600 34px/1.3 Sch;opacity:.75;margin-top:6px}
.big{font:700 380px/.85 Fraunces;letter-spacing:-.05em}.big.o{color:#FF6B1A}.big.l{color:#C9E27A}.big.w{color:#fff}
.pill{display:inline-block;align-self:flex-start;background:#FF6B1A;color:#fff;font:800 54px Sch;padding:20px 40px;border-radius:999px}
.orange .pill{background:#121815;color:#C9E27A}
.bar{height:34px;border-radius:17px;background:rgba(255,255,255,.14);overflow:hidden}.bar i{display:block;height:100%;width:0;background:#C9E27A}
.cm{background:#1E2522;border-radius:34px;padding:34px;display:flex;gap:24px;align-items:center;color:#fff}.cm .av{width:96px;height:96px;border-radius:50%;background:linear-gradient(135deg,#8BBF7A,#2E6B4F);flex:none}.cm small{font:600 28px Sch;color:#9AA39E;display:block}.cm .w{font:800 76px Sch;letter-spacing:.04em}
.brand{display:flex;align-items:center;gap:24px;font:800 52px Sch;color:#fff;margin-top:30px}.brand img{width:110px;height:110px;border-radius:50%;background:#fff;padding:10px;object-fit:contain}.brand small{display:block;font:600 30px JBM;color:#FF6B1A;letter-spacing:.1em}
.fine{font:600 28px JBM;letter-spacing:.08em;text-transform:uppercase;opacity:.6}
.cal{background:#fff;color:#121815;border-radius:34px;padding:30px;display:flex;gap:28px;align-items:center;box-shadow:0 30px 80px -20px rgba(0,0,0,.4)}.cal .d{width:150px;border-radius:22px;overflow:hidden;text-align:center;border:3px solid #1D4A37;flex:none}.cal .d small{display:block;background:#1D4A37;color:#fff;font:600 24px JBM;padding:8px 0}.cal .d b{display:block;font:800 76px Sch;padding:6px 0}.cal .tx b{font:800 44px Sch;color:#1D4A37;display:block}.cal .tx p{font:600 32px Sch;color:#6B746F}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:40;pointer-events:none}
#bar{position:absolute;left:0;top:0;height:10px;background:#FF6B1A;z-index:30}
#tag{position:absolute;top:70px;left:80px;z-index:25;display:flex;gap:16px;align-items:center;color:#fff;font:700 30px Sch}#tag img{width:62px;height:62px;border-radius:50%;background:#fff;object-fit:contain;padding:6px}
'''
def el(it):
    k=it['k']
    if k=='kicker':return f'<div class="k">{it["t"]}</div>'
    if k=='t':return f'<div class="t {it.get("c","")}">{it["t"]}</div>'
    if k=='sub':return f'<div class="sub">{it["t"]}</div>'
    if k=='row':return f'<div class="row"><div class="n">{it["n"]}</div><div><b>{it["t"]}</b><p>{it.get("p","")}</p></div></div>'
    if k=='big':return f'<div class="big {it.get("c","o")}">{it["t"]}</div>'
    if k=='pill':return f'<div class="pill">{it["t"]}</div>'
    if k=='fine':return f'<div class="fine">{it["t"]}</div>'
    if k=='bar':return '<div class="bar"><i></i></div>'
    if k=='cal':return f'<div class="cal"><div class="d"><small>{it["d"]}</small><b>{it["n"]}</b></div><div class="tx"><b>✓ {it["t"]}</b><p>{it["p"]}</p></div></div>'
    if k=='cta':return '<div class="cm"><div class="av"></div><div><small>Comment</small><div class="w" id="w">BOOK</div></div><div style="margin-left:auto;font-size:56px;color:#E2462E">♥</div></div><div class="brand"><img src="../assets/logo.webp"><div>Havtalia<small>Estimates for home service</small></div></div>'
    if k=='counter':return f'<div class="big l" id="cnt">0</div>'
    raise Exception(k)
sc=''
for i,s in enumerate(spec['scenes']):
    sc+=f'<div class="sc {s["bg"]}" id="s{i}"><div class="glow"></div>'+''.join(f'<div class="it" data-k="{it["k"]}">{el(it)}</div>' for it in s['items'])+'</div>'
html=head+css+'</style></head><body><div id="v"><div id="bar"></div><div id="tag"><img src="../assets/logo.webp"><span>@havtaliallc</span></div>'+sc+'<div id="flash"></div></div><script>var DUR='+str(spec['dur'])+';var S='+json.dumps([[s['start'],s['end'],s.get('pop',[])] for s in spec['scenes']])+';var CNT='+json.dumps(spec.get('counter'))+''';
function cl(x){return x<0?0:x>1?1:x}
function bk(t,a,b){var x=cl((t-a)/(b-a)),c1=1.9,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)}
function e(t,a,b){var x=cl((t-a)/(b-a));return 1-Math.pow(1-x,3)}
function $(i){return document.getElementById(i)}
var SC=S.map(function(s,i){return $("s"+i)});
function render(t){
 $("bar").style.width=(t/DUR*100)+"%";
 var fl=0;
 S.forEach(function(s,i){var el=SC[i],on=t>=s[0]&&t<s[1];el.style.opacity=on?1:0;
  if(t>=s[0]&&t<s[0]+.12)fl=Math.max(fl,.55*(1-(t-s[0])/.12));
  if(!on)return;var its=el.querySelectorAll(".it");var lt=t-s[0];
  el.style.transform="scale("+(1+0.035*lt/(s[1]-s[0]))+")";
  its.forEach(function(it,j){var a=.12+j*.42,p=bk(lt,a,a+.5),o=cl((lt-a)/.18);
   it.style.opacity=o;it.style.transform="translateY("+((1-p)*90)+"px) scale("+(.82+.18*p)+")";});
 });
 $("flash").style.opacity=fl;
 var w=$("w");if(w){var sI=S.length-1,b=S[sI][0];var k=Math.floor(cl((t-(b+1.2))/.6)*4);w.textContent="BOOK".slice(0,k)+((t*2|0)%2&&k<4?"|":"");}
 if(CNT){var c=$("cnt");if(c){var x=cl((t-CNT.a)/(CNT.b-CNT.a));c.textContent=Math.round(CNT.to*(1-Math.pow(1-x,2)));}
  var bi=document.querySelector(".bar i");if(bi&&CNT){bi.style.width=(100*cl((t-CNT.a)/(CNT.b-CNT.a)))+"%";}}
 var hide=(t>=S[S.length-1][0]);$("tag").style.opacity=hide?0:1;var dk=S.some(function(s,i){return t>=s[0]&&t<s[1]&&SC[i].classList.contains("sand")});$("tag").style.color=dk?"#121815":"#fff";
}
render(0);</script></body></html>'''
open(sys.argv[2],'w').write(html)
