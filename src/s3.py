from fx import *
import toon3d as T3, blob
from s6hand import sleeve, SL, SK
from s3geo import *
import s3geo as G
from s3geo import _cr
N=90
KX=CUT[0]
LIFT=[0,.55,1.0,.96,.40]; FIRST=4
def lift(d):
    k=d-FIRST
    if k<0: return [.96,1.0,.96,.40][d] if d<4 else 0
    n=k//5
    if n>=8 and k%5>0: return .30 if k%5==1 else .42
    return LIFT[k%5]
def pushed(d):
    """while the knife is up the other hand feeds the next slice out past it"""
    k=d-FIRST
    if k<0: return .0062
    n=k//5
    return 0.0 if n>=8 else [0,0,.0032,.0062,.0062][k%5]
GRN=dict(skin='#6FAE45',skin2='#4C8A38',deep='#356b2b',l1='#C4E38C',l2='#E9F4C0',l3='#A9D46A',line='#28501f',core='#7DB04A')
INK='#4f2c24'
def face(cv,E,lw=2.4):
    """concentric leaves of a cut spring onion; E(r) -> polyline of the ring at radius fraction r"""
    Shape(E(1.0),raw=True).fill(cv,GRN['skin']); Shape(E(.86),raw=True).fill(cv,GRN['l1']); Shape(E(.66),raw=True).fill(cv,GRN['l3']); Shape(E(.60),raw=True).fill(cv,GRN['l2']); Shape(E(.38),raw=True).fill(cv,GRN['l3']); Shape(E(.31),raw=True).fill(cv,GRN['l1']); Shape(E(.15),raw=True).fill(cv,GRN['deep'])
    for r,w,c in ((1.0,lw,GRN['line']),(.86,lw*.5,'#5d9440'),(.63,lw*.55,'#6b9f48'),(.34,lw*.5,'#6b9f48'),(.15,lw*.45,GRN['line'])): ink(cv,resample(E(r),2.5,True),w,c,closed=True,wob=.3,seed=int(r*50))
    q=E(.92); k=len(q); s=q[int(k*.56):int(k*.74)]
    if len(s)>4: cv.drawPath(poly(ribbon(s,lw*1.3*np.sin(np.pi*np.linspace(.05,.95,len(s))))),paint('#FFFFFF',.95))
def ringfn(c,rx,ry,rot,jit,seed):
    t=np.linspace(0,2*math.pi,56,endpoint=False); n1=noise1(56,9,seed,True)*jit
    def E(r):
        x=rx*r*(1+n1)*np.cos(t); y=ry*r*(1+n1)*np.sin(t); ca,sa=math.cos(rot),math.sin(rot); return np.c_[c[0]+x*ca-y*sa,c[1]+x*sa+y*ca]
    return E
def slice_(cv,x,y,R,k,thick,rot,seed,shadow=True):
    """one slice. k = how much of its face we see (0.36 flat .. 0.95 on edge)"""
    h=thick*math.sqrt(max(0,1-k*k)); ext=np.array([-math.sin(rot),math.cos(rot)])*h
    E=ringfn((x,y),R,R*k,rot,.035,seed); Eb=E(1.0)+ext
    hull=cv2.convexHull(np.vstack([E(1.0),Eb]).astype(np.float32))[:,0,:].astype(float); b=Shape(resample(hull,3,True),raw=True)
    if shadow: cv.drawPath(poly(ell(x-9+ext[0],y+ext[1]+R*k*.40,R*1.12,max(6,R*k*.9))),paint('#5a2a18',.42,blend='Multiply'))
    b.fill(cv,GRN['skin']); b.shade(cv,R*.5,-3,GRN['skin2'])
    for q in (-.62,-.25,.2,.58):
        a=np.array([x+R*q,y+R*k*math.sqrt(1-q*q)]); ink(cv,np.array([a,a+ext*.5,a+ext]),1.4,GRN['deep'],wob=0,taper=.2,a=.7)
    ink(cv,b.p,2.6,GRN['line'],closed=True,seed=seed); face(cv,E,2.2)
# ------------------ the drawing: hands, knife, onions ------------------
def stalk_art(cv,k,clip,leaf=False):
    """one spring onion, pale at the cut and deep green at the tip, painted inside its visible outline"""
    top=STK[k][1]>.02; L=LEN[k]*(.84 if leaf else 1); ss=np.linspace(.10 if leaf else max(0,float(s0(k,0.0))),L*.998,80)
    line3=lambda a,q=1.0:np.array([mid(k,s,leaf)+PB*rad(k,s,leaf)*q*math.cos(a)+np.array([0,0,rad(k,s,leaf)*q*math.sin(a)]) for s in ss])
    pr=lambda a,q=1.0:cam.pr(line3(a,q))[:,:2]
    cv.save(); cv.clipPath(clip,skia.ClipOp.kIntersect,True)
    c0=cam.pr((mid(k,0.0))[None])[0,:2]; c1=cam.pr(mid(k,LEN[k])[None])[0,:2]; cs=('#DDECB2','#B2D97C','#86BF55','#5A9C42','#3F8038') if top else ('#CFE3A2','#9FCD6C','#74B04A','#4D8E3C','#377333')
    cv.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*c0.tolist()),skia.Point(*c1.tolist())],[col(x) for x in cs],[0,.16,.36,.68,1])))
    cv.drawPath(poly(np.vstack([pr(math.radians(178)),pr(math.radians(122))[::-1]])),paint('#3A7A34',.50)); cv.drawPath(poly(np.vstack([pr(math.radians(-70)),pr(math.radians(-4))[::-1]])),paint('#3A7A34',.50))
    for a,w,al in ((86,1.8,.40),(104,1.4,.30),(30,1.5,.35)): ink(cv,pr(math.radians(a)),w,'#E2F2B4',a=al,wob=.3,taper=.35,seed=k*3+int(a))
    gl=pr(math.radians(58)); w=np.hypot(*(pr(math.radians(66))-pr(math.radians(50))).T)
    for i,j in ((3,16),(19,30),(34,56)) if not leaf else ((6,24),(30,44)): cv.drawPath(poly(ribbon(gl[i:j],w[i:j]*np.sin(np.pi*np.linspace(.04,.96,j-i))**.5)),paint('#F6FCDC',.85))
    cv.restore()
def cut_face(cv,k,clip,push=0.0):
    th=np.linspace(0,2*np.pi,48,endpoint=False); s=s0(k,th)-push/math.cos(PHI); r=STK[k][2]; rg3=np.array([mid(k,max(0,a))*[0,0,1]+(CUT*[1,1,0]+DB*a+PB*(STK[k][0]+r*math.cos(t_)))+np.array([0,0,r*math.sin(t_)]) for a,t_ in zip(s,th)]); ring=cam.pr(rg3)[:,:2]; c=ring.mean(0)
    cv.save(); cv.clipPath(clip,skia.ClipOp.kIntersect,True); face(cv,lambda q:c+(ring-c)*q,2.2); cv.restore()
def blade_art(cv,clip,l):
    """forged steel: dark hammered flank, wavering temper line, ground bevel and one clean light"""
    P=lambda y,z:tuple(cam.pr(rigid(np.array([[HEEL[0]+.0011*(0.2+.8*min(1,z/.03)),HEEL[1]+y,HEEL[2]+z]]),l))[0,:2])
    e,s=blade_outline(); E=_cr(e); S=_cr(s)
    cv.save(); cv.clipPath(clip,skia.ClipOp.kIntersect,True)
    a,b=P(0,.02),P(.18,.02); p=skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(*a),skia.Point(*b)],[col(x) for x in ('#8C99A6','#A5B3BE','#BFCAD1')],[0,.55,1])); cv.drawPaint(p)
    sp=lambda y:np.interp(y,S[::-1][:,0],S[::-1][:,1]); ed=lambda y:np.interp(y,E[:,0],E[:,1])
    ys=np.linspace(-.004,.1865,90)
    # the flat near the spine is left dark from the forge
    up=[P(y,sp(y)+.004) for y in ys]; lo=[P(y,ed(y)+(sp(y)-ed(y))*(.60+.018*math.sin(y*210)+.012*math.sin(y*97+1))) for y in ys]; cv.drawPath(poly(np.array(up+lo[::-1])),paint('#75838F'))
    lo2=[P(y,ed(y)+(sp(y)-ed(y))*(.80+.02*math.sin(y*160+2))) for y in ys]; cv.drawPath(poly(np.array(up+lo2[::-1])),paint('#667480',.75))
    # brushy planes of reflected room light
    r=np.random.default_rng(4)
    for i in range(26):
        y=r.uniform(0,.17); h=r.uniform(.28,.92); L=r.uniform(.010,.034); q=np.array([P(y+t*L,ed(y+t*L)+(sp(y+t*L)-ed(y+t*L))*h) for t in np.linspace(0,1,8)]); ink(cv,q,r.uniform(1.5,4.5),r.choice(['#93A2AE','#5d6b77','#A9B6BF','#8d7f7c']),a=r.uniform(.20,.45),taper=.6,wob=.3,seed=i)
    # bevel with the temper line
    hm=lambda y:ed(y)+(sp(y)-ed(y))*(.27+.030*math.sin(y*330)+.020*math.sin(y*171+.8))
    bv=[P(y,ed(y)-.003) for y in ys]; ht=[P(y,hm(y)) for y in ys]; cv.drawPath(poly(np.array(bv+ht[::-1])),paint('#E3EAEC')); ink(cv,resample(np.array(ht),6),2.0,'#F8FBFA',wob=.2,taper=.1)
    h2=[P(y,ed(y)+(sp(y)-ed(y))*.085) for y in ys]; cv.drawPath(poly(np.array(bv+h2[::-1])),paint('#FBFDFB')); ink(cv,resample(np.array(h2),6),1.2,'#A7B4BC',wob=.1,taper=.15,a=.8)
    # lamp light sliding along the spine + a warm bounce near the heel
    g=[P(y,sp(y)-.0016) for y in np.linspace(.004,.165,50)]; cv.drawPath(poly(ribbon(np.array(g),4.2*np.sin(np.pi*np.linspace(.02,.98,50))**.6)),paint('#FFF1D2',.95))
    def glint(y0,y1,w,al,c='#FFFFFF'):
        q=[P(y0+(y1-y0)*t,ed(y0)+(sp(y0)-ed(y0))*(.30+.28*t)) for t in np.linspace(0,1,14)]; cv.drawPath(poly(ribbon(np.array(q),w*np.sin(np.pi*np.linspace(.02,.98,14)))),paint(c,al))
    glint(.112,.128,15,.85); glint(.124,.137,5,.75); glint(.020,.032,9,.45,'#FFE2B4')
    cv.restore()
def folds(cv,wr,d,L,r0,seed,xf=None):
    """a few drawn compression folds where the sleeve is pushed up the wrist"""
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,d); r=np.random.default_rng(seed)
    vw=(cam.loc-wr); vw=vw-d*(vw@d); vw/=np.linalg.norm(vw); t0=math.atan2(vw@b,vw@a)
    for x0,dx,ta,tb,w in ((.026,.030,-1.45,-.75,3.0),(.030,.020,1.45,.80,3.0),(.050,.040,-1.5,-.35,2.8),(.052,.022,1.5,.95,2.4),(.085,.060,-1.5,-.5,3.0),(.110,.050,1.5,.7,2.6)):
        pts=[]
        for u in np.linspace(0,1,14):
            x=x0+dx*u**1.4; rr=r0*np.interp(x,[0,.006,.02,.06,.14,.40],[.92,.98,1.42,1.62,1.6,1.8]); tt=t0+ta+(tb-ta)*u; pts.append(wr+d*x+a*rr*math.cos(tt)+b*rr*math.sin(tt))
        pts=np.array(pts); q=cam.pr(xf(pts) if xf else pts)[:,:2]; ink(cv,resample(q,4),w,SL['line'],taper=(.02,.8),wob=.4,seed=int(x0*1000))
def cel(l,slide,push=0.0):
    def f(cv):
        objs=[(*stalk_mesh(k,push),30+k) for k in range(NST)]+[(*leaf_mesh(k),50+k) for k in range(NST)]
        Vl,Jl,Rl,ol=left_hand(); ol=ol+np.array([-slide,0,0]); Vl=Vl+np.array([-slide,0,0]); objs.append((Vl,T3.faces('L'),2)); Sv,Sf=sleeve(ol-Rl[:,0]*.004,-Rl[:,0]+np.array([-.0,-.1,.06]),L=.34,seed=3); objs.append((Sv,Sf,12))
        v,fc=blade_mesh(); objs.append((rigid(v,l),fc,3))
        for i,p in enumerate(('wood','horn','neck')): v,fc=handle_mesh(p); objs.append((rigid(v,l),fc,4+i))
        Vr,Jr,Rr,orr=right_hand(); objs.append((rigid(Vr,l),T3.faces('R'),1)); Sv,Sf=sleeve(orr-Rr[:,0]*.004,-Rr[:,0]+np.array([-.02,-.05,.06]),L=.34,seed=1); objs.append((rigid(Sv,l),Sf,11))
        res,st,Z=T3.study(cam,objs,(.30,.10,1),thr=.26,linethr=.0026)
        path=lambda i:T3.path_of(res[i]['sil']) if i in res else None
        for k in range(NST):
            if 30+k in res: stalk_art(cv,k,path(30+k))
            if 50+k in res: stalk_art(cv,k,path(50+k),True)
        for k in range(NST):
            if 30+k in res: cut_face(cv,k,path(30+k),push)
        if 6 in res: cv.drawPath(path(6),paint('#A9B5BD'))
        if 3 in res: blade_art(cv,path(3),l)
        if 4 in res: T3.draw_hand(cv,res,[],4,dict(base='#E0B980',shade='#B5824F',deep='#B5824F'))
        if 5 in res: T3.draw_hand(cv,res,[],5,dict(base='#463430',shade='#2a1c1a',deep='#2a1c1a'))
        for i,c in ((2,SK),(1,SK),(12,SL),(11,SL)):
            if i in res: T3.draw_hand(cv,res,[],i,c)
        for i,(w_,d_,xf) in {12:(ol-Rl[:,0]*.004,-Rl[:,0]+np.array([0,-.1,.06]),None),11:(orr-Rr[:,0]*.004,-Rr[:,0]+np.array([-.02,-.05,.06]),lambda v:rigid(v,l))}.items():
            cv.save(); cv.clipPath(path(i),skia.ClipOp.kIntersect,True); folds(cv,w_,d_,.34,.034,i,xf); cv.restore()
        for n,q in enumerate(st): ink(cv,q,3.1,INK,seed=n*7,taper=.16,wob=.25)
        cv.save(); cv.clipPath(path(2),skia.ClipOp.kIntersect,True); T3.details(cv,cam,Jl,Rl,ol,Z,'L',skin=SK,lw=2.4); cv.restore()
        # right hand turns with the knife
        th=math.radians(10.5)*l; Rk=blob.rotx(-th); pv=TIP+[0,-.012,0]; T3.details(cv,cam,Jr,Rk@Rr,Rk@(orr-pv)+pv+np.array([0,0,.021*l]),Z,'R',skin=SK,lw=2.4)
    return cache_img(f's3w1_{l:.2f}_{slide:.4f}_{push:.4f}',f)

def shadow(l,slide,push=0.0):
    """what the lamp throws on the board"""
    key=f'cache/s3shw_{l:.2f}_{slide:.4f}_{push:.4f}.png'
    if os.path.exists(key): return cv2.imread(key,0).astype(np.float32)/255
    m=np.zeros((H,W),np.uint8); LD=np.array([.42,-.22])
    Vl,Jl,Rl,ol=left_hand(); o=[(Vl-[slide,0,0],T3.faces('L')),sleeve(ol-Rl[:,0]*.004-[slide,0,0],-Rl[:,0]+np.array([0,-.1,.06]),L=.34,seed=3)]
    v,fc=blade_mesh(); o.append((rigid(v,l),fc))
    for p in ('wood','horn','neck'): v,fc=handle_mesh(p); o.append((rigid(v,l),fc))
    Vr,Jr,Rr,orr=right_hand(); o.append((rigid(Vr,l),T3.faces('R'))); v,fc=sleeve(orr-Rr[:,0]*.004,-Rr[:,0]+np.array([-.02,-.05,.06]),L=.34,seed=1); o.append((rigid(v,l),fc)); o+=[stalk_mesh(k,push) for k in range(NST)]+[leaf_mesh(k) for k in range(NST)]
    for v,fc in o:
        v=np.asarray(v,float).copy(); h=np.maximum(v[:,2]-BZ,0); v[:,0]+=h*LD[0]; v[:,1]+=h*LD[1]; v[:,2]=BZ; p=np.round(cam.pr(v)[:,:2]*16).astype(np.int32)
        for t in fc: cv2.fillConvexPoly(m,p[list(t)],255,cv2.LINE_8,4)
    m=cv2.GaussianBlur(m,(0,0),2.2); m=np.clip((m.astype(np.float32)-96)*2.6,0,255); m=cv2.GaussianBlur(m,(0,0),1.0); cv2.imwrite(key,m.astype(np.uint8)); return m/255
# ------------------ what has been cut ------------------
RN=np.random.default_rng(8)
def mkpile():
    out=[]
    for j in range(16):
        out.append(dict(t=-99,x=KX+RN.uniform(.055,.150),y=CUT[1]+.004+RN.normal(0,.036),k=RN.choice([.50,.55,.70,.85],p=[.5,.25,.15,.1]),rot=RN.uniform(-.5,.5),R=RN.uniform(.0098,.0112),s=int(RN.integers(999))))
    for c in range(9):
        for i,(dy,z,r) in enumerate(STK):
            x=KX+.026+RN.uniform(0,.090)*(.6+.4*(c<6)); yy=CUT[1]+dy+RN.normal(.002,.022); out.append(dict(t=FIRST+5*c,x=x,y=yy,k=RN.choice([.50,.55,.68,.86],p=[.52,.25,.13,.10]),rot=RN.uniform(-.45,.45),R=r,s=int(RN.integers(999)),y0=CUT[1]+dy,z0=z))
    for s in out: s['y']=max(3.468,min(3.60,s['y']))
    return out
PILE=mkpile()
def pile(cv,d):
    L=[]
    for s in PILE:
        if s['t']>d: continue
        k=d-s['t']
        if s['t']<0 or k>=4: x,y,z,kk,rot=s['x'],s['y'],0,s['k'],s['rot']
        else:
            u=[.12,.45,.80,.95][k]; x=KX+.006+(s['x']-KX-.006)*u; y=s['y0']+(s['y']-s['y0'])*u; z=(s['z0']-.006)*(1-u)+[0,.006,.004,0][k]; kk=[.95,.86,.70,.58][k]; rot=s['rot']*u
        hp=.006*max(0,1-abs(s['x']-KX-.06)/.06)*((s['s']%3)/2)
        p=cam.pr([[x,y,BZ+.004+z+hp]])[0]; px=cam.f/p[2]
        L.append((x,p[0],p[1],s['R']*px,kk,.0062*px,rot,s['s']))
    L.sort(key=lambda q:q[0])
    for x,a,b,R,kk,th,rot,sd_ in L: slice_(cv,a,b,R,kk,th,rot,sd_)
# ------------------ the table ------------------
def mkbg():
    from brush import stroke,jitter
    b0=plate('fin_s3').astype(np.float32); bm=idmask('s3',['board']); dist=cv2.GaussianBlur(cv2.dilate(bm,np.ones((41,41))),(0,0),14)[...,None]
    b=cv2.GaussianBlur(b0,(0,0),4.0)*(1-dist)+b0*dist
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(b,0,255).astype(np.uint8)),0,0)
    P=lambda x,y:tuple(cam.pr([[x,y,BZ]])[0,:2]); r=np.random.default_rng(3)
    I=skia.Surface(W,H); c2=I.getCanvas()
    # old cypress: broad boards of tone, then long soft grain, gouache over gouache
    for i in range(34):
        y0=3.36+i*.0105+r.uniform(-.004,.004); x0=r.uniform(2.05,2.45); L=r.uniform(.25,.7); ph=r.uniform(0,6); q=np.array([P(x0+L*u,y0+.002*math.sin(u*4+ph)) for u in np.linspace(0,1,24)])
        stroke(c2,q,r.uniform(16,46),jitter(r.choice(['#E2B176','#CF975A','#D9A667','#EBC288']),r,dv=4,ds=3),r.uniform(.25,.5),'mid',i%6)
    for i in range(70):
        y0=r.uniform(3.37,3.70); x0=r.uniform(2.1,2.6); L=r.uniform(.15,.55); wv=r.uniform(.0008,.003); ph=r.uniform(0,6); q=resample(np.array([P(x0+L*u,y0+wv*math.sin(u*5+ph)) for u in np.linspace(0,1,26)]),6)
        ink(c2,q,r.uniform(1.6,3.8),r.choice(['#A46C3C','#B27B48','#96602F']),a=r.uniform(.14,.34),taper=.5,wob=.8,seed=i)
    for yk,wk in ((3.435,.9),(3.600,1.1)):      # cathedral figure
        for j in range(6):
            w=(.005+.0065*j)*wk; tip=2.655-.045*j; us=np.linspace(0,1,40); q=np.array([P(tip-.5*(1-u)**1.0*1.0,yk+w*math.sqrt(max(0,1-u**1.6))) for u in us]+[P(tip-.5*(1-u),yk-w*math.sqrt(max(0,1-u**1.6))) for u in us[::-1]]); ink(c2,resample(q,6),2.4,'#9A6434',a=.32,taper=.3,wob=1.0,seed=j)
    for i in range(46):         # years of knife marks, all across the grain
        x=r.normal(2.590,.05); y=r.uniform(3.45,3.62); L=r.uniform(.012,.05); a_=r.normal(0,.10); p0,p1=np.array(P(x-a_*L/2,y-L/2)),np.array(P(x+a_*L/2,y+L/2)); ink(c2,resample(np.array([p0,p1]),4),r.uniform(1.2,2.2),'#84532E',a=r.uniform(.25,.5),taper=.45,wob=.3,seed=i)
    im=I.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType).astype(np.float32); a=to_np(s)[...,:3].astype(np.float32); m=bm[...,None]
    # keep the painted light of the board under the grain
    lum=cv2.GaussianBlur(b0.mean(2),(0,0),40); lum=lum/np.maximum(lum[bm>.9].mean(),1); g=im[...,:3]*lum[...,None]; al=im[...,3:]/255
    a=a*(1-al*m)+g*m
    return np.clip(a,0,255).astype(np.uint8)
TOP=idmask('s3',['board','ctop'])
_bg=None
def art(f):
    global _bg
    if _bg is None: _bg=mkbg()
    d=f//2; l=lift(d); k=(d-FIRST)%5 if d>=FIRST else 1
    sl={0:0,1:.0035,2:.0035,3:.0015,4:0}[k] if d>=FIRST and (d-FIRST)//5<8 else 0
    a=_bg.astype(np.float32); pu=pushed(d); sh=(shadow(l,sl,pu)*TOP)[...,None]; a=a*(1-sh*np.array([.40,.52,.50],np.float32))
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    cv.drawImage(cel(l,sl,pu),0,0); pile(cv,d)
    a=to_np(s)[...,:3].astype(np.float32)
    a=blend_screen(a,'#FFD79A',glowmap(1350,-60,1400,.95,1.8)*.20); dark=1-glowmap(1080,560,1500,.75,.8); a=a*(1-dark[...,None]*np.array([.26,.34,.32],np.float32)); a=blend_screen(a,'#FF8A3A',glowmap(60,700,760,.8,1.8)*.20*flick(d))
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=hold(f//2,lambda:art(f//2*2))
    z=1.0+.03*ease(f/N); a=zoom(a,z,1060,600)
    return finish(a,f,bloom=.18,vig=.16,grain=1.0,contrast=1.05,sat=1.06)
if __name__=='__main__': main('s3',N,frame)
