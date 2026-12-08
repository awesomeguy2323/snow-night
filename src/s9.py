from fx import *
import blob, child
from toon3d import Cam
import food as FD
N=158
cam=Cam((3.55,-2.45,1.52),(3.15,3.2,.86),30,2)
TB=(3.30,1.35)
P0=plate('fin_s9').astype(np.float32); P0=ironed(P0,'s9'); WIN=np.load('bg/fin_s9_win.npy').astype(np.float32)/255; FIRE=np.load('bg/fin_s9_fire.npy').astype(np.float32)/255
fy,fx_=np.nonzero(FIRE>.4); FX0,FX1,FY0,FY1=fx_.min(),fx_.max(),fy.min(),fy.max()
GP=(TB[0]-.98,TB[1]+.10,.09); GY=-1.25
CP=(TB[0]+.36,TB[1]+.80,.11); TMASK=idmask('s9',['table'])
KP=(TB[0]+1.00,TB[1]+.03,.09); KY=1.25
def granny(nod): 
    def f(cv):
        p,x=blob.granny_sit(nod=nod,arm=.25); _,Z=blob.draw_parts(cv,cam,blob.put(p,GP,GY),(.35,.0,.95),lw=2.4,thr=.10,nsig=14); blob.detail(cv,cam,Z,x['lines'],GP,GY,1.6)
        R=blob.rotz(GY); Rn=blob.rotx(-.10-nod*.12); C=lambda a:tuple(cam.pr((R@(np.array(x['hc'])+Rn@np.array(a))+np.array(GP))[None])[0,:2])
        e=C((.062,.072,.004)); line(cv,[C((.072,.052,.004)),C((.066,.068,.016)),C((.050,.084,.004))],2.4,'#4a2a22',taper=.3,wob=0)
        line(cv,[C((.072,.050,.034)),C((.064,.070,.042)),C((.048,.086,.034))],2.2,'#9a8f90',taper=.4,wob=0)
        line(cv,[C((.058,.066,-.066)),C((.044,.080,-.072)),C((.024,.092,-.062))],2.0,'#8a3a2c',taper=.3,wob=0)
        c=C((.064,.058,-.030)); radial(cv,c[0],c[1],11,'#E8705A',.6,blend='SrcOver')
    return cache_img(f's9c_gr_{nod:.2f}',f)
def kid(arm,eyes,mouth,cheek):
    def f(cv):
        p,x=blob.kid_sit(arm=arm); parts=blob.put(p,KP,KY); R=blob.rotz(KY); h=cam.pr((R@np.array(x['head'])+np.array(KP))[None])[0]
        hd=lambda part:(cv.save(),cv.translate(h[0]-10,h[1]+13),cv.scale(.235,.235),child.head(cv,eyes,mouth,cheek=cheek,lw=9.0,part=part),cv.restore())
        hd('back')
        _,Z=blob.draw_parts(cv,cam,parts,(-.45,-.1,.9),lw=2.2,thr=.10,nsig=12)
        # kasuri flecks on the jacket
        V=parts[2][0]; r=np.random.default_rng(4); n=blob.vnorm(V,parts[2][1])
        nm=n if isinstance(n,np.ndarray) else np.asarray(n); fc=np.array([ (nm[j]@((cam.loc-V[j])/np.linalg.norm(cam.loc-V[j]))) for j in range(len(V))]); cand=np.nonzero(np.abs(fc)>.45)[0]
        for j in r.choice(cand,110,False):
            q=cam.pr(V[j][None])[0]; xi,yi=int(q[0]*2),int(q[1]*2)
            if 0<=xi<W*2 and 0<=yi<H*2 and Z[yi,xi]>q[2]-.01: cv.drawPath(skia.Path.Circle(q[0],q[1],1.5),paint('#B7C2D6',.8))
        # the turtleneck and dark collar, then the head
        C=lambda a:tuple(cam.pr((R@np.array(a)+np.array(KP))[None])[0,:2])
        n0=C((0,.03,.50)); nk=Shape([(n0[0]-24,n0[1]-16),(n0[0]-27,n0[1]+6),(n0[0]-12,n0[1]+17),(n0[0]+14,n0[1]+16),(n0[0]+27,n0[1]+2),(n0[0]+24,n0[1]-18)]); nk.fill(cv,'#EAD7B2'); nk.shade(cv,-8,-6,'#C6A27E'); nk.ink(cv,2.0,'#5b4030',seed=3)
        hd('front')
        # soup bowl, with the near hand round it
        B=C(np.array(x['B'])+[0,.030,.028]); bx,by=B[0]+2,B[1]+2; w_=35
        bw=Shape([(bx-w_,by-9,1),(bx-w_*.88,by+10),(bx-w_*.45,by+25),(bx-w_*.36,by+31,1),(bx+w_*.36,by+31,1),(bx+w_*.45,by+25),(bx+w_*.88,by+10),(bx+w_,by-9,1)]); bw.fill(cv,'#B83A2C'); bw.shade(cv,-9,-3,'#842622'); rm=Shape(ell(bx,by-9,w_,8.5),raw=True); bw.ink(cv,2.0,'#4a1512',seed=2); rm.fill(cv,'#5b1f1a'); cv.drawPath(poly(ell(bx,by-7,w_*.8,5.2)),paint('#D9962F')); ink(cv,rm.p,2.0,'#4a1512',closed=True,wob=.2); line(cv,[(bx-w_*.8,by-1),(bx-w_*.62,by+8)],4,'#F0A088',taper=.4,wob=0)
        hx,hy=bx+25,by+9; f_=Shape([(hx+18,hy-10),(hx+2,hy-13),(hx-20,hy-6),(hx-26,hy-1),(hx-22,hy+3),(hx-28,hy+7),(hx-22,hy+12),(hx-20,hy+17),(hx-8,hy+18),(hx+10,hy+14),(hx+20,hy+6)]); f_.fill(cv,'#FCDDBD'); f_.shade(cv,-3,-8,'#EDB08E'); f_.ink(cv,2.0,'#7d3f2d',seed=5); line(cv,[(hx-22,hy+3),(hx-8,hy+1)],1.6,'#7d3f2d',taper=.4,wob=0); line(cv,[(hx-21,hy+12),(hx-7,hy+9)],1.6,'#7d3f2d',taper=.4,wob=0)
        sv=Shape([(hx+14,hy-15),(hx+30,hy-20),(hx+52,hy-8),(hx+60,hy+16),(hx+36,hy+24),(hx+16,hy+18),(hx+10,hy+2)]); sv.fill(cv,'#4a5e86'); sv.shade(cv,-4,-12,'#37456a'); line(cv,[(hx+30,hy-20),(hx+14,hy-15),(hx+10,hy+2),(hx+16,hy+18),(hx+36,hy+24)],2.2,'#1c2238',taper=.1,wob=0)
        # hands and bowl in front of the chin again if raised
    return cache_img(f's9d_kidb_{arm:.2f}_{eyes}_{mouth}_{cheek:.1f}',f)
def catim(eyes,e): return cache_img(f's9e_cat_{eyes}_{e:.1f}',lambda cv:blob.draw_cat(cv,cam,CP,1.40,1.05,eyes=eyes,light=(-.3,-.3,.9),lw=2.2,k=1.0,hyaw=.0,hpitch=.15,look=-.6,earR=e))
def pot():
    def f(cv):
        c=(TB[0],TB[1],.328); R=.200
        def lathe(prof,a0=0,n=72):
            V=[];F=[]
            for (r,z) in prof:
                for k in range(n): t=2*math.pi*k/n; V.append((c[0]+r*math.cos(t),c[1]+r*math.sin(t),c[2]+z))
            for i in range(len(prof)-1):
                for k in range(n): a=i*n+k;b=i*n+(k+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
            return np.array(V),np.array(F)
        body=lathe([(.10,0),(.15,.02),(.185,.055),(.198,.09),(.200,.105)]); rim=lathe([(.200,.103),(.206,.108),(.206,.116),(.196,.120),(.184,.118),(.178,.108)]); band=lathe([(.1865,.056),(.1945,.078),(.196,.082)])
        hs=[]
        for sg in (-1,1): hs.append(blob.sculpt(lambda p:blob.ellp(p,(c[0]+sg*.222,c[1],c[2]+.085),(.035,.04,.016)),(c[0]+sg*.222-.06,c[1]-.06,c[2]+.05),(c[0]+sg*.222+.06,c[1]+.06,c[2]+.12),.006))
        parts=[(body[0],body[1],41,'#5f3a27','#40241a'),(rim[0],rim[1],42,'#B47648','#7d4728'),(hs[0][0],hs[0][1],44,'#6b452f','#40241a'),(hs[1][0],hs[1][1],45,'#6b452f','#40241a')]
        blob.draw_parts(cv,cam,parts,(-.1,-.35,.9),lw=2.2,thr=.1,line='#2e170d',linethr=.02)
        ctr=cam.pr([[c[0],c[1],c[2]+.110]])[0]; rx=abs(cam.pr([[c[0]+.180,c[1],c[2]+.110]])[0,0]-ctr[0]); ry=abs(cam.pr([[c[0],c[1]-.180,c[2]+.110]])[0,1]-cam.pr([[c[0],c[1]+.180,c[2]+.110]])[0,1])/2
        inner=poly(ell(ctr[0],ctr[1],rx,ry)); cv.save(); cv.clipPath(inner,skia.ClipOp.kIntersect,True)
        big=skia.Surface(W,H); bc=big.getCanvas(); import dish as DS; DS.dish(bc,3); im=big.makeImageSnapshot()
        kx=rx/FD.RI[0]; ky=ry/FD.RI[1]; cv.translate(ctr[0]-FD.CX*kx,ctr[1]-FD.CY*ky); cv.scale(kx,ky); cv.drawImage(im,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); cv.restore()
        ink(cv,ell(ctr[0],ctr[1],rx,ry),1.8,'#3a1c10',closed=True)
    return cache_img('s9_pot',f)
PC=cam.pr([[TB[0],TB[1],.45]])[0]
def s9emit(F,i):
    for dx,ph in ((-58,0.),(8,2.1),(62,4.0)):
        if math.sin(i*.26+ph)>-.15: F.emit(PC[0]+dx+10*math.sin(i*.33+ph),PC[1]-2,24,9,.32+.14*math.sin(i*.5+ph)**2,1.0,rough=1.6,vx=1.6*math.sin(i*.41+ph*2),vy=-.2)
    F.step(2,wind=.010*math.sin(i*.16)+.006*math.sin(i*.37),tdiss=.972)
ST=steamcache('s9hi2',N//2+80,s9emit,seed=8,w=480,h=270,buoy=.048,eps=.55,diss=.983)
KID=[('happy','smile',0,0.0)]
def art(f):
    d=f//2; fk=flick(d)
    a=P0.copy()
    sn=flakes(d,240,(1.0,3.0),3.4,.15,seed=3,x0=560,x1=1300,y0=210,y1=470,sway=8); a=over(a,sn*WIN*.85,'#DCE6FF')
    fr=np.zeros_like(a); x0,x1,y0,y1=FX0-4,FX1+5,FY0-4,FY1+5; fr[y0:y1,x0:x1]=cv2.resize(fire(d,(x1-x0)*2,(y1-y0)*2,seed=5),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); a=a*(1-FIRE[...,None])+fr*FIRE[...,None]
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    bl=any(x<=d<x+2 for x in (11,38,66)); cv.drawImage(catim('closed' if bl else 'open',[0,.6,1,.4][d-24] if 24<=d<28 else 0),0,0)
    b_=to_np(s)[...,:3].astype(np.float32); b_=b_*(1-TMASK[...,None])+a*TMASK[...,None]
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(b_,0,255).astype(np.uint8)),0,0)
    for P,(rx,ry) in ((GP,(175,40)),(KP,(125,34))):
        q=cam.pr([list(P)])[0]; cv.drawPath(poly(ell(q[0]+(14 if P is GP else -10),q[1]+6,rx,ry)),paint('#3a1420',.5,blend='Multiply',blur=6))
    q=cam.pr([[TB[0],TB[1],.33]])[0]; cv.drawPath(poly(ell(q[0]+4,q[1]+8,112,24)),paint('#3a1420',.55,blend='Multiply',blur=5))
    t=f/24
    # child: sips, lowers the bowl, sighs happily
    arm=0.55; eyes,mouth='happy','smile'; chk=0
    if 1.2<t<2.2: eyes,mouth='closed','smile'
    if 3.6<t<4.5: eyes,mouth='happy','haa'
    cv.drawImage(kid(arm,eyes,mouth,chk),0,0)
    nod=keys(t,[(0,0),(2.2,0),(2.7,.8),(3.2,.2),(4.6,.2),(5.0,.6)]); nod=round(nod*4)/4
    cv.drawImage(granny(nod),0,0)
    cv.drawImage(pot(),0,0)
    a=to_np(s)[...,:3].astype(np.float32)
    st=steam_alpha(dens(ST[d+70]),levels=((.04,.09,.22),(.14,.22,.20),(.32,.42,.16)),soft=2.2); a=over(a,np.clip(st*1.35,0,.9),'#FFF1DC')
    dark=1-glowmap(960,640,1300,.82,.75); a=a*(1-dark[...,None]*np.array([.50,.53,.36],np.float32))
    a=blend_screen(a,'#FFCB7E',glowmap(906,196,640,1.1,2.0)*.38); a=blend_screen(a,'#FFF0C8',glowmap(906,196,105,.7,1.5)*.75); a=blend_screen(a,'#FFC27A',glowmap(960,800,620,.55,1.5)*.24)
    a=blend_screen(a,'#FF8A3A',glowmap(210,680,380,.8,1.8)*.28*fk); a=blend_screen(a,'#7FA4F0',glowmap(930,350,480,.5,1.6)*.12)
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=hold(f//2,lambda:art(f//2*2))
    z=1.16-.16*ease(f/(N-30)); a=zoom(a,z,960,760)
    o=finish(a,f,bloom=.20,vig=.18,grain=1.0,contrast=1.05,sat=1.06)
    if f>N-22: o=(o.astype(np.float32)*(1-ease((f-(N-22))/20))).astype(np.uint8)
    return o
if __name__=='__main__': main('s9',N,frame)
