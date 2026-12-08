from fx import *
import blob
from toon3d import Cam
N=96
cam=Cam((2.10,1.25,.56),(1.00,3.3,.50),35,2)
P0=plate('fin_s5').astype(np.float32)
OPEN=np.zeros((H,W),np.float32); cv2.fillPoly(OPEN,[np.array([(362,486),(556,486),(566,720),(374,708)],np.int32)],1.0,cv2.LINE_AA)
BAR=np.clip(idmask('s5',['grate'])*1.3,0,1); FRM=idmask('s5',['doorframe'])
OPEN=OPEN*(1-FRM); HOLE=OPEN*(1-BAR); DON=idmask('s5',['donabe']); IRON=np.clip(FRM+idmask('s5',['ashdoor','ashknob','doorhandle'])*.8,0,1)
STV=np.clip(idmask('s5',['stove','stovetop','stovebase','sleg','doorframe','ashdoor','pipe','pipering'])*1.0,0,1)
def _iron():
    g=P0.mean(2,keepdims=True); ir=(P0*.45+g*.55)*np.array([.60,.56,.56],np.float32); ir=ir*.92+6; return P0*(1-STV[...,None])+ir*STV[...,None]
P0=_iron(); P0=P0*(1-FRM[...,None]*np.array([.18,.20,.18],np.float32))
BAR=cv2.GaussianBlur(cv2.erode((BAR>.5).astype(np.uint8),np.ones((1,9),np.uint8)).astype(np.float32),(0,0),.8); HOLE=OPEN*(1-BAR)
D=(.50,3.30,.71); S=.205
def lid(dz,tilt):
    def f(cv):
        prof=[(1.03,.685),(1.03,.715),(1.0,.75),(.90,.825),(.80,.90),(.62,.975),(.45,1.02),(.24,1.05),(.17,1.09),(.155,1.14),(.20,1.21),(.205,1.25),(.16,1.285),(0,1.30)]
        n=64; c=np.array(D); th=np.linspace(0,2*np.pi,n,endpoint=False)
        def mk(i0,i1):
            V=[];F=[]; pr=prof[i0:i1]
            # refine
            Q=[]
            for a,b in zip(pr,pr[1:]):
                for k in range(4): Q.append((a[0]+(b[0]-a[0])*k/4,a[1]+(b[1]-a[1])*k/4))
            Q.append(pr[-1])
            for r,z in Q:
                for t in th: V.append((r*math.cos(t)*S,r*math.sin(t)*S,(z-.69)*S))
            for i in range(len(Q)-1):
                for k in range(n): a=i*n+k;b=i*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
            V=np.array(V)@blob.roty(tilt).T+c+[0,0,.69*S+dz]; return V,np.array(F)
        parts=[(*mk(0,3),1,'#9c5f3a','#6b3a22'),(*mk(2,5),2,'#E2C79C','#B18A66'),(*mk(4,8),3,'#7d4a2e','#54301f'),(*mk(7,14),4,'#8f5635','#5f3622')]
        objs=[(V,F,i) for V,F,i,*_ in parts]
        res,st,Z=blob.study(cam,objs,(-.35,-.5,.8),nsig=6,thr=.22,linethr=.006)
        for V,F,i,b_,s_ in parts:
            if i not in res: continue
            sil=blob.path_of(res[i]['sil']); cv.drawPath(sil,paint(b_)); cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True); cv.drawPath(blob.path_of(res[i]['shade']),paint(s_)); cv.restore()
        for n_,s in enumerate(st): ink(cv,s,2.8,'#34190d',seed=n_,taper=.15,wob=.3)
        # glaze glints, brush marks on the slip
        P=lambda r,z,a: tuple(cam.pr((np.array([r*math.cos(a)*S,r*math.sin(a)*S,(z-.69)*S])@blob.roty(tilt).T+c+[0,0,.69*S+dz])[None])[0,:2])
        for a0,a1,r,z,w,cc in [(-2.5,-1.75,.80,.90,7,'#FFF1D2'),(-1.65,-1.5,.80,.90,6,'#FFF1D2'),(-2.6,-1.9,.52,1.0,5,'#C98A5A'),(-2.2,-1.2,1.03,.70,5,'#D99A66')]:
            q=np.array([P(r,z,a) for a in np.linspace(a0,a1,24)]); cv.drawPath(poly(ribbon(q,w*np.sin(np.pi*np.linspace(.03,.97,24)))),paint(cc))
        q=np.array([P(.19,1.23,a) for a in np.linspace(-2.6,-1.7,12)]); cv.drawPath(poly(ribbon(q,4*np.sin(np.pi*np.linspace(.05,.95,12)))),paint('#E9B98A'))
    return cache_img(f's5_lid_{dz:.3f}_{tilt:.3f}',f)
CATP=(1.30,2.96,.105)
def kitty(k,eyes,hy,hp,earL,earR,b,tl):
    def f(cv):
        L=(-.45,-.65,.60); h=blob.cat_shadow(cam,CATP,.78,1.0,L,14,.10,k=k,hyaw=hy,hpitch=hp,breath=0.0); blob.draw_cat(cv,cam,CATP,.78,1.0,eyes=eyes,light=L,nsig=14,thr=.10,hold=h,rim='#FFC88E',lw=2.8,k=k,hyaw=hy,hpitch=hp,earL=earL,earR=earR,breath=b,tail=tl,look=-.5)
    return cache_img(f's5e_cat_{k:.2f}_{eyes}_{hy:.2f}_{hp:.2f}_{earL:.1f}_{earR:.1f}_{b:.1f}_{tl:.1f}',f)
def catpose(d):
    b=[0,.5,1,1,.5,0][(d//5)%6]; base=dict(k=.06,eyes='closed',hy=.46,hp=-.12,earL=0,earR=0,b=b,tl=0)
    if d in (13,14): base.update(earR=.8)
    elif d in (16,): base.update(earL=.8,earR=.4)
    if d>=19:
        seq=[(.02,'closed',.46,-.16),(.14,'closed',.48,-.05),(.46,'half',.54,.06),(.84,'open',.63,.18),(1.06,'open',.71,.26),(1.02,'open',.70,.23),(1.0,'open',.70,.22)]
        k,e,hy,hp=seq[min(d-19,len(seq)-1)]; base.update(k=k,eyes=e,hy=hy,hp=hp,b=0)
        if 29<=d<37:  # sniffing the air
            u=[0,.03,.06,.03,0,.04,.06,.02][d-29]; base.update(k=1.0+u,hp=.22+u*1.4)
        if d in (39,40): base.update(eyes='closed')
        if d in (34,35): base.update(tl=.6)
        if d in (36,37): base.update(tl=1.0)
        if d==38: base.update(tl=.4)
    return kitty(**base)
def lidpose(d):
    """kata-kata: the lid jumps on the boil"""
    if d<10: j=[(0,0)]*9+[(.003,.01)]; return j[d]
    cyc=[(.010,.035),(0,0),(.006,-.03),(0,0),(0,0),(.013,-.04),(.004,.02),(0,0),(.008,.03),(0,0),(0,0),(0,0)]; return cyc[(d-10)%12]
R0=cam.pr([[D[0]-.21,D[1]-.02,D[2]+.148]])[0]; R1=cam.pr([[D[0]+.21,D[1]-.02,D[2]+.148]])[0]; RC=cam.pr([[D[0],D[1]-.2,D[2]+.15]])[0]; HK=cam.pr([[D[0]+.06,D[1]-.05,D[2]+.205]])[0]
def emit(F,i):
    d=i-40; puff=lidpose(d)[0]>.002 if d>=0 else (i%11<2)
    r=.46 if puff else .16
    F.emit(R0[0]+6,R0[1],16,8,r,1.0,vx=-2.4*puff,vy=-.4,rough=1.2); F.emit(R1[0]-6,R1[1],16,8,r*1.0,1.0,vx=2.4*puff,vy=-.4,rough=1.2); F.emit(RC[0]+30*math.sin(i*1.3),RC[1]-4,26,6,r*.55,1.0,rough=1.4); F.emit(HK[0],HK[1]-6,11,8,.50,1.3,vy=-2.0)
    F.step(2,wind=.008*math.sin(i*.10)+.002)
ST=steamcache('s5b',N//2+42,emit,seed=12,buoy=.062,eps=.45,diss=.988)
FM=cv2.GaussianBlur(OPEN,(0,0),30)
def art(f):
    d=f//2; fk=flick(d)
    a=P0.copy()
    # inside of the firebox
    x0,x1,y0,y1=340,600,470,735; fr=np.zeros_like(a); fr[y0:y1,x0:x1]=fire(d,x1-x0,y1-y0,seed=5); s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(fr,0,255).astype(np.uint8)),0,0)
    for x,y,w_,r_ in ((418,700,150,-.10),(516,706,150,.10),(468,690,120,.02)):
        cv.save(); cv.translate(x,y); cv.rotate(math.degrees(r_)); lg=Shape([(-w_/2,-15),(0,-18),(w_/2,-14),(w_/2+7,3),(w_/2,18),(-w_/2,18),(-w_/2-7,2)]); lg.fill(cv,'#4a1a12'); within(cv,lg,lambda:[Shape([(-w_/2+10+i*26,-20),(-w_/2+26+i*26,-18),(-w_/2+22+i*26,-9+3*math.sin(d*.8+i)),(-w_/2+8+i*26,-11)]).fill(cv,'#FF8A2E' if (i+d//2)%3 else '#FFD067') for i in range(5)]); lg.ink(cv,2,'#2a0c0a'); cv.restore()
    fl=to_np(s)[...,:3].astype(np.float32); a=a*(1-HOLE[...,None])+fl*HOLE[...,None]
    br=(BAR*OPEN)[...,None]; a=a*(1-br)+np.array(rgb('#2c1210'),np.float32)*br
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    dz,tl=lidpose(d); cv.drawImage(lid(dz*1.5,tl),0,0)
    b_=to_np(s)[...,:3].astype(np.float32); b_=b_*(1-DON[...,None])+a*DON[...,None]; s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(b_,0,255).astype(np.uint8)),0,0)
    q=cam.pr([list(CATP)])[0]; cv.drawPath(poly(ell(q[0]+24,q[1]+14,250,52,-.02)),paint('#3a0f18',.55,blend='Multiply',blur=7))
    cp=skia.Paint(ColorFilter=skia.ColorFilters.Matrix([1.0,0,0,0,.0, 0,.94,0,0,0, 0,0,.84,0,0, 0,0,0,1,0])); cv.drawImage(catpose(d),0,0,skia.SamplingOptions(),cp)
    a=to_np(s)[...,:3].astype(np.float32)
    st=steam_alpha(dens(ST[d+40]),levels=((.04,.09,.24),(.14,.22,.22),(.32,.44,.18)),soft=2.0); a=over(a,st*1.2,'#FFF3E2')
    dark=1-glowmap(700,620,1500,.85,.75); a=a*(1-dark[...,None]*np.array([.50,.60,.50],np.float32))
    a=a*np.array([.96,.90,.84],np.float32)
    a=blend_screen(a,'#FF7A2A',glowmap(466,640,820,.85,1.8)*.30*fk*(1-.75*OPEN)); a=blend_screen(a,'#FFB060',np.clip(FM*1.0,0,1)*.30*fk*(1-.6*OPEN)); a=blend_screen(a,'#FF9040',glowmap(560,990,620,.35,1.5)*.22*fk)
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=hold(f//2,lambda:art(f//2*2))
    z=1.0+.04*ease(f/(N*1.1)); a=zoom(a,z,900,560)
    return finish(a,f,bloom=.22,vig=.18,grain=1.0,contrast=1.06,sat=1.05)
if __name__=='__main__': main('s5',N,frame)
