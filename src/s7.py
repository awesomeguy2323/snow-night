from fx import *
import dish as DS, food as FD
import s6
N=96
Z0=1.50; OX,OY=392,262
BP=np.array(FD.P(.10,.52))
def lift(d):
    """pinch height above broth, px"""
    return [0,0,6,10,14,40,96,170,250,322,382,428,458,474,480,478,470,466][d] if d<18 else 468+4*math.sin((d-18)*.45)*math.exp(-(d-18)*.04)
def sway(d,lag=0):
    k=max(0,d-9-lag); return 26*math.sin(k*.52)*math.exp(-k*.075)*(k>0)+3*math.sin(d*.22+lag)
NS=[(-92,30,0),(-58,12,1),(-26,-6,2),(4,-18,3),(36,-8,4),(70,10,5),(102,28,6)]
def strand_pts(i,d,side):
    h=lift(d); px=BP[0]+sway(d,0)*.6; py=BP[1]-h; w=26+9*abs(i-3)
    a=(i-3); top=py-20-8*(3-abs(a))
    return px,py,top
def noodle(cv,d,i,back):
    """one strand, draped over the sticks: rises from the broth on one side, falls on the other"""
    h=lift(d); px=BP[0]+sway(d)*.55; py=BP[1]-h; a=i-2.5
    off=a*23
    if h<24: return
    f=min(1,h/300)
    xb=BP[0]+a*(24+20*min(1,h/220))+8*math.sin(i*2.1); yb=BP[1]+96-6*abs(a)+6*math.sin(i*3)
    m1=sway(d,1.5+i*.15); m2=sway(d,3.2+i*.2)
    if back:    # the far leg
        xb=BP[0]+a*(26+26*min(1,h/220))+30; yb=BP[1]+62-5*abs(a)
        x0=px+off*.80+14; pts=[(x0,py+6-.423*(x0-px)-30),(px+off*.85+20,py+h*.16),(px+off*.95+26+m1*.5+5*math.sin(i+d*.3)*f,py+h*.46),(xb-6+m2*.35,py+h*.76),(xb,yb)]
    else:
        x0=px+off*.78-4; sl=py+6-.423*(x0-px); pts=[(x0,sl-22-4*math.sin(i*2.4)),(x0-2,sl+10),(px+off*.88-8,py+h*.18),(px+off*1.0-12+m1*.6+6*math.sin(i*1.7+d*.28)*f,py+h*.44),(xb-10+m2*.4+5*math.sin(i*2.3),py+h*.76),(xb,yb)]
    if h<130: p0,p1=np.array(pts[1 if not back else 0][:2]),np.array(pts[-1][:2]); pts=(pts[:2] if not back else pts[:1])+[tuple(p0+(p1-p0)*.36+[-3,0]),tuple(p0+(p1-p0)*.70+[-2,0]),pts[-1]]
    FD.strand(cv,pts,41,seed=200+i*13+(50 if back else 0),shadow=False if back else True,sh_off=(5,6),base='#EFD5A4' if back else '#FDECCB',shd='#D2A264' if back else '#E6BC80',deep=None if back else '#D7A566',lw=2.8)
def front(cv,d):
    """whatever lies nearer than the lifted strands: the front hank, carrots, onion, rim"""
    sh=lambda k:(2.2*math.sin(d*.42+k),1.3*math.cos(d*.36+k*1.7))
    def B(pts,n,sp,w,seed,k,**kw):
        dx,dy=sh(k); c=[(FD.P(*p)[0]+dx*(1+.4*math.sin(i*2+d*.3)),FD.P(*p)[1]+dy*(1+.4*math.cos(i*1.3+d*.35))) for i,p in enumerate(pts)]; FD.bundle(cv,c,n,sp,w,seed,**kw)
    cv.save(); cv.clipPath(poly(FD.E_RI),skia.ClipOp.kIntersect,True); cv.save(); cv.clipPath(poly(ell(*FD.BC,FD.BR[0]+8,FD.BR[1]+8)),skia.ClipOp.kIntersect,True)
    kw=dict(shd='#E8C48E',outl='#96633a',lw=2.3)
    B([(.18,1.06),(.06,.80),(.30,.56),(.62,.52),(.84,.66),(1.10,.62)],4,36,42,29,3.6,order=-1,**kw)
    B([(-1.12,.80),(-.78,.60),(-.42,.70),(-.14,.94),(.06,1.12)],4,36,42,33,4.0,**kw); B([(-.04,1.10),(.28,.90),(.62,.90),(.98,.72)],3,36,42,41,4.6,**kw)
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-200,FD.BC[1]+120,W+200,H+200)); FD.pool(cv,d); cv.restore(); cv.restore(); cv.restore()
    cv.save(); cv.clipPath(FD.FOODCLIP,skia.ClipOp.kIntersect,True)
    P=FD.P; FD.placed(cv,*P(.60,.34),d,5,lambda:FD.spinach(cv,*P(.64,.30),1.0,.35)); FD.placed(cv,*P(.30,.60),d,6,lambda:FD.carrot(cv,*P(.30,.60),1.0,.2)); FD.placed(cv,*P(.52,.62),d,7,lambda:FD.carrot(cv,*P(.53,.64),.9,.6)); FD.placed(cv,*P(-.66,.22),d,8,lambda:FD.carrot(cv,*P(-.70,.30),.9,1.0))
    for i in sorted(DS.NEGI,key=lambda q:q[1]-q[2]*.004): FD.negi(cv,*P(*i[:3]),*i[3:8],seed=i[8])
    cv.restore(); DS.rim_front(cv)
def stick(cv,d,k):
    px=BP[0]+sway(d)*.55; py=BP[1]-lift(d)+6; dip=max(0,30-lift(d))
    ang=-.40-(.0 if k else .045); ox,oy=(0,0) if k else (6,-30)
    open_=[20,12,4,0][d] if d<4 else 0
    ang-= (0 if k else open_*.004)
    dr=np.array([math.cos(ang),math.sin(ang)]); t0=-104+(40 if d<5 else 0); P0=np.array([px+ox,py+oy-(open_ if not k else 0)])
    ts=np.linspace(t0,1250,60); p=P0+dr*ts[:,None]+np.c_[np.zeros(60),np.zeros(60)]; w=np.interp(ts,[t0,t0+10,60,1250],[7,13,18,42])
    s=Shape(ribbon(p,w),raw=True)
    s.fill(cv,'#7a2f22'); nn=normals(p)
    sg=1 if (nn[:,1].mean()>0) else -1
    cv.drawPath(poly(np.vstack([p+nn*(sg*w*.10)[:,None],(p+nn*(sg*w*.5)[:,None])[::-1]])),paint('#4f1a18'))
    cv.drawPath(poly(ribbon(p-nn*(sg*w*.22)[:,None],w*.14)),paint('#E8A184'))
    j=ts>330; 
    for a,b in ((360,372),(384,390)):
        m=(ts>=a-12)&(ts<=b+12); q=P0+dr*np.linspace(a,b,4)[:,None]; cv.drawPath(poly(ribbon(q,np.interp(np.linspace(a,b,4),[60,1250],[18,42])*.96)),paint('#E9C26A'))
    ink(cv,resample(s.p,4,True),3.0,'#2e0f0e',closed=True,seed=k+1,wob=.2)
DRIP=[(9,-2.9,14),(12,2.9,16),(17,-2.8,24),(25,2.9,20),(34,-2.9,20)]
def drips(cv,d):
    for t0,a,v in DRIP:
        k=d-t0
        if k<0: continue
        x=BP[0]+a*40+sway(d)*.3; y0=BP[1]-lift(d)+lift(d)*.55; y=y0+8*k+12.0*k*k
        yb=BP[1]+30
        if y<yb:
            r=5; e=Shape([(x,y-14-k*4,1),(x+r*.8,y-2),(x+r*.75,y+5),(x,y+8),(x-r*.75,y+5),(x-r*.8,y-2)]); e.fill(cv,'#F6CB78'); e.ink(cv,1.2,'#B9772A'); cv.drawPath(poly(ell(x-1.5,y,1.6,2.4)),paint('#FFFFFF'))
def emit(F,i):
    for x,ph in ((520,0),(820,1.3),(1100,2.4),(1400,3.9)):
        if math.sin(i*.23+ph)>-.45: F.emit(x+50*math.sin(i*.17+ph),560+60*math.sin(ph*2),80,34,.080+.07*math.sin(i*.31+ph*2)**2,1.0,rough=1.5,vx=.5*math.sin(i*.3+ph))
    F.step(2,wind=.004*math.sin(i*.1)+.0006,tdiss=.975)
ST=steamcache('s7',N//2+42,emit,seed=41,buoy=.055,eps=.38,diss=.980)
# the wind-up: soft steam in front of the noodles as well
def art(f):
    d=f//2; t=f/24
    s=skia.Surface(W,H); cv=s.getCanvas(); push=1.0
    def cam(cv): cv.translate(W/2,H/2); cv.scale(push,push); cv.translate(-W/2,-H/2); cv.scale(Z0,Z0); cv.translate(-OX,-OY)
    cv.save(); cam(cv); cv.drawImage(s6.BGB,0,0,SM); DS.dish(cv,d,negi=DS.NEGI); cv.restore()
    a=to_np(s)[...,:3].astype(np.float32)
    # rack focus + steam haze between the pot and the lifted noodles
    k=ease((d-5)/10)
    if k>0: a=cv2.GaussianBlur(a,(0,0),.3+2.6*k)
    al=steam_alpha(dens(ST[d+40]),levels=((.04,.09,.22),(.14,.22,.20),(.34,.46,.16)),soft=2.6); a=over(a,np.clip(al*.95+.10*k,0,.8),'#FFEFD6')
    dark=1-glowmap(960,600,1450,.72,.8); a=a*(1-dark[...,None]*np.array([.36,.46,.42],np.float32))
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    cv.save(); cam(cv)
    for i in range(6): noodle(cv,d,i,True)
    stick(cv,d,0)
    for i in (0,5,1,4,2,3): noodle(cv,d,i,False)
    drips(cv,d); cv.restore()
    a=to_np(s)[...,:3].astype(np.float32)
    if d>=3:
        fs=skia.Surface(W,H); fc=fs.getCanvas(); cam(fc); front(fc,d); fr=fs.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType).astype(np.float32)
        if k>0: fr=cv2.GaussianBlur(fr,(0,0),.3+2.6*k)
        dk=(1-dark[...,None]*np.array([.36,.46,.42],np.float32)); hz=np.clip(al*.95+.10*k,0,.8)[...,None]*.5; fa=fr[...,3:]/255
        col_=fr[...,:3]*(1-hz)+np.array(rgb('#FFEFD6'),np.float32)*hz*fa; a=a*(1-fa)+col_*dk
    # the sticks lie over everything; only the strands they grip pass in front of the far one
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0); cv.save(); cam(cv)
    px=BP[0]+sway(d)*.55
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(px+(78 if lift(d)>=24 else -500),-500,2600,BP[1]+900)); stick(cv,d,0); cv.restore()
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-500,-500,2600,BP[1]+900)); stick(cv,d,1); cv.restore()
    cv.restore(); a=to_np(s)[...,:3].astype(np.float32)
    a=blend_screen(a,'#FFDCA0',glowmap(420,40,1300,.9,1.8)*.16)
    st=steam_alpha(dens(ST[min(len(ST)-1,d+22)][:,::-1]),levels=((.05,.12,.16),(.2,.32,.12)),soft=4.0); a=over(a,st*.55,'#FFF6E6')
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=zoom(hold(f//2,lambda:art(f//2*2)),1.0+.04*ease(f/N),960,540)
    return finish(a,f,bloom=.20,vig=.16,grain=1.0,contrast=1.04,sat=1.06)
if __name__=='__main__': main('s7',N,frame)
