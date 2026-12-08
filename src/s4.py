from fx import *
import dish as DS, food as FD
import toon3d as T3, blob
from s6hand import cam, sleeve, SL, SK, TBX, TBY
N=120
Z0=1.18; OX,OY=92,132
BG=cv2.GaussianBlur(plate('fin_s4').astype(np.float32)*np.array([1.12,1.0,.92],np.float32),(0,0),3.0)
EP=np.array(FD.P(-.19,.12))
def bgb():
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(BG,0,255).astype(np.uint8)),0,0); cv.drawPath(poly(ell(990,720,820,460)),paint('#2a0f18',.6,blend='Multiply',blur=30)); return s.makeImageSnapshot()
BGI=bgb()
# ------- hand with egg (all in the pot's own space, traced from a posed study)
EC=np.array([TBX-.033,TBY-.012,.505])      # where the egg is held
def half(sgn,open_,inner=False):
    """half shell; sgn +1 right/-1 left"""
    n=40; m=16; V=[];F=[]; r=np.random.default_rng(5 if sgn>0 else 6); jag=.10*np.abs(noise1(n,2.2,3+sgn+1,True))
    k=.93 if inner else 1.0; ax=np.array([.0285,.0225,.0225])*k
    for i in range(m+1):
        for j in range(n):
            ph=2*np.pi*j/n; th=(np.pi/2*1.02-jag[j]*1.2)*i/m
            V.append((sgn*math.cos(th)*ax[0],math.sin(th)*math.cos(ph)*ax[1],math.sin(th)*math.sin(ph)*ax[2]))
    for i in range(m):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; q=[(a,b,b+n),(a,b+n,a+n)]; F+=q if (sgn>0)!=inner else [t[::-1] for t in q]
    V=np.array(V)@blob.roty(sgn*open_*1.0).T; V=V+np.array([sgn*open_*.018,0,open_*.004]); return V,np.array(F)
def whole():
    n=40;m=24;V=[];F=[]
    for i in range(m+1):
        th=np.pi*i/m
        for j in range(n): ph=2*np.pi*j/n; V.append((-math.cos(th)*.0285,math.sin(th)*math.cos(ph)*.0225,math.sin(th)*math.sin(ph)*.0225))
    for i in range(m):
        for j in range(n): a=i*n+j;b=i*n+(j+1)%n; F+=[(a,b,b+n),(a,b+n,a+n)]
    return np.array(V),np.array(F)
def handegg(op,press=0):
    def f(cv):
        fx=np.array([-.92,.05,-.26]); R=T3.frame(fx,(-.40,-.16,.90))
        pose={'I':(34-op*6,44-op*6,24,4+op*3),'M':(40-op*2,46,26,1),'R':(48+op*2,48,28,-4),'P':(52+op*4,46,28,-9-op*3),'T':(22+press*4,12,16,-10-op*4)}
        V,J=T3.hand(pose,'R'); 
        tip=(J['index-finger-tip'][0]+J['middle-finger-tip'][0])*.35+J['thumb-tip'][0]*.30
        org=EC-R@tip+np.array([.006,.004,.012]); Vw=V@R.T+org
        Sv,Sf=sleeve(org-R[:,0]*.004,-R[:,0]+np.array([0,.0,.10]),seed=4)
        Rz=blob.rotz(.35)
        objs=[]
        if op<=0:
            v,fc=whole(); objs.append((v@Rz.T+EC,fc,3))
        else:
            for sg,i in ((-1,3),(1,5)):
                v,fc=half(sg,op); objs.append((v@Rz.T+EC,fc,i)); v,fc=half(sg,op,True); objs.append((v@Rz.T+EC,fc,i+1))
        res,st,Z=T3.study(cam,[(Vw,T3.faces('R'),1),(Sv,Sf,2)]+objs,(-.45,-.55,.75),thr=.12,linethr=.0030)
        for i in (4,6,3,5):
            if i in res:
                inner=i in(4,6); T3.draw_hand(cv,{i:res[i]},[],i,dict(base='#FFF6E4' if inner else '#EBC79C',shade='#E8D3BC' if inner else '#C9976A',deep='#E8D3BC' if inner else '#C9976A'))
        T3.draw_hand(cv,res,[],1,SK); T3.draw_hand(cv,res,st,2,SL,lw=3.0)
        T3.details(cv,cam,J,R,org,Z,'R',skin=SK,lw=2.2)
        c=cam.pr(EC[None])[0]
        for i in (3,5):
            if i not in res: continue
            sil=T3.path_of(res[i]['sil']); cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True); bb=sil.getBounds(); rr=np.random.default_rng(i)
            for j in range(46): cv.drawPath(poly(ell(rr.uniform(bb.left(),bb.right()),rr.uniform(bb.top(),bb.bottom()),rr.uniform(.8,2.0),rr.uniform(.7,1.5))),paint('#B98558',.55))
            if op<=0:
                q=spline([(c[0]-70,c[1]+18),(c[0]-72,c[1]-8),(c[0]-52,c[1]-34)]); cv.drawPath(poly(ribbon(q,15*np.sin(np.pi*np.linspace(.03,.97,len(q))))),paint('#FFF6E2',.92)); cv.drawPath(poly(ell(c[0]-66,c[1]+38,6,9,.2)),paint('#FFF6E2',.9))
            cv.restore()
    return cache_img(f's4d_hand_{op:.2f}_{press:.1f}',f)
EC2=cam.pr(EC[None])[0,:2]
def falling(cv,y,stretch,tail):
    """egg on its way down, trailing white"""
    x=EP[0]-6+(1-min(1,(y-EC2[1])/(EP[1]-EC2[1])))*(EC2[0]-EP[0]+6); ry=84*stretch; rx=104/stretch**.6
    top=EC2[1]+20 if tail else y-ry*2.0
    w=Shape([(x-10,top,0),(x-16,(top+y-ry)/2),(x-rx*.75,y-ry*.55),(x-rx*1.05,y+ry*.15),(x-rx*.62,y+ry*.95),(x,y+ry*1.18),(x+rx*.66,y+ry*.92),(x+rx*1.05,y+ry*.1),(x+rx*.7,y-ry*.6),(x+14,(top+y-ry)/2),(x+10,top)])
    w.fill(cv,'#FFF8E4',.80); w.shade(cv,-8,-9,'#EBD3A2',.8); w.ink(cv,2.4,'#a0703c',seed=3)
    q=spline([(x-rx*.7,y-ry*.2),(x-rx*.82,y+ry*.25),(x-rx*.55,y+ry*.7)]); cv.drawPath(poly(ribbon(q,9*np.sin(np.pi*np.linspace(.04,.96,len(q))))),paint('#FFFFFF'))
    yx,yy=x+2,y+ry*.22; r1,r2=rx*.74,ry*.74; k=Shape(ell(yx,yy,r1,r2),raw=True); k.fill(cv,'#FFB01C'); k.shade(cv,-12,-12,'#F58E0E'); within(cv,k,lambda:cv.drawPath(poly(ell(yx-10,yy-11,r1*.66,r2*.62)),paint('#FFC637'))); k.ink(cv,2.6,'#b9580c')
    Shape([(yx-r1*.6,yy-r2*.15),(yx-r1*.45,yy-r2*.5),(yx-r1*.1,yy-r2*.72),(yx-r1*.1,yy-r2*.5),(yx-r1*.38,yy-r2*.2),(yx-r1*.5,yy+r2*.1)]).fill(cv,'#FFFDF2')
DROPS=[(-1.0,.95,7),(-.62,1.2,9),(-.36,.8,6),(.34,1.15,8),(.66,.85,7),(1.0,1.05,9)]
def ripple(cv,k):
    if k<0 or k>9: return
    x,y=EP; cv.save(); cv.clipPath(poly(ell(*FD.BC,FD.BR[0],FD.BR[1])),skia.ClipOp.kIntersect,True)
    for q in range(2):
        rr=190+k*46+q*44; al=max(0,.8-.10*k-.2*q); ink(cv,wobble(ell(x,y+6,rr,rr*.55),3,40,k+q,True),4.2-q,'#FFF0C0',a=al,closed=True,wob=0); ink(cv,ell(x,y+12,rr*.97,rr*.535),2,'#A8651C',a=al*.6,closed=True,wob=0)
    cv.restore()
def splash(cv,k):
    """k drawings since impact: a few bright beads thrown clear"""
    if k<0 or k>3: return
    x,y=EP
    for dx,v,r in DROPS:
        t=k+1; px=x+dx*(150+52*t); py=y-18-v*52*t+10.5*t*t; r=r*(1-.12*k)
        e=Shape(ell(px,py,r*.85,r*1.15,dx*.5),raw=True); e.fill(cv,'#F8D88E'); e.shade(cv,-r*.4,-r*.4,'#E0A544'); e.ink(cv,1.8,'#a8681c'); cv.drawPath(poly(ell(px-r*.3,py-r*.4,r*.28,r*.32)),paint('#FFFFFF'))
IMP=13
def emit(F,i):
    for x,ph in ((470,0),(760,1.3),(1050,2.4),(1330,3.9)):
        if math.sin(i*.23+ph)>-.4: F.emit(x+50*math.sin(i*.17+ph),430+60*math.sin(ph*2),70,28,.075+.06*math.sin(i*.31+ph*2)**2,1.0,rough=1.5,vx=.5*math.sin(i*.3+ph))
    if 36<=i-40+26<=0: pass
    F.step(2,wind=.004*math.sin(i*.1),tdiss=.975)
ST=steamcache('s4',N//2+42,emit,seed=31,buoy=.055,eps=.38,diss=.978)
ITEMS=('kama','shii','spin','carr')
def art(f):
    d=f//2; t=f/24
    s=skia.Surface(W,H); cv=s.getCanvas()
    push=1.0
    cv.save(); cv.translate(W/2,H/2); cv.scale(push,push); cv.translate(-W/2,-H/2); cv.scale(Z0,Z0); cv.translate(-OX,-OY)
    cv.drawImage(BGI,0,0,SM)
    k=d-IMP
    na=1.0+(2.2*math.exp(-k*.16) if k>=0 else 0)
    DS.base(cv,d,noodle_amp=na)
    amp=1.0+(2.0*math.exp(-k*.15) if k>=0 else 0)
    DS.layer_food(cv,d,('kama',),amp=amp)
    if k>=0:
        ripple(cv,k)
        sc=[.82,.92,1.07,.97,1.02,1.0][min(k,5)]; st_=ease(k/34); wb=max(0,1-k/12)
        jy=[0,10,-6,5,-3,2,-1,0][min(k,7)]; jx=1.4*math.sin(d*1.1)*math.exp(-k*.06)
        FD.placed(cv,*EP,d,4,lambda:FD.egg(cv,EP[0],EP[1],sc,jx,jy*.6,set_=st_,wob=wb),amp)
    if k>=0 : pass
    DS.layer_food(cv,d,('shii','spin','carr'),amp=amp)
    if k>=0: splash(cv,k)
    DS.rim_front(cv)
    # the hand
    if d<8: 
        pr=1 if d in(5,6,7) else 0
        hy=[0,1,2,2,1,4,6,2][d]
        cv.save(); cv.translate(0,hy-2); cv.drawImage(handegg(0,pr),0,0,SM)
        if d>=5:   # the crack runs round
            c=EC2+np.array([-8,6]); line(cv,[(c[0]-6,c[1]-34),(c[0]+5,c[1]-18),(c[0]-7,c[1]-4),(c[0]+6,c[1]+12),(c[0]-3,c[1]+30)],3,'#7a4a2a',wob=0,taper=.2)
        cv.restore()
    elif d<22:
        op=[.35,.75,.95,1.0,1.0][min(d-8,4)]; 
        ux,uy=0,0
        if d>=14: q=d-14; ux=[6,24,62,120,200,300,420,560][min(q,7)]; uy=[-4,-18,-46,-92,-150,-220,-300,-390][min(q,7)]
        if 8<=d<=12:
            if d>=9: fd=f/2-8; falling(cv,np.interp(fd,[0,1,2,3,4,5],[EC2[1]+50,452,505,585,660,720]),np.interp(fd,[0,1,2,3,4,5],[1,1.15,1.3,1.5,1.30,1.1]),fd<=3.2)
        cv.save(); cv.translate(ux,uy); cv.rotate(ux*.02,1500,300); cv.drawImage(handegg(op),0,0,SM); cv.restore()
        if 8<=d<=8: falling(cv,EC2[1]+50,.95,True)
    cv.restore()
    a=to_np(s)[...,:3].astype(np.float32)
    a=blend_screen(a,'#FFD79A',glowmap(500,0,1400,.9,1.8)*.20); dark=1-glowmap(930,500,1500,.75,.8); a=a*(1-dark[...,None]*np.array([.26,.36,.34],np.float32))
    st=steam_alpha(dens(ST[d+40]),levels=((.04,.09,.22),(.14,.22,.18),(.34,.46,.16)),soft=2.6); a=over(a,st*.95,'#FFF3DF')
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    k=f if 16<=f<28 else f//2*2
    a=zoom(hold(k,lambda:art(k)),1.0+.05*ease((f-30)/(N-30)),960,560)
    return finish(a,f,bloom=.20,vig=.16,grain=1.0,contrast=1.04,sat=1.07)
if __name__=='__main__': main('s4',N,frame)
