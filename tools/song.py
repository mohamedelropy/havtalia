# Original energetic track, 133.33 BPM, drop at 5.4s. python3 song.py out.wav 20
import numpy as np, sys, soundfile as sf
SR=44100; out=sys.argv[1]; DUR=float(sys.argv[2])
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
B=0.45  # beat seconds
DROPB=int(sys.argv[3]); DROP=DROPB*B
rng=np.random.default_rng(7)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR)
    if i>=N: return
    s=sig[:N-i]*g
    L[i:i+len(s)]+=s*np.sqrt(0.5*(1-pan)); R[i:i+len(s)]+=s*np.sqrt(0.5*(1+pan))
def env(n,a,d):
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick():
    n=int(.45*SR); t=np.arange(n)/SR
    f=48+140*np.exp(-t*28); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)*np.exp(-t*7.5); s+=0.35*np.exp(-t*90)*rng.standard_normal(n)*0.3
    return np.tanh(s*2.2)*0.9
def clap():
    n=int(.3*SR); t=np.arange(n)/SR; nz=rng.standard_normal(n)
    e=np.exp(-t*22)
    for d in (0.008,0.017): e+=np.exp(-np.maximum(t-d,0)*60)*(t>d)*0.6
    s=nz*e; s=np.diff(np.concatenate([[0],s]))  # brighten
    return s*0.5
def hat(open_=False):
    n=int((.22 if open_ else .05)*SR); t=np.arange(n)/SR
    s=np.diff(np.concatenate([[0],rng.standard_normal(n)]))
    return s*np.exp(-t*(14 if open_ else 80))*0.18
def saw(f,n,det=(0,-0.12,0.12,-0.06,0.06)):
    t=np.arange(n)/SR; s=np.zeros(n)
    for d in det:
        ff=f*2**(d/12); s+=2*((t*ff+rng.random())%1)-1
    return s/len(det)
def lp(x,a):  # one-pole lowpass, a in 0..1 (higher = brighter)
    y=np.zeros_like(x); p=0.0
    for i in range(len(x)):
        p+=a*(x[i]-p); y[i]=p
    return y
def note(m): return 440*2**((m-69)/12)
# progression Am F C G (2 bars each = 8 beats? use 4 beats each)
prog=[[57,60,64],[53,57,60],[48,55,60],[55,59,62]]
bassn=[45,41,36,43]
total_beats=int(DUR/B)+1
# --- chords
for b in range(0,total_beats,4):
    ch=prog[(b//4)%4]; t0=b*B; n=int(4*B*SR)
    s=sum(saw(note(m),n) for m in ch)/3 + 0.5*saw(note(ch[0]+12),n)
    if t0<DROP:
        s=lp(s,0.04+0.25*(t0/DROP)) ; g=0.22
    else:
        s=lp(s,0.35); g=0.30
        # sidechain pump per beat
        tt=(np.arange(n)/SR)%B; s*=np.minimum(1,0.15+tt/0.18)
    s*=np.minimum(1,np.arange(n)/(SR*.01)); s[-400:]*=np.linspace(1,0,400)
    add(s,t0,-0.3,g); add(s[::-1][::-1],t0+0.012,0.3,g)
# --- lead arp in drop
arp=[0,7,12,7,3,7,12,15]
for b8 in range(int(DROP/B*2),total_beats*2):
    t0=b8*B/2; ch=prog[(int(b8/2)//4)%4]; m=ch[0]+12+arp[b8%8]
    n=int(B/2*SR*0.9); s=saw(note(m),n,(0,0.08,-0.08))*env(n,0.004,0.12)
    add(lp(s,0.5),t0,0.15*((-1)**b8),0.16)
# --- bass offbeat in drop
for b in range(DROPB,total_beats):
    t0=b*B+B/2; m=bassn[(b//4)%4]; n=int(B/2*SR*0.95); t=np.arange(n)/SR
    s=np.tanh(2.5*(np.sin(2*np.pi*note(m)*t)+0.4*np.sin(4*np.pi*note(m)*t)))*env(n,0.005,0.2)
    add(s,t0,0,0.42)
# --- drums
K=kick(); C=clap()
for b in range(total_beats):
    t0=b*B
    if b>=4 and (b<DROPB-1 or b>=DROPB): add(K,t0,0,0.95 if b>=DROPB else 0.7)
    if b>=DROPB and b%2==1: add(C,t0,0,0.8)
    if b>=DROPB: add(hat(True),t0+B/2,0.2,1)
    if b>=6:
        for k in range(4): add(hat(),t0+k*B/4,-0.25,0.9 if k%2 else 0.5)
# snare roll build beats 8-12
t=(DROPB-4)*B
while t<DROP-0.01:
    frac=(t-(DROPB-4)*B)/(4*B); step=B/2 if frac<.5 else (B/4 if frac<.8 else B/8)
    add(C,t,0,0.25+0.5*frac); t+=step
# riser noise 0..DROP
n=int(DROP*SR); tt=np.arange(n)/SR
nz=rng.standard_normal(n); r=np.zeros(n); p=0
a=0.01+0.5*(tt/DROP)**2
for i in range(n): p+=a[i]*(nz[i]-p); r[i]=p
add(r*(tt/DROP)**2*0.35,0,0,1)
# impacts
def impact():
    n=int(1.6*SR); t=np.arange(n)/SR
    return (np.sin(2*np.pi*(40+60*np.exp(-t*6))*t)*np.exp(-t*2.5)+0.4*rng.standard_normal(n)*np.exp(-t*8))*0.8
for ti in (DROP, float(sys.argv[4])): add(impact(),ti,0,0.8)
mix=np.stack([L,R],1)
fo=int(1.5*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix=np.tanh(mix/np.max(np.abs(mix))*1.6)/np.tanh(1.6)*0.92
sf.write(out,mix,SR)
print('ok')
