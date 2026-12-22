# python3 make_clarity.py specs/<name>.json out/<name>.html
# "Bold type on dark gradient" short (1080x1920, no voiceover, music via music.sh). Style reference: big heavy headlines,
# dot-grid + green glow backgrounds, time-stamp hooks, chat bubbles, small node-chain icons, one clear CTA.
# Spec: {"dur":16,"scenes":[{"bg":"dark|green|light","start":0,"end":4,"items":[{"k":...}]}]}
# item kinds: label{t} h{t,c} (use *word* for accent) time{t} msg{t,who} race{rows:[[name,what,tag,good]]} chain{icons:[..]} stat{t} sub{t} pill{t} cta{}
import json, sys, re
spec = json.load(open(sys.argv[1]))
F = "../node_modules"
css = '''
@font-face{font-family:"Sch";src:url(@@F@@/@fontsource/schibsted-grotesk/files/schibsted-grotesk-latin-600-normal.woff2);font-weight:600}
@font-face{font-family:"Sch";src:url(@@F@@/@fontsource/schibsted-grotesk/files/schibsted-grotesk-latin-800-normal.woff2);font-weight:800}
@font-face{font-family:"JBM";src:url(@@F@@/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-600-normal.woff2);font-weight:600}
*{box-sizing:border-box;margin:0;padding:0}html,body{width:1080px;height:1920px;overflow:hidden;background:#0b110e}
#v{position:relative;width:1080px;height:1920px;overflow:hidden;font-family:Sch,sans-serif}
.sc{position:absolute;inset:0;opacity:0;padding:0 80px;display:flex;flex-direction:column;justify-content:center;gap:34px}
.sc:before{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2px,transparent 2.5px);background-size:54px 54px;opacity:.55}
.sc.dark{background:radial-gradient(ellipse at 20% 85%,rgba(120,190,130,.28),transparent 55%),radial-gradient(ellipse at 85% 10%,rgba(60,110,80,.35),transparent 50%),#0b110e;color:#F4F1EA}
.sc.green{background:linear-gradient(160deg,#79b383,#4d8a5e 60%,#3b7350);color:#0b110e}
.sc.light{background:radial-gradient(ellipse at 15% 90%,rgba(140,200,150,.35),transparent 55%),#F4F1EA;color:#0b110e}
.sc.light:before{background-image:radial-gradient(rgba(0,0,0,.12) 2px,transparent 2.5px)}
.it{position:relative}
.label{font:600 30px JBM;letter-spacing:.16em;text-transform:uppercase;opacity:.75}
.h{font:800 128px/1.0 Sch;letter-spacing:-.045em}.h.m{font-size:108px}.h.s{font-size:88px}
.a{color:#8fcf9a}.light .a{color:#3f8f55}.green .a{color:#fff}
.time{font:800 230px/.9 Sch;letter-spacing:-.05em}.time small{font-size:90px;letter-spacing:-.02em;margin-left:14px}
.sub{font:600 52px/1.25 Sch;opacity:.85}
.stat{font:800 330px/.85 Sch;letter-spacing:-.06em;color:#8fcf9a}.light .stat{color:#3f8f55}
.msg{max-width:860px;border-radius:44px;padding:38px 46px;font:600 50px/1.25 Sch}
.msg.them{background:#fff;color:#0b110e;border-bottom-left-radius:10px;box-shadow:0 30px 80px -20px rgba(0,0,0,.5)}
.msg.me{background:#4d8a5e;color:#fff;margin-left:auto;border-bottom-right-radius:10px}
.race{display:flex;flex-direction:column;gap:22px}
.rw{display:flex;align-items:center;gap:26px;border-radius:30px;padding:30px 36px;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.14)}
.rw b{font:800 46px Sch;flex:1}.rw span{font:600 34px Sch;opacity:.8;flex:1.3}
.rw i{font:800 28px JBM;font-style:normal;letter-spacing:.08em;padding:14px 22px;border-radius:999px;background:rgba(255,255,255,.14);white-space:nowrap}
.rw.good{background:rgba(143,207,154,.2);border-color:#8fcf9a}.rw.good i{background:#8fcf9a;color:#0b110e}
.chain{display:flex;align-items:center;gap:0;justify-content:center}
.node{width:150px;height:150px;border-radius:38px;background:#fff;color:#0b110e;display:grid;place-items:center;font-size:74px;box-shadow:0 24px 60px -18px rgba(0,0,0,.55)}
.dark .node{background:#16201b;border:2px solid rgba(255,255,255,.18);color:#fff}
.ln{width:46px;height:4px;background:currentColor;opacity:.4}
.chain{align-items:flex-start}.nw{display:flex;flex-direction:column;align-items:center;gap:14px;width:150px}.nlab{font:600 22px JBM;letter-spacing:.06em;text-transform:uppercase;opacity:.7;text-align:center}.ln{margin-top:73px}
.pill{align-self:flex-start;background:#8fcf9a;color:#0b110e;font:800 64px Sch;padding:26px 52px;border-radius:999px}
.brand{display:flex;align-items:center;gap:24px;font:800 54px Sch}.brand img{width:110px;height:110px;border-radius:50%;background:#fff;padding:10px;object-fit:contain}
.brand small{display:block;font:600 28px JBM;letter-spacing:.1em;opacity:.7;margin-top:6px}
#tag{position:absolute;bottom:90px;left:0;right:0;text-align:center;font:600 30px Sch;opacity:.6;color:#fff;z-index:20}
#flash{position:absolute;inset:0;background:#fff;opacity:0;z-index:40;pointer-events:none}
'''.replace('@@F@@', F)

def acc(t): return re.sub(r'\*(.+?)\*', r'<span class="a">\1</span>', t)

def el(it):
    k = it['k']
    if k == 'label': return f'<div class="label">{it["t"]}</div>'
    if k == 'h': return f'<div class="h {it.get("c","")}">{acc(it["t"])}</div>'
    if k == 'time': return f'<div class="time">{it["t"]}<small>{it.get("ap","")}</small></div>'
    if k == 'sub': return f'<div class="sub">{acc(it["t"])}</div>'
    if k == 'stat': return f'<div class="stat">{it["t"]}</div>'
    if k == 'msg': return f'<div class="msg {it.get("who","them")}">{it["t"]}</div>'
    if k == 'race':
        return '<div class="race">' + ''.join(f'<div class="rw {"good" if r[3] else ""}"><b>{r[0]}</b><span>{r[1]}</span><i>{r[2]}</i></div>' for r in it['rows']) + '</div>'
    if k == 'chain':
        L = it.get('labels', [])
        n = ''.join(f'<div class="nw"><div class="node">{i}</div>' + (f'<span class="nlab">{L[j]}</span>' if L else '') + '</div>' + ('<div class="ln"></div>' if j < len(it['icons']) - 1 else '') for j, i in enumerate(it['icons']))
        return f'<div class="chain">{n}</div>'
    if k == 'pill': return f'<div class="pill">{it["t"]}</div>'
    if k == 'cta': return '<div class="brand"><img src="../assets/logo.webp"><div>Havtalia<small>Estimates for home service</small></div></div>'
    raise Exception(k)

sc = ''
for i, s in enumerate(spec['scenes']):
    sc += f'<div class="sc {s["bg"]}" id="s{i}">' + ''.join(f'<div class="it">{el(it)}</div>' for it in s['items']) + '</div>'
S = [[s['start'], s['end']] for s in spec['scenes']]
html = ('<!doctype html><html><head><meta charset="utf-8"><style>' + css + '</style></head><body><div id="v">' + sc +
        '<div id="tag">@havtaliallc</div><div id="flash"></div></div><script>var DUR=' + str(spec['dur']) + ';var S=' + json.dumps(S) + '''
function cl(x){return x<0?0:x>1?1:x}
function bk(t,a,b){var x=cl((t-a)/(b-a)),c1=1.7,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)}
function $(i){return document.getElementById(i)}
function render(t){var fl=0;
 S.forEach(function(s,i){var el=$("s"+i),on=t>=s[0]&&t<s[1];el.style.opacity=on?1:0;
  if(t>=s[0]&&t<s[0]+.1)fl=Math.max(fl,.35*(1-(t-s[0])/.1));
  if(!on)return;var lt=t-s[0];el.style.transform="scale("+(1+0.03*lt/(s[1]-s[0]))+")";
  el.querySelectorAll(".it").forEach(function(it,j){var a=.1+j*.38,p=bk(lt,a,a+.55),o=cl((lt-a)/.2);
   it.style.opacity=o;it.style.transform="translateY("+((1-p)*80)+"px) scale("+(.9+.1*p)+")";});});
 $("flash").style.opacity=fl;var last=S[S.length-1][0];$("tag").style.opacity=t>=last?0:.6;var lt=S.some(function(s,i){return t>=s[0]&&t<s[1]&&$("s"+i).classList.contains("light")});$("tag").style.color=lt?"#0b110e":"#fff";}
render(0);</script></body></html>''')
open(sys.argv[2], 'w').write(html)
