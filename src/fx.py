from shot import *
def flakes(d,n,size,fall,drift=.6,seed=1,y0=-40,y1=H+40,x0=-60,x1=W+60,blur=0,sway=14,alpha=(.55,1.0),streak=0):
    """d = drawing number (12/s). returns HxW float alpha of painted snowflakes"""
    r=np.random.default_rng(seed); s=skia.Surface(W,H); cv=s.getCanvas(); hspan=y1-y0; wspan=x1-x0
    for i in range(n):
        sz=r.uniform(*size); k=(sz-size[0])/(size[1]-size[0]+1e-6); v=fall*(.7+.6*k)*r.uniform(.85,1.15); px=r.uniform(0,wspan); py=r.uniform(0,hspan); ph=r.uniform(0,6.28); fr=r.uniform(.05,.13); al=r.uniform(*alpha)
        y=y0+(py+v*d)%hspan; cyc=int((py+v*d)//hspan); x=x0+(px+drift*v*d+cyc*397+sway*math.sin(ph+d*fr)*(.4+k))%wspan
        t=np.linspace(0,6.283,9 if sz<4 else 14,endpoint=False); sh=r.uniform(0,6.28); q=np.c_[x+sz*(1+.18*np.sin(2*t+sh))*np.cos(t),y+sz*(1+.18*np.sin(3*t+sh))*np.sin(t)*(1+streak)]
        cv.drawPath(poly(q) if sz>2.2 else skia.Path.Circle(x,y,sz),paint('#FFFFFF',al,blur=blur))
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,3].astype(np.float32)/255
def flame(cv,d,x,y,w,h,seed=0,cols=('#E8541C','#FF9A2E','#FFD65C','#FFF4C0')):
    """hand-drawn fire: licking tongues in flat nested colours. base centre (x,y)"""
    for L,c in enumerate(cols):
        k=1-.23*L; ww=w*k; hh=h*(1-.20*L)
        n=5-L if L<3 else 2
        base=[]
        for i in range(n):
            u=(i+.5)/n*2-1; ph=seed+i*1.9+L*.7; lick=.55+.45*math.sin(d*1.25+ph*2.3)*.5+.25*math.sin(d*2.1+ph*3.1)
            tall=hh*(1-.45*abs(u)**1.4)*max(.35,lick); cx=x+u*ww*.42; sw=ww/n*.78; lean=sw*.9*math.sin(d*.9+ph*1.7)
            base.append(Shape([(cx-sw,y,1),(cx-sw*1.05,y-tall*.28),(cx-sw*.45+lean*.2,y-tall*.62),(cx+lean,y-tall,1),(cx+sw*.5+lean*.25,y-tall*.58),(cx+sw*1.05,y-tall*.26),(cx+sw,y,1)]))
        for b in base: b.fill(cv,c)
        Shape([(x-ww*.5,y+2,1),(x-ww*.46,y-hh*.22),(x,y-hh*.30),(x+ww*.46,y-hh*.22),(x+ww*.5,y+2,1)]).fill(cv,c)
def flick(d,seed=0): return 1+.06*math.sin(d*1.7+seed)+.05*math.sin(d*2.9+seed*2)+.03*math.sin(d*4.7)
def cache_img(key,fn):
    """cache a drawn cel (rgba) to disk; returns skia image"""
    os.makedirs('cache',exist_ok=True); f=f'cache/{key}.png'
    if not os.path.exists(f):
        s=skia.Surface(W,H); fn(s.getCanvas()); s.makeImageSnapshot().save(f,skia.kPNG)
    if f not in _mem: _mem[f]=skia.Image.open(f)
    return _mem[f]
_mem={}

_FN={}
def fire(d,w,h,seed=0,scale=1.0):
    """posterised fire for a window of w x h px: returns rgb float (h,w,3) - licking tongues in five flat colours"""
    k=(seed,w,h)
    if k not in _FN:
        r=np.random.default_rng(seed); ng=[]
        for q in ((8,4),(15,8),(27,15)):      # three octaves of tall, stretched noise that loops over 4x the height
            a=r.random((q[1]*3,q[0]+1)).astype(np.float32); a=np.vstack([a,a[:1]]); ng.append(cv2.resize(a,(w,h*4),interpolation=cv2.INTER_CUBIC))
        _FN[k]=ng
    ng=_FN[k]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32); yn=1-yy/h; xn=xx/w*2-1
    n=np.zeros((h,w),np.float32)
    for o,(g,am,sp) in enumerate(zip(ng,(.60,.28,.14),(.085,.13,.19))):
        off=(yy+d*sp*h*(1.0))%(h*4-1); wx=xx+8*scale*np.sin(yy*.02*(o+1)+d*.5+o)*yn; n+=am*cv2.remap(g,wx.astype(np.float32),off.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    heat=1.02-yn*1.12-.30*np.abs(xn)**2.4+(n-.52)*(.60+1.00*yn)-.25*np.maximum(0,yn-.75)
    heat=cv2.GaussianBlur(heat,(0,0),2.0)
    out=np.empty((h,w,3),np.float32); out[:]=rgb('#5a130c')
    for lo,c in ((.02,'#8f2410'),(.16,'#D24A14'),(.30,'#F27C1E'),(.47,'#FDB53C'),(.66,'#FFE27C'),(.86,'#FFF8D8')):
        m=np.clip((heat-lo)/.022+.5,0,1)[...,None]; out=out*(1-m)+np.array(rgb(c),np.float32)*m
    return out

def ironed(P,name):
    """the stove is black iron, not clay"""
    from shot import idmask as _im
    m=np.clip(_im(name,['stove','stovetop','stovebase','sleg','doorframe','ashdoor','pipe','pipering']),0,1)[...,None]; g=P.mean(2,keepdims=True); return P*(1-m)+((P*.45+g*.55)*np.array([.60,.56,.56],np.float32)*.92+6)*m
