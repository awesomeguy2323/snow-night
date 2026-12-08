"""the snowy wood seen through the kitchen window"""
from trees import *
s,cv=surface(); sky(cv,top='#22335f',mid='#3f5b97',low='#8fa3cf',horizon=760,seed=8)
ridge(cv,[(-40,520),(160,430),(380,500),(640,380),(900,470),(1180,400),(1420,480),(1700,410),(1960,500)],'#4a629b','#8ea4d6',6,700,200,False)
lingrad(cv,0,420,0,800,'#7f95c6',0,'#8fa3cf',.8)
r=np.random.default_rng(3)
for i in range(60):
    x=r.uniform(-60,W+60); d=r.uniform(0,1); h=r.uniform(260,460)*(.8+.5*d); c=.6-.5*d
    cedar(cv,x,780+d*70,h,300+i,dark=mixc('#1d3158','#6f86ba',c),mid=mixc('#2c487a','#7f95c6',c),snow=mixc('#7d97cf','#93a8d6',c),snowl=mixc('#b1c4ee','#b3c2e6',c),dens=.7)
for (x,h,k) in [(150,900,1),(520,640,2),(1350,700,3),(1760,960,4)]: cedar(cv,x,1010,h,k,dark='#16284a',mid='#24406c',snow='#6f8bc6',snowl='#a9beec')
# snowfield
g=Shape([(-40,880,1),(300,860),(700,890),(1200,850),(1600,885),(1960,860,1),(1960,1100,1),(-40,1100,1)]); g.fill(cv,'#8fa6dc'); g.clip(cv)
for i in range(700):
    x,y=r.uniform(-50,W),r.uniform(850,1090); L=r.uniform(60,240); k=(y-850)/240; stroke(cv,spline([(x,y),(x+L*.5,y-r.uniform(0,10)),(x+L,y+r.uniform(-4,6))],step=14),r.uniform(8,28),jitter(mixc('#7f98d2','#c6d4f4',np.clip(k*.8+r.uniform(-.2,.3),0,1)),r,dv=4,ds=3),r.uniform(.3,.7),'gou' if r.random()<.6 else 'soft',i%6)
cv.restore()
save(to_np(s),'bg/outside.png')
