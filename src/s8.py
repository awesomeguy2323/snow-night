from fx import *
import toon3d as T3, blob, child
from toon3d import Cam
N=120
cam=Cam((0,-1.25,.30),(0,0,.14),60,2)
HX,HY=905,405; HS=240
KS=.78    # child's hand scale
IND=dict(base='#4a5e86',shade='#37456a',deep='#37456a',line='#1f2740')
KSK=dict(base='#FCDDBD',shade='#EDB08E',deep='#EDB08E',line='#80412f')
def bowlmesh(inner=False):
    pr=[(.0,.0),(.026,.0),(.027,.008),(.030,.011),(.048,.026),(.060,.045),(.0655,.062),(.0670,.068)]
    if inner: pr=[(.0665,.068),(.060,.056),(.046,.034),(.02,.022),(0,.020)]
    Q=[]
    for a,b in zip(pr,pr[1:]):
        for k in range(5): Q.append((a[0]+(b[0]-a[0])*k/5,a[1]+(b[1]-a[1])*k/5))
    Q.append(pr[-1]); n=72; V=[];F=[]
    for r,z in Q:
        for j in range(n): t=2*np.pi*j/n; V.append((r*math.cos(t),r*math.sin(t),z-.036))
    for i in range(len(Q)-1):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    return np.array(V),np.array(F)
def soupdisc():
    n=72; V=[(0,0,.050-.036)]+[(.0615*math.cos(2*np.pi*j/n),.0615*math.sin(2*np.pi*j/n),.050-.036) for j in range(n)]; return np.array(V),np.array([(0,1+j,1+(j+1)%n) for j in range(n)])
POSE={'T':(22,16,18,-18)}
for k,s,fl in (('I',-3,14),('M',0,18),('R',3,22),('P',7,26)): POSE[k]=(fl,40,28,s)
def ksleeve(wr,d,L=.26,seed=0):
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,d); th=np.linspace(0,2*np.pi,48,endpoint=False); V=[]; s=np.linspace(0,1,50)
    for q in s:
        x=q*L; r=np.interp(x,[0,.01,.05,.12,.26],[.036,.040,.047,.053,.060]); rr=r*(1+.05*np.sin(th*2+x*30+seed)+.04*np.sin(x*50+np.sin(th+seed))); V.append(wr+d*x+np.outer(rr*np.cos(th),a)+np.outer(rr*np.sin(th),b))
    V=np.vstack(V); F=[]; n=48
    for i in range(len(s)-1):
        for j in range(n): p=i*n+j;q=i*n+(j+1)%n; F+=[(p,q+n,q),(p,p+n,q+n)]
    return V,np.array(F)
def cuprig(zc,tilt,yc=0.0):
    """bowl + both hands + sleeves"""
    C=np.array([-.028,yc,zc]); R=blob.rotx(-math.radians(tilt))
    tf=lambda V:np.asarray(V)@R.T+C
    objs=[]; hands=[]
    for sg,side in ((1,'L'),(-1,'R')):
        V,J=T3.hand(POSE,side); V=V*KS; Rh=T3.frame((-sg*.30,-.95,.06),(sg*.95,-.30,.10)); kn=J['middle-finger-phalanx-proximal'][0]*KS
        org=np.array([sg*.066,-.004,-.010])-Rh@kn; Vw=V@Rh.T+org; hands.append((tf(Vw),side,sg,tf(org[None])[0],R@Rh))
    b,bf=bowlmesh(); bi,bif=bowlmesh(True); sd,sf=soupdisc()
    objs=[(tf(b),bf,1),(tf(bi),bif,2),(tf(sd),sf,3)]
    ids=[]
    for k,(Vw,side,sg,org,Rw) in enumerate(hands):
        objs.append((Vw,T3.faces(side),10+k)); d=-Rw[:,0]*.15+np.array([sg*.50,.30,-.85]); Sv,Sf=ksleeve(org+Rw[:,0]*.022,d,seed=k*2); objs.append((Sv,Sf,20+k))
    return objs,tf
def cup_cel(zc,tilt,yc):
    def f(cv):
        objs,tf=cuprig(zc,tilt,yc); res,st,Z=T3.study(cam,objs,(-.45,-.35,.85),thr=.20,linethr=.0032)
        D=lambda i,c:T3.draw_hand(cv,res,[],i,c) if i in res else None
        D(2,dict(base='#5b1f1a',shade='#3a1412',deep='#3a1412')); D(3,dict(base='#D9962F',shade='#D9962F',deep='#D9962F'))
        D(1,dict(base='#B83A2C',shade='#842622',deep='#842622'))
        if 1 in res:
            sil=T3.path_of(res[1]['sil']); cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True)
            P=lambda a,h,r:tuple(cam.pr(tf(np.array([[r*math.cos(a),r*math.sin(a),h-.036]])))[0,:2])
            q=np.array([P(a,.052,.0635) for a in np.linspace(-2.6,-1.75,24)]); cv.drawPath(poly(ribbon(q,13*np.sin(np.pi*np.linspace(.03,.97,24)))),paint('#F6A58C'))
            q=np.array([P(a,.052,.0635) for a in np.linspace(-1.66,-1.5,8)]); cv.drawPath(poly(ribbon(q,11*np.sin(np.pi*np.linspace(.1,.9,8)))),paint('#F6A58C'))
            q=np.array([P(a,.0665,.0668) for a in np.linspace(-3.1,-.04,60)]); cv.drawPath(poly(ribbon(q,6)),paint('#E9B45A'))
            cv.restore()
        if 3 in res:
            c=cam.pr(tf(np.array([[0,0,.014]])))[0,:2]
            cv.save(); cv.clipPath(T3.path_of(res[3]['sil']),skia.ClipOp.kIntersect,True)
            for dx,dy,r_ in ((-60,4,14),(30,-6,20),(70,6,10),(-10,8,9)): e=ell(c[0]+dx,c[1]+dy,r_,r_*.35); cv.drawPath(poly(e),paint('#F3C364')); ink(cv,e,1.4,'#FFEAB2',closed=True,wob=0)
            cv.restore()
        for k in (0,1): D(20+k,IND); D(10+k,KSK)
        # woven flecks on the sleeves
        r=np.random.default_rng(6)
        for k in (0,1):
            if 20+k not in res: continue
            cv.save(); cv.clipPath(T3.path_of(res[20+k]['sil']),skia.ClipOp.kIntersect,True)
            b=T3.path_of(res[20+k]['sil']).getBounds()
            for yy in np.arange(b.top(),b.bottom(),50):
                for xx in np.arange(b.left(),b.right(),58): child.kasuri(cv,xx+(29 if int(yy/50)%2 else 0)+r.uniform(-4,4),yy+r.uniform(-4,4),.5*(1 if k else -1)+r.uniform(-.1,.1),5.2)
            cv.restore()
        sl=[T3.path_of(res[20+k]['sil']) for k in (0,1) if 20+k in res]; hb=[T3.path_of(res[i]['sil']) for i in (1,10,11) if i in res]
        near=lambda ps,q:any(p.contains(q[0]+dx,q[1]+dy) for p in ps for dx in (-5,0,5) for dy in (-5,0,5))
        for n_,s in enumerate(st):
            run=[near(hb,q) for q in s[::max(1,len(s)//24)]]; c='#5b2a22' if sum(run)>.35*len(run) else '#1c2238'
            ink(cv,s,3.0,c,seed=n_*7,taper=.2,wob=.3)
    return cache_img(f's8c2_cup_{zc:.3f}_{tilt:.0f}_{yc:.3f}',f)
BG=cv2.GaussianBlur(plate('fin_s8').astype(np.float32),(0,0),7.0)
#        d :  zc, tilt, yc , head dy, head rot, eyes, mouth
UP=(.094,44,-.02); LOW=(-.006,0,-.02)
def pose(d):
    if d<20:
        g=[0,0,1,2,2,1,0,0,0,0,1,2,2,1,0,0,0,0,0,0][d]   # two slow swallows
        return (.094+.0015*g,44+g*2,-.02),-6-g*1.5,3.2+g*.5,'closed','flat',0
    k=d-20
    cz=[.090,.074,.048,.022,.004,-.005,-.009,-.007,-.006]; tl=[38,28,17,8,3,0,0,0,0]
    i=min(k,8); hd=[-4,0,6,9,8,6,5,4,4][i]; hr=[2.6,1.2,-.4,-1.4,-1.6,-1.2,-1,-1,-1][i]
    ey='closed' if k<4 else 'happy'; mo='o' if k<4 else ('haa' if k<24 else 'smile')
    return (cz[i],tl[i],-.02),hd,hr,ey,mo,1
def breath(F,i):
    d=i-20
    b=LOW if d>=24 else UP
    cx,cy=(893,862) if d>=24 else (880,520)
    if d>=24:
        for dx,ph in ((-70,0),(0,1.7),(70,3.1)):
            if math.sin(i*.27+ph)>-.4: F.emit(cx+dx*.9,cy-70 if d>=24 else cy-60,36,14,.24+.14*math.sin(i*.4+ph)**2,1.0,rough=1.4,vx=.4*math.sin(i*.31+ph))
    if 25<=d<36 and False:
        F.emit(800-6*(d-25),600+2*(d-25),22,18,.40 if d<33 else .2,.8,vx=-6.0 if d<32 else -3.0,vy=-.4,rough=.8)
    F.step(2,wind=.010*math.sin(i*.09),tdiss=.984)
ST=steamcache('s8f',N//2+22,breath,seed=51,buoy=.060,eps=.45,diss=.985)
def hl_(d): return 0 if d<20 else [0,-2,-6,-9,-4,5,8,4,1,0,-1,0][min(d-20,11)]
def art(f):
    d=f//2; t=f/24
    (zc,tl,yc),hd,hr,ey,mo,ph=pose(d)
    a=BG.copy(); a=a*np.array([.80,.72,.70],np.float32)
    sn=flakes(d,60,(3,7),5.0,.15,seed=3,x0=0,x1=1500,y0=100,y1=620,sway=10,blur=2.5); 
    a=blend_screen(a,'#FFC27A',glowmap(300,60,1100,.9,1.8)*.30)
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    br=1.2*math.sin(d*.35) if d>30 else 0
    sh=hd*.35+(0 if d<24 else 4)
    cv.save(); cv.translate(0,sh+br); cv.restore(); cv.save(); cv.translate(HX,HY+hd+br*.8); cv.rotate(hr); child.head(cv,part='back',hair=hl_(d),S=HS,lw=3.0); cv.restore(); cv.save(); cv.translate(0,sh+br); child.body(cv,HX+36,HY+236,S=192,lw=3.0); cv.restore()
    hl=hl_(d)
    blink=False
    cv.save(); cv.translate(HX,HY+hd+br*.8); cv.rotate(hr); child.head(cv,ey,mo,blush=1.0 if d<24 else 1.25,hair=hl,cheek=.6 if d<20 else (.5 if mo=='smile' else 0),S=HS,lw=3.0,hide_mouth=(d<20),part='front'); cv.restore()
    cv.save(); cv.translate(0,br*.6); cv.drawImage(cup_cel(zc,tl,yc),0,0,SM); cv.restore()
    a=to_np(s)[...,:3].astype(np.float32)
    st=steam_alpha(dens(ST[d+20]),levels=((.04,.09,.24),(.14,.22,.20),(.34,.46,.18)),soft=2.8); a=over(a,st*1.0,'#FFF4E4')
    a=blend_screen(a,'#FFD59A',glowmap(420,0,1300,1.0,1.8)*.20); dark=1-glowmap(900,520,1450,.80,.8); a=a*(1-dark[...,None]*np.array([.40,.48,.40],np.float32))
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=hold(f//2,lambda:art(f//2*2))
    z=1.0+.035*ease(f/N); a=zoom(a,z,900,480)
    return finish(a,f,bloom=.20,vig=.16,grain=1.0,contrast=1.03,sat=1.05)
if __name__=='__main__': main('s8',N,frame)
