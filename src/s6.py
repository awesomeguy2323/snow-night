from fx import *
import dish as DS, food as FD
import s6hand
N=156
BG=cv2.GaussianBlur(plate('fin_s6').astype(np.float32),(0,0),3.2)
def bgbase():
    a=BG.copy(); s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    cv.drawPath(poly(ell(1010,760,900,470)),paint('#3a1420',.55,blend='Multiply',blur=40)); cv.drawPath(poly(ell(985,700,800,440)),paint('#3a1420',.45,blend='Multiply',blur=14)); return to_np(s)[...,:3]
BGB=skim(bgbase())
# ---- pinch of spring onion, falling
R_=np.random.default_rng(11)
FALL=[]
for i,nn in enumerate(sorted(DS.NEGI,key=lambda q:q[1])):
    land=44+int(R_.integers(0,17)); FALL.append((land,nn,R_.uniform(-60,60),R_.uniform(0,6.28)))
def negi_state(d):
    rest=[];air=[]
    for land,nn,ox,ph in FALL:
        k=d-land
        if k>=0:
            # tiny hop on landing
            z=nn[2]+([0,7,3,0][k] if k<4 else 0); rest.append((nn[0],nn[1],z)+nn[3:])
        elif k>=-6:
            t=(-k); z=nn[2]+14*t*t*.9+40*t; air.append((nn[0]+ox*.0004*t,nn[1],z,nn[3],nn[4]+ph*t*.5,max(.25,abs(math.cos(ph+t*1.1))),nn[6],nn[7],nn[8]))
    return rest,air
LIFT={0:(0,0,0),7:(0,0,0),8:(0,4,.25),9:(1,5,.3),10:(-3,-16,-.6),11:(-12,-70,-1.6),12:(-32,-160,-2.8),13:(-72,-285,-4),14:(-130,-430,-5),15:(-205,-590,-6),16:(-290,-780,-7),17:(-380,-1000,-8)}
def liftpos(d):
    if d<=7: return (0,0,0)
    if d>17: return None
    k=int(math.floor(d)); a,b=LIFT.get(k),LIFT.get(k+1,LIFT[17]); u=d-k; return tuple(x+(y-x)*u for x,y in zip(a,b))
def emit(F,i):
    d=i-30
    if d<10:
        for a in (2.6,3.4,-.3,.6): 
            if (i+int(a*5))%7<4: F.emit(960+735*math.cos(a),612+400*math.sin(a)-10,30,16,.16,1.0,rough=1.2)
        F.emit(1228,395,10,10,.22,1.2,vy=-1.0)
    elif d<22:
        s=1.0 if d<16 else .5
        for a in np.linspace(0,6.283,16,endpoint=False): F.emit(960+(560+60*math.sin(d+a*3))*math.cos(a),610+300*math.sin(a),150,80,.20*s,1.6,vx=2.6*math.cos(a)*s,vy=-1.6*s,rough=.45)
    else:
        k=1.0 if d<34 else .75
        for x,ph in ((520,0),(760,1.3),(1010,2.4),(1260,3.9),(1450,5)):
            if math.sin(i*.23+ph)>-.45: F.emit(x+50*math.sin(i*.17+ph),470+80*math.sin(ph*2),70,30,.085*k+.07*k*math.sin(i*.31+ph*2)**2,1.0,rough=1.5,vx=.5*math.sin(i*.3+ph))
    F.step(2,wind=.004*math.sin(i*.1),tdiss=.975)
ST=steamcache('s6c',N//2+32,emit,seed=21,buoy=.055,eps=.38,diss=.978)
_mem6={}
def liftgroup():
    return cache_img('s6d_group',s6hand.group)
def art(f):
    d=f//2; t=f/24
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(BGB,0,0)
    lp=liftpos(f/2)
    amp=1.0; rest,air=negi_state(d)
    yk=(0,0)
    if 44<=d<64: yk=(1.6*math.sin(d*2.1)*math.exp(-(d-44)*.06),1.4*math.cos(d*2.3)*math.exp(-(d-44)*.06))
    if d<=9:
        cv.drawImage(FD._img(FD._pot_under,'under'),0,0,SM); cv.drawImage(FD._img(FD._pot_rim,'rim'),0,0,SM)
    else:
        DS.dish(cv,d,yolk=yk,negi=rest)
        for i in air: FD.negi(cv,*FD.P(*i[:3]),*i[3:8],seed=i[8],shadow=False)
    if lp is not None:
        x,y,r=lp
        if d>10: # shadow of the lid sliding off the food
            cv.save(); cv.translate(x*.4,y*.25); cv.drawPath(poly(ell(960,640,690,370)),paint('#3a1420',max(0,.38-.07*(d-10)),blend='Multiply',blur=18)); cv.restore()
        cv.save(); cv.translate(x,y); cv.rotate(r,960,400); cv.drawImage(liftgroup(),0,0,SM); cv.restore()
    a=to_np(s)[...,:3].astype(np.float32)
    # lamplight from upper left
    a=blend_screen(a,'#FFDCA0',glowmap(420,40,1300,.9,1.8)*.20)
    dark=1-glowmap(960,560,1500,.75,.8); a=a*(1-dark[...,None]*np.array([.34,.44,.40],np.float32))
    lv=((.04,.09,.24),(.14,.22,.22),(.34,.46,.18)) if d>34 else ((.05,.11,.28),(.18,.28,.26),(.42,.56,.24))
    st=steam_alpha(dens(ST[d+30]),levels=lv,soft=2.6)
    veil=keys(t,[(0,0),(.82,0),(1.25,.50),(1.6,.62),(2.3,.34),(3.0,.10),(3.8,.0)])
    v=veil*(.75+.25*vnoise(H//4,W//4,60,d//2,2)); v=cv2.resize(v.astype(np.float32),(W,H)) if np.ndim(v) else v
    al=1-(1-np.clip(st,0,.9))*(1-v); a=over(a,np.clip(al,0,.94),'#FFF3DF')
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    k=f if 16<=f<=36 else f//2*2
    a=hold(k,lambda:art(k))
    z=1.0+.075*ease(max(0,(f-50))/(N*1.0)); a=zoom(a,z,900,640)
    return finish(a,f,bloom=.20,vig=.16,grain=1.0,contrast=1.04,sat=1.07)
if __name__=='__main__': main('s6',N,frame)
