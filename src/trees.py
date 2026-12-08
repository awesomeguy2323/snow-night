from brush import *
def cedar(cv,x,y,h,seed=0,dark='#1f3552',mid='#2f4d6e',snow='#9fb6e2',snowl='#cfdcf6',trunk='#2a2c40',w=.34,dens=1.0,al=1.0):
    """snow-laden cedar, painted bough by bough from the top down. (x,y)=foot"""
    r=np.random.default_rng(seed); lean=r.uniform(-.02,.02)
    ax=lambda t:x+lean*h*(1-t)
    stroke(cv,np.array([[ax(0),y-h],[ax(.5),y-h*.5],[x,y]]),h*.022+2,rgb(trunk),al,'wet',seed)
    tiers=int(13*dens+h/46); ks=min(1,520/h)**.55
    for k in range(tiers):
        t=(k+.6)/tiers; cy=y-h*(1-t*.94); hw=h*w*(t**.85)*r.uniform(.78,1.12)+3
        nb_=int((4+t*9)/ks)
        bl=[]
        for b in range(nb_):
            s=r.uniform(-1,1); s=math.copysign(abs(s)**.7,s); L=hw*abs(s); sg=1 if s>0 else -1; dr=h*.035*r.uniform(.6,1.4)+L*.22
            p=spline([(ax(t)+sg*L*.05,cy-h*.012),(ax(t)+sg*L*.55,cy+dr*.25),(ax(t)+sg*L,cy+dr)],step=6); bl.append((p,L))
        for p,L in bl:
            wd=max(4,h*.030*ks*r.uniform(.8,1.4)); c=jitter(dark if r.random()<.6 else mid,r,dv=6,ds=3)
            stroke(cv,p+[0,wd*.35],wd*1.5,c,al,'dry',int(r.integers(6)),prof=np.linspace(1,.35,len(p)))
            for q in range(3):
                j=r.integers(len(p)//3,len(p)); a=p[j]; stroke(cv,np.array([a,a+[r.uniform(-3,3),wd*.9],a+[r.uniform(-6,6),wd*1.9]]),max(2,wd*.35),jitter(dark,r,dv=5,ds=2),al*.9,'gou',int(r.integers(6)),prof=np.array([1,.8,.2]))
        for p,L in bl:
            if r.random()<.82:
                wd=max(3,h*.024*ks*r.uniform(.7,1.3)); k0=int(len(p)*r.uniform(0,.3)); pp=p[k0:]
                if len(pp)<4: continue
                stroke(cv,pp-[0,wd*.35],wd*1.15,jitter(snow,r,dv=7,ds=3),al,'gou',int(r.integers(6)),prof=np.concatenate([np.linspace(.5,1,len(pp)//2),np.linspace(1,.55,len(pp)-len(pp)//2)]))
                if r.random()<.75: stroke(cv,pp[:max(3,int(len(pp)*.8))]-[2,wd*.7],wd*.55,jitter(snowl,r,dv=5,ds=3),al*.95,'gou',int(r.integers(6)))
    stroke(cv,np.array([[ax(0)-1,y-h*1.02],[ax(0),y-h*.97],[ax(0)+1,y-h*.92]]),max(4,h*.02),rgb(snowl),al,'gou',1,prof=np.array([.3,1,.8]))
def sky(cv,top='#34497f',mid='#5c76ad',low='#a7b6d8',horizon=640,seed=3,clouds=True):
    p=skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,0),skia.Point(0,horizon)],[col(top),col(mid),col(low)],[0,.55,1]),Dither=True); cv.drawRect(skia.Rect.MakeWH(W,H),p)
    r=np.random.default_rng(seed)
    g=lambda y:mixc(top,mid,min(1,y/(horizon*.55))) if y<horizon*.55 else mixc(mid,low,min(1,(y-horizon*.55)/(horizon*.45)))
    for i in range(900):
        y=r.uniform(-20,horizon); x=r.uniform(-100,W); L=r.uniform(120,420); stroke(cv,spline([(x,y),(x+L*.5,y+r.uniform(-8,8)),(x+L,y+r.uniform(-12,12))],step=20),r.uniform(14,52),jitter(g(y),r,dv=3.5,ds=3),r.uniform(.15,.4),'soft' if r.random()<.7 else 'gou',i%6)
    if clouds:
        for cx,cy,sw,n in [(300,150,520,60),(1300,90,700,70),(900,300,900,60),(1700,330,500,50),(120,380,460,40)]:
            for i in range(n):
                x=cx+r.normal(0,sw*.4); y=cy+r.normal(0,26)+abs(r.normal(0,14)); L=r.uniform(60,220); c=mixc(g(y),'#1f2f5e',.28) if r.random()<.55 else mixc(g(y),'#c9c6e0',.28)
                stroke(cv,spline([(x,y),(x+L*.5,y-r.uniform(2,10)),(x+L,y)],step=16),r.uniform(12,40),jitter(c,r,dv=4,ds=3),r.uniform(.12,.32),'soft',i%6)
def ridge(cv,pts,c,snowc,seed,n=500,fall=200,trees=True,shade=None):
    """a mountain range: jagged crest, lit and shaded spurs falling from it"""
    r=np.random.default_rng(seed); P=[]
    for i in range(len(pts)-1):
        a,b=np.array(pts[i][:2],float),np.array(pts[i+1][:2],float); k=6
        for q in range(k): t=q/k; e=a*(1-t)+b*t; P.append((e[0],e[1]+r.normal(0,7)*(0<q)))
    P.append(pts[-1]); top=resample(np.array([p[:2] for p in P],float),4)
    s=Shape(np.vstack([[-40,H+20],top,[W+40,H+20]]),raw=True); s.fill(cv,c); s.clip(cv); shade=shade or mixc(c,'#26386e',.35)
    for i in range(n):
        j=r.integers(len(top)); x,y=top[j]; off=r.uniform(0,1)**1.4*fall; y+=off-3; d=r.choice([-1,1]); L=r.uniform(14,60)
        slope=top[min(len(top)-1,j+4),1]-top[max(0,j-4),1]; lit=slope<0
        cc=mixc(snowc,c,min(1,off/fall)*.8) if (d<0)==True else mixc(shade,c,min(1,off/fall)*.8)
        stroke(cv,np.array([[x,y],[x+d*L*.35,y+L*.5],[x+d*L*.8,y+L*.95]]),r.uniform(4,15),jitter(cc,r,dv=4,ds=3),r.uniform(.25,.7),'gou' if r.random()<.6 else 'dry',i%6,prof=np.array([.5,1,.4]))
    if trees:
        for i in range(n*2):
            j=r.integers(len(top)); x,y=top[j]; y+=r.uniform(0,fall); h=r.uniform(10,26)
            stroke(cv,np.array([[x,y-h],[x+.5,y-h*.5],[x,y]]),h*.42,jitter(mixc(c,'#1c2a50',.45),r,dv=5,ds=3),r.uniform(.35,.75),'gou',i%6,prof=np.array([.15,.6,1.]))
            if r.random()<.6: stroke(cv,np.array([[x-h*.1,y-h*.8],[x-h*.14,y-h*.5],[x-h*.16,y-h*.3]]),h*.18,jitter(snowc,r,dv=4,ds=3),.6,'gou',i%6)
    cv.restore()
