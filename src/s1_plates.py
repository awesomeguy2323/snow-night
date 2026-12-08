from trees import *; import json, s1_over
A=np.load('bg/s1_A.npy'); m=np.load('bg/s1_m.npy'); I=np.load('bg/s1_I.npy')
meta=json.load(open('bg/s1_meta.json'))['meta']; gid=[]
g=np.isin(I,gid)
hm=cv2.GaussianBlur(((I>0)&~g).astype(np.float32),(0,0),.7)
def rgba(A,al): return np.dstack([(np.clip(A,0,1)*255).astype(np.uint8),(np.clip(al,0,1)*255).astype(np.uint8)])
def dump(s,fn): 
    a=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType); cv2.imwrite(fn,cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA))
HZ=560
# far
s,cv=surface(); sky(cv,horizon=620,top='#2c3f78',mid='#526ca8',low='#b9bfdc')
radial(cv,1000,640,1100,'#e8c9c4',.35,blend='SrcOver',sy=.28)
ridge(cv,[(-40,400),(90,350),(200,300),(330,372),(430,300),(520,236),(600,300),(720,350),(900,290),(1040,190),(1160,262),(1260,330),(1370,262),(1440,220),(1560,318),(1680,300),(1790,236),(1860,290),(1960,340)],'#7389bd','#b4c3e6',3,900,190,False)
lingrad(cv,0,300,0,620,'#a9b6da',0,'#b7c1df',.85)
ridge(cv,[(-40,500),(150,440),(380,470),(600,400),(820,450),(1080,410),(1330,470),(1560,420),(1760,470),(1960,420)],'#4e659c','#8fa5d4',5,700,150)
lingrad(cv,0,420,0,660,'#93a5d2',0,'#a5b3da',.75)
dump(s,'bg/s1_far.png')
# forest belt behind the house
s,cv=surface(); r=np.random.default_rng(4)
for i in range(46):
    x=r.uniform(-60,W+60); d=r.uniform(0,1); h=r.uniform(170,300)*(.8+.4*d); 
    if 560<x<1240: h*=.75
    c=.55-.35*d
    cedar(cv,x,HZ+70+d*26,h,100+i,dark=mixc('#28406a','#8296c8',c),mid=mixc('#38588a','#8fa3d2',c),snow=mixc('#93abdc','#aab9df',c),snowl=mixc('#bccdf0','#c0cbe8',c),trunk=mixc('#2a3350','#7a8cbc',c),dens=.7)
lingrad(cv,0,HZ-60,0,HZ+110,'#a9b7dc',0,'#b4bfdf',.75,blend='SrcATop')
for (x,y,h,sd_) in [(60,690,520,1),(215,660,430,2),(330,640,330,3),(1640,650,430,4),(1750,690,560,5),(1890,680,480,6),(1545,640,300,7)]:
    cedar(cv,x,y,h,sd_,dark='#22395f',mid='#34547f',snow='#8fa8da',snowl='#c3d2f2')
dump(s,'bg/s1_mid.png')
# ground + house
r=np.random.default_rng(9)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
snowm=np.clip((A[...,2]-.45)*6,0,1)*np.clip((A[...,2]-A[...,0])*12,0,1)
roofp=np.zeros((H,W),np.float32); cv2.fillPoly(roofp,[np.array([(690,225),(1230,232),(1420,410),(1618,582),(1200,588),(465,578),(560,470),(640,330)],np.int32)],1.0); roofp=cv2.GaussianBlur(roofp,(0,0),5)*np.clip(m,0,1)
yard=np.clip((yy-860)/120,0,1)*snowm*np.clip(m,0,1); yard=cv2.GaussianBlur(yard,(0,0),3)
# the roof turns: lit from the upper left, violet at the right
gx=np.clip((xx-620-(yy-230)*.55)/900,0,1); gy=np.clip((yy-230)/350,0,1)
A=A*(1-roofp[...,None]*(gx*.24+gy*.05-(1-gx)*(1-gy)*.13)[...,None]*np.array([1.15,1.0,.62],np.float32))
A=np.clip(A,0,1)
def glaze(mask,cols,n,w,L,al,ang,seed,box):
    global A
    r=np.random.default_rng(seed); s,cv=surface()
    for i in range(n):
        x,y=r.uniform(box[0],box[2]),r.uniform(box[1],box[3]); l=r.uniform(*L); a=ang+r.normal(0,.10); c=cols[r.integers(len(cols))]; stroke(cv,spline([(x,y),(x+l*.5*math.cos(a),y+l*.5*math.sin(a)-r.uniform(0,5)),(x+l*math.cos(a),y+l*math.sin(a))],step=10),r.uniform(*w),jitter(c,r,dv=4,ds=3),r.uniform(*al),'soft',i%6)
    g=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255; al_=g[...,3:]*mask[...,None]; A=A*(1-al_)+g[...,:3]*al_
A=s1_over.fix(A)
# drifts down the slope of the thatch, following its fall
def slope(n,cols,w,al,seed):
    global A
    r=np.random.default_rng(seed); s,cv=surface()
    for i in range(n):
        u=r.uniform(.02,.98); v0=r.uniform(0,.8); v1=min(1,v0+r.uniform(.15,.45)); pt=lambda v:(690+540*u+(470-690+(1145-540)*u)*v**1.05,238+340*v); q=spline([pt(v0),pt((v0+v1)/2),pt(v1)],step=10); stroke(cv,q,r.uniform(*w),jitter(r.choice(cols),r,dv=3,ds=2),r.uniform(*al),'soft',i%6)
    g=s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255; al_=g[...,3:]*roofp[...,None]; A=A*(1-al_)+g[...,:3]*al_
slope(26,['#b7c7f0','#c4d2f5'],(60,150),(.03,.08),4); slope(26,['#8fa3d8','#889cd4'],(40,110),(.04,.10),6)
glaze(yard,['#c9d6f6','#bccbf1','#d6e0fa'],70,(20,60),(120,360),(.06,.18),-.02,8,(0,880,1900,1075))
glaze(yard,['#8b9fd6','#8094cd'],60,(16,50),(120,320),(.06,.18),.03,11,(0,900,1900,1075))
s,cv=surface(); cv.drawImage(img(rgba(A,m)),0,0)
def capsnow(x0,x1,y,h,c,lo):
    n=int((x1-x0)/20)+3; xs=np.linspace(x0,x1,n); top=[(x,y-h*(.35+.65*abs(math.sin(math.pi*(x-x0+3)/(x1-x0+6)))**.45)*r.uniform(.8,1.15)) for x in xs]; sh=Shape([(x0-3,y+2)]+top+[(x1+3,y+2),((x0+x1)/2,y+4)]); sh.fill(cv,c); sh.clip(cv); cv.drawPath(poly(np.array([(x0-9,y+9),(x0-9,y-h*.25),(x0+(x1-x0)*.5,y-h*.10),(x1+9,y-h*.35),(x1+9,y+9)],float)),paint(lo)); cv.restore()
s1_over.over(cv)
# trodden threshold instead of a row of lumps
th=Shape([(1166,858),(1200,842),(1260,846),(1320,842),(1342,856),(1290,866),(1210,868)]); th.fill(cv,'#f7d7a8')
for i in range(40): x=r.uniform(1170,1320); y=r.uniform(846,864); stroke(cv,np.array([[x,y],[x+12,y-1],[x+r.uniform(18,40),y+1]]),r.uniform(3,8),jitter('#ffe6bd' if i%2 else '#e2b58a',r,dv=6),.6,'gou',i%6)
dump(s,'bg/s1_house.png')
# foreground framing
s,cv=surface()
cedar(cv,-30,1230,1200,21,dark='#101e3c',mid='#1a2e54',snow='#44609a',snowl='#6f8ac0',w=.27,dens=1.1)
cedar(cv,-240,1200,1100,22,dark='#0e1a34',mid='#182a4c',snow='#3d5890',snowl='#6480b8',w=.36)
cedar(cv,1990,1290,1080,23,dark='#101e3c',mid='#1a2e54',snow='#44609a',snowl='#6f8ac0',w=.26,dens=1.1)
dump(s,'bg/s1_fg.png')
out,cv=surface()
for f in ('far','mid','house','fg'):
    a=cv2.cvtColor(cv2.imread(f'bg/s1_{f}.png',-1),cv2.COLOR_BGRA2RGBA); cv.drawImage(img(a),0,0)
save(to_np(out),'preview/s1.png')
