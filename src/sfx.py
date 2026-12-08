import numpy as np,subprocess,soundfile as sf,math
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve,resample_poly
SR=48000; D='samples/freesound/'; FPS=24; TOTAL=1076/24; L=int((TOTAL+.2)*SR)
_l={}
def load(i):
    if i not in _l:
        o=subprocess.run(['ffmpeg','-v','error','-i',f'{D}{i}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout; _l[i]=np.frombuffer(o,np.float32).reshape(-1,2).astype(float)
    return _l[i]
def cut(i,a,b,fi=.004,fo=.04,rate=1.0):
    x=load(i)[int(a*SR):int(b*SR)].copy()
    if rate!=1:
        n=int(len(x)/rate); p=np.linspace(0,len(x)-1,n); x=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in (0,1)],1)
    f=min(int(fi*SR),len(x)//3); x[:f]*=np.linspace(0,1,f)[:,None]; f=min(int(fo*SR),len(x)//2); x[-f:]*=(np.cos(np.linspace(0,np.pi,f))*.5+.5)[:,None]; return x
def flt(x,kind,fc,o=2): return sosfilt(butter(o,fc,kind,fs=SR,output='sos'),x,axis=0)
db=lambda v:10**(v/20)
OUT=np.zeros((L,2)); SEND=np.zeros((L,2))
def put(x,t,g_db,pan=0,send=.0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),L-i)
    if n<=0: return
    y=x[:n]*db(g_db)*np.array([math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)])*1.414; OUT[i:i+n]+=y; SEND[i:i+n]+=y*send
def norm(x,peak=1.0): return x/np.abs(x).max()*peak
def rmsn(x,v=-20): return x*db(v)/np.sqrt((x**2).mean())
def bed(i,a,b,env,v,filt=None,send=0,knee=4.0):
    """loop [a,b] of a field recording under an envelope [(t,dB)]"""
    src=load(i)[int(a*SR):int(b*SR)].copy()
    if filt: src=filt(src)
    q=np.sqrt((src**2).mean())*knee; src=np.tanh(src/q)*q; src=flt(src,'low',7500 if knee<4 else 12000); src=rmsn(src,v); xf=int(.8*SR); n=len(src); y=np.zeros((L+n,2)); p=0; w=np.sqrt(np.linspace(0,1,xf))[:,None]
    while p<L:
        s=src.copy(); 
        if p>0: s[:xf]*=w
        s[-xf:]*=w[::-1]; y[p:p+n]+=s; p+=n-xf
    t=np.arange(L)/SR; e=np.interp(t,[q[0] for q in env],[q[1] for q in env]); y=y[:L]*(10**(e/20))[:,None]; OUT[:]+=y; SEND[:]+=y*send
F=lambda f:f/FPS
S=dict(s1=0,s2=132,s3=240,s4=330,s5=450,s6=546,s7=702,s8=798,s9=918)
t2,t3,t4,t5,t6,t7,t8,t9=[F(S[k]) for k in ('s2','s3','s4','s5','s6','s7','s8','s9')]
X=-90
# ---- air: snow night outside, then the same wind heard through old walls
bed(370266,60,140,[(0,-60),(1.2,0),(t2-.02,0),(t2+.04,-20),(t3,-30),(TOTAL-3,-30),(TOTAL-.2,-60)],-33,lambda x:flt(flt(x,'high',90),'low',5200))
bed(845502,20,110,[(0,-60),(1.0,0),(t2-.02,0),(t2+.04,-9),(t3,-13),(t9,-10),(TOTAL-.6,-12),(TOTAL,-60)],-35,lambda x:flt(x,'high',55))
# ---- stove fire
bed(563766,3,48,[(0,X),(t2-.03,-50),(t2+.01,-4),(t3-.05,-5),(t3+.05,-13),(t4,-9),(t5-.04,-9),(t5+.08,4),(t6-.04,3),(t6+.08,-14),(t8,-14),(t9-.05,-12),(t9+.1,-5),(TOTAL-1.2,-5),(TOTAL,-60)],-36,lambda x:flt(flt(x,'high',120),'low',8500),.10,knee=2.4)
bed(532191,5,55,[(0,X),(t5-.04,X),(t5+.1,0),(t6-.05,0),(t6+.05,X),(t9,X),(t9+.2,-12),(TOTAL-1,-12),(TOTAL,-60)],-35,lambda x:flt(flt(np.clip(x,-.5,.5),'high',100),'low',5200),.08,knee=1.6)
# ---- the pot
bed(730089,2,32,[(0,X),(t2,X),(t2+.2,-20),(t4-.04,-20),(t4+.06,-1),(t5-.05,-1),(t5+.05,-11),(t6,-11),(t6+.80,-9),(t6+1.1,-1),(t6+2.2,-2),(t7-.05,-3),(t7+.1,-4),(t8-.05,-6),(t8+.05,-22),(t9,-24),(t9+.3,-17),(TOTAL-1,-18),(TOTAL,-60)],-34,lambda x:flt(np.clip(x,-.35,.35),'high',90),.10,knee=1.9)
bed(862444,30,150,[(0,X),(t4-.04,X),(t4+.06,-4),(t5-.05,-4),(t5+.05,-16),(t6+.85,-14),(t6+1.1,-6),(t7,-9),(t8,-12),(t8+.05,X),(TOTAL,X)],-36,lambda x:flt(flt(np.clip(x,-.4,.4),'high',140),'low',4200),.1,knee=1.9)
# ---- knife on the board: real cuts through leaves into wood
TK=[(760374,2.505,2.95,.085),(760374,4.70,5.15,.095),(760374,8.43,8.86,.10),(760374,9.55,9.98,.10)]; WD=[(481875,.665,.95),(481875,1.365,1.65),(481875,2.895,3.18),(481875,4.375,4.65)]
R=np.random.default_rng(5)
def chop(t,g,far=False):
    k=R.integers(len(TK)); i,a,b,lead=TK[k]; x=norm(cut(i,a,b,.006,.12,rate=R.uniform(.97,1.05)))*.8; j=int(np.argmax(np.abs(x).max(1))); w=norm(cut(*WD[R.integers(4)],.002,.10,rate=R.uniform(1.0,1.10)))*.75; jw=int(np.argmax(np.abs(w).max(1)))
    if far: x=flt(x,'low',2600); w=flt(w,'low',2200)
    put(flt(x,'high',110),t-j/SR,g-3,-.1 if not far else .0,.10 if not far else .35); put(flt(w,'high',90),t-jw/SR,g-2,-.08,.12 if not far else .35)
for k in range(11): chop(F(S['s2']+10*k+6),-31+R.normal(0,.8),True)
for k in range(9): chop(F(S['s3']+8+10*k),-14.5+R.normal(0,.8)+(0 if k<8 else -2))
# ---- egg
e=norm(cut(118608,.43,.75,.003,.1)); put(flt(e,'high',160),F(S['s4']+10)-.02,-23,.05,.12)
e=norm(cut(336614,3.55,3.85,.004,.08)); put(flt(e,'high',200),F(S['s4']+16)-.02,-19,.05,.12)
p=norm(cut(683102,.04,.5,.002,.2,rate=.62)); put(p,F(S['s4']+26)-.05,-17,0,.10); p=norm(cut(683102,.04,.4,.002,.2,rate=.85)); put(p,F(S['s4']+28)-.03,-27,.1,.10)
w=load(398773); 
m=np.abs(w).max(1); on=int(np.argmax(m)); s=w[max(0,on-int(.05*SR)):on+int(.5*SR)].copy(); s[-int(.3*SR):]*=np.linspace(1,0,int(.3*SR))[:,None]; s[:400]*=np.linspace(0,1,400)[:,None]; put(flt(norm(s),'low',3800),F(S['s4']+26)-.04,-25,0,.1)
# ---- lid dancing on the boil
OK=[(776175,13.46,13.62),(776175,9.17,9.33),(776175,5.75,5.91),(776175,4.395,4.54),(776175,13.345,13.47),(776175,13.16,13.32)]
def lidpose(d):
    if d<10: return ([0]*9+[.003])[d]
    return [.010,0,.006,0,0,.013,.004,0,.008,0,0,0][(d-10)%12]
for d in range(1,48):
    if lidpose(d)==0 and lidpose(d-1)>0:
        g=-27+min(4,lidpose(d-1)*300)+R.normal(0,1); x=norm(cut(*OK[R.integers(len(OK))],.003,.06,rate=R.uniform(.78,.90))); put(flt(x,'high',180),F(S['s5']+2*d),g,-.35,.18)
# ---- the cat, waking
c=norm(cut(668825,.02,.84,.01,.06,rate=1.12)); put(flt(c,'high',140),F(S['s5']+50),-29,.15,.22)
# ---- lid off; the breath of the pot
x=norm(cut(390538,15.38,16.0,.004,.2,rate=.86)); put(x,F(S['s6']+17),-22,0,.22)
h=load(635745)[int(120*SR):int(124*SR)].copy(); h=flt(flt(rmsn(h,-20),'high',700),'low',7500); n=int(2.3*SR); h=h[:n]; t=np.arange(n)/SR; h*=(np.clip(t/.22,0,1)**1.5*np.exp(-np.clip(t-.3,0,9)*2.0))[:,None]; put(h,F(S['s6']+20),-13.5,0,.25)
# ---- pinch of onion
for k,(a,b) in enumerate(((1.76,2.0),(1.88,2.12),(2.0,2.3),(2.09,2.35),(3.0,3.2))):
    x=norm(cut(775015,a,b,.01,.10,rate=1.15)); put(flt(flt(x,'high',900),'low',8000),F(S['s6']+88+k*7),-35+R.normal(0,1),.1,.1)
for k in range(7): x=norm(cut(683102,.04,.2,.002,.1,rate=R.uniform(1.4,1.9))); put(x,F(S['s6']+90+k*5+R.integers(0,3)),-39+R.normal(0,1.5),R.uniform(-.3,.1),.1)
# ---- noodles drawn from the broth
s=load(398773)[int(2.0*SR):int(3.5*SR)].copy(); s=norm(s); n=len(s); s*=(np.clip(np.arange(n)/(.15*SR),0,1)*np.clip((n-np.arange(n))/(.7*SR),0,1))[:,None]; put(flt(flt(s,'high',150),'low',5200),F(S['s7']+7),-22,0,.12)
for d0 in (9,12,17,25,34): x=norm(cut(683102,.04,.35,.002,.15,rate=R.uniform(1.15,1.5))); put(x,F(S['s7']+2*(d0+8)),-32,R.uniform(-.2,.2),.14)
# ---- sip, swallow, sigh
x=norm(cut(447388,2.22,3.02,.06,.15,rate=1.04)); put(flt(flt(x,'high',350),'low',6500),F(S['s8']+3),-28,0,.10)
x=norm(cut(447388,3.55,4.25,.06,.12,rate=1.08)); put(flt(flt(x,'high',350),'low',6000),F(S['s8']+19),-30,0,.10)
x=norm(cut(528182,.26,.50,.01,.06,rate=1.2)); put(flt(x,'high',120),F(S['s8']+40)-.1,-27,0,.10)
x=norm(cut(528182,.77,1.75,.02,.4,rate=1.22)); put(flt(flt(x,'high',260),'low',6000),F(S['s8']+49),-24,-.05,.18)
# ---- home
x=norm(cut(528894,0,1.2,.01,.3)); 
on=int(np.argmax(np.abs(load(528894)).max(1)))/SR; x=norm(cut(528894,max(0,on-.06),on+.5,.01,.25,rate=1.1)); put(flt(x,'high',120),F(S['s9']+60),-33,.35,.25)
# small wooden room
r=np.random.default_rng(2); n=int(.9*SR); tt=np.arange(n)/SR; ir=np.stack([sosfilt(butter(2,[160,5200],'band',fs=SR,output='sos'),r.normal(0,1,n))*np.exp(-tt*9.5) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0)); OUT+=np.stack([fftconvolve(SEND[:,c],ir[:,c])[:L] for c in (0,1)],1)*.8
sf.write('audio/sfx.wav',OUT,SR,subtype='FLOAT')
mus,_=sf.read('audio/music.wav'); mus=mus[:L]; 
tl=np.arange(L)/SR
# the score steps in softly and opens with the pot
e=np.interp(tl,[0,5.5,9,13,18,22.5,24.9,33,38,43,TOTAL-1.3,TOTAL],[-1,-1,-1.5,-2.5,-2.5,-2,0,-1,-.5,0,-2,-40]); mus=mus*(10**(e/20))[:,None]
MG=db(-5.0)
mix=mus*MG+OUT*2.0
pk=np.abs(mix).max(); print('peak',pk,'sfx peak',np.abs(OUT).max(),'music peak',np.abs(mus*MG).max())
# gentle look-ahead limiting to -1.2 dBTP at about -18.5 LUFS
from scipy.ndimage import minimum_filter1d,gaussian_filter1d
y=sosfilt(butter(2,36,'high',fs=SR,output='sos'),mix,axis=0)*db(3.2); up=np.abs(resample_poly(y,4,1,axis=0)).max(1); n=len(y); tp=up[:n*4].reshape(n,4).max(1); g=np.minimum(1,db(-1.6)/np.maximum(tp,1e-9)); g=minimum_filter1d(g,int(.006*SR)); g=gaussian_filter1d(g,int(.0025*SR)); g=np.minimum(g,1); y=y*g[:,None]
f=int(.25*SR); y[-f:]*=np.linspace(1,0,f)[:,None]; y[:int(.05*SR)]*=np.linspace(0,1,int(.05*SR))[:,None]
y=y[:int(round(TOTAL*SR))]
sf.write('audio/mix.wav',y,SR,subtype='PCM_24')
for k in range(0,45,3): print(k,'sfx',round(20*np.log10(np.sqrt((OUT[k*SR:(k+3)*SR]**2).mean())*2.0+1e-9),1),'mus',round(20*np.log10(np.sqrt((mus[k*SR:(k+3)*SR]**2).mean())*MG+1e-9),1))
