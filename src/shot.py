from core import *
import subprocess,os,sys,json,time
from fluid import Fluid,steam_alpha,over,ss
def plate(n): return cv2.cvtColor(cv2.imread(f'bg/{n}.png',-1),cv2.COLOR_BGR2RGB if cv2.imread(f'bg/{n}.png',-1).shape[2]==3 else cv2.COLOR_BGRA2RGBA)
def ids(n): return np.load(f'bg/plate_{n}_id.npy').astype(np.int32)
def idmask(n,names,pre=None):
    I2=ids(n); meta=json.load(open(f'bg/{n}_meta.json'))['meta']; k=[int(a) for a,v in meta.items() if v['name'] in names or v['tag'] in names]
    m=np.isin(I2,k).astype(np.float32); return cv2.resize(cv2.GaussianBlur(m,(0,0),1.0),(W,H),interpolation=cv2.INTER_AREA)
def skim(a): 
    if a.shape[2]==3: a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    return img(a.astype(np.uint8))
def layer_rgba(fn):
    """draw with skia into transparent rgba (premul->straight float)"""
    s=skia.Surface(W,H); fn(s.getCanvas()); return s.makeImageSnapshot()
_hold={}
def hold(key,fn):
    """a drawing exposed on twos is only painted once"""
    if _hold.get('k')!=key: _hold['k']=key; _hold['v']=fn()
    return _hold['v']
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def eout(t,p=2.2): t=max(0,min(1,t)); return 1-(1-t)**p
def ein(t,p=2.2): t=max(0,min(1,t)); return t**p
def keys(t,ks,fn=ease):
    """piecewise keys [(time,value)]"""
    if t<=ks[0][0]: return ks[0][1]
    for (a,va),(b,vb) in zip(ks,ks[1:]):
        if t<=b:
            k=fn((t-a)/(b-a)); va_=np.asarray(va,float); return (va_+(np.asarray(vb,float)-va_)*k) if np.ndim(va) else va+(vb-va)*k
    return ks[-1][1]
def steamcache(name,n,fn,**k):
    """run a steam simulation once; returns uint8 array of n drawings"""
    os.makedirs('cache',exist_ok=True); f=f'cache/{name}.npy'
    if os.path.exists(f):
        a=np.load(f,mmap_mode='r')
        if len(a)==n: return a
    F=Fluid(**k); out=np.empty((n,F.h,F.w),np.uint8)
    for i in range(n): 
        r=fn(F,i); out[i]=np.clip(F.d/1.6*255,0,255)
    np.save(f,out); return out
def dens(a): return a.astype(np.float32)/255*1.6
def blend_screen(f,c,a): 
    """f float 0..255, a HxW"""
    c=np.array(rgb(c) if isinstance(c,str) else c,np.float32)/255; return 255*(1-(1-f/255)*(1-a[...,None]*c))
_gl={}
def glowmap(x,y,r,sy=1.0,p=2.0):
    k=(x,y,r,sy,p)
    if k not in _gl:
        yy,xx=np.mgrid[0:H:4,0:W:4].astype(np.float32); d=np.sqrt(((xx-x)/r)**2+((yy-y)/(r*sy))**2); _gl[k]=cv2.resize(np.clip(1-d,0,1)**p,(W,H),interpolation=cv2.INTER_LINEAR)
    return _gl[k]
def zoom(a,s,cx=W/2,cy=H/2,dx=0,dy=0):
    M=np.float32([[s,0,cx-s*cx+dx],[0,s,cy-s*cy+dy]]); return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LANCZOS4 if s>1.001 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
ENC=['-c:v','libx264','-preset','medium','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-x264-params','keyint=24']
def render(name,n,fn,a=0,b=None):
    b=n if b is None else b; out=f'out/{name}_{a:04d}.mp4'; tmp=f'out/tmp_{name}_{a:04d}.mp4'; os.makedirs('out',exist_ok=True)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv']+ENC+[tmp],stdin=subprocess.PIPE)
    t=time.time()
    for f in range(a,b):
        im=fn(f); p.stdin.write(np.ascontiguousarray(im[...,:3]).tobytes())
        if f==a or (f-a)%24==0: print(name,f,b,round((time.time()-t)/(f-a+1),2),'s/f',flush=True)
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,out)
def main(name,n,fn):
    """usage: python sX.py still f1 f2..  |  render a b"""
    if sys.argv[1]=='still':
        for f in sys.argv[2:]:
            t=time.time(); save(fn(int(f)),f'preview/{name}_{int(f):04d}.png'); print(f,round(time.time()-t,2))
    elif sys.argv[1]=='sheet':
        fs=[int(x) for x in sys.argv[2:]]; ims=[cv2.resize(fn(f),(640,360),interpolation=cv2.INTER_AREA) for f in fs]; c=3; rows=[np.hstack(ims[i:i+c]+[np.zeros((360,640,3),np.uint8)]*(c-len(ims[i:i+c]))) for i in range(0,len(ims),c)]; save(np.vstack(rows),f'preview/{name}_sheet.png')
    else:
        a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else n; render(name,n,fn,a,b)
