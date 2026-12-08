import toon3d; globals().update({k:v for k,v in vars(toon3d).items() if not k.startswith("__")})
from lid import lid
TBX,TBY=3.30,1.35
cam=Cam((TBX,TBY-.95*math.cos(.62),.325+.12+.95*math.sin(.62)),(TBX,TBY,.445),66,2)
SL=dict(base='#FAEBD2',shade='#D3AFA4',deep='#D3AFA4',line='#5f3d34'); SK=dict(SKIN,deep=SKIN['shade'])
def sleeve(wr,d,L=.40,r0=.034,seed=0):
    d=np.array(d,float); d/=np.linalg.norm(d); a=np.cross(d,[0,0,1]); a/=np.linalg.norm(a); b=np.cross(a,d)
    s=np.linspace(0,1,70); th=np.linspace(0,2*np.pi,48,endpoint=False); V=[]
    for q in s:
        x=q*L; r=r0*np.interp(x,[0,.006,.02,.06,.14,.40],[.92,.98,1.42,1.62,1.6,1.8])
        rr=r*(1+.05*np.sin(th*3+x*60+seed)*np.exp(-x*8)+.06*np.sin(th*2+x*38+seed*2)+.10*np.sin(x*55+seed+np.sin(th+seed))*np.exp(-x*5)*(x>.02))
        V.append(wr+d*x+np.outer(rr*np.cos(th),a)+np.outer(rr*np.sin(th),b))
    n=48; V=np.vstack(V); F=[]
    for i in range(len(s)-1):
        for j in range(n): p=i*n+j; q=i*n+(j+1)%n; F+=[(p,q+n,q),(p,p+n,q+n)]
    return V,np.array(F)
def cloth(cv):
    """folded tenugui over the hot knob"""
    c=Shape([(742,372),(756,320),(826,286),(930,276),(1040,284),(1122,318),(1150,372),(1168,440),(1150,500),(1104,478),(1070,520),(1010,492),(960,534),(900,500),(846,526),(806,484),(752,498),(738,440)])
    q=skia.Path(c.path); q.offset(10,20); cv.drawPath(q,paint('#2a120c',.40,blend='Multiply'))
    c.fill(cv,'#F6EBD6')
    def ins():
        # shadow side and folds
        Shape([(1180,300),(1090,330),(1060,400),(1086,470),(1070,530),(1200,540)]).fill(cv,'#CDB2B4'); Shape([(730,420),(800,430),(860,470),(900,440),(960,480),(1010,446),(1060,480),(1060,540),(730,540)]).fill(cv,'#DFC6BE')
        for k,(y0) in enumerate((300,452)):
            for dy,w in ((0,12),(20,5)):
                p=spline([(730,y0+96+dy),(800,y0+40+dy),(930,y0+14+dy),(1060,y0+30+dy),(1180,y0+100+dy)]); ink(cv,p,w,'#4a6496',taper=.02,wob=1.5,seed=k,press=.1)
    within(cv,c,ins); c.ink(cv,3.2,'#4a342e',seed=4)
    for p in [((806,484),(816,440),(842,400)),((900,500),(904,452),(916,420)),((1010,492),(1004,452),(990,424)),((1104,478),(1086,430),(1064,400)),((846,526),(850,490),(860,460)),((960,534),(962,500),(958,470)),((1070,520),(1062,490),(1050,462))]: line(cv,p,2.4,'#5f463e',taper=(.05,.7))
def group(cv):
    lid(cv); cloth(cv)
    K=np.array([TBX,TBY,.497]); pose={'I':(28,52,30,8),'M':(33,54,30,1),'R':(38,54,30,-5),'P':(40,50,30,-11),'T':(30,10,14,4)}
    V,J=hand(pose,'L'); R=frame((.72,-.50,-.38),(.25,-.10,.96)); org=K-R[:,0]*.076+R[:,2]*.030+np.array([-.006,.026,.004]); Vw=V@R.T+org
    Sv,Sf=sleeve(org-R[:,0]*.004,-R[:,0]+np.array([0,.0,.06]),L=.5,seed=2)
    res,st,Z=study(cam,[(Vw,faces('L'),1),(Sv,Sf,2)],(-.45,-.35,.85),thr=.16)
    draw_hand(cv,res,[],1,SK); draw_hand(cv,res,st,2,SL,lw=3.2); details(cv,cam,J,R,org,Z,'L',skin=SK,lw=2.4)
if __name__=='__main__':
    s,cv=surface(bg='#8a5a38'); import dish; dish.base(cv,1); group(cv); save(finish(to_np(s)),'preview/l.png')
