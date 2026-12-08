from fx import *
N=132
L={k:cv2.cvtColor(cv2.imread(f'bg/s1_{k}.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32) for k in('far','mid','house','fg')}
for k in L: L[k][...,:3]*=L[k][...,3:]/255   # premultiply
fg=cv2.GaussianBlur(L['fg'],(0,0),3.5); fg[...,:3]*=np.array([.62,.68,.80],np.float32); L['fg']=fg
L['mid'][...,:3]*=np.array([.74,.79,.89],np.float32); L['far'][...,:3]*=np.array([.86,.88,.94],np.float32)
H_=L['house']; warm=np.clip((H_[...,0]-H_[...,2])/60,0,1)[...,None]; H_[...,:3]*=warm*1.04+(1-warm)*np.array([.86,.88,.95],np.float32)
def emit(F,i):
    F.emit(428,450,11,8,.42,1.0,vx=.6,vy=-1.0,rough=.8); F.step(2,wind=.010+.004*math.sin(i*.07),tdiss=.97)
ST=steamcache('s1b',N//2+90,emit,seed=61,buoy=.045,eps=.35,diss=.988)
def comp(base,l,s,dx=0,dy=0,cx=900,cy=720):
    M=np.float32([[s,0,cx-s*cx+dx],[0,s,cy-s*cy+dy]]); q=cv2.warpAffine(l,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=q[...,3:]/255; return base*(1-a)+q[...,:3]
def frame(f):
    d=f//2; p=f/24; k=f/N; k=k-.04*math.sin(2*math.pi*k)  # slow push, never quite still
    a=np.zeros((H,W,3),np.float32)
    a=comp(a,L['far'],1.02+.015*k); a=comp(a,L['mid'],1.02+.035*k)
    sn=flakes(d,900,(.7,1.6),2.2,.25,seed=1,alpha=(.35,.8)); a=over(a,sn*.75,'#C9D6F5')
    # chimney smoke rides with the house
    h=L['house'].copy()
    st=steam_alpha(dens(ST[d+85]),levels=((.04,.10,.26),(.16,.26,.22),(.4,.55,.16)),soft=3.0); 
    sc=1.02+.06*k; M=np.float32([[sc,0,900-sc*900],[0,sc,720-sc*720]]); st=cv2.warpAffine(st,M,(W,H)); 
    a=comp(a,h,sc)
    a=over(a,np.clip(st*1.45,0,.85),'#C3CDEB')
    pt=lambda x,y:(900+(x-900)*sc,720+(y-720)*sc)
    fl=.97+.03*math.sin(d*.9)+.02*math.sin(d*2.3)
    gl=np.zeros((H,W),np.float32)
    for x,y,r,s_,w in ((872,715,330,.62,.50),(1252,750,360,.66,.50),(437,735,210,.62,.36),(1150,905,620,.22,.34),(880,900,420,.20,.22)):
        X,Y=pt(x,y); yy,xx=_g; g=np.clip(1-np.sqrt(((xx-X)/r)**2+((yy-Y)/(r*s_))**2),0,1)**1.8; gl+=cv2.resize(g,(W,H),interpolation=cv2.INTER_LINEAR)*w
    a=blend_screen(a,'#FF9A3C',np.clip(gl*fl*.85,0,1))
    sn=flakes(d,420,(1.4,3.2),4.6,.30,seed=2,alpha=(.5,.95)); a=over(a,sn*.9,'#DCE6FB')
    a=comp(a,L['fg'],1.02+.14*k,cx=960,cy=700)
    sn=flakes(d,150,(2.6,5.5),7.5,.34,seed=3,alpha=(.6,1),sway=20); a=over(a,sn*.95,'#EAF0FF')
    sn=flakes(d,36,(8,17),13.0,.40,seed=4,alpha=(.25,.5),sway=34,blur=4); a=over(a,sn*.8,'#F2F6FF')
    o=finish(a,f,bloom=.24,vig=.24,grain=1.0,contrast=1.06,sat=1.0)
    if f<26: o=(o.astype(np.float32)*ease((f+1)/26)).astype(np.uint8)
    return o
_g=np.mgrid[0:H:4,0:W:4].astype(np.float32)
if __name__=='__main__': main('s1',N,frame)
