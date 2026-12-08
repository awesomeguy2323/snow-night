from core import *
CX,CY=960,612
RO=(745,424); RI=(676,374); BC=(960,662); BR=(640,348)   # rim outer/inner radii, broth centre/radii
def P(u,v,z=0): return (BC[0]+BR[0]*u, BC[1]+BR[1]*v-z*0.83)
LT=(-0.55,-0.83)
OUT='#5a2f17'
SHADOW='#8a4a1e'

def cast(cv,shape,dx=9,dy=15,a=0.42,c='#7a3c12'):
    q=skia.Path(shape.path); m=skia.Matrix(); m.setTranslate(dx,dy); q.transform(m)
    cv.drawPath(q,paint(c,a,blend='Multiply'))

# ---------------- noodle ----------------
def strand(cv,pts,w=36,seed=0,shadow=True,base='#FCEBCB',shd='#E5BE84',hi='#FFFFFF',outl='#8c5628',raw=False,lw=2.6,gloss=True,deep=None,sh_off=(7,12)):
    p=np.asarray(pts,float) if raw else spline(pts,step=5)
    p=resample(p,5); n=len(p); L=arclen(p)
    ww=w*(1+0.05*noise1(n,26,seed+3))
    nn=normals(p)
    if shadow:
        q=poly(ribbon(p+np.array(sh_off),ww+3)); cv.drawPath(q,paint('#9a5518',0.50,blend='Multiply'))
    # body
    def rib(c,wid,a=1):
        cv.drawPath(_caps(p,wid),paint(c,a))
    cv.drawPath(_caps(p,ww+2*lw*0.8),paint(outl))
    rib(base,ww-lw*0.2)
    s=nn@np.array([0.5,0.86])     # + => normal faces away from light
    side=np.sign(s); m=np.abs(s)
    # shade band: on the side away from the light
    edge=(ww/2-lw*.1)
    inner=edge*(0.92-0.62*m)
    a=p+nn*(side*edge)[:,None]; b=p+nn*(side*inner)[:,None]
    _bands(cv,a,b,m>0.10,shd,1)
    if deep: 
        inner2=edge*(1.02-0.30*m); b2=p+nn*(side*inner2)[:,None]; _bands(cv,a,b2,m>0.3,deep,1)
    if gloss:
        r=np.random.default_rng(seed+77); pos=r.uniform(10,60)
        while pos<L[-1]-25:
            ln=r.uniform(26,92); i0=np.searchsorted(L,pos); i1=min(n-1,np.searchsorted(L,pos+ln))
            if i1-i0>3:
                k=slice(i0,i1); off=-(side[k]*edge[k]*0.42*np.maximum(m[k],.25))
                q=p[k]+nn[k]*off[:,None]; tt=np.linspace(0,1,i1-i0); wd=w*0.15*np.sqrt(np.sin(np.pi*np.clip(tt,.02,.98)))
                cv.drawPath(poly(ribbon(q,wd)),paint(hi,0.96))
            pos+=ln+r.uniform(30,140)
    return p
def _caps(p,w):
    w=np.broadcast_to(np.asarray(w,float),(len(p),))
    r=ribbon(p,w); pth=poly(r)
    for k in (0,-1): pth.addCircle(float(p[k,0]),float(p[k,1]),float(w[k]/2*0.92))
    return pth
def _bands(cv,a,b,mask,c,al):
    n=len(a); i=0
    while i<n:
        if mask[i]:
            j=i
            while j+1<n and mask[j+1]: j+=1
            if j-i>2: cv.drawPath(poly(np.vstack([a[i:j+1],b[i:j+1][::-1]])),paint(c,al))
            i=j+1
        else: i+=1
def bundle(cv,center,n,spread,w=36,seed=0,order=1,**k):
    """a folded hank: n strands offset across a guide curve (screen coords)"""
    c=spline(center,step=6); c=resample(c,6); nn=normals(c); r=np.random.default_rng(seed)
    T=np.linspace(0,1,len(c)); idx=range(n) if order>0 else range(n-1,-1,-1)
    for i in idx:
        o=(i-(n-1)/2)*spread; jit=noise1(len(c),34,seed+i*7)*spread*0.34+np.linspace(-1,1,len(c))*r.normal(0,spread*.30)
        q=c+nn*(o+jit)[:,None]
        a=int(len(c)*r.uniform(0,0.03)); b=len(c)-int(len(c)*r.uniform(0,0.03))
        strand(cv,q[a:b],w*(1+r.uniform(-.05,.05)),seed+i*31,raw=True,**k)

# ---------------- egg ----------------
def egg(cv,x,y,s=1.0,jx=0,jy=0,set_=1.0,seed=3,shadow=True,wob=0.0):
    """poached egg. jx,jy yolk jiggle; set_ 0..1 how set the white is"""
    t=np.linspace(0,2*math.pi,150,endpoint=False)
    r=1+.10*np.sin(2*t+.8)+.07*np.sin(3*t+2.1)+.045*np.sin(5*t+.4)+.03*np.sin(8*t)+wob*.04*np.sin(4*t+wob*9)
    mk=lambda k,ox=0,oy=0: Shape(np.c_[x+ox+232*s*k*r*np.cos(t), y+oy+142*s*k*r*np.sin(t)],raw=True)
    out=mk(1.07); wh=mk(1.0); r3=r+.07*np.sin(4*t+1.3)+.05*np.sin(7*t+.2)+.03*np.sin(11*t); wsp=Shape(np.c_[x+232*s*1.13*r3*np.cos(t),y+4+142*s*1.17*r3*np.sin(t)],raw=True); wsp.fill(cv,'#FBEBC6',.30+.25*set_)
    if shadow: cast(cv,wh,6,11,0.40)
    out.fill(cv,'#F9DFA6',0.55+.3*set_)
    wh.fill(cv,mixc('#F6E7BC','#FFFAEE',set_),.42+.58*set_)
    wh.shade(cv,-9*s,-12*s,'#EBD2A0',.4+.6*set_)
    inner=mk(.80,-4,-4)
    def folds():
        for k,(a0,a1,rr) in enumerate([(0.2,1.1,.86),(1.5,2.2,.84),(2.5,3.3,.88),(3.6,4.4,.82),(5.0,5.9,.86)]):
            tt=np.linspace(a0,a1,40); q=np.c_[x+232*s*rr*np.cos(tt)*(1+.05*np.sin(5*tt)), y+142*s*rr*np.sin(tt)*(1+.05*np.sin(5*tt))]
            ink(cv,q,2.6*s,'#E3C48D',seed=seed+k,taper=.5)
        # glossy wet highlights on the white
        for a0,a1,rr,wd in [(3.35,4.05,.90,11),(4.25,4.42,.90,9),(2.55,2.85,.91,8),(0.55,0.95,.74,6)]:
            tt=np.linspace(a0,a1,40); rrr=rr*(1+.10*np.sin(2*tt+.8)+.07*np.sin(3*tt+2.1))
            q=np.c_[x+232*s*rrr*np.cos(tt), y+142*s*rrr*np.sin(tt)]
            cv.drawPath(poly(ribbon(q,wd*s*np.sqrt(np.sin(np.pi*np.linspace(.03,.97,40))))),paint('#FFFFFF'))
    within(cv,wh,folds)
    wh.ink(cv,2.4*s,'#a0703c',seed=seed)
    # yolk
    yx,yy=x-10*s+jx,y-22*s+jy; rx,ry=104*s,80*s
    sh=Shape(ell(yx+12*s,yy+17*s,rx*1.03,ry*1.03),raw=True); sh.fill(cv,'#E9CD98')
    yk=Shape(ell(yx,yy,rx,ry),raw=True); yk.fill(cv,'#FFB01C')
    yk.shade(cv,-20*s,-19*s,'#F58E0E')
    def sheen():
        cv.drawPath(poly(ell(yx-20*s,yy-20*s,rx*.70,ry*.66)),paint('#FFC637'))
        # bounce light along lower edge
        tt=np.linspace(0.35,1.65,50); q=np.c_[yx+rx*.88*np.cos(tt),yy+ry*.87*np.sin(tt)]
        cv.drawPath(poly(ribbon(q,9*s*np.sin(np.pi*np.linspace(.02,.98,50)))),paint('#FFD765'))
    within(cv,yk,sheen)
    yk.ink(cv,2.7*s,'#b9580c',seed=seed+1)
    # window-shaped hard highlight
    hi=Shape([(yx-66*s,yy-22*s),(yx-52*s,yy-46*s),(yx-22*s,yy-60*s),(yx-6*s,yy-58*s),(yx-14*s,yy-38*s),(yx-34*s,yy-28*s),(yx-50*s,yy-8*s),(yx-62*s,yy-6*s)])
    hi.fill(cv,'#FFFDF2')
    Shape(ell(yx+16*s,yy-52*s,12*s,7*s,.3),raw=True).fill(cv,'#FFFDF2')
    Shape(ell(yx-68*s,yy+10*s,5*s,9*s,.2),raw=True).fill(cv,'#FFF3C9')

# ---------------- tempura prawn ----------------
def tempura(cv,pts,s=1.0,seed=5,shadow=True):
    c=resample(spline(pts,step=4),4); n=len(c); L=arclen(c); T=L/L[-1]; nn=normals(c); r=np.random.default_rng(seed)
    prof=np.interp(T,[0,.05,.16,.4,.7,.9,1],[18,44,58,60,52,38,26])*s
    def side(sg,k):
        b=np.abs(noise1(n,5.5,seed+k))*13*s+np.abs(noise1(n,2.5,seed+k+1))*6*s+noise1(n,30,seed+k+2)*5*s
        return c+nn*(sg*(prof+b))[:,None]
    A=side(1,1); B=side(-1,5)
    # tail direction
    e=c[-1]; d=c[-1]-c[-8]; d/=np.hypot(*d); pn=np.array([-d[1],d[0]])
    def lobe(ang,ln,wd):
        ca,sa=math.cos(ang),math.sin(ang); dd=np.array([d[0]*ca-d[1]*sa,d[0]*sa+d[1]*ca]); pp=np.array([-dd[1],dd[0]])
        b=e-d*14*s
        return Shape([tuple(b-pp*10*s),tuple(b+dd*ln*.5*s-pp*wd*s),tuple(b+dd*ln*.95*s-pp*wd*.55*s),tuple(b+dd*ln*s),tuple(b+dd*ln*.9*s+pp*wd*.6*s),tuple(b+dd*ln*.45*s+pp*wd*.9*s),tuple(b+pp*10*s)])
    body=Shape(np.vstack([A,B[::-1]]),raw=True)
    lobes=[(lobe(-.55,96,22),'#E4572C'),(lobe(.55,92,22),'#D9481F'),(lobe(0,104,20),'#F06A38')]
    if shadow:
        cast(cv,body,11,18,.45)
        for l,_ in lobes: cast(cv,l,9,14,.4)
    for l,cc in lobes:
        l.fill(cv,cc); l.shade(cv,-5,-7,'#B8341A'); l.ink(cv,2.6*s,'#6b1d0c',seed=seed)
        b=l.p.mean(0); 
        q=np.array([e+(b-e)*k for k in np.linspace(.3,1.5,12)]); ink(cv,q-np.array([3,4])*s,3.2*s,'#FFB08A',taper=.5,seed=2)
    body.fill(cv,'#EFB24A')
    def inner():
        # shadow side, ragged edge
        sg=1 if (nn@np.array([.5,.86])).mean()>0 else -1
        k=np.abs(noise1(n,5,seed+30))*16*s+noise1(n,18,seed+31)*8*s
        a=c+nn*(sg*(prof+40*s))[:,None]; b=c+nn*(sg*(prof*.22+k))[:,None]
        cv.drawPath(poly(np.vstack([a,b[::-1]])),paint('#D68C2E'))
        b=c+nn*(sg*(prof*.68+k*.7))[:,None]; cv.drawPath(poly(np.vstack([a,b[::-1]])),paint('#B9691F'))
        # lit crust nodules
        for i in range(int(46)):
            j=r.integers(4,n-4); off=r.uniform(-.95,.9)*sg*-1; ctr=c[j]+nn[j]*off*prof[j]
            lit=off*(-1)*sg  # >0 lit side roughly
            sz=r.uniform(5,13)*s; blob=_blob(ctr,sz,sz*.72,r)
            side_=(nn[j]*off)@np.array([.5,.86])
            base='#FBD57E' if side_<0.1 else '#E6A53F'
            dk='#B9691F' if side_<0.1 else '#9c5216'
            cv.drawPath(poly(blob+np.array([2.5,3.5])*s),paint(dk)); cv.drawPath(poly(blob),paint(base))
            if side_<-.1 and r.random()<.55: cv.drawPath(poly(_blob(ctr-np.array([1.5,2])*s,sz*.38,sz*.26,r)),paint('#FFF6D6'))
        for i in range(20):
            j=r.integers(6,n-6); off=r.uniform(-.8,.8); ctr=c[j]+nn[j]*off*prof[j]; a0=r.uniform(0,6.28)
            q=ell(ctr[0],ctr[1],r.uniform(5,11)*s,r.uniform(4,8)*s,0,14,a0,a0+r.uniform(1.4,2.6)); ink(cv,q,2.0*s,'#9c5216',taper=.5,seed=int(r.integers(999)))
    within(cv,body,inner)
    # lacy batter flakes round the silhouette
    for i in range(26):
        j=r.integers(2,n-10); sg=r.choice([-1,1]); ctr=c[j]+nn[j]*sg*(prof[j]+r.uniform(2,11)*s); sz=r.uniform(5,10)*s
        f=Shape(_blob(ctr,sz,sz*.8,r),raw=True); lit=(nn[j]*sg)@np.array([.5,.86])<0
        f.fill(cv,'#F6C766' if lit else '#C97C28'); f.ink(cv,2.0*s,'#8a4a17',seed=i)
    body.ink(cv,2.9*s,'#7a3d12',seed=seed)
    # oily glints
    for k in range(9):
        j=r.integers(8,n-8); off=-r.uniform(.2,.7)*(1 if (nn[j]@np.array([.5,.86]))>0 else -1); ctr=c[j]+nn[j]*off*prof[j]
        cv.drawPath(poly(_blob(ctr,r.uniform(4,8)*s,r.uniform(2,3.5)*s,r)),paint('#FFFBEA'))
def _blob(c,rx,ry,r,n=18):
    t=np.linspace(0,2*math.pi,n,endpoint=False); k=1+.16*np.sin(2*t+r.uniform(0,6))+.12*np.sin(3*t+r.uniform(0,6))
    a=r.uniform(-.5,.5); x=rx*k*np.cos(t); y=ry*k*np.sin(t)
    return resample(np.c_[c[0]+x*math.cos(a)-y*math.sin(a), c[1]+x*math.sin(a)+y*math.cos(a)],2.0,True)

# ---------------- shiitake ----------------
def shiitake(cv,x,y,s=1.0,rot=0.0,seed=9,shadow=True):
    t=np.linspace(0,2*math.pi,140,endpoint=False); k=1+.025*np.sin(3*t+1)+.018*np.sin(5*t)
    cap=Shape(np.c_[x+128*s*k*np.cos(t),y+86*s*k*np.sin(t)],raw=True)
    rim=Shape(np.c_[x+130*s*k*np.cos(t),y+20*s+88*s*k*np.sin(t)],raw=True)
    if shadow: cast(cv,rim,9,14,.45)
    rim.fill(cv,'#C99A5E').shade(cv,-4,-9,'#A0713E').ink(cv,2.8*s,OUT,seed=seed)
    cap.fill(cv,'#7E4B27')
    cap.shade(cv,-20*s,-19*s,'#5f3419')
    def inner():
        cv.drawPath(poly(wobble(ell(x-22*s,y-18*s,92*s,52*s),2,30,seed,True)),paint('#94602F'))
        # skin flecks
        r=np.random.default_rng(seed)
        for i in range(26):
            a=r.uniform(0,6.28); rr=r.uniform(.72,.97); c=(x+128*s*rr*math.cos(a),y+86*s*rr*math.sin(a))
            cv.drawPath(poly(_blob(c,r.uniform(3,7)*s,r.uniform(2,4)*s,r)),paint('#B98650' if a>2.6 and a<5.6 else '#4d2912',.8))
        tt=np.linspace(.2,2.3,60); q=np.c_[x+120*s*np.cos(tt),y+79*s*np.sin(tt)]; cv.drawPath(poly(ribbon(q,6*s*np.sin(np.pi*np.linspace(.02,.98,60)))),paint('#A06A36'))
        # star cut, three grooves
        for g in range(3):
            a=rot+g*math.pi/3; dx,dy=math.cos(a)*92*s,math.sin(a)*60*s
            p0=np.array([x-6*s-dx,y-7*s-dy]); p1=np.array([x-6*s+dx,y-7*s+dy]); d=(p1-p0)/np.hypot(*(p1-p0)); pn=np.array([-d[1],d[0]]); m=(p0+p1)/2; wd=(10+3*abs(math.sin(a)))*s
            lens=Shape([(*p0,1),tuple(m+pn*wd-d*34*s),tuple(m+pn*wd+d*34*s),(*p1,1),tuple(m-pn*wd+d*34*s),tuple(m-pn*wd-d*34*s)])
            lens.fill(cv,'#F3E0B6')
            h=Shape([(*p0,1),(*m,),(*p1,1),tuple(m-pn*wd*np.sign(pn[1] or 1)*1.0+d*34*s),tuple(m-pn*wd*np.sign(pn[1] or 1)-d*34*s)]); 
            within(cv,lens,lambda:h.fill(cv,'#D3AC72'))
            lens.ink(cv,1.8*s,'#5a2f17',seed=g)
    within(cv,cap,inner)
    cap.ink(cv,2.9*s,'#45230f',seed=seed+1)
    for a0,a1,rr,wd in [(3.5,4.35,.86,10),(4.5,4.66,.86,8)]:
        tt=np.linspace(a0,a1,40); q=np.c_[x+128*s*rr*np.cos(tt),y+86*s*rr*np.sin(tt)]
        cv.drawPath(poly(ribbon(q,wd*s*np.sqrt(np.sin(np.pi*np.linspace(.03,.97,40))))),paint('#FFEFD2'))

# ---------------- kamaboko ----------------
def kamaboko(cv,x,y,n=3,s=1.0,dx=58,dy=16,rot=-.12,seed=2):
    for i in range(n):
        cx,cy=x+i*dx*s,y+i*dy*s; w,h=84*s,104*s
        arch=lambda g:[(-w*g,0,1),(-w*g*1.0,-h*g*.50),(-w*g*.62,-h*g*.92),(0,-h*g*1.04),(w*g*.62,-h*g*.92),(w*g,-h*g*.50),(w*g,0,1)]
        tr=lambda pts,ox=0,oy=0:[tuple(xf([p[:2]],cx+ox,cy+oy,rot)[0])+tuple(p[2:]) for p in pts]
        back=Shape(tr(arch(1.0),-16*s,7*s)); cast(cv,back,8,12,.4)
        back.fill(cv,'#E3708A').shade(cv,-5,-6,'#C95573').ink(cv,2.5*s,'#7d2d3f',seed=seed+i)
        f=Shape(tr(arch(1.0))); f.fill(cv,'#F58FA6')
        inn=Shape(tr(arch(.80)))
        def fi():
            inn.fill(cv,'#FFF7EA')
            inn.shade(cv,-11*s,-7*s,'#F0DCC4')
        within(cv,f,fi)
        # highlight on the pink skin
        q=np.array(tr([(-w*.9,-h*.45),(-w*.6,-h*.84),(-w*.1,-h*.96)])); cv.drawPath(poly(ribbon(spline(q),7*s*np.sin(np.pi*np.linspace(.03,.97,len(spline(q)))))),paint('#FFE3E6'))
        q=np.array(tr([(-w*.58,-h*.28),(-w*.5,-h*.52),(-w*.3,-h*.66)])); sp=spline(q); cv.drawPath(poly(ribbon(sp,9*s*np.sin(np.pi*np.linspace(.03,.97,len(sp))))),paint('#FFFFFF'))
        f.ink(cv,2.6*s,'#8a3a48',seed=seed+i+5)

# ---------------- carrot flower ----------------
def carrot(cv,x,y,s=1.0,rot=0.0,seed=1,thick=18,k=.70,shadow=True):
    t=np.linspace(0,2*math.pi,160,endpoint=False)
    rr=.76+.26*np.abs(np.cos(2.5*t))**.75
    prj=lambda a,r,oy=0:(x+86*s*r*np.cos(a+rot), y+oy+86*s*k*r*np.sin(a+rot))
    top=Shape(np.c_[prj(t,rr)],raw=True); bot=Shape(np.c_[prj(t,rr,thick*s)],raw=True)
    top=Shape(np.stack(prj(t,rr),1),raw=True); bot=Shape(np.stack(prj(t,rr,thick*s),1),raw=True)
    hull=skia.Op(top.path,bot.path,skia.PathOp.kUnion_PathOp)
    if shadow: cast(cv,bot,9,13,.42)
    for o in np.linspace(thick,0,6):
        m=Shape(top.p+[0,o*s],raw=True); m.fill(cv,'#CF5614')
    bot.ink(cv,2.6*s,'#7c2c08',seed=seed); 
    for o in np.linspace(thick-1,0,6): Shape(top.p+[0,o*s],raw=True).fill(cv,'#D4591a')
    top.fill(cv,'#F58A2E')
    def fac():
        for i in range(5):
            a=2*math.pi*(i+.5)/5      # notch
            nt=prj(a,.80); ce=prj(0,0); md=prj(a-2*math.pi/10,1.06); q=prj(a-.30,.60)
            Shape([(*ce,1),tuple(prj(a-.12,.45)),(*nt,1),tuple(prj(a-.33,.98)),tuple(prj(a-.42,.62))]).fill(cv,'#E2691A')
            Shape([(*ce,1),tuple(prj(a+.10,.45)),(*nt,1),tuple(prj(a+.16,.6))]).fill(cv,'#FFB35C')
            ink(cv,spline([ce,prj(a-.05,.45),nt]),2.2*s,'#9c3d0b',taper=(0,.4),seed=i)
            # wet highlight on each petal
            b=a-2*math.pi/10+.10; h=[prj(b-.16,.80),prj(b,.88),prj(b+.18,.83)]; sp=spline(h)
            c_=prj(b,.85)
            if (c_[0]-x)*.55+(c_[1]-y)*.83<25*s: cv.drawPath(poly(ribbon(sp,9*s*np.sin(np.pi*np.linspace(.05,.95,len(sp))))),paint('#FFF1D8'))
    within(cv,top,fac)
    Shape(np.stack(prj(t,np.full_like(t,.14)),1),raw=True).fill(cv,'#FFB35C').ink(cv,1.6*s,'#9c3d0b')
    top.ink(cv,2.7*s,'#7c2c08',seed=seed+2)

# ---------------- spring onion ring ----------------
def negi(cv,x,y,r=14,rot=0,tilt=.6,kind=0,h=9,lw=1.8,shadow=True,seed=0):
    g=[('#6FAE3E','#A9D65E','#EEF6C4','#4a7d2b'),('#4F9238','#86C150','#DDEFA4','#3a6a24'),('#A5CF63','#D3EA98','#FBFCE6','#6b9a3c')][kind%3]
    e0=ell(x,y,r,r*tilt,rot,36); e1=e0+[0,h]
    from_=np.vstack([e0,e1]); hull=cv2.convexHull(from_.astype(np.float32))[:,0,:]
    b=Shape(hull,raw=True)
    if shadow: cast(cv,b,4,6,.38)
    b.fill(cv,g[0]); b.shade(cv,-r*.35,-2,g[3]); 
    ink(cv,resample(hull,2.0,True),lw*1.15,'#2c5220',closed=True,seed=seed)
    Shape(e0,raw=True).fill(cv,g[1])
    Shape(ell(x,y,r*.74,r*.74*tilt,rot,30),raw=True).fill(cv,g[2])
    hole=Shape(ell(x,y,r*.40,r*.40*tilt,rot,24),raw=True).fill(cv,g[3])
    q=ell(x,y,r*.57,r*.57*tilt,rot,30); ink(cv,q,lw*.55,g[0],closed=True,wob=0)
    ink(cv,e0,lw*.8,'#2c5220',closed=True,wob=0,seed=seed)
    tt=np.linspace(3.5,4.5,14); q=np.c_[x+r*.86*np.cos(tt),y+r*.86*tilt*np.sin(tt)]; cv.drawPath(poly(ribbon(q,r*.16)),paint('#FFFFFF',.9))

# ---------------- spinach ----------------
def spinach(cv,x,y,s=1.0,rot=0,seed=4):
    r=np.random.default_rng(seed)
    tr=lambda pts:[tuple(xf([p[:2]],x,y,rot,s,s*.8)[0])+tuple(p[2:]) for p in pts]
    leaves=[((-30,10),(-120,-34),(-190,-10),34),((-20,20),(-110,34),(-170,70),32),((0,0),(-60,-60),(-120,-86),30),((10,10),(-70,6),(-150,28),38),((20,24),(-40,56),(-96,96),30),((24,8),(-30,-20),(-92,-34),36)]
    stems=[((104,8),(60,-4),(10,0)),((108,22),(64,24),(10,18)),((102,34),(60,42),(16,28)),((100,-6),(54,-22),(0,-12))]
    for i,st in enumerate(stems):
        p=spline(tr(st)); cv.drawPath(poly(ribbon(p+[5,10],22*s)),paint('#7a3c12',.4,blend='Multiply'))
        cv.drawPath(_caps(p,20*s+4),paint('#2f5a22')); cv.drawPath(_caps(p,20*s),paint('#86B854'))
        cv.drawPath(poly(ribbon(p+np.array([1,5])*s,7*s)),paint('#5F9440')); cv.drawPath(poly(ribbon(p+np.array([-1,-5])*s,3.5*s)),paint('#DDF2A8'))
    for i,(a,b,c,wd) in enumerate(leaves):
        p=resample(spline(tr([a,b,c])),4); n=len(p); T=np.linspace(0,1,n)
        w=2*wd*s*np.interp(T,[0,.2,.55,.85,1],[.35,.85,1,.6,.04])*(1+.10*noise1(n,5,seed+i)); nn=normals(p)
        sh=Shape(ribbon(p,w),raw=True); cast(cv,sh,6,10,.4)
        sh.fill(cv,['#3E8040','#347237','#468A43'][i%3])
        def ins():
            q=p+nn*(w*.25)[:,None]; k=nn@np.array([.5,.86])
            sgn=1 if k.mean()>0 else -1
            a_=p; b_=p+nn*(sgn*w*.6)[:,None]; cv.drawPath(poly(np.vstack([a_,b_[::-1]])),paint('#265b31'))
            ink(cv,p,3.0*s,'#8CC46A',taper=(0,.6),seed=i)
            for f in (.25,.42,.58,.72):
                j=int(n*f)
                for sg in (-1,1):
                    e=min(n-1,j+int(n*.16)); q=spline([p[j],p[(j+e)//2]+nn[(j+e)//2]*sg*w[j]*.22,p[e]+nn[e]*sg*w[e]*.42]); ink(cv,q,2.0*s,'#69A957',taper=(0,.6))
            q=p+nn*(-sgn*w*.27)[:,None]; k0,k1=int(n*.2),int(n*.5); cv.drawPath(poly(ribbon(q[k0:k1],6*s*np.sin(np.pi*np.linspace(.03,.97,k1-k0)))),paint('#E4F6BE'))
        within(cv,sh,ins); sh.ink(cv,2.5*s,'#1c4022',seed=seed+i)

# ---------------- pot ----------------
def ring(outer,inner):
    p=poly(outer); q=poly(inner); r=skia.Path(p); r.addPath(q); r.setFillType(skia.PathFillType.kEvenOdd); return r
def pot_back(cv,lit=1.0):
    """outside belly + handles + inner wall, everything under the food"""
    # belly
    b=Shape([(CX-RO[0],CY,1),(CX-RO[0]+10,CY+90),(CX-RO[0]+96,CY+300),(CX-430,CY+520),(CX,CY+600),(CX+430,CY+520),(CX+RO[0]-96,CY+300),(CX+RO[0]-10,CY+90),(CX+RO[0],CY,1),(CX,CY-60)])
    for sg in (-1,1):
        h=lambda p:[(CX+sg*a,b_)+tuple(c) for a,b_,*c in p]
        o=Shape(h([(690,CY+10,1),(760,CY-18),(842,CY-6),(884,CY+40),(872,CY+96),(800,CY+128),(706,CY+120,1)]))
        o.fill(cv,'#5f3a26'); o.shade(cv,-8,-22,'#3f2318')
        def ho():
            q=spline(h([(720,CY+4),(800,CY+2),(860,CY+40)])); cv.drawPath(poly(ribbon(q,16*np.sin(np.pi*np.linspace(.04,.96,len(q))))),paint('#a56d45'))
            q=spline(h([(742,CY+0),(800,CY-4),(838,CY+16)])); cv.drawPath(poly(ribbon(q,6*np.sin(np.pi*np.linspace(.04,.96,len(q))))),paint('#e8b98a'))
        within(cv,o,ho)
        o.ink(cv,3.6,'#2e170d',seed=3+sg)
    b.fill(cv,'#5a3524')
    def bi():
        lingrad(cv,0,CY+300,0,1080,'#5a3524',0,'#371d14',.9)
        r=np.random.default_rng(4)
        # cream slip band, brushed
        for k in range(44):
            a0=r.uniform(.15,2.8); a1=a0+r.uniform(.15,.7); f=r.uniform(1.06,1.125); yy=CY+r.uniform(26,66)
            t=np.linspace(a0,a1,30); q=np.c_[CX+RO[0]*f*.985*np.cos(t),yy+RO[1]*f*np.sin(t)]
            cv.drawPath(poly(ribbon(q,r.uniform(3,11)*np.sin(np.pi*np.linspace(.02,.98,30)))),paint('#d9b88a',r.uniform(.25,.75)))
        lingrad(cv,960,0,1720,0,'#2a1230',0,'#2a1230',.45,blend='Multiply')
    within(cv,b,bi); b.ink(cv,3.6,'#2e170d',seed=8)
    # rim ring base
    cv.drawPath(poly(ell(CX,CY,*RO)),paint('#9c5c36'))
    # inner wall
    iw=Shape(ell(CX,CY,*RI),raw=True); iw.fill(cv,'#E6CB98')
    def wall():
        # shadow under rim (far-left) and bounce
        q=skia.Path(poly(ell(CX+26,CY+34,RI[0],RI[1]))); q.toggleInverseFillType(); cv.drawPath(q,paint('#C29559'))
        q=skia.Path(poly(ell(CX+10,CY+14,RI[0],RI[1]))); q.toggleInverseFillType(); cv.drawPath(q,paint('#9a6a3a'))
        r=np.random.default_rng(6)
        for k in range(46):   # glaze crackle and brush rings
            a0=r.uniform(3.3,6.1); t=np.linspace(a0,a0+r.uniform(.05,.3),16); f=r.uniform(.945,.995); q=np.c_[CX+RI[0]*f*np.cos(t),CY+14+RI[1]*f*np.sin(t)]
            ink(cv,q,r.uniform(1,2.4),'#b98d55',a=.5,taper=.5,seed=k)
        # broth stain line
        t=np.linspace(math.pi,2*math.pi,200); q=np.c_[BC[0]+(BR[0]+12)*np.cos(t),BC[1]-14+(BR[1]+4)*np.sin(t)]
        ink(cv,q,9,'#c6883c',a=.75,taper=.1,seed=2)
    within(cv,iw,wall)
def pot_front(cv):
    """rim on top of the food"""
    rg=ring(ell(CX,CY,*RO),ell(CX,CY,*RI))
    cv.save(); cv.clipPath(rg,skia.ClipOp.kIntersect,True)
    cv.drawPath(rg,paint('#A7643A'))
    # shade: outer slope on right/bottom, inner lip
    q=skia.Path(poly(ell(CX-12,CY-10,RO[0]-10,RO[1]-8))); q.toggleInverseFillType(); cv.drawPath(q,paint('#7a4124'))
    cv.drawPath(ring(ell(CX,CY,RI[0]+20,RI[1]+14),ell(CX,CY,RI[0]-4,RI[1]-4)),paint('#8a4d2b'))
    cv.drawPath(ring(ell(CX+7,CY+6,RI[0]+16,RI[1]+12),ell(CX,CY,RI[0]-4,RI[1]-4)),paint('#6b3820'))
    # top highlight bands
    for a0,a1,f,w,c in [(2.9,5.35,.955,15,'#CF8D58'),(3.5,4.75,.957,8,'#F3C590'),(4.9,5.06,.957,7,'#F3C590'),(0.6,1.5,.955,9,'#C27E4B'),(.35,.5,.955,7,'#C27E4B'),(5.5,5.9,.955,9,'#C08050')]:
        t=np.linspace(a0,a1,160); q=np.c_[CX+RO[0]*f*np.cos(t),CY+RO[1]*f*np.sin(t)]
        cv.drawPath(poly(ribbon(q,w*np.sqrt(np.sin(np.pi*np.linspace(.004,.996,160))))),paint(c))
    r=np.random.default_rng(12)
    for k in range(260):
        a=r.uniform(0,6.28); f=r.uniform(.915,.998); x,y=CX+RO[0]*f*math.cos(a),CY+RO[1]*f*math.sin(a)
        cv.drawPath(poly(_blob((x,y),r.uniform(1,3.2),r.uniform(.8,2.2),r,10)),paint(['#5a2d17','#d79b66','#5a2d17'][k%3],.55))
    cv.restore()
    ink(cv,ell(CX,CY,*RO),3.8,'#34190d',closed=True,seed=4,lightdir=(.3,.9))
    ink(cv,ell(CX,CY,*RI),2.8,'#4b2714',closed=True,seed=5)
def broth(cv,t=0):
    b=Shape(ell(*BC,*BR),raw=True); b.fill(cv,'#D9962F')
    def ins():
        radial(cv,BC[0],BC[1]+40,700,'#A9590F',.75,blend='SrcOver',sy=.55)
        q=skia.Path(poly(wobble(ell(BC[0]-6,BC[1]-4,BR[0]-34,BR[1]-24),4,60,3,True))); q.toggleInverseFillType(); cv.drawPath(q,paint('#E4A53C'))
        q=skia.Path(poly(wobble(ell(BC[0]-2,BC[1]+2,BR[0]-11,BR[1]-8),2,60,5,True))); q.toggleInverseFillType(); cv.drawPath(q,paint('#FBD98A'))
    within(cv,b,ins)
def oil(cv,seed=1,n=44,t=0):
    r=np.random.default_rng(seed)
    for i in range(n):
        a=r.uniform(0,6.28); f=math.sqrt(r.uniform(.1,.95)); sz=r.choice([6,9,13,20,28],p=[.3,.3,.2,.14,.06])
        dx=3*math.sin(t*.35+i); dy=1.6*math.cos(t*.3+i*2)
        x,y=P(f*math.cos(a),f*math.sin(a)); x+=dx;y+=dy
        e=ell(x,y,sz,sz*.56); cv.drawPath(poly(e),paint('#F2BE57',.8)); ink(cv,e,1.4,'#FFE6A6',closed=True,wob=0,a=.9)
        tt=np.linspace(3.3,4.6,12); q=np.c_[x+sz*.7*np.cos(tt),y+sz*.4*np.sin(tt)]; cv.drawPath(poly(ribbon(q,max(1.6,sz*.14))),paint('#FFFFFF',.95))

# =================== painted ("harmony") pot, cached ===================
from brush import stroke,jitter,arc_strokes
_cache={}
def wob_ell(cx,cy,rx,ry,amp=3.0,seed=0,n=400):
    t=np.linspace(0,2*math.pi,n,endpoint=False); k=noise1(n,50,seed,True)*amp
    return np.c_[cx+(rx+k)*np.cos(t),cy+(ry+k*.6)*np.sin(t)]
E_RO=wob_ell(CX,CY,*RO,4,1); E_RI=wob_ell(CX,CY,*RI,3,2)
def _img(fn,key):
    if key not in _cache:
        s=skia.Surface(W*2,H*2); c_=s.getCanvas(); c_.scale(2,2); fn(c_)
        im=s.makeImageSnapshot(); s2=skia.Surface(W,H); c2=s2.getCanvas(); c2.drawImageRect(im,skia.Rect.MakeWH(W,H),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); _cache[key]=s2.makeImageSnapshot()
    return _cache[key]
def _ang_lit(a): return .5+.5*math.cos(a-math.radians(232))     # lamp from upper left
def _pot_under(cv):
    r=np.random.default_rng(2)
    # handles
    for sg in (-1,1):
        h=lambda p:[(CX+sg*a,b_)+tuple(c) for a,b_,*c in p]
        o=Shape(h([(700,CY+2,1),(776,CY-22),(856,CY-8),(900,CY+40),(890,CY+98),(816,CY+134),(706,CY+126,1)]))
        o.fill(cv,'#65402a'); o.clip(cv)
        Shape(h([(700,CY+70),(800,CY+86),(880,CY+60),(930,CY+60),(900,CY+150),(700,CY+150)])).fill(cv,'#432518')
        for i in range(70):
            a=r.uniform(0,1); p=np.array(h([(700+a*190,CY+r.uniform(-20,130)),(740+a*190,CY+r.uniform(-20,130))])); yy=(p[0,1]-CY)/130
            stroke(cv,np.vstack([p[0]-[0,yy*yy*8],p.mean(0)+[0,-4],p[1]+[0,6]]),r.uniform(16,34),jitter(mixc('#7d5236','#3d2216',np.clip(yy+(.25 if sg>0 else 0),0,1)),r,dv=3,ds=3),r.uniform(.15,.35),'soft',i%6)
        q=spline(h([(724,CY+4),(800,CY-8),(866,CY+26)])); stroke(cv,q,15,rgb('#b98258'),.9,'gou',2); stroke(cv,q[8:-14]-[2,3],6,rgb('#efc79a'),.95,'gou',3)
        cv.restore(); o.ink(cv,3.4,'#2e170d',seed=3+sg)
    b=Shape([(CX-RO[0],CY,1),(CX-RO[0]-2,CY+120),(CX-RO[0]+50,CY+330),(CX-430,CY+560),(CX,CY+640),(CX+430,CY+560),(CX+RO[0]-50,CY+330),(CX+RO[0]+2,CY+120),(CX+RO[0],CY,1),(CX,CY-60)])
    b.fill(cv,'#563222'); b.clip(cv)
    for i in range(900):
        a=r.uniform(-.15,3.3); f=r.uniform(1.0,1.28); d=(f-1)/.28; t=np.linspace(a,a+r.uniform(.08,.3),10)
        lit=np.clip(.42-.32*math.cos(a)*1.0-.55*d,0,1)
        c=mixc('#301a13','#7f4f33',lit)
        if .30<d<.62 and r.random()<.62: c=mixc('#7d6148','#dcbf95',np.clip(lit+.25,0,1))
        stroke(cv,np.c_[CX+RO[0]*(1+.03*d)*np.cos(t),CY+(f-1)*RO[1]*1.3+RO[1]*np.sin(t)],r.uniform(5,20),jitter(c,r,dv=6,ds=4),r.uniform(.4,.85),'gou',i%6)
    cv.restore(); b.ink(cv,3.4,'#2e170d',seed=8)
    # inner wall
    iw=Shape(E_RI,raw=True); iw.fill(cv,'#E2C48F'); iw.clip(cv)
    for i in range(700):
        a=r.uniform(math.pi*.96,math.pi*2.04); f=r.uniform(.90,1.0); t=np.linspace(a,a+r.uniform(.06,.28),10); dep=(1-f)/.10
        c=mixc('#9b6a3b','#EBD3A2',np.clip(dep*1.6-.1+.25*(1-_ang_lit(a)),0,1))
        stroke(cv,np.c_[CX+RI[0]*f*np.cos(t),CY+10+RI[1]*f*np.sin(t)+dep*16],r.uniform(5,16),jitter(c,r,dv=5,ds=5),r.uniform(.4,.8),'gou',i%6)
    q=skia.Path(poly(E_RI+[14,17])); q.toggleInverseFillType(); cv.drawPath(q,paint('#8a5a30',.75))
    t=np.linspace(math.pi,2*math.pi,200); q=np.c_[BC[0]+(BR[0]+12)*np.cos(t),BC[1]-12+(BR[1]+6)*np.sin(t)]; ink(cv,q,8,'#b87a35',a=.8,taper=.1,seed=2); ink(cv,q+[0,-9],2,'#8a5526',a=.5,taper=.1,seed=3)
    cv.restore()
def _pot_rim(cv):
    r=np.random.default_rng(7); rg=ring(E_RO,E_RI); cv.drawPath(rg,paint('#9c5d37')); cv.save(); cv.clipPath(rg,skia.ClipOp.kIntersect,True)
    for i in range(1500):
        a=r.uniform(0,6.283); f=r.uniform(0,1); t=np.linspace(a,a+r.uniform(.04,.22),9); rx=RI[0]+(RO[0]-RI[0])*f; ry=RI[1]+(RO[1]-RI[1])*f
        prof=math.sin(f*math.pi)**.6; side=(.75 if f>.5 else .55)
        lit=np.clip(.15+.75*_ang_lit(a if f>.35 else a+math.pi)*prof+.12*prof,0,1)
        c=mixc('#5d2f1b','#c98a58',lit)
        stroke(cv,np.c_[CX+rx*np.cos(t),CY+ry*np.sin(t)],r.uniform(5,15),jitter(c,r,dv=6,ds=5),r.uniform(.45,.9),'gou',i%6)
    for a0,a1,f,w,c,al in [(2.95,5.3,.60,11,'#e0a876',.85),(3.5,4.7,.62,6,'#fbdfb6',.95),(4.86,5.02,.62,5,'#fbdfb6',.9),(.7,1.5,.55,7,'#c98a58',.8),(1.9,2.5,.55,7,'#c08050',.7)]:
        t=np.linspace(a0,a1,90); rx=RI[0]+(RO[0]-RI[0])*f; ry=RI[1]+(RO[1]-RI[1])*f; stroke(cv,wobble(np.c_[CX+rx*np.cos(t),CY+ry*np.sin(t)],1.5,40,3),w,rgb(c),al,'gou',1,prof=np.sin(np.pi*np.linspace(.01,.99,90))**.5)
    for k in range(420):
        a=r.uniform(0,6.28); f=r.uniform(0,1); rx=RI[0]+(RO[0]-RI[0])*f; ry=RI[1]+(RO[1]-RI[1])*f; cv.drawPath(poly(_blob((CX+rx*math.cos(a),CY+ry*math.sin(a)),r.uniform(.8,3),r.uniform(.6,2),r,10)),paint(['#3f2012','#e0ae7a','#4a2614'][k%3],.6))
    cv.restore()
    ink(cv,resample(E_RO,4,True),3.4,'#34190d',closed=True,seed=4,lightdir=(.3,.9)); ink(cv,resample(E_RI,4,True),2.6,'#4b2714',closed=True,seed=5)
def food_clip():
    p=poly(E_RI); q=skia.Path(); q.addRect(skia.Rect.MakeLTRB(-200,-400,W+200,CY+6)); return skia.Op(p,q,skia.PathOp.kUnion_PathOp)
FOODCLIP=food_clip()
def bubbles(cv,t,seed=5,n=70,zones=None,size=1.0):
    """simmer. t = drawing number; every bubble swells, trembles, pops"""
    r=np.random.default_rng(seed); zones=zones or [(-.2,-.78,.5,.10),(.45,-.72,.4,.10),(-.82,-.22,.10,.35),(.9,-.1,.07,.3),(.1,-.55,.22,.10),(.02,.95,.5,.04)]
    for i in range(n):
        z=zones[r.integers(len(zones))]; u=z[0]+r.normal(0,z[2]*.5); v=z[1]+r.normal(0,z[3]*.5); L=int(r.integers(7,15)); ph=(t+int(r.integers(99)))%(L+3); R=r.choice([7,10,14,20,27],p=[.3,.28,.22,.14,.06])*size
        if u*u+v*v>.97: continue
        x,y=P(u,v)
        if ph<L:
            k=min(1,(ph+1)/(L*.5)); rr=R*k; e=ell(x,y-rr*.18,rr,rr*.72)
            cv.drawPath(poly(ell(x,y+rr*.2,rr*1.12,rr*.62)),paint('#FBE0A0',.55)); cv.drawPath(poly(e),paint('#EDB85A',.75)); 
            cv.drawPath(poly(ell(x+rr*.12,y+rr*.05,rr*.7,rr*.45)),paint('#D9942F',.55)); ink(cv,e,max(1.3,rr*.10),'#FFF0C4',closed=True,wob=0); tt=np.linspace(.2,2.6,12); ink(cv,np.c_[x+rr*np.cos(tt),y-rr*.18+rr*.72*np.sin(tt)],max(1.2,rr*.09),'#a8621a',wob=0,taper=.3)
            cv.drawPath(poly(ell(x-rr*.34,y-rr*.48,max(1.2,rr*.26),max(.9,rr*.16),-.4)),paint('#FFFFFF'))
        elif ph==L:
            for a0,a1 in ((.3,1.2),(2.0,2.9),(3.6,4.4),(5.0,5.8)): tt=np.linspace(a0,a1,8); ink(cv,np.c_[x+R*1.3*np.cos(tt),y-R*.25+R*.75*np.sin(tt)],2.0,'#FFF3CF',wob=0,taper=.4)
            ink(cv,ell(x,y,R*1.15,R*.6),1.5,'#FFF0C4',closed=True,wob=0)
        else:
            ink(cv,ell(x,y,R*(1.5 if ph==L+1 else 1.9),R*(.8 if ph==L+1 else 1.0)),1.3,'#FBDF9C',a=.8 if ph==L+1 else .45,closed=True,wob=0)
def sparkle(cv,t,seed=2,n=16,a=.9):
    """hard little lamp-glints sliding on the broth"""
    r=np.random.default_rng(seed)
    for i in range(n):
        u,v=r.uniform(-.75,.75),r.uniform(-.9,-.5); 
        if u*u+v*v>.9: continue
        L=r.uniform(20,90); ph=math.sin(t*.55+i*1.7); 
        if ph<-.35: continue
        x,y=P(u+.012*math.sin(t*.4+i),v); w=L*(.55+.45*ph); q=np.c_[np.linspace(x-w/2,x+w/2,24),y+2.5*np.sin(np.linspace(0,3.1,24)+t*.5+i)]
        cv.drawPath(poly(ribbon(q,5.5*np.sin(np.pi*np.linspace(.02,.98,24)))),paint('#FFF6DA',a))
def noodles(cv,t=0,amp=1.0):
    s=lambda k:(2.2*amp*math.sin(t*.42+k),1.3*amp*math.cos(t*.36+k*1.7))
    def B(pts,n,sp,w,seed,k,**kw):
        dx,dy=s(k); c=[(P(*p)[0]+dx*(1+.4*math.sin(i*2+t*.3)),P(*p)[1]+dy*(1+.4*math.cos(i*1.3+t*.35))) for i,p in enumerate(pts)]; bundle(cv,c,n,sp,w,seed,**kw)
    # what lies deep in the broth: no ink, just paler shapes under amber
    sub=dict(base='#E6B25C',shd='#D59A42',hi='#F9E2AC',outl='#C88A34',shadow=False,gloss=False,lw=1.2)
    B([(-1.0,-.30),(-.66,-.62),(-.25,-.50),(.12,-.66),(.5,-.58),(.8,-.72)],3,36,40,3,.3,**sub)
    B([(-.5,-.40),(0,-.36),(.5,-.50),(1.0,-.30)],3,36,40,5,.3,**sub)
    cv.save(); cv.clipPath(poly(ell(*BC,BR[0]+4,BR[1]+4)),skia.ClipOp.kIntersect,True); cv.drawPaint(paint('#CC8526',.45))
    # the lamp, lying in long soft patches on the surface
    for u,v,w_,h_,al in ((-.30,-.74,.36,.050,.55),(.22,-.80,.24,.034,.55),(.52,-.62,.20,.040,.42),(-.74,-.46,.12,.060,.38)):
        x,y=P(u+.008*math.sin(t*.3+u*9),v); n=70; th=np.linspace(0,2*np.pi,n,endpoint=False); wv=1+.16*np.sin(th*3+t*.25+u*5)+.09*np.sin(th*5-t*.3); cv.drawPath(poly(np.c_[x+w_*BR[0]*wv*np.cos(th),y+h_*BR[1]*wv*np.sin(th)]),paint('#F3C25C',al))
    cv.restore()
    oil(cv,9,40,t)
    kw=dict(shd='#E8C48E',outl='#96633a',lw=2.3)
    B([(-1.12,.02),(-.70,-.32),(-.22,-.16),(.22,-.30),(.62,-.22),(.86,.02),(1.14,.06)],5,36,42,11,1.0,**kw)
    B([(1.14,.30),(.80,.02),(.42,.06),(.12,.26),(-.30,.22),(-.66,.02),(-1.12,.22)],5,36,42,16,2.0,order=-1,**kw)
    B([(-1.12,.46),(-.74,.34),(-.40,.50),(.02,.40),(.40,.56),(.80,.38),(1.14,.52)],5,36,42,25,3.1,**kw)
    B([(.18,1.06),(.06,.80),(.30,.56),(.62,.52),(.84,.66),(1.10,.62)],4,36,42,29,3.6,order=-1,**kw)
    B([(-1.12,.80),(-.78,.60),(-.42,.70),(-.14,.94),(.06,1.12)],4,36,42,33,4.0,**kw)
    B([(-.04,1.10),(.28,.90),(.62,.90),(.98,.72)],3,36,42,41,4.6,**kw)
def pool(cv,t=0):
    """broth lapping over the noodles round the rim: two clear steps of amber and a broken line of light"""
    n=420; th=np.linspace(0,2*math.pi,n,endpoint=False); k=.862+.040*np.sin(th*2+.4)+.026*np.sin(th*3+1.7)+.020*np.sin(th*5+t*.22)+.012*np.sin(th*9-t*.31)+.008*np.sin(th*14+t*.4)
    mk=lambda kk:np.c_[BC[0]+BR[0]*kk*np.cos(th),BC[1]+BR[1]*kk*np.sin(th)]
    out=ell(*BC,BR[0]+14,BR[1]+10)
    cv.drawPath(ring(out,mk(k)),paint('#E0A040',.50)); cv.drawPath(ring(out,mk(k+.030+.010*np.sin(th*6+t*.2))),paint('#D08A2A',.82))
    q=mk(k); r=np.random.default_rng(4)
    for j in range(16):
        a=int(r.uniform(0,n)); L=int(r.uniform(14,38)); seg=q[np.arange(a,a+L)%n]; ink(cv,resample(seg,4),3.0,'#FFF0C6',a=.95,wob=0,taper=.45,seed=j)
    q2=mk(k+.030+.010*np.sin(th*6+t*.2))
    for j in range(12):
        a=int(r.uniform(0,n)); L=int(r.uniform(16,40)); seg=q2[np.arange(a,a+L)%n]; ink(cv,resample(seg,4),1.8,'#A9671C',a=.55,wob=0,taper=.45,seed=j)
def bob(t,k,a=1.0): return (a*1.8*math.sin(t*.40+k*2.1),a*1.5*math.sin(t*.52+k*1.3),a*.010*math.sin(t*.36+k))
def placed(cv,x,y,t,k,fn,a=1.0):
    dx,dy,ro=bob(t,k,a); cv.save(); cv.translate(x+dx,y+dy); cv.rotate(math.degrees(ro)); cv.translate(-x,-y); fn(); cv.restore()
