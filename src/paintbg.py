from brush import *
import numba as nb, json, time, sys
os_=__import__('os')
def rd(fn,w,h,interp): 
    a=cv2.imread(fn,cv2.IMREAD_UNCHANGED); 
    return a
@nb.njit(cache=True,parallel=False)
def idsmooth(img,idm,offs):
    h,w,_=img.shape; out=np.zeros_like(img)
    for y in range(h):
        for x in range(w):
            k=idm[y,x]; r=img[y,x,0]; g=img[y,x,1]; b=img[y,x,2]; n=1.0
            for q in range(offs.shape[0]):
                yy=y+offs[q,0]; xx=x+offs[q,1]
                if yy>=0 and yy<h and xx>=0 and xx<w and idm[yy,xx]==k:
                    r+=img[yy,xx,0]; g+=img[yy,xx,1]; b+=img[yy,xx,2]; n+=1
            out[y,x,0]=r/n; out[y,x,1]=g/n; out[y,x,2]=b/n
    return out
def disk(R,n,seed=0):
    r=np.random.default_rng(seed); a=r.uniform(0,6.283,n); q=R*np.sqrt(r.uniform(0,1,n)); return np.stack([np.round(q*np.sin(a)),np.round(q*np.cos(a))],1).astype(np.int64)
@nb.njit(cache=True)
def trace(x,y,idm,dx,dy,dist,L,w,flex,pts,wd):
    """walk both ways along the direction field, staying on one object"""
    h,wm=idm.shape; k=idm[int(y),int(x)]; n=0
    # backwards first
    for sgn in (-1.0,1.0):
        px,py=x,y; ld=0.0; lx=dx[int(y),int(x)]*sgn; ly=dy[int(y),int(x)]*sgn; tmp=0
        if sgn>0:
            pts[n,0]=x; pts[n,1]=y; wd[n]=min(w,2*dist[int(y),int(x)]+1.6); n+=1
        start=n
        while ld<L/2 and n<60:
            vx=dx[int(py),int(px)]; vy=dy[int(py),int(px)]
            if vx*lx+vy*ly<0: vx=-vx; vy=-vy
            lx=lx*(1-flex)+vx*flex; ly=ly*(1-flex)+vy*flex; m=(lx*lx+ly*ly)**.5+1e-9; lx/=m; ly/=m
            px+=lx*4; py+=ly*4; ld+=4
            if px<0 or py<0 or px>=wm or py>=h: break
            if idm[int(py),int(px)]!=k: break
            pts[n,0]=px; pts[n,1]=py; wd[n]=min(w,2*dist[int(py),int(px)]+1.6); n+=1
        if sgn<0:
            # reverse
            a=0;b=n-1
            while a<b:
                for c in range(2):
                    t=pts[a,c]; pts[a,c]=pts[b,c]; pts[b,c]=t
                t=wd[a]; wd[a]=wd[b]; wd[b]=t
                a+=1;b-=1
    return n
def axis_field(meta,idm):
    """per-pixel paint direction from each object's long axis, through its vanishing point"""
    M=np.array(meta['M'])[:3,:3]; f=meta['lens']/36*W
    dx=np.zeros(idm.shape,np.float32); dy=np.zeros(idm.shape,np.float32); has=np.zeros(idm.shape,bool)
    mx=max(int(k) for k in meta['meta']); lut=np.zeros((mx+2,3),np.float32); ok=np.zeros(mx+2,bool)
    for k,a in meta['axis'].items(): lut[int(k)]=M@np.array(a[0]); ok[int(k)]=True
    v=lut[idm]; has=ok[idm]
    yy,xx=np.mgrid[0:idm.shape[0],0:idm.shape[1]].astype(np.float32); X=(xx-W/2)/f; Y=-(yy-H/2)/f
    # image velocity of a point at depth 1 moving along v (camera looks -z): P=(X,Y,-1)
    vx=v[...,0]+X*v[...,2]; vy=v[...,1]+Y*v[...,2]
    m=np.hypot(vx,vy)+1e-6; return vx/m,-vy/m,has
def flow_field(l,sig=4):
    gx=cv2.Sobel(l,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(l,cv2.CV_32F,0,1,ksize=3)
    a=cv2.GaussianBlur(gx*gx,(0,0),sig); b=cv2.GaussianBlur(gx*gy,(0,0),sig); c=cv2.GaussianBlur(gy*gy,(0,0),sig)
    th=.5*np.arctan2(2*b,a-c)+np.pi/2
    # where the form gives no direction, the wrist does: broad slow curves
    coh=np.sqrt((a-c)**2+4*b*b)/(a+c+1e-6); en=a+c; k=np.clip((coh-.35)*3,0,1)*np.clip(en/.0016,0,1); k=cv2.GaussianBlur(k,(0,0),3)
    t2=.55*vnoise(l.shape[0],l.shape[1],260,91)+.12; vx=np.cos(2*th)*k+np.cos(2*t2)*(1-k); vy=np.sin(2*th)*k+np.sin(2*t2)*(1-k); th=.5*np.arctan2(vy,vx)
    return np.cos(th).astype(np.float32),np.sin(th).astype(np.float32)
def grade(f,shadow=(.030,.004,.050),lift=.0,gamma=1.0,sat=1.0):
    f=np.clip(f,0,1)**gamma; l=f@np.array([.3,.59,.11],np.float32); k=np.clip(1-l*2.2,0,1)[...,None]**1.3
    f=f+k*np.array(shadow,np.float32)+lift; l=(f@np.array([.3,.59,.11],np.float32))[...,None]; return np.clip(l+(f-l)*sat,0,1)
def paint_plate(name,out,gamma=.78,sat=1.08,seed=1,warp=1.7,edge=.62,light=1.0,layers=((46,.50,.75,3.4),(26,.50,.75,3.4),(15,.55,.70,4),(9,.60,.60,4.5),(5,.42,.55,5)),grain=True,shadow=(.030,.004,.050),merge=()):
    t0=time.time()
    B=cv2.imread(f'{name}_beauty.png',cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype(np.float32); B/=B.max() if B.max()<=255 and B.dtype!=np.uint16 and B.max()<256 else 65535.
    I2=cv2.imread(f'{name}_id.png',cv2.IMREAD_UNCHANGED)[...,:3][...,::-1].astype(np.int32); I2=I2[...,0]+256*I2[...,1]
    if B.shape[0]!=H: B=cv2.resize(B,(W,H),interpolation=cv2.INTER_CUBIC)
    if I2.shape[0]!=2*H: I2=cv2.resize(I2.astype(np.float32),(2*W,2*H),interpolation=cv2.INTER_NEAREST).astype(np.int32)
    meta=json.load(open(f'{name}_meta.json')); names={int(k):v['name'] for k,v in meta['meta'].items()}
    I2[I2>max(names)]=0
    if merge:
        g=[k for k,v in names.items() if v in merge]; lut=np.arange(max(names)+1); lut[g]=g[0]; I2=lut[I2].astype(np.int32)
    # despeckle
    med=cv2.medianBlur((np.clip(B,0,1)*255).astype(np.uint8),5).astype(np.float32)/255; d=np.abs(B-med).max(-1,keepdims=True); B=np.where(d>.06,med,B)
    B=grade(B,gamma=gamma,sat=sat,shadow=shadow)*light
    # hand wobble: nothing is drawn with a ruler
    wx=vnoise(H,W,150,seed)*warp*1.25+vnoise(H,W,38,seed+1)*warp*.42; wy=vnoise(H,W,150,seed+2)*warp*1.25+vnoise(H,W,38,seed+3)*warp*.42
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); mx,my=xx+wx,yy+wy
    B=cv2.remap(B,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    I2=cv2.remap(I2.astype(np.float32),cv2.resize(mx,(2*W,2*H))*2,cv2.resize(my,(2*W,2*H))*2,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REFLECT).astype(np.int32)
    I=I2[::2,::2].copy()
    S3=idsmooth(B,I,disk(5,36,1)); S1=idsmooth(S3,I,disk(14,40,2)); S0=idsmooth(S1,I,disk(34,40,3))
    ed=np.zeros((H,W),np.uint8); ed[:-1]|=(I[1:]!=I[:-1]); ed[:,:-1]|=(I[:,1:]!=I[:,:-1])
    dist=cv2.distanceTransform(1-ed,cv2.DIST_L2,3)
    ax,ay,has=axis_field(meta,I); fx,fy=flow_field(cv2.cvtColor(S3,cv2.COLOR_RGB2GRAY),5)
    dx=np.where(has,ax,fx).astype(np.float32); dy=np.where(has,ay,fy).astype(np.float32)
    # ji-nuri: wet base coat
    n1=vnoise(H,W,120,seed+9,3); n2=vnoise(H,W,70,seed+10,3)
    base=S1*(1+.05*n1[...,None])+np.stack([n2*.012,n2*.002,-n2*.014],-1)
    s=skia.Surface(W,H); cv=s.getCanvas(); rgba=np.dstack([np.clip(base*255,0,255).astype(np.uint8),np.full((H,W),255,np.uint8)]); cv.drawImage(img(rgba),0,0)
    gg=cv2.cvtColor(S3,cv2.COLOR_RGB2GRAY); detail=np.clip(cv2.GaussianBlur(np.abs(gg-cv2.GaussianBlur(gg,(0,0),5)),(0,0),3)*28,0,1)
    r=np.random.default_rng(seed); pts=np.zeros((64,2)); wd=np.zeros(64)
    outside={k for k,v in names.items() if v in('outside','firebox','bulb')}
    for li,(w,prob,al,lf) in enumerate(layers):
        sp=w*.52; src=(S0,S1,S1,S3,B)[min(li,4)]; big=(S0,S0,S0,S1,S3)[min(li,4)]; small=w<7
        gy=np.arange(sp/2,H,sp); gx=np.arange(sp/2,W,sp); G=[(x,y) for y in gy for x in gx]; r.shuffle(G)
        for (x,y) in G:
            if r.random()>prob: continue
            if small and detail[int(min(H-1,y)),int(min(W-1,x))]<r.random(): continue
            x=x+r.uniform(-.5,.5)*sp; y=y+r.uniform(-.5,.5)*sp
            if not(0<=x<W and 0<=y<H): continue
            xi,yi=int(x),int(y); d=dist[yi,xi]
            if d<w*.16: continue
            if I[yi,xi] in outside: continue
            n=trace(x,y,I,dx,dy,dist,w*lf*r.uniform(.6,1.3),w,.5 if has[yi,xi] else .7,pts,wd)
            if n<3: continue
            c=src[yi,xi]; c=c+(c-big[yi,xi])*.35
            v=1+r.normal(0,.045)+.03*n1[yi,xi]; h=r.normal(0,.010); c=c*v+np.array([h,0,-h])
            p=pts[:n].copy(); ww=wd[:n].copy()
            if not has[yi,xi] : p=p+0
            stroke(cv,p,w*.9,tuple(np.clip(c*255,0,255)),al*r.uniform(.6,1.0),'gou' if r.random()<.8 else 'dry',int(r.integers(6)),prof=np.minimum(1,ww/w))
    # wood grain & plaster marks: thin drawn lines
    for q in range(9000):
        x,y=r.uniform(0,W),r.uniform(0,H); xi,yi=int(x),int(y)
        if I[yi,xi] in outside or dist[yi,xi]<2.5: continue
        if has[yi,xi]:
            n=trace(x,y,I,dx,dy,dist,r.uniform(30,200),r.uniform(1.4,3.4),.6,pts,wd)
            if n<5: continue
            c=S1[yi,xi]; k=r.choice([.66,.74,1.2,1.3]); c=c*k; p=wobble(pts[:n].copy(),1.2,40,q)
            stroke(cv,p,wd[:n].max(),tuple(np.clip(c*255,0,255)),r.uniform(.25,.6),'gou',q%6,prof=np.sin(np.pi*np.linspace(.05,.95,n))*.7+.3)
        elif r.random()<.35:
            c=S1[yi,xi]*r.choice([.86,.92,1.08,1.12]); a=r.uniform(0,6.28); L=r.uniform(6,26); p=np.array([[x,y],[x+L*.5*math.cos(a),y+L*.5*math.sin(a)],[x+L*math.cos(a+.4),y+L*math.sin(a+.4)]]); 
            if 0<p[-1][0]<W and 0<p[-1][1]<H and I[int(p[-1][1]),int(p[-1][0])]==I[yi,xi]: stroke(cv,p,r.uniform(2,6),tuple(np.clip(c*255,0,255)),r.uniform(.25,.5),'gou',q%6)
    A=to_np(s)[...,:3].astype(np.float32)/255
    # soften the joins: a brush never leaves a staircase
    ej=cv2.dilate(ed,np.ones((3,3),np.uint8)).astype(np.float32); ej=np.clip(cv2.GaussianBlur(ej,(0,0),.9)*1.3,0,1)[...,None]; A=A*(1-ej)+cv2.GaussianBlur(A,(0,0),1.15)*ej
    # drawn edges
    e2=np.zeros((2*H,2*W),np.float32); e2[:-1]+=(I2[1:]!=I2[:-1]); e2[:,:-1]+=(I2[:,1:]!=I2[:,:-1]); e2=np.clip(e2,0,1)
    E=cv2.resize(cv2.GaussianBlur(e2,(0,0),1.5),(W,H),interpolation=cv2.INTER_AREA); E=np.clip(E*1.75,0,1)
    thin=np.clip(.62+.55*vnoise(H,W,46,seed+20,2),.12,1); E=E*thin
    mn=cv2.erode(S3,np.ones((5,5),np.uint8)); dark=mn*np.array([.46,.38,.44],np.float32)+np.array([.03,.005,.02],np.float32)
    A=A*(1-edge*E[...,None])+dark*edge*E[...,None]
    # lit upper edges: the painter's last, loaded-brush highlights
    up=np.zeros((2*H,2*W),np.float32); k=3; up[k:]=(I2[k:]!=I2[:-k])&(I2[k:]!=0); 
    up=cv2.resize(cv2.GaussianBlur(up,(0,0),.9),(W,H),interpolation=cv2.INTER_AREA); up=np.roll(up,1,0)
    lum=S3@np.array([.3,.59,.11],np.float32); k=np.clip((lum-.16)*3,0,1)*np.clip(.25+.9*vnoise(H,W,60,seed+31,2),0,1)
    hl=(up*k*.75)[...,None]; A=A*(1-hl)+np.clip(S3*1.42+np.array([.10,.06,.015],np.float32),0,1)*hl
    # crisp spec from the light study
    sp=np.clip(B-S1-.045,0,1); sp=cv2.GaussianBlur(sp,(0,0),.7); A=A+sp*.8
    if grain:
        g=np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.1); g/=g.std(); g2=vnoise(H,W,5,77); A=A*(1+(.010*g+.012*g2)[...,None])
    A=np.clip(A,0,1); save((A*255).astype(np.uint8),out); np.save(out.replace('.png','_id.npy'),I2.astype(np.int16))
    print(name,round(time.time()-t0,1),'s'); return A,I2,names
if __name__=='__main__':
    paint_plate(sys.argv[1],sys.argv[2])
