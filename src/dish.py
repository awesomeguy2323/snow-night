import food; globals().update({k:v for k,v in vars(food).items() if not k.startswith("__")})
def _negi_list(n,seed=3,c=(-.40,.56),sp=(.12,.10)):
    r=np.random.default_rng(seed); return [(r.normal(c[0],sp[0]),r.normal(c[1],sp[1]),r.uniform(0,26),r.uniform(12,18),r.uniform(-.6,.6),r.uniform(.45,.8),int(r.integers(3)),r.uniform(6,13),int(r.integers(99))) for _ in range(n)]
NEGI=_negi_list(64)
def waterline(cv,x,y,w,seed=0):
    """broth lapping at the foot of something standing in it"""
    q=np.c_[np.linspace(x-w/2,x+w/2,40),y+5*np.sin(np.linspace(0,9,40)+seed)]; b=np.vstack([q,[[x+w/2+10,y+46],[x-w/2-10,y+46]]])
def layer_food(cv,t,items,yolk=(0,0),egg_kw=None,negi=(),amp=1.0):
    cv.save(); cv.clipPath(FOODCLIP,skia.ClipOp.kIntersect,True)
    if 'kama' in items: placed(cv,*P(-.28,-.5),t,1,lambda:kamaboko(cv,*P(-.40,-.40),3,1.0,rot=-.20),amp)
    if 'temp' in items: placed(cv,*P(.6,-.2),t,3,lambda:(tempura(cv,[P(.10,.04,20),P(.26,-.20,38),P(.46,-.46,42),P(.60,-.62,42)],1.04,5),tempura(cv,[P(.28,.22,20),P(.46,-.02,40),P(.66,-.24,42),P(.80,-.38,40)],1.04,16)),amp*.6)
    if 'egg' in items: placed(cv,*P(-.12,.10),t,4,lambda:egg(cv,*P(-.19,.12),1.0,*yolk,**(egg_kw or {})),amp)
    if 'shii' in items: placed(cv,*P(-.64,-.16),t,2,lambda:shiitake(cv,*P(-.68,-.12),1.0,.3),amp)
    if 'spin' in items: placed(cv,*P(.60,.34),t,5,lambda:spinach(cv,*P(.64,.30),1.0,.35),amp)
    if 'carr' in items:
        placed(cv,*P(.30,.60),t,6,lambda:carrot(cv,*P(.30,.60),1.0,.2),amp); placed(cv,*P(.52,.62),t,7,lambda:carrot(cv,*P(.53,.64),.9,.6),amp); placed(cv,*P(-.66,.22),t,8,lambda:carrot(cv,*P(-.70,.30),.9,1.0),amp)
    for i in sorted(negi,key=lambda q:q[1]-q[2]*.004): food.negi(cv,*P(*i[:3]),*i[3:8],seed=i[8])
    cv.restore()
def base(cv,t,amp=1.0,front_bub=True,noodle_amp=1.0):
    cv.drawImage(_img(_pot_under,'under'),0,0,SM)
    cv.save(); cv.clipPath(poly(E_RI),skia.ClipOp.kIntersect,True); broth(cv,t); cv.restore()
    cv.drawImage(_img(_pot_rim,'rim'),0,0,SM)
    cv.save(); cv.clipPath(poly(E_RI),skia.ClipOp.kIntersect,True); cv.save(); cv.clipPath(poly(ell(*BC,BR[0]+8,BR[1]+8)),skia.ClipOp.kIntersect,True)
    noodles(cv,t,noodle_amp); pool(cv,t); sparkle(cv,t); bubbles(cv,t); cv.restore(); cv.restore()
def rim_front(cv):
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-400,CY+6,W+400,H+400)); cv.clipPath(ring(E_RO+0,E_RI),skia.ClipOp.kIntersect,True); cv.drawImage(_img(_pot_rim,'rim'),0,0,SM); cv.restore()
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(-400,CY+6,W+400,H+400)); ink(cv,resample(E_RI,4,True),2.6,'#4b2714',closed=True,seed=5); cv.restore()
ALL=('kama','shii','temp','egg','spin','carr')
def dish(cv,t,items=ALL,yolk=(0,0),egg_kw=None,negi=NEGI,amp=1.0):
    base(cv,t,amp); layer_food(cv,t,items,yolk,egg_kw,negi,amp); rim_front(cv)
if __name__=='__main__':
    s,cv=surface(bg='#8a5a38'); dish(cv,3); save(finish(to_np(s)),'preview/f.png')
