import numpy as np, skia, cv2, math, functools
W,H=1920,1080
cv2.setNumThreads(1)

# ---------- colour ----------
def rgb(h):
    if not isinstance(h,str): return tuple(h)
    h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def col(h,a=1.0):
    r,g,b=rgb(h) if isinstance(h,str) else h
    return skia.Color(int(r),int(g),int(b),int(round(a*255)))
def mixc(a,b,t):
    a=np.array(rgb(a) if isinstance(a,str) else a,float); b=np.array(rgb(b) if isinstance(b,str) else b,float)
    c=a*(1-t)+b*t; return tuple(int(round(v)) for v in c)
def paint(h,a=1.0,blend=None,blur=0,stroke=None):
    p=skia.Paint(AntiAlias=True,Color=col(h,a))
    if blend: p.setBlendMode(getattr(skia.BlendMode,'k'+blend))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

# ---------- geometry ----------
def _cr_run(P,step):
    P=np.asarray(P,float)
    if len(P)==2:
        n=max(2,int(np.hypot(*(P[1]-P[0]))/step)+1); t=np.linspace(0,1,n)[:,None]
        return P[0]*(1-t)+P[1]*t
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]])
    out=[]
    for i in range(len(P)-1):
        out.append(_seg(Q[i],Q[i+1],Q[i+2],Q[i+3],step))
    return np.vstack(out+[P[-1:]])
def _seg(p0,p1,p2,p3,step):
    a=0.5
    d=lambda u,v:max(1e-4,np.hypot(*(v-u))**a)
    t0=0;t1=d(p0,p1);t2=t1+d(p1,p2);t3=t2+d(p2,p3)
    n=max(2,int(np.hypot(*(p2-p1))/step)+1)
    t=(t1+(t2-t1)*np.arange(n)/n)[:,None]
    A1=(t1-t)/(t1-t0)*p0+(t-t0)/(t1-t0)*p1
    A2=(t2-t)/(t2-t1)*p1+(t-t1)/(t2-t1)*p2
    A3=(t3-t)/(t3-t2)*p2+(t-t2)/(t3-t2)*p3
    B1=(t2-t)/(t2-t0)*A1+(t-t0)/(t2-t0)*A2
    B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3
    return (t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2
def spline(pts,closed=False,step=3.0):
    """smooth curve through points. A third element 1 marks a hard corner."""
    xy=np.array([p[:2] for p in pts],float); cr=[len(p)>2 and p[2]==1 for p in pts]
    n=len(xy)
    if closed:
        if any(cr):
            k=cr.index(True); xy=np.roll(xy,-k,0); cr=cr[k:]+cr[:k]
            xy=np.vstack([xy,xy[:1]]); cr=cr+[True]; n+=1
        else:
            out=[]
            for i in range(n):
                out.append(_seg(xy[i-1],xy[i],xy[(i+1)%n],xy[(i+2)%n],step))
            return np.vstack(out)
    runs=[];s=0
    for i in range(1,n):
        if cr[i] or i==n-1:
            runs.append(xy[s:i+1]); s=i
    out=[_cr_run(r,step) for r in runs if len(r)>1]
    return np.vstack(out)
def resample(p,step=3.0,closed=False):
    if closed: p=np.vstack([p,p[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
    n=max(3,int(d[-1]/step)); t=np.linspace(0,d[-1],n,endpoint=not closed)
    return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def arclen(p): return np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
def normals(p,closed=False):
    if closed:
        t=np.roll(p,-1,0)-np.roll(p,1,0)
    else: t=np.gradient(p,axis=0)
    l=np.hypot(t[:,0],t[:,1])+1e-9
    return np.c_[t[:,1]/l,-t[:,0]/l]
def rng(*seed): return np.random.default_rng([abs(hash(s))%(2**31) if not isinstance(s,(int,np.integer)) else int(s)%(2**31) for s in seed])
import zlib
def sd(*a): return zlib.crc32(repr(a).encode())&0x7fffffff
def noise1(n,wl,seed,closed=False):
    """smooth 1-D noise, ~unit range, n samples, wavelength in samples"""
    k=max(3,int(n/max(1,wl))+2); r=np.random.default_rng(abs(int(seed))).uniform(-1,1,k)
    x=np.linspace(0,k if closed else k-1,n,endpoint=not closed)
    i=np.floor(x).astype(int); f=x-i; f=f*f*(3-2*f)
    return r[i%k]*(1-f)+r[(i+1)%k]*f
def wobble(p,amp=0.7,wl=40,seed=0,closed=False):
    nn=normals(p,closed); s=noise1(len(p),wl/3,seed,closed)
    return p+nn*(s*amp)[:,None]
def poly(p,closed=True):
    b=skia.Path(); b.addPoly([skia.Point(float(x),float(y)) for x,y in p],closed); return b
def ell(cx,cy,rx,ry,rot=0,n=None,a0=0,a1=2*math.pi):
    n=n or max(12,int(abs(a1-a0)*max(rx,ry)/4)); full=abs(a1-a0)>6.28
    t=np.linspace(a0,a1,n,endpoint=not full); c,s=math.cos(rot),math.sin(rot)
    x=rx*np.cos(t); y=ry*np.sin(t)
    return np.c_[cx+x*c-y*s, cy+x*s+y*c]
def xf(p,tx=0,ty=0,rot=0,sx=1,sy=None,ox=0,oy=0):
    sy=sx if sy is None else sy
    p=np.asarray(p,float)-[ox,oy]; c,s=math.cos(rot),math.sin(rot)
    p=p*[sx,sy]
    return np.c_[p[:,0]*c-p[:,1]*s, p[:,0]*s+p[:,1]*c]+[ox+tx,oy+ty]
def area2(p): x,y=p[:,0],p[:,1]; return np.sum(x*np.roll(y,-1)-y*np.roll(x,-1))

# ---------- ink ----------
INK='#4b2b1c'
def ribbon(p,w):
    nn=normals(p); w=np.broadcast_to(np.asarray(w,float),(len(p),))[:,None]/2
    return np.vstack([p+nn*w,(p-nn*w)[::-1]])
def ink(cv,p,w=3.0,c=INK,a=1.0,taper=0.25,seed=0,press=0.3,closed=False,lightdir=None,wob=0.5,wl=70):
    """hand-inked stroke with pressure. p dense polyline."""
    p=np.asarray(p,float)
    if len(p)<3: return
    if closed:
        k=seed*37%len(p); p=np.roll(p,-k,0); p=np.vstack([p,p[:max(3,len(p)//40)]])
    if wob: p=wobble(p,wob,wl,seed+11)
    n=len(p); L=arclen(p); T=L[-1]+1e-6
    ww=w*(1+press*noise1(n,max(6,60/ (T/n+1e-6)),seed+5))
    if lightdir is not None:
        nn=normals(p)
        if area2(p)<0 : nn=-nn
        ww=ww*(1+0.38*(nn@np.array(lightdir)))
    if taper:
        tl=(min(T*0.5,taper*T) if taper<=1 else min(taper,T*0.5)) if np.isscalar(taper) else None
        if tl is not None: t0=t1=tl
        else:
            t0,t1=[(x*T if x<=1 else min(x,T*.5)) for x in taper]
        if closed: t0=t1=min(18,T*.1)
        prof=np.ones(n)
        if t0>0: prof*=np.clip(0.18+0.82*np.sqrt(np.clip(L/t0,0,1)),0,1)
        if t1>0: prof*=np.clip(0.18+0.82*np.sqrt(np.clip((T-L)/t1,0,1)),0,1)
        ww=ww*prof
    cv.drawPath(poly(ribbon(p,ww)),paint(c,a))
def line(cv,pts,w=3.0,c=INK,closed=False,**k):
    ink(cv,spline(pts,closed),w,c,closed=closed,**k)

# ---------- cel shape ----------
class Shape:
    def __init__(s,pts,closed=True,step=3.0,raw=False):
        s.p=np.asarray(pts,float) if raw else spline(pts,True,step)
        s.path=poly(s.p)
    def fill(s,cv,c,a=1.0,**k): cv.drawPath(s.path,paint(c,a,**k)); return s
    def clip(s,cv): cv.save(); cv.clipPath(s.path,skia.ClipOp.kIntersect,True)
    def shade(s,cv,dx,dy,c,a=1.0,grow=1.0,blend=None):
        """hard cel shadow: area of the shape not covered by a shifted copy"""
        q=skia.Path(s.path); b=s.path.getBounds(); m=skia.Matrix()
        m.setScale(grow,grow,b.centerX(),b.centerY()); m.postTranslate(dx,dy); q.transform(m)
        q.toggleInverseFillType()
        s.clip(cv); cv.drawPath(q,paint(c,a,blend=blend)); cv.restore(); return s
    def ink(s,cv,w=3.0,c=INK,seed=0,**k):
        k.setdefault('lightdir',(0.45,0.8)); ink(cv,s.p,w,c,closed=True,seed=seed,**k); return s
def within(cv,shape,fn):
    shape.clip(cv); fn(); cv.restore()

def surface(w=W,h=H,bg=None):
    s=skia.Surface(w,h); c=s.getCanvas(); c.clear(col(bg) if bg else 0); return s,c
def to_np(s): return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
def img(a):
    """rgba uint8 (straight alpha) -> skia image"""
    return skia.Image.fromarray(np.ascontiguousarray(a),colorType=skia.kRGBA_8888_ColorType)
def radial(cv,x,y,r,c,a,blend='Screen',sy=1.0,stops=((0,1),(.35,.55),(1,0))):
    cols=[col(c,a*k) for _,k in stops]; pos=[t for t,_ in stops]
    p=skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeRadial(skia.Point(0,0),r,cols,pos))
    p.setBlendMode(getattr(skia.BlendMode,'k'+blend)); p.setDither(True)
    cv.save(); cv.translate(x,y); cv.scale(1,sy); cv.drawRect(skia.Rect.MakeLTRB(-r,-r,r,r),p); cv.restore()
def lingrad(cv,x0,y0,x1,y1,c0,a0,c1,a1,blend='SrcOver',rect=None):
    p=skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(x0,y0),skia.Point(x1,y1)],[col(c0,a0),col(c1,a1)]))
    p.setBlendMode(getattr(skia.BlendMode,'k'+blend)); p.setDither(True)
    cv.drawRect(rect or skia.Rect.MakeWH(W,H),p)

# ---------- 2-D noise ----------
def vnoise(h,w,cell,seed,octaves=1,persist=0.5):
    out=np.zeros((h,w),np.float32); amp=1;tot=0
    for o in range(octaves):
        c=max(2,cell/2**o); gh,gw=int(h/c)+3,int(w/c)+3
        g=np.random.default_rng(abs(int(seed+o*17))).uniform(-1,1,(gh,gw)).astype(np.float32)
        big=cv2.resize(g,(int(gw*c),int(gh*c)),interpolation=cv2.INTER_CUBIC)
        out+=amp*big[:h,:w]; tot+=amp; amp*=persist
    return out/tot

# ---------- film finish ----------
_vig=None;_grains=None
def finish(a,frame=0,bloom=0.16,warm=(1.0,1.0,1.0),vig=0.16,grain=2.2,contrast=1.04,sat=1.05,soft=0.45):
    """a: uint8 RGB(A). diffusion glow, vignette, fine grain -> uint8 RGB"""
    global _vig,_grains
    f=a[...,:3].astype(np.float32)/255
    if soft: f=cv2.GaussianBlur(f,(0,0),soft)
    if bloom:
        s=cv2.resize(f,(W//4,H//4),interpolation=cv2.INTER_AREA); s=s*s
        g=cv2.GaussianBlur(s,(0,0),5)*.55+cv2.GaussianBlur(s,(0,0),22)*.45
        g=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)
        f=1-(1-f)*(1-bloom*g)
    if sat!=1:
        l=f@np.array([.299,.587,.114],np.float32); f=l[...,None]+(f-l[...,None])*sat
    if contrast!=1: f=(f-.5)*contrast+.5
    f=f*np.array(warm,np.float32)
    if _vig is None:
        y,x=np.mgrid[0:H,0:W]; r=np.hypot((x-W/2)/(W/2),(y-H/2)/(H/2))
        _vig=np.clip((r-.45)/1.0,0,1)[...,None].astype(np.float32)**1.7
        _grains=[]
        for i in range(6):
            g=np.random.default_rng(900+i).normal(0,1,(H,W)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),0.8); _grains.append((g/g.std())[...,None])
    f=f*(1-vig*_vig*np.array([1,.96,.86],np.float32)[None,None])
    f=f*255
    if grain: f=f+_grains[(frame*5+frame//6)%6]*grain
    return np.clip(f,0,255).astype(np.uint8)
def save(a,fn):
    import os
    os.makedirs(os.path.dirname(fn) or '.',exist_ok=True); cv2.imwrite(fn,cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2BGR))
SM=skia.SamplingOptions(skia.FilterMode.kLinear)
