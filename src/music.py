import numpy as np,soundfile as sf,glob,re,math,os
os.makedirs('audio',exist_ok=True)
from scipy.ndimage import map_coordinates
from scipy.signal import fftconvolve,butter,sosfilt,sosfiltfilt
SR=48000; D='samples/'
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11,'Bb':10,'Eb':3,'Ab':8}
def nm(s): m=re.match(r'([A-G][#b]?)(-?\d)',s); return NN[m[1]]+12*(int(m[2])+1)
def bank(pat,rx,off=0):
    b={}
    for f in sorted(glob.glob(pat)):
        m=re.search(rx,f); 
        if m: b.setdefault(NN[m[1]]+12*(int(m[2])+1)+off,f)
    return b
B=dict(p3=bank(D+'SalamanderGrandPiano/Samples/*v3.flac',r'/([A-G]#?)(\d)v3'),p5=bank(D+'SalamanderGrandPiano/Samples/*v5.flac',r'/([A-G]#?)(\d)v5'),p7=bank(D+'SalamanderGrandPiano/Samples/*v7.flac',r'/([A-G]#?)(\d)v7'),p9=bank(D+'SalamanderGrandPiano/Samples/*v9.flac',r'/([A-G]#?)(\d)v9'),
 vln=bank(D+'VSCO-2-CE/Strings/Violin Section/susVib/*_v1.wav',r'susVib_([A-G]#?)(\d)_',12),vla=bank(D+'VSCO-2-CE/Strings/Viola Section/susvib/*_v1_1.wav',r'susvib_([A-G]#?)(\d)_',12),vc=bank(D+'VSCO-2-CE/Strings/Cello Section/susvib/*_v1_1.wav',r'susvib_([A-G]#?)(\d)_',12),cb=bank(D+'VSCO-2-CE/Strings/Solo Contrabass/SusVib/*_v1_rr1.wav',r'SusVib_([A-G]#?)(\d)_',12),
 fl=bank(D+'VSCO-2-CE/Woodwinds/Flute/susvib/*_v1_1.wav',r'susvib_([A-G]#?)(\d)_',12),cl=bank(D+'VSCO-2-CE/Woodwinds/Clarinet/susLong/*_v1_*.wav',r'susLong_([A-G]#?)(\d)_',12),hp=bank(D+'VSCO-2-CE/Strings/Harp/*_m*.wav',r'KSHarp_([A-G]#?)(\d)_',0),gl=bank(D+'VSCO-2-CE/Percussion/Glock/*.wav',r'medium_([A-G]#?)(\d)',12))
_c={}
def samp(f):
    if f not in _c:
        x,sr=sf.read(f); x=np.atleast_2d(x.T).T if x.ndim>1 else np.c_[x,x]
        m=np.abs(x).max(1); pk=m.max(); i0=max(0,int(np.argmax(m>pk*.02))-int(.004*sr)); x=x[i0:]; a=np.abs(x).max(1); w=int(.02*sr)
        ref=np.sqrt((x[int(.25*sr):int(1.5*sr)]**2).mean())
        _c[f]=(x,sr,ref)
    return _c[f]
def note(inst,midi,dur,rel=.3,att=0.0,start=0.0):
    b=B[inst]; k=min(b,key=lambda q:abs(q-midi)); x,sr,ref=samp(b[k]); r=2**((midi-k)/12)*sr/SR
    n=int((dur+rel)*SR); pos=start*sr+np.arange(n)*r; pos=pos[pos<len(x)-2]
    y=np.stack([map_coordinates(x[:,c],[pos],order=3,mode='nearest') for c in (0,1)],1); n=len(y); env=np.ones(n); nr=int(rel*SR); nd=min(n,int(dur*SR))
    if nd<n: env[nd:]=np.exp(-np.arange(n-nd)/(nr/5.0))
    if att>0: na=min(n,int(att*SR)); env[:na]*=.5-.5*np.cos(np.pi*np.arange(na)/na)
    f=min(n,int(.01*SR)); env[-f:]*=np.linspace(1,0,f)
    return y*env[:,None],ref
L=int(47*SR)
TR={}
def put(trk,t,y,g,pan=0.0):
    b=TR.setdefault(trk,np.zeros((L,2))); i=int(t*SR)
    if i<0: y=y[-i:]; i=0
    n=min(len(y),L-i)
    if n<=0: return
    b[i:i+n]+=y[:n]*g*np.array([math.cos((pan+1)*math.pi/4),math.sin((pan+1)*math.pi/4)])*1.414
R=np.random.default_rng(12)
# ---------------- tempo map: 3/4, quarter = 84, breathing at the end ----------------
T0=5.62; BAR=2.143
bars=[BAR]*18; bars[8]=BAR*1.06; bars[15]=BAR*1.02; bars[16]=BAR*1.10; bars[17]=BAR*1.3
start=np.r_[0,np.cumsum(bars)]+T0
# land the theme (bar 10) as the steam opens, 24.95 s
shift=24.95-start[9]; 
def tm(bar,beat): return start[bar-1]+bars[bar-1]*beat/3+ (shift*min(1,(bar-1)/9) if bar<=9 else shift)
def piano(bar,beat,n,vel,dur,hum=.010):
    m=nm(n) if isinstance(n,str) else n; lay='p3' if vel<42 else 'p5' if vel<56 else 'p7' if vel<70 else 'p9'
    y,ref=note(lay,m,dur,.35); g=(vel/64)**1.6*.085/({'p3':.030,'p5':.045,'p7':.065,'p9':.09}[lay])
    put('piano',tm(bar,beat)+R.normal(0,hum),y,g*.62,pan=(m-64)/64*.5)
def arp(bar,notes,vel=40,pat=None):
    """left hand: broken chord in quavers, pedal to the bar line"""
    bl=bars[bar-1]
    for i,n in enumerate(notes):
        if n is None: continue
        b=i*.5; v=vel*(1.12 if i==0 else .92 if i%2 else .98)+R.normal(0,1.6); piano(bar,b,n,v,max(.5,bl*(1-b/3)+.15))
def mel(bar,seq,vel=54,oct=0):
    b=0
    for n,d in seq:
        if n: piano(bar,b,nm(n)+12*oct,vel+R.normal(0,2)+ (3 if b==0 else 0),d*bars[bar-1]/3+.5,hum=.012)
        b+=d
# left hand
LH={1:['F2','C3','G3','A3','C4','A3'],2:['F2','C3','G3','A3','C4','G3'],3:['Bb1','F2','D3','F3','A3','F3'],4:['A1','F2','C3','F3','A3','C4'],5:['D2','A2','F3','A3','C4','A3'],6:['A1','E2','C3','G3','C4','G3'],7:['Bb1','F2','D3',None,'F3',None],8:['G1','D2','Bb2',None,'F3',None],9:['C2','G2','C3','F3','G3','Bb3'],
10:['F1','C3','F3','A3','C4','A3'],11:['E2','C3','G3','C4','E4','C4'],12:['D2','A2','F3','A3','C4','A3'],13:['Bb1','F2','D3','F3','A3','C4'],14:['A1','F2','C3','F3','A3','F3'],15:['G1','D2','Bb2','F3','C3','E3'],16:['D2','A2','F3','Bb1','F3','A3'],17:['C2','G2','Bb2','F3','C3','E3'],18:['F1','C2','A2','C3','G3','A3']}
for b,n in LH.items():
    v={1:34,2:36,3:38,4:38,5:38,6:37,7:33,8:34,9:42}.get(b,{10:50,11:48,12:48,13:48,14:44,15:43,16:40,17:38,18:34}.get(b,44)); arp(b,n,v)
# right hand, hesitant at first
mel(1,[(None,2),('C5',.5),('D5',.5)],44); mel(2,[('F5',2),('C5',.5),('D5',.5)],46); mel(3,[('A4',1.5),('C5',.5),('D5',1)],46); mel(4,[('C5',2),('A4',.5),('C5',.5)],45)
mel(5,[('F5',1.5),('E5',.5),('D5',1)],47); mel(6,[('E5',1),('C5',1),('G4',1)],44); mel(9,[('G4',.5),('C5',.5),('D5',.5),('F5',.5),('G5',.5),('C6',.5)],50)
TH={10:[('C5',1.5),('D5',.5),('F5',1)],11:[('G5',1.5),('F5',.5),('E5',1)],12:[('F5',1.5),('E5',.5),('C5',1)],13:[('D5',2),('F5',.5),('G5',.5)],14:[('A5',1.5),('G5',.5),('F5',1)],15:[('G5',1),('F5',.5),('D5',.5),('E5',1)],16:[('F5',2),('C5',.5),('D5',.5)],17:[('F5',1),('D5',.5),('F5',.5),('G5',1)],18:[('A5',3)]}
for b,s in TH.items(): mel(b,s,{10:56,11:56,12:54,13:54,14:54,15:52,16:47,17:45,18:42}[b])
for b,ns in {10:['A4'],11:['C5'],12:['A4'],13:['A4'],14:['C5'],16:['A4'],18:['F5']}.items():
    for n in ns: piano(b,0,n,38,2.0)
for i,n in enumerate(['F4','C5','G5','C6','F6']): piano(18,1.0+i*.42,n,32-i,3.5)
# clarinet: the cat's little tune
def wind(inst,trk,bar,seq,g,att=.03,leg=.06,pan=0,vib=0):
    b=0
    for n,d in seq:
        if n:
            du=d*bars[bar-1]/3; y,ref=note(inst,nm(n),du+leg,.16,att,start=.0); put(trk,tm(bar,b)-.03+R.normal(0,.006),y,g*.055/ref,pan)
        b+=d
wind('cl','clar',7,[('D4',.5),('F4',.5),('A4',.5),('C5',.5),('D5',1)],.50,pan=-.2); wind('cl','clar',8,[('Bb4',1),('D5',.5),('C5',.5),('A4',.9)],.50,pan=-.2)
# flute sings the theme over the opened pot, returns at the close
for b in (10,11,12,13): wind('fl','flute',b,TH[b],.62,att=.04,leg=.05,pan=.18)
wind('fl','flute',16,[('F5',2),('C5',.5),('D5',.5)],.34,att=.06,pan=.18); wind('fl','flute',17,[('F5',1),('D5',.5),('F5',.5),('G5',1)],.32,att=.05,pan=.18); wind('fl','flute',18,[('A5',2.6)],.26,att=.08,pan=.18)
# strings
def pad(inst,bar,ns,beats=3,beat0=0,g=.5,att=.45,pan=0):
    for n in ns:
        du=beats*bars[bar-1]/3; y,ref=note(inst,nm(n),du+.25,.55,att,start=.12); put('str',tm(bar,beat0)-.16,y,g*.030/ref,pan)
VO={10:('F2','C4 A3','F4 C5'),11:('E2','C4 G3','E4 C5'),12:('D2','C4 A3','F4 A4'),13:('Bb1','D4 A3','F4 A4'),14:('A1','C4 F3','F4 C5'),15:('G1','Bb3 F3','D4 Bb4'),16:('D2','C4 A3','F4 A4'),17:('C2','Bb3 G3','D4 G4'),18:('F1','C4 A3','F4 C5')}
gain={10:.95,11:.95,12:.9,13:.9,14:.8,15:.8,16:.62,17:.60,18:.55}
pad('vc',7,['Bb2'],g=.30); pad('vc',8,['G2'],g=.34)
pad('vla',9,['G3','Bb3'],g=.55,att=1.1); pad('vln',9,['F4','C5'],g=.50,att=1.5); pad('vc',9,['C3'],g=.6,att=.9)
for b,(bs,al,vi) in VO.items():
    g=gain[b]; bt=3.6 if b==18 else 3
    pad('vc',b,[bs] if nm(bs)>=36 else [bs[:-1]+str(int(bs[-1])+1)],bt,g=g*1.0,pan=.25); pad('cb',b,[bs],bt,g=g*.26,pan=.3) if nm(bs)<=45 else None
    pad('vla',b,al.split(),bt,g=g*.62,pan=.15); pad('vln',b,vi.split(),bt,g=g*.60,pan=-.25)
# harp and bells
def harp(bar,beat,ns,g=.5,sp=.055):
    for i,n in enumerate(ns):
        y,ref=note('hp',nm(n),2.5,.8); put('harp',tm(bar,beat)+i*sp,y,g*.05/max(ref,.01)*(.8+.06*i),-.3)
harp(9,1.6,['C4','F4','G4','Bb4','C5','F5','G5','C6'],.36,.085); harp(10,0,['F3','C4','F4','A4','C5','F5'],.42); harp(12,0,['D4','F4','A4','C5'],.28); harp(14,0,['A3','C4','F4','A4','C5'],.32); harp(16,0,['D4','F4','A4'],.22); harp(18,0,['F3','C4','G4','A4','C5','F5'],.30,.11)
for b,bt,n,g in ((10,0,'C6',.22),(14,0,'A5',.16),(18,2.0,'C6',.12),(18,2.5,'F6',.10)):
    y,ref=note('gl',nm(n)+0,2.5,.8); put('bell',tm(b,bt),y,g*.10/max(ref,.004)*.3,.35)
# ---------------- the room it was recorded in ----------------
def hall(sec=2.6,seed=3,lp=5200):
    r=np.random.default_rng(seed); n=int(sec*SR); t=np.arange(n)/SR; out=np.zeros((n,2))
    for c in (0,1):
        for lo,hi,rt in ((80,400,2.1),(400,1500,1.9),(1500,4000,1.35),(4000,9000,.8)):
            w=r.normal(0,1,n); s=butter(2,[lo,hi],'band',fs=SR,output='sos'); out[:,c]+=sosfilt(s,w)*np.exp(-6.9*t/rt)
        for k in range(14): d=int(r.uniform(.008,.075)*SR); out[d,c]+=r.choice([-1,1])*18*math.exp(-d/SR*26)
    out*=np.clip(t/.012,0,1)[:,None]; return out/np.sqrt((out**2).sum(0))
IR=hall()
def wet(x,m): 
    if not m: return x
    y=np.stack([fftconvolve(x[:,c],IR[:,c])[:len(x)] for c in (0,1)],1); return x+y*m
def shelf(x,fc,db):
    s=butter(1,fc,'low',fs=SR,output='sos'); lo=sosfilt(s,x,axis=0); return lo+(x-lo)*10**(db/20)
def hp_(x,fc): return sosfilt(butter(2,fc,'high',fs=SR,output='sos'),x,axis=0)
mix=np.zeros((L,2))
mix+=wet(shelf(hp_(TR['piano'],35),4200,-3.5),.42)*1.0
mix+=wet(hp_(hp_(TR['str'],58),40),.55)*.92; mix+=wet(shelf(TR['flute'],5000,-2),.60)*1.75; mix+=wet(TR['clar'],.5)*1.5; mix+=wet(TR['harp'],.55)*.5; mix+=wet(TR['bell'],.8)*1.6
print({k:round(float(np.abs(v).max()),3) for k,v in TR.items()},'mix',np.abs(mix).max())
mix/=np.abs(mix).max()*1.25
sf.write('audio/music.wav',mix,SR,subtype='FLOAT'); print('bars',[round(tm(b,0),2) for b in range(1,19)])
for k in range(0,46,3): s=mix[k*SR:(k+3)*SR]; print(k,round(20*np.log10(np.sqrt((s**2).mean())+1e-9),1),end=' | ')
print()
for k,g in (('piano',1),('str',.92),('flute',.62),('clar',.8),('harp',.34),('bell',.8)):
    x=TR[k]*g; print(k,[round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9),1) for a,b in ((6,10),(18.5,22.5),(25,33),(38,44))])
