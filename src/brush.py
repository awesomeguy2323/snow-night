from core import *
# ---- bristle textures (white, alpha) ----
def _mk(kind,seed,L=512,B=96):
    r=np.random.default_rng(seed)
    x=np.linspace(0,1,L)[None]; y=np.linspace(-1,1,B)[:,None]
    streak=vnoise(B,L,6,seed,1); streak=cv2.resize(cv2.resize(r.normal(0,1,(B//2,10)).astype(np.float32),(L,B//2),interpolation=cv2.INTER_CUBIC),(L,B),interpolation=cv2.INTER_LINEAR)
    fine=cv2.GaussianBlur(r.normal(0,1,(B,L)).astype(np.float32),(0,0),sigmaX=9,sigmaY=.7); fine/=fine.std()
    streak=streak*.6+fine*.6
    edge=np.clip((1-np.abs(y)+.05*streak)*(9 if kind!='soft' else 1.6),0,1)
    rag0=.035+.03*cv2.resize(r.uniform(-1,1,(12,1)).astype(np.float32),(1,B),interpolation=cv2.INTER_CUBIC)
    rag1=.10+.09*cv2.resize(r.uniform(-1,1,(18,1)).astype(np.float32),(1,B),interpolation=cv2.INTER_CUBIC)
    st=np.clip((x-np.abs(rag0))/.03,0,1); en=np.clip((1-x-np.abs(rag1))/.06,0,1)
    if kind=='wet': a=np.clip(.93+.10*streak,0,1)
    elif kind=='dry':
        dry=np.clip(x*1.5-.1,0,1); a=np.clip(.75-.2*dry+(.42+.3*dry)*streak,0,1); a=np.clip((a-.28)*2.2,0,1)
    elif kind=='gou':
        # opaque poster-colour dab: rounded, slightly ragged, faint streaks
        yy=np.abs(y); rnd0=np.clip((x-.06*(yy**2.2)-.012*np.abs(streak))/.018,0,1); rnd1=np.clip((1-x-.07*(yy**2.2)-.03*np.abs(streak)*1.2)/.03,0,1)
        st=rnd0; en=rnd1; a=np.clip(.95+.05*streak-.10*np.clip(x-.75,0,1)*4*(streak>0.4),0,1); edge=np.clip((1-np.abs(y)+.03*streak)*10,0,1)
    elif kind=='mid': a=np.clip(.80+.26*streak-.15*x,0,1)
    else: a=np.full((B,L),.9)
    a=a*edge*st*en if kind!='soft' else edge*np.clip(x/.25,0,1)*np.clip((1-x)/.25,0,1)
    a=np.clip(a,0,1); out=np.empty((B,L,4),np.uint8); out[...,:3]=(a*255)[...,None]; out[...,3]=a*255
    return out
TEX={k:[_mk(k,100*i+j) for j in range(6)] for i,k in enumerate(['wet','dry','mid','soft','gou'])}
_sh={}
def _shader(kind,i):
    if (kind,i) not in _sh:
        im=skia.Image.fromarray(np.ascontiguousarray(TEX[kind][i]),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
        _sh[kind,i]=im.makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)) if True else None
    return _sh[kind,i]
def stroke(cv,p,w,c,a=1.0,kind='mid',seed=0,prof=None):
    """one loaded-brush stroke along polyline p (k,2); w px; c rgb tuple or hex"""
    p=np.asarray(p,float); n=len(p)
    if n<2: return
    nn=normals(p); ww=(np.full(n,w) if prof is None else w*prof)[:,None]/2
    A=p+nn*ww; Bb=p-nn*ww
    L=arclen(p); u=L/(L[-1]+1e-6)*511
    pos=np.empty((2*n,2)); pos[0::2]=A; pos[1::2]=Bb
    tx=np.empty((2*n,2)); tx[0::2]=np.c_[u,np.full(n,1.)]; tx[1::2]=np.c_[u,np.full(n,95.)]
    if isinstance(c,str): c=rgb(c)
    cc=skia.Color(int(min(255,max(0,c[0]))),int(min(255,max(0,c[1]))),int(min(255,max(0,c[2]))),int(a*255))
    v=skia.Vertices(skia.Vertices.VertexMode.kTriangleStrip_VertexMode,[skia.Point(*q) for q in pos.tolist()],[skia.Point(*q) for q in tx.tolist()],[cc]*(2*n))
    pt=skia.Paint(AntiAlias=True,Shader=_shader(kind,seed%6))
    cv.drawVertices(v,pt,skia.BlendMode.kModulate)
def jitter(c,r,dh=0.0,dv=8,ds=6):
    """hand-mixed pigment variation"""
    c=np.array(rgb(c) if isinstance(c,str) else c,float); v=r.normal(0,dv); w=r.normal(0,ds)
    return tuple(np.clip(c+v+np.array([w,0.1*w,-w]),0,255))
def arc_strokes(cv,cx,cy,rx,ry,a0,a1,f0,f1,n,wr,cols,kind='mid',alpha=(.4,.9),lr=(.1,.5),seed=0,dv=7):
    r=np.random.default_rng(seed)
    for i in range(n):
        a=r.uniform(a0,a1); b=a+r.uniform(*lr); f=r.uniform(f0,f1); t=np.linspace(a,b,14)
        c=cols[r.integers(len(cols))] if not callable(cols) else cols((a+b)/2,f)
        stroke(cv,np.c_[cx+rx*f*np.cos(t),cy+ry*f*np.sin(t)],r.uniform(*wr),jitter(c,r,dv=dv),r.uniform(*alpha),kind,int(r.integers(6)))
if __name__=='__main__':
    import time
    s,cv=surface(bg='#d9c29a'); r=np.random.default_rng(0); t0=time.time()
    for k,kind in enumerate(['wet','dry','mid','soft','gou']):
        for i in range(10):
            y=60+k*250+i*20; x=100+r.uniform(0,900); p=spline([(x,y),(x+200,y+r.uniform(-30,30)),(x+500+r.uniform(0,300),y)],step=12)
            stroke(cv,p,r.uniform(10,50),jitter('#8a5030',r,dv=25),.9,kind,i)
    print(time.time()-t0); save(to_np(s),'preview/b.png')
