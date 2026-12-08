"""rough clay maquettes -> traced into ink lines and flat cel colours (nothing 3-D survives to the screen)"""
import toon3d; globals().update({k:v for k,v in vars(toon3d).items() if not k.startswith("__")})
from skimage.measure import marching_cubes
def ellp(p,c,r,R=None):
    q=p-np.array(c); 
    if R is not None: q=q@R
    q=q/np.array(r); k0=np.sqrt((q**2).sum(-1)); k1=np.sqrt(((q/np.array(r))**2).sum(-1))+1e-9; return k0*(k0-1)/k1
def cap(p,a,b,ra,rb=None):
    a,b=np.array(a,float),np.array(b,float); rb=ra if rb is None else rb; ab=b-a; h=np.clip(((p-a)@ab)/(ab@ab+1e-12),0,1); return np.sqrt(((p-a-h[...,None]*ab)**2).sum(-1))-(ra+(rb-ra)*h)
def smin(ds,k):
    d=ds[0]
    for e in ds[1:]: h=np.clip(.5+.5*(e-d)/k,0,1); d=e+(d-e)*h-k*h*(1-h)
    return d
def sculpt(fn,lo,hi,res):
    lo=np.array(lo,float); hi=np.array(hi,float); n=np.ceil((hi-lo)/res).astype(int)+1
    g=np.stack(np.meshgrid(*[lo[i]+res*np.arange(n[i]) for i in range(3)],indexing='ij'),-1).astype(np.float32)
    d=fn(g).astype(np.float32); V,F,_,_=marching_cubes(d,0); return V*res+lo,F
def rotz(a): c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def roty(a): c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def rast_attr(cam,V,F,A,Zref=None):
    """rasterise a 3-channel vertex attribute"""
    k=cam.k; w,h=W*k,H*k; Z=np.full((h,w),1e9); Nb=np.zeros((h,w,3)); I=np.zeros((h,w),np.int32); P=cam.pr(V); P[:,:2]*=k; _rast(P,A.astype(float),F,np.ones(len(F),np.int32),w,h,Z,Nb,I); return Z,Nb,I
def rast_window(cam,objs): return rast(cam,objs)
# ---------------- calico cat ----------------
def cat_parts(k=0.0,breath=0.0,hyaw=0.0,hpitch=0.0,tail=0.0,earL=0.0,earR=0.0):
    """cat space: facing -x, up z. k: 0 chin on paws .. 1 head up"""
    H_=np.array([-.185,-.01,.075])*(1-k)+np.array([-.150,-.01,.235])*k
    b=breath*.006
    def body(p):
        d=[ellp(p,(.055,0,.120+b),(.190,.125+b,.126+b)),ellp(p,(-.06,0,.105),(.110,.102,.108))]; hn=[ellp(p,(.135,s*.092,.085),(.100,.048,.088)) for s in (-1,1)]
        nk=cap(p,(-.085,0,.12),H_+[.03,0,-.01],.086,.062)
        fr=[cap(p,(-.09,s*.048,.026),(-.205,s*.040,.022),.028,.025) for s in (-1,1)]
        hf=[cap(p,(.12,s*.112,.022),(.035,s*.118,.020),.026,.023) for s in (-1,1)]
        return smin([smin([smin(d+[nk],.055)]+hn,.012)]+fr+hf,.016)
    Vb,Fb=sculpt(body,(-.27,-.2,-.01),(.28,.2,.34),.0075)
    tl=[np.array(q) for q in [(.235,-.02,.05),(.275,-.10,.035),(.23,-.18,.026),(.13,-.205,.024),(.02,-.20,.024),(-.07,-.185-.01*tail,.024+.012*tail),(-.125,-.165-.015*tail,.026+.03*tail)]]
    tp=spline([tuple(q[:2]) for q in tl],step=.02); 
    from scipy.interpolate import CubicSpline
    cs=CubicSpline(np.linspace(0,1,len(tl)),np.array(tl)); T=cs(np.linspace(0,1,22))
    def tail_(p): 
        d=cap(p,T[0],T[1],.024); 
        for i in range(1,21): d=np.minimum(d,cap(p,T[i],T[i+1],.0235 if i<19 else .020))
        return d
    Vt,Ft=sculpt(tail_,(-.2,-.28,-.02),(.32,.06,.12),.0065)
    R=rotz(hyaw)@roty(hpitch)
    def headf(p):
        q=(p-H_)@R
        d=[ellp(q,(.004,0,.004),(.094,.108,.088)),ellp(q,(-.050,-.046,-.030),(.044,.052,.038)),ellp(q,(-.050,.046,-.030),(.044,.052,.038)),ellp(q,(-.078,0,-.034),(.028,.036,.026)),ellp(q,(0,.066,-.026),(.05,.044,.044)),ellp(q,(0,-.066,-.026),(.05,.044,.044))]
        h=smin(d,.022)
        e=[]
        for s,tw in ((-1,earL),(1,earR)):
            base=np.array([.012,s*.060,.046]); tip=np.array([-.004+tw*.03,s*(.090+.018*tw),.134-abs(tw)*.022]); ax=tip-base; L=np.linalg.norm(ax); ax/=L; side=np.array([.45*s,1.,0]) ; side-=ax*(side@ax); side/=np.linalg.norm(side); fr=np.cross(ax,side)
            r=q-base; t=r@ax; u=r@side; v=r@fr; k_=1-np.clip(t/(L*1.06),0,1)**1.25; e.append(np.maximum(np.sqrt((u/(.056*k_+.005))**2+(v/(.030*k_+.004))**2)-1,np.maximum((-t-.03)/.03,(t-L)/.03))*.022)
        return smin([h]+e,.014)
    r=.20; Vh,Fh=sculpt(headf,H_-r,H_+r,.0065)
    def patch(V,head=False):
        f=lambda x:np.clip(x*40+1,0,2)
        if head:
            q=(V-H_)@R; o=np.minimum(q[:,1]-.018-.006*np.sin(q[:,2]*60),q[:,2]-.030-.10*(q[:,1]-.05)+.25*q[:,0]*(q[:,0]<0)+.004*np.sin(q[:,0]*70)+.62*np.maximum(q[:,0],0)); d=np.minimum(-q[:,1]-.022-.004*np.sin(q[:,2]*70),q[:,2]-.030+.25*q[:,0]*(q[:,0]<0)+.004*np.sin(q[:,0]*80)+.62*np.maximum(q[:,0],0)); return np.c_[f(o),f(d),0*o]
        n=np.sin(V[:,0]*34+1)*.012+np.sin(V[:,1]*40+V[:,2]*30)*.012
        o=np.maximum(.085-np.hypot(V[:,0]-.025,(V[:,2]-.235)*.9)+n,.05-np.hypot(V[:,0]-.225,V[:,2]-.10)+n)
        d=.080-np.hypot(V[:,0]-.165,V[:,2]-.18)+n
        return np.c_[f(np.minimum(o,-d)),f(d),0*o]
    return dict(body=(Vb,Fb,patch(Vb)),head=(Vh,Fh,patch(Vh,True)),tail=(Vt,Ft,None),H=H_,R=R,T=T)
def draw_cat(cv,cam,pos,yaw,scale=1.0,eyes='closed',light=(-.6,-.3,.75),lw=2.8,rim=None,look=0.0,tint=None,nsig=9,thr=.18,hold=None,**pose):
    parts=cat_parts(**pose); Rw=rotz(yaw); earL_,earR_=pose.get('earL',0),pose.get('earR',0); TW=lambda V:(V*scale)@Rw.T+np.array(pos)
    Vb,Vh,Vt=TW(parts['body'][0]),TW(parts['head'][0]),TW(parts['tail'][0]); Fb,Fh,Ft=parts['body'][1],parts['head'][1],parts['tail'][1]
    objs=[(Vb,Fb,1),(Vh,Fh,2),(Vt,Ft,3)]
    res,st,Z=study(cam,objs,light,nsig=nsig,thr=thr,linethr=.008*scale)
    C=dict(white='#FBF0DF',wsh='#DDBDB0',org='#E5964A',orsh='#BC6E36',drk='#57433f',dksh='#3b2b2f',ln='#4a2d25')
    # patch masks per object, visible only
    k=cam.k; _,_,I=rast(cam,objs)
    allV=np.vstack([Vb,Vh,Vt]); 
    def region(V,F,A,i):
        z,at,ii=rast_attr(cam,V,F,A); vis=(I==i); return [_contours(vis&(at[...,c]>1),k,4,40*k) for c in (0,1)]
    for i,(V,F,A) in ((1,(Vb,Fb,parts['body'][2])),(3,(Vt,Ft,None)),(2,(Vh,Fh,parts['head'][2]))):
        if i not in res: continue
        sil=path_of(res[i]['sil']); sh=path_of(res[i]['shade'])
        cv.drawPath(sil,paint(C['white'] if i!=3 else C['org']))
        if hold is not None and i==1: sh=hold
        cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True); cv.drawPath(sh,paint(C['wsh'] if i!=3 else C['orsh']))
        if A is not None:
            po,pd=region(V,F,A,i)
            for cs,c,cs_ in ((po,C['org'],C['orsh']),(pd,C['drk'],C['dksh'])):
                pp=path_of(cs); cv.drawPath(pp,paint(c)); cv.save(); cv.clipPath(pp,skia.ClipOp.kIntersect,True); cv.drawPath(sh,paint(cs_)); cv.restore()
        else:
            T=TW(parts['T']); pr=cam.pr(T)[:,:2]
            q=resample(pr,2.0); L=arclen(q); w=90
            tn=np.gradient(q,axis=0); tn/=np.hypot(*tn.T)[:,None]+1e-9; nn=np.c_[-tn[:,1],tn[:,0]]
            hw=float(np.hypot(*(cam.pr(TW(parts['T'][10:11]+[0,0,.024]))-cam.pr(TW(parts['T'][10:11])))[0,:2]))*1.25
            def arc(j,sg=1): e=np.linspace(-1,1,15); return np.array([q[j]+nn[j]*hw*k_+tn[j]*sg*hw*.42*(1-k_*k_) for k_ in e])
            for f in (.14,.27,.40,.53,.66,.78):
                j=int(len(q)*f); j2=min(len(q)-2,j+max(4,len(q)//24)); cv.drawPath(poly(np.vstack([arc(j),arc(j2)[::-1]])),paint('#BF6E34',.95))
            j=int(len(q)*.89); e=arc(j,-1); cv.drawPath(poly(np.vstack([e,q[-1]+nn[-1]*hw*2+tn[-1]*hw*3,q[-1]-nn[-1]*hw*2+tn[-1]*hw*3])) if np.dot(e[-1]-e[0],nn[j])>0 else poly(np.vstack([e[::-1],q[-1]-nn[-1]*hw*2+tn[-1]*hw*3,q[-1]+nn[-1]*hw*2+tn[-1]*hw*3])),paint(C['white']))
        if rim: 
            b=skia.Path(sil); b.offset(5*scale,3); b.toggleInverseFillType(); cv.drawPath(b,paint(rim,.75))
        cv.restore()
    for n,s in enumerate(st): ink(cv,s,lw,C['ln'],seed=n*7,taper=.2,wob=.3)
    # ---- face, pencilled on in head space
    H_,R=parts['H'],parts['R']
    def fp(x,y,z): return cam.pr(TW((H_+R@np.array([x,y,z]))[None]))[0]
    def vis(x,y,z):
        P=fp(x,y,z); xi,yi=int(P[0]*k),int(P[1]*k); return 0<=xi<W*k and 0<=yi<H*k and Z[yi,xi]>P[2]-.016*scale
    flw=lw*.9
    # body lines the pencil would add: haunch, shoulder, chest fur
    def bl(pts,w=1.0):
        pr=cam.pr(TW(np.array(pts))); ok=[0<=int(p[0]*k)<W*k and 0<=int(p[1]*k)<H*k and Z[int(p[1]*k),int(p[0]*k)]>p[2]-.030*scale for p in pr]
        run=[p[:2] for p,o in zip(pr,ok) if o]
        if len(run)>5 and 1 in res: cv.save(); cv.clipPath(path_of(res[1]['sil']),skia.ClipOp.kIntersect,True); line(cv,[tuple(p) for p in run],lw*w,C['ln'],taper=.35,wob=.3); cv.restore()
    for s in (-1,1):
        bl([(.135+.098*math.cos(t),s*(.092+.046*abs(math.sin(t))**.3*.6),.088+.092*math.sin(t)) for t in np.linspace(math.radians(215),math.radians(85),26)],.95)
        bl([(-.068+.030*math.sin(u*3),s*(.094-.02*u),.135-.085*u) for u in np.linspace(0,1,14)],.75)
    for dx,dz in ((-.142,.118),(-.150,.100),(-.146,.084)):
        bl([(dx-.004,-.030,dz),(dx-.010,-.022,dz-.014),(dx-.008,-.016,dz-.004)],.7)
    Vl=(parts['head'][0]-H_)@R; fr_=Vl[Vl[:,0]<-.01]
    from scipy.spatial import cKDTree
    tree=cKDTree(fr_[:,1:3])
    def on(y,z):
        d_,j_=tree.query((y,z),k=8); w_=1/(d_+1e-4); return float((fr_[j_,0]*w_).sum()/w_.sum())
    def skin(y,z): return fp(on(y,z)-.0012,y,z)
    headclip=path_of(res[2]['sil']) if 2 in res else None
    if headclip is not None: cv.save(); cv.clipPath(headclip,skia.ClipOp.kIntersect,True)
    for s in (-1,1):
        ez=.008; ey0=.037
        ex=lambda a,b:tuple(skin(s*ey0+a*.0170,ez+b*.0175)[:2])
        if not vis(on(s*ey0,ez)-.003,s*ey0,ez): continue
        if eyes=='closed': line(cv,[ex(-1,.20),ex(-.5,-.28),ex(.0,-.42),ex(.5,-.28),ex(1,.20)],flw*1.35,'#2c1a18',taper=.3,wob=.1)
        else:
            op=1 if eyes=='open' else .42
            e=Shape([ex(-1,-.05),ex(-.62,.70*op),ex(0,.98*op),ex(.62,.72*op),ex(1,.0),ex(.6,-.70*op),ex(0,-.90*op),ex(-.6,-.70*op)],step=1.0); e.fill(cv,'#E9C552')
            up=np.array(ex(0,1))-np.array(ex(0,-1)); hgt=np.hypot(*up)/2; wid=np.hypot(*(np.array(ex(1,0))-np.array(ex(-1,0))))/2; c_=np.array(ex(0,.04))+np.array([look*wid*.45,0])
            within(cv,e,lambda:(Shape([ex(-1.3,1.3),ex(1.3,1.3),ex(1.3,.35),ex(0,.55),ex(-1.3,.35)]).fill(cv,'#C1973A'),cv.drawPath(poly(ell(c_[0],c_[1],wid*.56,hgt*.86)),paint('#221312')),cv.drawPath(poly(ell(c_[0]-wid*.20,c_[1]-hgt*.38,wid*.26,hgt*.25)),paint('#FFFFFF'))))
            e.ink(cv,flw*.7,'#3a2320',wob=.1)
            line(cv,[ex(-1.06,-.10),ex(-.64,.72*op),ex(0,1.0*op),ex(.64,.74*op),ex(1.06,-.02)],flw*1.35,'#2c1a18',taper=.25,wob=.1)
    if headclip is not None: cv.restore()
    if vis(-.108,0,-.020):
        n=Shape([fp(-.105,-.0105,-.016)[:2].tolist(),fp(-.107,0,-.0145)[:2].tolist(),fp(-.105,.0105,-.016)[:2].tolist(),fp(-.107,0,-.0265)[:2].tolist()],step=1.0); n.fill(cv,'#E58A82'); n.ink(cv,flw*.6,C['ln'],wob=.1)
        line(cv,[fp(-.107,0,-.0265)[:2],fp(-.106,0,-.036)[:2]],flw*.6,C['ln'],taper=.2,wob=.1)
        line(cv,[fp(-.090,-.034,-.031)[:2],fp(-.098,-.024,-.041)[:2],fp(-.104,-.010,-.044)[:2],fp(-.106,0,-.036)[:2],fp(-.104,.010,-.044)[:2],fp(-.098,.024,-.041)[:2],fp(-.090,.034,-.031)[:2]],flw*.85,C['ln'],taper=.3,wob=.1)
    for s in (-1,1):
        if vis(-.090,s*.050,-.030):
            for q in range(3): line(cv,[fp(-.088,s*.052,-.024-q*.007)[:2],fp(-.098,s*.092,-.020-q*.012)[:2],fp(-.092,s*.135,-.024-q*.020)[:2]],flw*.5,'#FFF8EA',taper=(0,.9),wob=0)
        # inner ear
        base=np.array([.012,s*.060,.046]); tw=earL_ if s<0 else earR_; tip=np.array([-.004+tw*.03,s*(.090+.018*tw),.134-abs(tw)*.022]); ax=tip-base; L_=np.linalg.norm(ax); ax/=L_; side=np.array([.45*s,1.,0]); side-=ax*(side@ax); side/=np.linalg.norm(side); fr=np.cross(ax,side); fr=fr if fr[0]<0 else -fr
        sf=lambda u,t:H_+R@(base+ax*t*L_+side*u*(.056*(1-min(1,t/1.06)**1.25))+fr*(.030*(1-min(1,t/1.06)**1.25)+.004)*math.sqrt(max(0,1-u*u)))
        nw=Rw@(R@fr); cpt=TW(sf(0,.4)[None])[0]; v_=(cam.loc-cpt); v_/=np.linalg.norm(v_)
        if nw@v_>.52 and 2 in res:
            p=[tuple(cam.pr(TW(sf(u,t)[None]))[0,:2]) for u,t in ((-.55,.16),(-.50,.42),(-.30,.68),(.02,.86),(.30,.66),(.50,.40),(.55,.16),(0,.22))]
            cv.save(); cv.clipPath(path_of(res[2]['sil']),skia.ClipOp.kIntersect,True); e=Shape(p,step=1.5); e.fill(cv,'#E9B3A0'); e.ink(cv,flw*.55,C['ln'],wob=.2); cv.restore()
    return Z

def cat_shadow(cam,pos,yaw,scale,light,nsig,thr,**pose):
    p=cat_parts(**pose); Rw=rotz(yaw); TW=lambda V:(V*scale)@Rw.T+np.array(pos); res,_,_=study(cam,[(TW(p['body'][0]),p['body'][1],1),(TW(p['head'][0]),p['head'][1],2),(TW(p['tail'][0]),p['tail'][1],3)],light,nsig=nsig,thr=thr,linethr=.008*scale); return path_of(res[1]['shade'])
# ---------------- generic maquette drawing ----------------
def draw_parts(cv,cam,parts,light,lw=2.8,nsig=9,thr=.2,linethr=.012,line='#4a2d25',extra=None,minlen=None,minshade=0,shades=None):
    """parts: list of (V,F,id,base,shade,line). shades(res) -> {id: skia path} overrides the computed shadow, so it cannot pop between drawings"""
    objs=[(V,F,i) for V,F,i,*_ in parts]; res,st,Z=study(cam,objs,light,nsig=nsig,thr=thr,linethr=linethr)
    own=shades(res) if shades else {}
    for V,F,i,base,shade,*_ in parts:
        if i not in res: continue
        sil=path_of(res[i]['sil']); cv.drawPath(sil,paint(base)); cv.save(); cv.clipPath(sil,skia.ClipOp.kIntersect,True); cv.drawPath(own[i] if i in own else path_of(res[i]['shade']),paint(shade))
        if extra and i in extra: extra[i](cv,res[i])
        cv.restore()
    for n,s in enumerate(st):
        if minlen and len(s)<minlen: continue
        ink(cv,s,lw,line,seed=n*7,taper=.18,wob=.3)
    return res,Z

# ---------------- grandmother ----------------
KAP,KAPS,MOM,MOMS,HAIR,HAIRS,SKN,SKNS='#F8E8CF','#CFA9A0','#744a5c','#523244','#D6CBC2','#A4939A','#F9D2AC','#DFA07E'
def granny_stand(sway=0.0,armR=0.0,nod=0.0):
    """facing +y. armR: chopping arm lift"""
    L=lambda x,y,z:np.array([x+sway*.03*max(0,z-.5),y+.10*max(0,z-.95),z])
    tc=lambda p:smin([ellp(p,L(0,.0,1.10),(.155,.112,.17)),ellp(p,L(0,.01,.86),(.185,.155,.17)),cap(p*np.array([1,1.15,1]),(0,0,.84),(0,0,.545),.150,.190),ellp(p,L(0,-.03,1.17),(.145,.098,.11))],.07)
    def arms(p):
        d=[]
        for sg in (-1,1):
            sh=L(sg*.135,.0,1.215); el=L(sg*.235,.05,.985)+[0,0,(armR*.03 if sg>0 else 0)]; wr=L(sg*.12,.27,.95)+[0,0,(armR*.05 if sg>0 else 0)]
            d.append(smin([cap(p,sh,el,.060,.066),cap(p,el,wr,.066,.050),ellp(p,el+np.array([0,0,.02]),(.068,.066,.072))],.03))
        return np.minimum(d[0],d[1])
    hem=lambda p:np.maximum(np.maximum(tc(p),.50-p[...,2]+.012*np.sin(np.arctan2(p[...,1],p[...,0])*5)),-9)
    tor=lambda p:smin([hem(p),arms(p)],.035)
    hc=L(0,.06+nod*.012,1.385-nod*.012)
    neck=lambda p:cap(p,L(0,.0,1.22),hc,.048)
    col=lambda p:np.maximum(cap(p,L(0,.0,1.20),L(0,.03,1.295),.066,.058),-cap(p,L(0,.0,1.2),L(0,.05,1.36),.047))
    hair=lambda p:smin([ellp(p,hc+[0,-.020,.020],(.092,.100,.100)),ellp(p,hc+[0,-.035,-.04],(.074,.060,.062))],.03)
    ear=lambda p:np.minimum(*[ellp(p,hc+np.array([s_*.086,.015,-.018]),(.014,.022,.032)) for s_ in (-1,1)])
    bun=lambda p:smin([ellp(p,hc+[0,-.118,.018],(.048,.040,.042)),ellp(p,hc+[.012,-.13,.035],(.030,.028,.026))],.012)
    pin=lambda p:cap(p,hc+[-.085,-.125,.040],hc+[.085,-.120,.0],.0055)
    legs=lambda p:smin([cap(p,(s_*.072,0,.62),(s_*.068,.005,.15),.092,.070) for s_ in (-1,1)]+[cap(p,(s_*.068,.005,.14),(s_*.066,.01,.08),.060,.048) for s_ in (-1,1)],.022)
    feet=lambda p:np.minimum(*[ellp(p,(s_*.072,.045,.034),(.044,.10,.034)) for s_ in (-1,1)])
    yb=-.160
    bow=lambda p:smin([ellp(p,L(.052,yb,.925),(.048,.014,.026),roty(.45).T),ellp(p,L(-.052,yb,.925),(.048,.014,.026),roty(-.45).T),ellp(p,L(0,yb-.008,.92),(.020,.018,.020)),cap(p,L(.010,yb-.008,.91),L(.044+sway*.02,yb-.03,.76),.012,.016),cap(p,L(-.010,yb-.008,.91),L(-.036+sway*.02,yb-.03,.78),.012,.016)],.006)
    r=.010
    parts=[(*sculpt(legs,(-.25,-.2,.0),(.25,.2,.75),r),10,MOM,MOMS),(*sculpt(feet,(-.2,-.15,-.02),(.2,.2,.12),r),17,'#EFE6DC','#C0A9AC'),(*sculpt(neck,(-.1,-.1,1.15),(.1,.2,1.45),r*.8),13,SKN,SKNS),(*sculpt(col,(-.12,-.12,1.1),(.12,.16,1.36),r*.5),22,'#7a5068','#573649'),(*sculpt(tor,(-.4,-.3,.42),(.4,.44,1.36),r),11,KAP,KAPS),(*sculpt(hair,(-.18,-.16,1.2),(.18,.26,1.58),r*.8),14,HAIR,HAIRS),(*sculpt(ear,hc-.14,hc+.14,r*.6),21,SKN,SKNS),(*sculpt(bun,hc-.09+[0,-.12,.02],hc+.09+[0,-.12,.03],r*.6),15,HAIR,HAIRS),(*sculpt(pin,hc-.12+[0,-.1,0],hc+.12+[0,-.1,0],r*.4),23,'#8a4a2c','#5d2e1c'),(*sculpt(bow,(-.16,-.26,.68),(.16,-.10,1.02),r*.5),16,KAP,KAPS)]
    ln=[]
    # hand-drawn detail: back opening, folds at the waist and elbows, hair combed to the bun
    for pts in [[(0,-.085,1.24),(.004,-.125,1.10),(0,-.150,.96)],[(0,-.165,.86),(.006,-.190,.70),(.002,-.200,.53)],[(.045,-.15,.95),(.09,-.135,.985),(.125,-.10,1.0)],[(-.045,-.15,.95),(-.09,-.135,.98),(-.12,-.10,.99)],[(.04,-.16,.89),(.09,-.15,.84),(.12,-.14,.80)],[(-.04,-.16,.89),(-.10,-.15,.85),(-.13,-.13,.82)],[(.13,-.07,1.13),(.15,-.04,1.08),(.155,0,1.03)],[(-.13,-.07,1.13),(-.15,-.04,1.08),(-.155,0,1.03)],[(.10,-.17,.72),(.11,-.185,.62),(.10,-.19,.53)],[(-.09,-.175,.70),(-.10,-.185,.60),(-.09,-.19,.53)]]: ln.append([L(*q) if q[2]>.5 else np.array(q) for q in pts])
    for a_ in np.linspace(-1.1,1.1,6): ln.append([hc+np.array([math.sin(a_)*.092,.02,.02+math.cos(a_)*.090]),hc+np.array([math.sin(a_)*.075,-.07,.03+math.cos(a_)*.060]),hc+np.array([math.sin(a_)*.035,-.115,.02+math.cos(a_)*.03])])
    return parts, dict(hc=hc,lines=ln)
def granny_sit(nod=0.0,lean=0.0,arm=0.0):
    """kneeling, facing +y, tea cup in her lap"""
    L=lambda x,y,z:np.array([x,y+lean*.10*max(0,z-.2)+.06*max(0,z-.4),z])
    skirt=lambda p:smin([ellp(p,(s_*.075,.12,.125),(.098,.27,.105)) for s_ in (-1,1)]+[ellp(p,(0,-.12,.17),(.185,.16,.15))],.06)
    W_=L(0,.235,.375+arm*.10)
    def arms(p):
        d=[]
        for sg in (-1,1):
            sh=L(sg*.135,-.01,.625); el=L(sg*.225,.055,.41); wr=W_+np.array([sg*.062,-.02,0]); d.append(smin([cap(p,sh,el,.060,.066),cap(p,el,wr,.066,.050),ellp(p,el+np.array([0,0,.02]),(.066,.064,.072))],.03))
        return np.minimum(d[0],d[1])
    tc=lambda p:smin([ellp(p,L(0,-.02,.52),(.155,.112,.17)),ellp(p,L(0,-.03,.32),(.178,.150,.16)),ellp(p,L(0,-.055,.58),(.142,.095,.11)),ellp(p,(0,.06,.23),(.18,.17,.07))],.07)
    tor=lambda p:smin([tc(p),arms(p)],.035)
    hands=lambda p:np.minimum(*[ellp(p,W_+np.array([s_*.040,.012,.012]),(.030,.036,.036)) for s_ in (-1,1)])
    cupf=lambda p:cap(p,W_+[0,.02,.0],W_+[0,.02,.045],.034,.038)
    hc=L(0,.04+nod*.018,.805-nod*.014); Rn=rotx(-.10-nod*.12)
    hq=lambda p:(p-hc)@Rn.T.T
    head=lambda p:smin([ellp(hq(p),(0,0,0),(.084,.094,.106)),cap(p,L(0,.0,.66),hc,.046),ellp(hq(p),(0,.090,-.028),(.015,.016,.014)),ellp(hq(p),(0,.055,-.070),(.045,.038,.034))],.016)
    hair=lambda p:np.maximum(smin([ellp(hq(p),(0,-.020,.022),(.096,.102,.100)),ellp(hq(p),(0,-.040,-.035),(.078,.062,.066))],.03),-ellp(hq(p),(0,.118,-.045),(.088,.088,.105)))
    bun=lambda p:smin([ellp(hq(p),(0,-.118,.018),(.048,.040,.042)),ellp(hq(p),(.012,-.13,.035),(.030,.028,.026))],.012)
    pin=lambda p:cap(hq(p),(-.085,-.125,.040),(.085,-.120,.0),.0055)
    col=lambda p:np.maximum(cap(p,L(0,.0,.60),L(0,.02,.70),.068,.060),-cap(p,L(0,.0,.6),L(0,.03,.76),.047))
    yb=-.172
    bow=lambda p:smin([ellp(p,L(.052,yb,.38),(.048,.014,.026),roty(.45).T),ellp(p,L(-.052,yb,.38),(.048,.014,.026),roty(-.45).T),ellp(p,L(0,yb-.008,.375),(.020,.018,.020)),cap(p,L(.010,yb-.008,.365),L(.044,yb-.05,.22),.012,.016),cap(p,L(-.010,yb-.008,.365),L(-.036,yb-.05,.24),.012,.016)],.006)
    ear=lambda p:np.minimum(*[ellp(hq(p),(s_*.084,.004,-.016),(.014,.022,.032)) for s_ in (-1,1)])
    feet=lambda p:np.minimum(*[ellp(p,(s_*.07,-.27,.045),(.045,.09,.036)) for s_ in (-1,1)])
    r=.010
    parts=[(*sculpt(feet,(-.2,-.42,-.02),(.2,-.1,.14),r),17,'#EFE6DC','#C0A9AC'),(*sculpt(skirt,(-.32,-.34,-.01),(.32,.5,.42),r),18,MOM,MOMS),(*sculpt(col,(-.12,-.12,.5),(.12,.16,.76),r*.5),22,'#7a5068','#573649'),(*sculpt(tor,(-.4,-.26,.1),(.4,.42,.8),r),11,KAP,KAPS),(*sculpt(cupf,W_-.09,W_+.11,r*.5),19,'#7d9a8c','#5a7569'),(*sculpt(hands,W_-.10,W_+.10,r*.6),13,SKN,SKNS),(*sculpt(head,(-.16,-.14,.6),(.16,.30,.98),r*.75),20,SKN,SKNS),(*sculpt(hair,(-.18,-.20,.64),(.18,.24,.99),r*.75),14,HAIR,HAIRS),(*sculpt(ear,hc-.14,hc+.14,r*.6),21,SKN,SKNS),(*sculpt(bun,hc-.10+[0,-.12,.02],hc+.10+[0,-.12,.03],r*.6),15,HAIR,HAIRS),(*sculpt(pin,hc-.13+[0,-.1,0],hc+.13+[0,-.1,0],r*.4),23,'#8a4a2c','#5d2e1c'),(*sculpt(bow,(-.16,-.30,.16),(.16,-.1,.48),r*.5),16,KAP,KAPS)]
    ln=[[L(*q) for q in pts] for pts in [[(0,-.085,.64),(.004,-.135,.52),(0,-.160,.42)],[(0,-.18,.32),(.004,-.17,.2),(0,-.15,.16)],[(.045,-.16,.40),(.10,-.14,.44),(.135,-.10,.45)],[(-.045,-.16,.40),(-.09,-.14,.43),(-.12,-.11,.44)],[(.04,-.17,.35),(.11,-.14,.31),(.15,-.10,.29)],[(.16,.0,.50),(.19,.04,.45),(.20,.08,.41)]]]
    for a_ in np.linspace(-1.2,1.2,7): ln.append([hc+Rn@np.array([math.sin(a_)*.094,.02,.02+math.cos(a_)*.090]),hc+Rn@np.array([math.sin(a_)*.077,-.07,.03+math.cos(a_)*.060]),hc+Rn@np.array([math.sin(a_)*.035,-.112,.02+math.cos(a_)*.03])])
    return parts, dict(hc=hc,lines=ln)
def detail(cv,cam,Z,lines,pos,yaw,lw=2.0,c='#6b4a48',eps=.02):
    R=rotz(yaw)
    for pts in lines:
        w=np.array(pts)@R.T+np.array(pos); pr=cam.pr(w); ok=True
        for q in pr:
            x,y=int(q[0]*cam.k),int(q[1]*cam.k)
            if not(0<=x<Z.shape[1] and 0<=y<Z.shape[0]) or Z[y,x]<q[2]-eps: ok=False
        if ok: line(cv,[tuple(q[:2]) for q in pr],lw,c,taper=.45,wob=.3)
def kid_sit(arm=0.0,lean=0.0):
    """small child kneeling, facing +y, both hands round a soup bowl; head is drawn separately"""
    L=lambda x,y,z:np.array([x,y+lean*.1*max(0,z-.1),z])
    B=L(0,.215,.325+arm*.10)
    def arms(p):
        d=[]
        for sg in (-1,1):
            sh=L(sg*.105,0,.415); el=L(sg*.180,.07,.275+arm*.03); wr=B+np.array([sg*.078,-.052,-.012]); d.append(smin([cap(p,sh,el,.056,.060),cap(p,el,wr,.060,.048)],.025))
        return np.minimum(d[0],d[1])
    tor=lambda p:smin([smin([ellp(p,L(0,0,.31),(.130,.105,.16)),ellp(p,L(0,0,.405),(.120,.080,.07)),ellp(p,L(0,0,.17),(.155,.135,.11))],.06),arms(p)],.025)
    legs=lambda p:smin([ellp(p,(s_*.07,.10,.06),(.078,.17,.062)) for s_ in (-1,1)]+[ellp(p,(0,-.06,.08),(.14,.11,.075))],.03)
    hands=lambda p:np.minimum(*[smin([ellp(p,B+np.array([s_*.070,-.006,.0]),(.026,.040,.030)),ellp(p,B+np.array([s_*.052,.040,.002]),(.020,.026,.024))],.012) for s_ in (-1,1)])
    bowl=lambda p:np.maximum(ellp(p,B+[0,.035,.035],(.072,.072,.066)),p[...,2]-(B[2]+.050))
    neck=lambda p:cap(p,L(0,0,.42),L(0,.02,.52),.050,.044)
    r=.009
    return [(*sculpt(legs,(-.25,-.25,-.02),(.25,.34,.2),r),30,'#7a5a42','#573c30'),(*sculpt(neck,(-.1,-.1,.35),(.1,.12,.6),r),31,'#EAD7B2','#C6A27E'),(*sculpt(tor,(-.32,-.22,.02),(.32,.34,.52),r),32,'#4b5f88','#344062'),(*sculpt(bowl,B-.1,B+.1,r*.5),33,'#A8362A','#74211f'),(*sculpt(hands,B-.11,B+.11,r*.55),34,SKN,SKNS)],dict(B=B,head=L(0,.02,.60))
def put(parts,pos,yaw):
    R=rotz(yaw); return [((V@R.T)+np.array(pos),F,i,*c) for V,F,i,*c in parts]
if __name__=='__main__':
    import time
    s,cv=surface(bg='#8a6240'); t=time.time()
    c2=Cam((.9,-3.4,1.4),(.9,0,.72),44,2)
    p,x=granny_stand(); _,Z=draw_parts(cv,c2,put(p,(.3,0,0),.2),(-.35,-.35,.85)); detail(cv,c2,Z,x['lines'],(.3,0,0),.2)
    p,x=granny_sit(); _,Z=draw_parts(cv,c2,put(p,(1.4,0,0),-1.0),(.3,-.1,.95)); detail(cv,c2,Z,x['lines'],(1.4,0,0),-1.0)
    draw_cat(cv,c2,(.85,-.9,0),.35,1.0,k=0,hyaw=1.1); print(time.time()-t)
    save(finish(to_np(s)),'preview/k.png')
