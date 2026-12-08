from core import *
import numba as nb
@nb.njit(cache=True,fastmath=True)
def adv(f,u,v,dt,diss):
    h,w=f.shape; o=np.empty_like(f)
    for y in range(h):
        for x in range(w):
            px=x-u[y,x]*dt; py=y-v[y,x]*dt
            if px<0: px=0.
            if px>w-1.001: px=w-1.001
            if py<0: py=0.
            if py>h-1.001: py=h-1.001
            i=int(px); j=int(py); a=px-i; b=py-j
            o[y,x]=diss*((f[j,i]*(1-a)+f[j,i+1]*a)*(1-b)+(f[j+1,i]*(1-a)+f[j+1,i+1]*a)*b)
    return o
@nb.njit(cache=True,fastmath=True)
def project(u,v,it,p):
    h,w=u.shape; d=np.zeros_like(u)
    for y in range(1,h-1):
        for x in range(1,w-1): d[y,x]=-.5*(u[y,x+1]-u[y,x-1]+v[y+1,x]-v[y-1,x])
    for k in range(it):
        for y in range(1,h-1):
            for x in range(1,w-1): p[y,x]=(d[y,x]+p[y,x-1]+p[y,x+1]+p[y-1,x]+p[y+1,x])*.25
    for y in range(1,h-1):
        for x in range(1,w-1):
            u[y,x]-=.5*(p[y,x+1]-p[y,x-1]); v[y,x]-=.5*(p[y+1,x]-p[y-1,x])
@nb.njit(cache=True,fastmath=True)
def vort(u,v,eps):
    h,w=u.shape; c=np.zeros_like(u)
    for y in range(1,h-1):
        for x in range(1,w-1): c[y,x]=.5*(v[y,x+1]-v[y,x-1]-u[y+1,x]+u[y-1,x])
    for y in range(2,h-2):
        for x in range(2,w-2):
            gx=.5*(abs(c[y,x+1])-abs(c[y,x-1])); gy=.5*(abs(c[y+1,x])-abs(c[y-1,x])); m=(gx*gx+gy*gy)**.5+1e-5
            u[y,x]+=eps*(gy/m)*c[y,x]; v[y,x]-=eps*(gx/m)*c[y,x]
class Fluid:
    def __init__(s,w=384,h=216,seed=1,buoy=.06,eps=.28,diss=.985,vdiss=.995,it=26):
        s.w,s.h=w,h; s.u=np.zeros((h,w),np.float32); s.v=np.zeros((h,w),np.float32); s.d=np.zeros((h,w),np.float32); s.t=np.zeros((h,w),np.float32); s.p=np.zeros((h,w),np.float32)
        s.buoy,s.eps,s.diss,s.vdiss,s.it=buoy,eps,diss,vdiss,it; s.r=np.random.default_rng(seed); s.yy,s.xx=np.mgrid[0:h,0:w].astype(np.float32); s.k=0; s.seed=seed
    def emit(s,x,y,rx,ry,rate,heat=1.0,vx=0,vy=0,rough=.5):
        """x,y in screen px"""
        c=W/s.w; m=np.exp(-(((s.xx-x/c)/(rx/c))**2+((s.yy-y/c)/(ry/c))**2))
        n=1+rough*vnoise(s.h,s.w,9,s.seed*1000+s.k,2)*1.6
        m=m*np.clip(n,0,3); s.d+=rate*m; s.t+=heat*rate*m; s.u+=vx*m*.2; s.v+=vy*m*.2
    def step(s,n=1,wind=0.0,tdiss=.985,cool=0):
        for _ in range(n):
            s.v-=s.buoy*s.t; s.u+=wind*(s.d>.02)
            vort(s.u,s.v,s.eps); project(s.u,s.v,s.it,s.p)
            u,v=s.u.copy(),s.v.copy()
            s.u=adv(s.u,u,v,1.,s.vdiss); s.v=adv(s.v,u,v,1.,s.vdiss); s.d=adv(s.d,u,v,1.,s.diss); s.t=np.maximum(0,adv(s.t,u,v,1.,tdiss)-cool)
            s.d=np.minimum(s.d,1.6); s.k+=1
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def steam_alpha(d,levels=((.10,.17,.22),(.28,.38,.20),(.52,.66,.18)),soft=2.0,fade=None):
    """posterised steam: overlapping flat shapes with a soft painted edge"""
    d=cv2.GaussianBlur(d,(0,0),1.1); D=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC); D=cv2.GaussianBlur(D,(0,0),3.0)
    a=np.zeros((H,W),np.float32)
    for lo,hi,al in levels: a+=al*ss(lo,hi,D)
    wide=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),5),(W,H))
    a=cv2.GaussianBlur(a,(0,0),soft)*.72+wide*.36
    if fade is not None: a=a*fade
    return a
def over(rgb_,alpha,c): 
    c=np.array(rgb(c) if isinstance(c,str) else c,np.float32); return rgb_*(1-alpha[...,None])+c*alpha[...,None]
if __name__=='__main__':
    import time; t=time.time()
    f=Fluid(seed=3)
    for k in range(60):
        for (x,ph) in ((520,0),(820,1.5),(1150,3),(1420,4.4)): f.emit(x+60*math.sin(k*.21+ph),560,90,40,.05+.04*math.sin(k*.33+ph*2)**2)
        f.step(2,wind=.002)
    print(time.time()-t)
    bg=cv2.imread('preview/f.png')[...,::-1].astype(np.float32)
    a=steam_alpha(f.d); print(f.d.max(),a.max()); save(np.clip(over(bg,a,'#FFF8EC'),0,255).astype(np.uint8),'preview/st.png')
