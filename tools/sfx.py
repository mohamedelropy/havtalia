import numpy as np, soundfile as sf, sys
SR=44100;DUR=float(sys.argv[2]);N=int(SR*DUR);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(3)
def add(s,t,g=1,pan=0):
    i=int(t*SR);s=s[:max(0,N-i)]*g;L[i:i+len(s)]+=s*np.sqrt(.5*(1-pan));R[i:i+len(s)]+=s*np.sqrt(.5*(1+pan))
def T(d):return np.arange(int(d*SR))/SR
def lp(x,a):
    y=np.empty_like(x);p=0.
    for i in range(len(x)):p+=a[i]*(x[i]-p) if hasattr(a,'__len__') else a*(x[i]-p);y[i]=p
    return y
def whoosh(d=.45,up=True):
    t=T(d);n=rng.standard_normal(len(t));x=t/d
    a=(0.02+0.5*(x if up else 1-x)**2);y=lp(n,a);e=np.sin(np.pi*x)**1.5;return y*e*1.2
def boom():
    t=T(1.4);s=np.sin(2*np.pi*np.cumsum(38+90*np.exp(-t*9))/SR)*np.exp(-t*3)
    s+=lp(rng.standard_normal(len(t)),0.15)*np.exp(-t*10)*1.5;return np.tanh(s*1.8)
def thump():
    t=T(.25);return np.tanh(2*np.sin(2*np.pi*np.cumsum(60+160*np.exp(-t*30))/SR)*np.exp(-t*16))+rng.standard_normal(len(t))*np.exp(-t*60)*.3
def pop(f=900):
    t=T(.12);return np.sin(2*np.pi*np.cumsum(f*(1+1.5*np.exp(-t*60)))/SR)*np.exp(-t*35)
def tick():
    t=T(.03);return np.sin(2*np.pi*2400*t)*np.exp(-t*250)*.6+rng.standard_normal(len(t))*np.exp(-t*400)*.3
def click():
    t=T(.05);return rng.standard_normal(len(t))*np.exp(-t*180)+np.sin(2*np.pi*1800*t)*np.exp(-t*150)
def ding(f=1320):
    t=T(.6);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.01*t)+.3*np.sin(2*np.pi*f*3.02*t))*np.exp(-t*7)*.5
def kaching():
    s=np.concatenate([click()*.8,np.zeros(int(.04*SR))]);t=T(.9)
    bell=sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in ((2093,4),(2637,5),(3136,6)))/3
    out=np.zeros(len(s)+len(bell));out[:len(s)]+=s;out[len(s)-int(.02*SR):][:len(bell)]+=bell[:len(out)-len(s)+int(.02*SR)];return out
def swipe():return whoosh(.25,False)*.9
def beep():
    t=T(.16);return np.sign(np.sin(2*np.pi*880*t))*np.exp(-t*4)*.22
def glitch():
    t=T(.45);sq=np.sign(np.sin(2*np.pi*(120+rng.integers(0,600,len(t))//400*40)*t));g=(np.floor(t*40)%2)
    return (sq*.3+rng.standard_normal(len(t))*.4)*g*np.exp(-t*4)*.6
def key():
    t=T(.06);return rng.standard_normal(len(t))*np.exp(-t*120)*.6+np.sin(2*np.pi*3000*t)*np.exp(-t*300)*.3
def thunk():
    t=T(.15);return np.tanh(3*np.sin(2*np.pi*np.cumsum(140+200*np.exp(-t*40))/SR)*np.exp(-t*25))*.7
# timeline
add(boom(),0.15,1.0);add(glitch(),0.15,.8)
for tt in (1.3,1.55):add(thump(),tt,.9)
add(swipe(),1.95,.7,-.3)
for tt in (2.4,2.8,3.2):add(ding(1568),tt,.55,.2);add(pop(700),tt,.6)
for tt in (4.15,8.65,10.15,15.1):add(whoosh(),tt,.9)
add(whoosh(.9),5.9,.6)
for tt in (4.45,4.55,4.65,4.75,4.85,4.95):add(thump(),tt,.35)
for tt in (4.95,5.15,5.4,5.6):add(pop(1000),tt,.6)
add(click(),6.15,.8)
for k in range(15):add(tick(),6.8+k*.03,.7)
add(boom(),7.25,1.0);add(kaching(),7.3,.7)
add(swipe(),7.5,.8,.3)
add(boom(),9.0,.9);add(thump(),9.0,.9)
for i in range(10):add(tick(),10.6+i*.06,.6,(i%5-2)/3)
for i in range(6):add(thunk(),12.05+i*.17,.8,(i%5-2)/3)
add(boom(),13.55,.9)
for tt in (13.6,13.9,14.2):add(beep(),tt,1)
add(pop(800),15.5,.7)
for tt in (15.75,15.9,16.05,16.2):add(key(),tt,.9)
add(pop(1200),16.35,.7);add(ding(1760),16.4,.35)
for tt in (16.6,16.78,16.96):add(thump(),tt,.6)
add(pop(900),17.3,.6)
mix=np.stack([L,R],1);mix=np.tanh(mix*1.1)*.9;sf.write(sys.argv[1],mix,SR);print('ok')
