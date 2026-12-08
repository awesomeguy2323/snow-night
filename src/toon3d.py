"""posable hand study -> traced to clean ink lines and flat cel regions"""
from core import *
import numba as nb, scipy.sparse as sp
from skimage.morphology import skeletonize
_d=np.load(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'hand.npz'))
def _merge(V,J,Wt,F):
    key=np.round(V*1e5).astype(np.int64); u,idx,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel()
    F=inv[F]; F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]
    return V[idx],J[idx],Wt[idx],F
V0,J0,W0,F0=_merge(_d['V'],_d['J'].astype(int),_d['W'],_d['F'].astype(np.int64)); BIND=_d['bind'].astype(float); NAMES=list(_d['names'])
def loop_subdiv(F,n):
    E={}
    adj=[{} for _ in range(0)]
    def ek(a,b): return (a,b) if a<b else (b,a)
    for t in F:
        for i in range(3):
            E.setdefault(ek(t[i],t[(i+1)%3]),[]).append(t[(i+2)%3])
    eid={e:k for k,e in enumerate(E)}; nb_=[[] for _ in range(n)]; bnd=[[] for _ in range(n)]
    for (a,b),o in E.items():
        nb_[a].append(b); nb_[b].append(a)
        if len(o)==1: bnd[a].append(b); bnd[b].append(a)
    r=[];c=[];v=[]
    for i in range(n):
        if bnd[i]:
            r+= [i]*3; c+=[i,*bnd[i][:2]] if len(bnd[i])>=2 else [i,i,i]; v+=[.75,.125,.125] if len(bnd[i])>=2 else [1/3]*3
        else:
            k=len(nb_[i]); b=(5/8-(3/8+.25*math.cos(2*math.pi/k))**2)/k if k else 0
            r+=[i]*(k+1); c+=[i]+nb_[i]; v+=[1-k*b]+[b]*k
    for (a,b),o in E.items():
        k=n+eid[(a,b)]
        if len(o)==2: r+=[k]*4; c+=[a,b,o[0],o[1]]; v+=[.375,.375,.125,.125]
        else: r+=[k]*2; c+=[a,b]; v+=[.5,.5]
    F2=[]
    for t in F:
        m=[n+eid[ek(t[i],t[(i+1)%3])] for i in range(3)]
        F2+=[(t[0],m[0],m[2]),(m[0],t[1],m[1]),(m[2],m[1],t[2]),(m[0],m[1],m[2])]
    return sp.csr_matrix((v,(r,c)),shape=(n+len(E),n)),np.array(F2)
S1_,F1_=loop_subdiv(F0,len(V0)); S2_,F2_=loop_subdiv(F1_,S1_.shape[0]); SUB=S2_@S1_; FS=F2_
FINGJ=None
FING={'T':[1,2,3,4],'I':[5,6,7,8,9],'M':[10,11,12,13,14],'R':[15,16,17,18,19],'P':[20,21,22,23,24]}
def _parts():
    w=W0/W0.sum(1,keepdims=True); M=np.zeros((len(V0),6))
    for n,f in enumerate('TIMRP'):
        ch=FING[f][1:] if f=='T' else FING[f][1:]
        for q in range(4): M[:,n+1]+=w[:,q]*np.isin(J0[:,q],ch)
    M=SUB@M; M[:,0]=.5; lab=M.argmax(1); return lab[FS[:,0]]
PARTS=_parts()
PAR={}
for f,ch in FING.items():
    p=0
    for k in ch: PAR[k]=p; p=k
def Rx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0,0],[0,c,-s,0],[0,s,c,0],[0,0,0,1.]])
def Ry(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s,0],[0,1,0,0],[-s,0,c,0],[0,0,0,1.]])
def Rz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0,0],[s,c,0,0],[0,0,1,0],[0,0,0,1.]])
def hand(pose,side='R',fat=1.0):
    """pose: finger -> (flexMCP, flexPIP, flexDIP, spread, [meta flex, twist]) degrees. Thumb: (opp, flexMCP, flexIP, spread, twist).
    returns dense verts in hand space (metres): origin wrist, +x = toward fingers, +y = thumb side->pinky lateral, +z = back of hand"""
    G={0:BIND[0].copy()}
    for k in range(1,25):
        f=[q for q,ch in FING.items() if k in ch][0]; i=FING[f].index(k); p=PAR[k]; a=pose.get(f,(0,0,0,0)); d=math.radians
        loc=np.linalg.inv(BIND[p])@BIND[k]; R=np.eye(4)
        if f!='T':
            if i==1: R=Ry(d(a[3]))@Rx(-d(a[0]))
            elif i==2: R=Rx(-d(a[1]))
            elif i==3: R=Rx(-d(a[2]))
            elif i==0 and len(a)>4: R=Rx(-d(a[4]))
        else:
            if i==0: R=Rz(d(a[4] if len(a)>4 else 0))@Ry(d(a[3]))@Rx(-d(a[0]))
            elif i==1: R=Rx(-d(a[1]))
            elif i==2: R=Rx(-d(a[2]))
        G[k]=G[p]@loc@R
    M=np.stack([G[k]@np.linalg.inv(BIND[k]) for k in range(25)])
    Vh=np.c_[V0,np.ones(len(V0))]; w=W0/W0.sum(1,keepdims=True); out=np.zeros((len(V0),3))
    for q in range(4): out+=w[:,q:q+1]*np.einsum('nij,nj->ni',M[J0[:,q]][:,:3],Vh)
    T=np.array([[0,-1,0],[0,0,-1],[1,0,0.]]) # hand space: fingers(-y)->x, z->y , x(back)->z
    o=BIND[0][:3,3]; V=(SUB@out-o)@T.T
    JP={NAMES[k]:((G[k][:3,3]-o)@T.T, (T@G[k][:3,:3])) for k in range(25)}
    if side=='L':
        V=V*[1,-1,1]; JP={k:(p*[1,-1,1],R*np.array([[1],[-1],[1]])) for k,(p,R) in JP.items()}
    return V,JP
def frame(fx,bz):
    """rotation whose columns are hand axes in world: fingers fx, back-of-hand bz"""
    x=np.array(fx,float); x/=np.linalg.norm(x); z=np.array(bz,float); z-=x*(z@x); z/=np.linalg.norm(z); y=np.cross(z,x); return np.stack([x,y,z],1)
def faces(side='R'): return FS if side=='R' else FS[:,::-1]
def euler(rx,ry,rz):
    r=[math.radians(v) for v in (rx,ry,rz)]; return (Rz(r[2])@Ry(r[1])@Rx(r[0]))[:3,:3]
class Cam:
    def __init__(s,loc,tgt,lens,scale=2):
        s.loc=np.array(loc,float); f=np.array(tgt,float)-s.loc; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f)
        s.R=np.stack([r,u,f]); s.f=lens/36*W; s.k=scale
    def pr(s,P):
        q=(np.atleast_2d(P)-s.loc)@s.R.T; return np.c_[W/2+s.f*q[:,0]/q[:,2], H/2-s.f*q[:,1]/q[:,2], q[:,2]]
@nb.njit(cache=True)
def _rast(P,N,F,ids,w,h,Z,Nb,I):
    for t in range(F.shape[0]):
        a,b,c=F[t]; x0,y0,z0=P[a];x1,y1,z1=P[b];x2,y2,z2=P[c]
        d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-9: continue
        mnx=max(0,int(min(x0,x1,x2))); mxx=min(w-1,int(max(x0,x1,x2))+1); mny=max(0,int(min(y0,y1,y2))); mxy=min(h-1,int(max(y0,y1,y2))+1)
        for y in range(mny,mxy+1):
            for x in range(mnx,mxx+1):
                px=x+.5;py=y+.5
                u=((x1-px)*(y2-py)-(x2-px)*(y1-py))/d; v=((x2-px)*(y0-py)-(x0-px)*(y2-py))/d; q=1-u-v
                if u<-1e-6 or v<-1e-6 or q<-1e-6: continue
                z=1/(u/z0+v/z1+q/z2)
                if z<Z[y,x]:
                    Z[y,x]=z; I[y,x]=ids[t]
                    for k in range(3): Nb[y,x,k]=u*N[a,k]+v*N[b,k]+q*N[c,k]
def vnorm(V,F):
    n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V)
    for k in range(3): np.add.at(N,F[:,k],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
PB=None
def rast(cam,objs):
    """objs list of (V world, F, id[, per-face part labels])"""
    global PB
    k=cam.k; w,h=W*k,H*k; Z=np.full((h,w),1e9,np.float64); Nb=np.zeros((h,w,3)); I=np.zeros((h,w),np.int32)
    for V,F,i,*pt in objs:
        N=vnorm(V,F); P=cam.pr(V); P[:,:2]*=k; lab=np.full(len(F),i*16,np.int32)+(pt[0].astype(np.int32) if pt else (PARTS if len(F)==len(FS) else 0)); _rast(P,N,F,lab.astype(np.int32),w,h,Z,Nb,I)
    PB=I%16
    return Z,Nb,I//16
# ---------- tracing ----------
def edge_mask(Z,I,thr=.0030):
    h,w=Z.shape; E=np.zeros((h,w),bool); z=np.where(Z>1e8,np.nan,Z)
    for ax in (0,1):
        d=np.diff(z,axis=ax); a=[slice(None)]*2; b=[slice(None)]*2; a[ax]=slice(0,-1); b[ax]=slice(1,None)
        dj=np.abs(d)
        # subtract local slope (neighbouring differences)
        s=np.minimum(np.roll(dj,1,ax),np.roll(dj,-1,ax)); jump=(dj-np.nan_to_num(s,nan=0))>thr
        near_a=np.nan_to_num(z[tuple(a)],nan=9)<np.nan_to_num(z[tuple(b)],nan=9)
        idd=I[tuple(a)]!=I[tuple(b)]
        if PB is not None and PB.shape==I.shape: pa,pb=PB[tuple(a)],PB[tuple(b)]; idd=idd|((pa!=pb)&(pa>0)&(pb>0))
        m=jump|idd
        E[tuple(a)]|=m&near_a; E[tuple(b)]|=m&~near_a
    return E
def trace_lines(mask,minlen=16):
    sk=skeletonize(mask); ys,xs=np.nonzero(sk); S=set(zip(ys.tolist(),xs.tolist()))
    N8=[(-1,0),(1,0),(0,-1),(0,1),(-1,-1),(-1,1),(1,-1),(1,1)]
    nb_=lambda p:[(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in S]
    deg={p:len(nb_(p)) for p in S}; used=set(); out=[]
    def walk(p,q):
        path=[p,q]; used.add((p,q)); used.add((q,p))
        while deg[q]==2 or (deg[q]>2 and False):
            n=[r for r in nb_(q) if r!=path[-2] and (q,r) not in used]
            if not n: break
            r=n[0]; used.add((q,r)); used.add((r,q)); path.append(r); q=r
            if q==path[0]: break
        return path
    starts=[p for p in S if deg[p]!=2]
    for p in starts:
        for q in nb_(p):
            if (p,q) not in used: out.append((walk(p,q),deg[p]))
    for p in S:
        if deg[p]==2:
            for q in nb_(p):
                if (p,q) not in used: out.append((walk(p,q),2)); break
    L=[]
    for path,_ in out:
        if len(path)<minlen: continue
        a=np.array(path,float)[:,::-1]; L.append((a,deg[path[0]]==1,deg[path[-1]]==1,path[0]==path[-1]))
    return L
def merge_lines(L,maxgap=3,ang=.6):
    """join segments across junctions when they continue smoothly, so a stroke reads as one pen line"""
    segs=[l[0] for l in L]; ch=True
    while ch:
        ch=False; best=None
        ends=[(i,0) for i in range(len(segs))]+[(i,1) for i in range(len(segs))]
        def tip(i,e): s=segs[i]; return (s[0] if e==0 else s[-1])
        def dr(i,e):
            s=segs[i]; n=min(14,len(s)-1); v=(s[0]-s[n]) if e==0 else (s[-1]-s[-1-n]); return v/(np.hypot(*v)+1e-9)
        for x in range(len(ends)):
            for y in range(x+1,len(ends)):
                i,e=ends[x]; j,f=ends[y]
                if i==j: continue
                if np.abs(tip(i,e)-tip(j,f)).max()>maxgap: continue
                c=-(dr(i,e)@dr(j,f))
                if c>math.cos(ang) and (best is None or c>best[0]): best=(c,i,e,j,f)
        if best:
            _,i,e,j,f=best; a=segs[i] if e==1 else segs[i][::-1]; b=segs[j] if f==0 else segs[j][::-1]
            segs=[s for k,s in enumerate(segs) if k not in (i,j)]+[np.vstack([a,b])]; ch=True
    return segs
def smooth(p,sig,closed=False):
    from scipy.ndimage import gaussian_filter1d as g
    if closed: return np.stack([g(p[:,0],sig,mode='wrap'),g(p[:,1],sig,mode='wrap')],1)
    q=np.stack([g(p[:,0],sig,mode='nearest'),g(p[:,1],sig,mode='nearest')],1); q[0]=p[0]; q[-1]=p[-1]; return q

# ---------- cel hand ----------
SKIN=dict(base='#F6CDA6',shade='#DD9C7A',deep='#C27F66',line='#7c3a29',nail='#FBDCC6',nailline='#b9705a')
def _contours(mask,k,sig=3,minarea=60):
    cs,_=cv2.findContours(mask.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    for c in cs:
        c=c[:,0,:].astype(float)
        if len(c)<20 or cv2.contourArea(c.astype(np.float32))<minarea: continue
        out.append((smooth(c,sig,True)+.5)/k)
    return out
def study(cam,objs,light,nsig=7,thr=.32,linethr=.0028):
    """run the 3-D pose study once; returns 2-D shapes: {id:{'sil':[...],'shade':[...]}}, strokes"""
    Z,N,I=rast(cam,objs); k=cam.k; L=np.array(light,float); L/=np.linalg.norm(L)
    res={}
    for _,_,i,*_p in objs:
        m=(I==i)
        if not m.any(): continue
        w=m.astype(np.float32); NL=(N@L).astype(np.float32)*w
        NL=cv2.GaussianBlur(NL,(0,0),nsig)/(cv2.GaussianBlur(w,(0,0),nsig)+1e-4)
        res[i]=dict(sil=_contours(m,k),shade=_contours(m&(NL<thr),k,5,700*k),deep=_contours(m&(NL<thr-.42),k,5,260*k))
    E=edge_mask(Z,I,linethr); E=cv2.dilate(E.astype(np.uint8),np.ones((3,3),np.uint8))>0
    L_=merge_lines(trace_lines(E,10)); strokes=[smooth(a,4.0)/k for a in L_ if len(a)>=22*k]
    return res,strokes,Z
def nail(cam,V,J,joint,tip,Z,side='R',wd=.0056,ln=.0078):
    p,R=J[joint]; q=J[tip][0]; loc=(V-q)@R   # local x lateral,y dorsal,z back toward wrist
    m=((loc[:,0]/wd)**2+((loc[:,2]-.0005)/ln)**2<1)&(loc[:,1]>0.0015)
    return V[m]
def path_of(cs):
    p=skia.Path()
    for c in cs: p.addPath(poly(c))
    p.setFillType(skia.PathFillType.kEvenOdd); return p
def draw_hand(cv,res,strokes,i=1,skin=SKIN,lw=3.0,seed=0,wr=0.6):
    r=res[i]; sil=path_of(r['sil']); cv.drawPath(sil,paint(skin['base']))
    cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True)
    cv.drawPath(path_of(r['shade']),paint(skin['shade'])); 
    if r['deep']: cv.drawPath(path_of(r['deep']),paint(skin['deep']))
    cv.restore()
    for n,s in enumerate(strokes): ink(cv,s,lw,skin['line'],seed=seed+n*7,taper=.22,wob=.3,press=.28)

def details(cv,cam,J,R,org,Z,side='R',s=1.0,lw=2.2,nails=True,wrinkles=True,skin=SKIN,eps=.006,knuckles=False):
    """finger-nails and knuckle creases, pencilled in from the pose"""
    k=cam.k
    W_=lambda p:(np.asarray(p)*s)@R.T+org
    def vis(q):
        x,y=int(q[0]*k),int(q[1]*k); return 0<=x<Z.shape[1] and 0<=y<Z.shape[0] and Z[y,x]>q[2]-eps
    nm={'T':'thumb','I':'index-finger','M':'middle-finger','R':'ring-finger','P':'pinky-finger'}
    for f,n in nm.items():
        tip,Rt=J[f'{n}-tip']; dis,Rd=J[f'{n}-phalanx-distal']
        sc={'T':1.25,'I':1.0,'M':1.02,'R':.98,'P':.82}[f]
        loc=lambda x,z,o=0.0:tip+Rd@np.array([x*sc,(.0066*math.sqrt(max(0,1-(x/.0092)**2))+o)*sc,z*sc])
        if nails:
            pts=[(-.0046,.0115),(-.0050,.006),(-.0046,.0012),(-.0026,-.0008),(0,-.0014),(.0026,-.0008),(.0046,.0012),(.0050,.006),(.0046,.0115),(.0024,.0134),(0,.0140),(-.0024,.0134)]
            pr=cam.pr(W_(np.array([loc(x,z) for x,z in pts]))); ctr=cam.pr(W_(loc(0,.006)[None]))[0]; nrm=R@(Rd@np.array([0,1,0])); ok=nrm@((cam.loc-W_(loc(0,.006)[None])[0])/np.linalg.norm(cam.loc-W_(loc(0,.006)[None])[0]))
            if ok>.18 and vis(ctr):
                sh=Shape([tuple(q[:2]) for q in pr],step=1.5); sh.fill(cv,skin.get('nail','#FBDCC6')); sh.ink(cv,lw*.75,skin.get('nailline','#b9705a'),wob=.2)
                q=[tuple(v) for v in cam.pr(W_(np.array([loc(-.0022,.0098),loc(-.0026,.006),loc(-.0022,.0024)])))[:,:2]]; line(cv,q,lw*1.1,'#FFF6EC',taper=.45,wob=0)
        if wrinkles and f!='T':
            j,Rj=J[f'{n}-phalanx-intermediate']
            for dz in (-.0022,.0022):
                p=[j+Rj@np.array([x,.0088*math.sqrt(max(0,1-(x/.0105)**2))*sc,dz+.0016*(1-(x/.004)**2)*np.sign(dz)]) for x in (-.004,0,.004)]; pr=cam.pr(W_(np.array(p))); nrm=R@(Rj@np.array([0,1,0])); v=cam.loc-W_(p[1][None])[0]
                if nrm@(v/np.linalg.norm(v))>.35 and vis(pr[1]): line(cv,[tuple(q[:2]) for q in pr],lw*.8,skin['line'],taper=.5,wob=.1,a=.8)
    # the row of knuckles: a short drawn hollow beside each bent joint
    if knuckles:
        for f in 'IMRP':
            n=nm[f]; j,Rj=J[f'{n}-phalanx-proximal']; m,Rm=J[f'{n}-metacarpal']; ax=(Rm+Rj)[:,1]; ax=ax/np.linalg.norm(ax); bk=(m-j)/np.linalg.norm(m-j); sd=np.cross(ax,bk); sg=1 if side=='R' else -1
            c=j+ax*.0115; p=np.array([c+bk*.0075+sd*sg*.0045*u+bk*.0030*(1-u*u)-ax*.0012*u*u for u in np.linspace(-1,1,9)]); pr=cam.pr(W_(p)); v=cam.loc-W_(c[None])[0]
            if (R@ax)@(v/np.linalg.norm(v))>.30 and vis(pr[4]):
                q=pr[:,:2]; cv.drawPath(poly(ribbon(q,lw*2.2*np.sin(np.pi*np.linspace(.03,.97,9)))),paint(skin['shade'],.85)); 
