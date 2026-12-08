from core import *
from brush import stroke,jitter
CX,CY=960,612
R=716; Hh=205; KY=.57; KZ=.82
def zf(r): return Hh*(max(0,1-(r/R)**2))**.72
def pos(r,a): return np.array([CX+r*math.cos(a), CY-8-KZ*zf(r)+KY*r*math.sin(a)])
def lid(cv):
    rn=np.random.default_rng(3)
    # silhouette of the dome
    m=np.zeros((H+400,W),np.uint8)
    for r in np.linspace(R,1,160): cv2.ellipse(m,(int(CX),int(CY-8-KZ*zf(r))+200),(int(r),int(KY*r)),0,0,360,255,-1,cv2.LINE_AA)
    c,_=cv2.findContours((m>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); p=c[0][:,0,:].astype(float)-[0,200]
    from scipy.ndimage import gaussian_filter1d as g
    p=np.c_[g(p[:,0],6,mode='wrap'),g(p[:,1],6,mode='wrap')]; sil=Shape(resample(p,4,True),raw=True)
    cols=[(1.0,'#8f5231'),(.935,'#5d3320'),(.915,'#e3c79b'),(.64,'#5d3320'),(.625,'#74452b')]
    def band(f):
        c='#8f5231'
        if f<.935: c='#dcbf92'
        if f<.64: c='#744429'
        return c
    for r in np.linspace(R,1,240): cv.drawPath(poly(ell(CX,CY-8-KZ*zf(r),r,KY*r)),paint(band(r/R)))
    sil.clip(cv)
    L=np.array([-.50,-.28,.82]); v=np.array([0,.82,.57]); items=[]
    for i in range(5200):
        f=math.sqrt(rn.uniform(.002,1)); r=f*R; a=rn.uniform(0,6.283); e=2.; dz=(zf(min(R,r+e))-zf(max(0,r-e)))/(2*e); th=math.atan(-dz); n=np.array([math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),math.cos(th)])
        if n@v<.02: continue
        items.append((math.sin(a)*f,f,a,n@L))
    items.sort()
    for k,(_,f,a,lt) in enumerate(items):
        b=band(f); lt=np.clip((lt-.35)/.6,0,1); da=rn.uniform(.05,.2)/max(.3,f); t=np.linspace(a,a+da,7); fr=min(.999,max(.02,f)); 
        lo,hi={'#8f5231':('#4f2a1a','#c07c4e'),'#dcbf92':('#8d6a55','#f6e2bb'),'#744429':('#3d2118','#a06a44')}[b]
        c=jitter(mixc(lo,hi,lt),rn,dv=6,ds=5)
        if b=='#dcbf92' and rn.random()<.25: c=jitter(mixc('#6b4a38','#b98f66',lt),rn,dv=6,ds=4)  # clay showing through the brushed slip
        if b=='#dcbf92':
            t=np.linspace(a,a+rn.uniform(.25,.8),16); sl=rn.uniform(-.02,.02); stroke(cv,np.array([pos(min(.926,max(.648,fr+sl*(x-a)))*R,x) for x in t]),rn.uniform(3,9),c,rn.uniform(.35,.8),'gou' if rn.random()<.6 else 'soft',k%6)
        else: stroke(cv,np.array([pos(fr*R,x) for x in t]),rn.uniform(5,17)*(.6+.4*f),c,rn.uniform(.35,.85),'gou',k%6)
    # incised rings
    for f,w,c in ((.935,5,'#3d2014'),(.64,5,'#3d2014'),(.655,2.5,'#8a5a3c'),(.30,3,'#3d2014')):
        t=np.linspace(0,2*math.pi,200,endpoint=False); q=np.array([pos(f*R,x) for x in t]); ink(cv,resample(q,4,True),w,c,closed=True,wob=1.0,seed=int(f*99))
    # hard glaze lights
    for f,a0,a1,w,c in ((.80,3.55,4.35,24,'#FFF6DC'),(.80,4.43,4.55,20,'#FFF6DC'),(.50,3.45,4.2,17,'#D9A070'),(.97,3.2,4.6,9,'#E9B582'),(.97,.9,1.6,7,'#B5734A')):
        t=np.linspace(a0,a1,60); q=np.array([pos(f*R,x) for x in t]); cv.drawPath(poly(ribbon(q,w*np.sqrt(np.sin(np.pi*np.linspace(.01,.99,60))))),paint(c))
    # vent hole
    h=pos(.40*R,-.35); cv.drawPath(poly(ell(h[0],h[1],15,9)),paint('#1f0f0a')); ink(cv,ell(h[0],h[1],15,9),2.5,'#2e170d',closed=True)
    cv.restore(); sil.ink(cv,3.8,'#34190d',seed=2,lightdir=(.3,.9))
    # knob
    z0=Hh-4; pr=[(104,0),(92,14),(88,26),(98,40),(122,58),(128,68)]
    q0=lambda r,z:(CX,CY-8-KZ*(z0+z))
    cv.drawPath(poly(ell(CX+10,CY-8-KZ*z0+16,128,74)),paint('#2a120c',.45,blend='Multiply'))
    prev=None
    for k in range(50):
        t=k/49; z=68*t; r=np.interp(z,[a[1] for a in pr],[a[0] for a in pr]); x,y=q0(r,z); cv.drawPath(poly(ell(x,y,r,r*KY)),paint(mixc('#40231a','#7a482d',t)))
    x,y=q0(128,68); top=Shape(ell(x,y,128,73),raw=True); top.fill(cv,'#a0663f'); top.ink(cv,3.2,'#34190d',seed=5); inn=Shape(ell(x+2,y+4,100,55),raw=True); inn.fill(cv,'#5d3421'); inn.shade(cv,6,10,'#3d2016'); ink(cv,inn.p,2.4,'#34190d',closed=True)
    t=np.linspace(3.3,4.6,40); q=np.c_[x+114*np.cos(t),y+64*np.sin(t)]; cv.drawPath(poly(ribbon(q,9*np.sin(np.pi*np.linspace(.02,.98,40)))),paint('#F0C496'))
if __name__=='__main__':
    s,cv=surface(bg='#8a5a38'); import dish; dish.dish(cv,3); lid(cv); save(finish(to_np(s)),'preview/l.png')
