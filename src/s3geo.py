"""staging for the chopping shot: one study holds both hands, knife and the onions so nothing can overlap wrongly"""
from fx import *
import toon3d as T3, blob
from s6hand import sleeve, SL, SK
from toon3d import Cam
cam=Cam((3.06,3.25,1.40),(2.515,3.515,.912),52,2)
BZ=.8935
CUT=np.array([2.560,3.530,BZ])          # where the edge meets the onions
BLEN,BH=.1865,.0424
HEEL=np.array([CUT[0],CUT[1]-.085,BZ])  # heel of the edge, on the board
TIP=HEEL+np.array([0,BLEN,0])
def blade_outline(n=1):
    """santoku, (y along blade, z up). crisp: straight spine, sheep's-foot drop, honest edge, squared heel"""
    edge=[(0,.0004),(.03,.0),(.07,.0),(.11,.0006),(.14,.0030),(.160,.0068),(.176,.0120),(.1865,.0180)]
    spine=[(.1865,.0180),(.182,.0236),(.173,.0300),(.160,.0352),(.142,.0385),(.118,.0402),(.07,.0414),(.0,.0424)]
    return edge,spine
def blade_mesh():
    e,s=blade_outline(); E=_cr(e); S=_cr(s); o=np.vstack([E,S]); n=len(o); V=[];F=[]
    for sx in (-.0011,.0011):
        for a,b in o: V.append((HEEL[0]+sx*(0 if b<.002 else 1),HEEL[1]+a,HEEL[2]+b))
    # triangulate between edge and spine (both run heel->tip->heel): fan by matching y
    m=min(len(E),len(S)); Er=_re(E,60); Sr=_re(S[::-1],60); V=[];F=[]
    for sx in (-.0011,.0011):
        for k in range(60): V.append((HEEL[0]+sx*.2,HEEL[1]+Er[k,0],HEEL[2]+Er[k,1])); V.append((HEEL[0]+sx,HEEL[1]+Sr[k,0],HEEL[2]+Sr[k,1]))
    for side in (0,1):
        b=side*120
        for k in range(59):
            q=[(b+2*k,b+2*k+1,b+2*k+2),(b+2*k+2,b+2*k+1,b+2*k+3)]; F+=q if side else [t[::-1] for t in q]
    for k in range(59): a=2*k+1; F+=[(a,a+2,a+120),(a+2,a+122,a+120)]
    return np.array(V),np.array(F)
def _cr(p): return spline([(a*1e4,b*1e4) for a,b in p],False,8)/1e4
def _re(p,n): d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
HL=.085
def handle_mesh(part):
    """wa-handle: octagonal magnolia with a dark horn collar. part 'wood' | 'horn' | 'neck'"""
    r=dict(wood=(-.032,-.012-HL),horn=(-.012,-.032),neck=(-.0006,-.013))[part]; V=[];F=[];n=8 if part!='neck' else 12; L=12; cz=.0318
    for i in range(L+1):
        y=r[0]+(r[1]-r[0])*i/L
        if part=='neck': rx,rz=.0024,.0085
        else: k=np.interp(y,[-.012-HL,-.06,-.012],[1.10,1.0,.94]); rx,rz=.0105*k,.0132*k
        for j in range(n): t=2*np.pi*(j+.5)/n; V.append((HEEL[0]+rx*math.cos(t)*1.04,HEEL[1]+y,HEEL[2]+cz+rz*math.sin(t)*1.04))
    for i in range(L):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    for base,flip in ((0,False),(L*n,True)):
        c=len(V); V.append(tuple(np.mean(V[base:base+n],0))); F+=[((base+j,c,base+(j+1)%n) if flip else (base+(j+1)%n,c,base+j)) for j in range(n)]
    return np.array(V),np.array(F)
def rigid(V,l):
    """rocking lift about the tip"""
    th=math.radians(10.5)*l; R=blob.rotx(-th); pv=TIP+[0,-.012,0]; return (np.asarray(V)-pv)@R.T+pv+np.array([0,0,.021*l])
GRIP={'I':(56,52,30,2),'M':(72,62,40,0),'R':(76,64,42,-1),'P':(78,62,40,-3),'T':(30,10,18,2)}
RH=dict(fx=(.70,.70,-.08),bz=(.22,.05,.97),at=(.004,-.050,.030))
def right_hand(pose=None,rh=None):
    g=pose or GRIP; h=rh or RH; V,J=T3.hand(g,'R'); R=T3.frame(h['fx'],h['bz'])
    pc=(J['middle-finger-phalanx-proximal'][0]+J['middle-finger-tip'][0]+J['ring-finger-phalanx-proximal'][0]+J['ring-finger-tip'][0])/4
    org=HEEL+np.array(h['at'])-R@pc; return V@R.T+org,J,R,org
CLAW={'I':(20,82,50,2),'M':(24,86,50,0),'R':(28,86,50,-2),'P':(34,82,48,-5),'T':(14,20,20,-22)}
LH=dict(fx=(.93,.16,-.34),bz=(.34,.06,.94),at=(-.043,.012,.047))
def left_hand(pose=None,lh=None):
    g=pose or CLAW; h=lh or LH; V,J=T3.hand(g,'L'); R=T3.frame(h['fx'],h['bz']); kn=(J['index-finger-phalanx-intermediate'][0]+J['middle-finger-phalanx-intermediate'][0]+J['ring-finger-phalanx-intermediate'][0])/3
    org=CUT+np.array(h['at'])-R@kn; return V@R.T+org,J,R,org
PHI=math.radians(25); DB=np.array([-math.cos(PHI),math.sin(PHI),0.]); PB=np.array([math.sin(PHI),math.cos(PHI),0.])
_rb=.0094
STK=[(-.0290,_rb,_rb),(-.0098,_rb*1.02,_rb*1.02),(.0094,_rb,_rb),(.0286,_rb*.97,_rb*.97),(-.0194,.0260,_rb*.96),(.0000,.0262,_rb),(.0190,.0258,_rb*.95)]   # offset across the bunch, height, radius
NST=len(STK)
LEN=[.300,.345,.325,.285,.270,.330,.305]; BEND=[-.040,-.012,.022,.062,-.026,.006,.042]
def rad(k,s,leaf):
    r=STK[k][2]; L=LEN[k]; u=s/L; w=np.interp(u,[0,.35,.55,.75,.90,1.0],[1,.98,.90,.66,.36,.05])
    if leaf: L2=L*.84; u=(s-.10)/(L2-.10); w=np.interp(u,[0,.2,.5,.85,1.0],[.70,.74,.62,.30,.05])
    return r*w
def mid(k,s,leaf=False):
    """centre line of stalk k, s metres behind the knife"""
    dy,z,r=STK[k]; L=LEN[k]; t=max(0,s-.085); b=BEND[k]; sg=1 if k%2 else -1
    off=dy*(1+2.6*t)+b*(t/.24)**1.7+.0012*math.sin(s*50+k*2)*min(1,s/.04)
    if leaf: t2=max(0,s-.10); off+=sg*.034*(t2/.16)**1.5
    zz=z if z<.02 else z-(z-.0125)*min(1,max(0,(s-.10)/.09))
    if leaf: zz+=.010*(max(0,s-.10)/.16)
    return CUT*[1,1,0]+DB*s+PB*off+np.array([0,0,BZ+zz])
def s0(k,th): dy,z,r=STK[k]; return (math.sin(PHI)*(dy+r*np.cos(th))+.0015)/math.cos(PHI)
def tube(k,leaf=False,n=28,push=0.0):
    th=np.linspace(0,2*np.pi,n,endpoint=False); L=LEN[k]*(.84 if leaf else 1); a0=np.full(n,.10) if leaf else s0(k,th)-push/math.cos(PHI); V=[];F=[]; us=np.linspace(0,1,46)
    for u in us:
        for j in range(n):
            s=a0[j]+(L-a0[j])*u; r=rad(k,max(s,0),leaf); V.append(mid(k,s,leaf)+PB*r*math.cos(th[j])+np.array([0,0,r*math.sin(th[j])]))
    for i in range(len(us)-1):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    c=len(V); V.append(tuple(np.mean(V[:n],0))); F+=[((j+1)%n,j,c) for j in range(n)]
    return np.array(V),np.array(F)
def stalk_mesh(k,push=0.0): return tube(k,push=push)
def leaf_mesh(k): return tube(k,True)
