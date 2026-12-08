"""the last pass of gouache on the snowbound house: windows, eaves, sills, woodpile, wall"""
from trees import *
def grad(cv,path,x0,y0,x1,y1,cs,ps):
    cv.drawPath(path,skia.Paint(AntiAlias=True,Shader=skia.GradientShader.MakeLinear([skia.Point(x0,y0),skia.Point(x1,y1)],[col(c) for c in cs],ps)))
def rect(x0,y0,x1,y1,seed=0,j=1.2): r=np.random.default_rng(seed); q=resample(np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],float),12,True); return poly(wobble(q,j,40,seed,True))
def bar(cv,x0,y0,x1,y1,w,c,seed=0,a=1): ink(cv,resample(np.array([(x0,y0),(x1,y1)],float),6),w,c,a=a,taper=.0,wob=.5,seed=seed)
def glow(cv,x0,y0,x1,y1,c0='#FFF0B4',c1='#FFCB63',c2='#EE9A36'):
    p=rect(x0,y0,x1,y1,3); cv.drawPath(p,paint(c2)); cv.save(); cv.clipPath(p,skia.ClipOp.kIntersect,True); cx,cy=(x0+x1)/2,(y0+y1)/2; w,h=(x1-x0)/2,(y1-y0)/2
    radial(cv,cx,cy,w*1.55,c1,1.0,blend='SrcOver',sy=h/w*1.1,stops=((0,1),(.55,.9),(1,0))); radial(cv,cx,cy+h*.10,w*1.0,c0,.95,blend='SrcOver',sy=h/w,stops=((0,1),(.4,.8),(1,0)))
    r=np.random.default_rng(int(x0))
    for i in range(26): xx=r.uniform(x0,x1); yy=r.uniform(y0,y1); stroke(cv,np.array([[xx,yy],[xx+r.uniform(-3,3),yy+20],[xx+r.uniform(-4,4),yy+r.uniform(30,70)]]),r.uniform(10,26),rgb('#FFF6CC' if i%2 else '#F5A63E'),.10,'soft',i%6)
    cv.restore(); return p
def snowcap(cv,x0,x1,y,h,seed=0,top='#F1E4E2',lo='#B8A4BE',warm=None):
    r=np.random.default_rng(seed); n=max(5,int((x1-x0)/26)+2); xs=np.linspace(x0+7,x1-7,n); up=[(x,y-h*(.80+.20*math.sin(math.pi*(x-x0)/(x1-x0)))*r.uniform(.86,1.06)) for x in xs]
    s=Shape([(x0,y+2),(x0-3,y-h*.35),(x0,y-h*.68)]+up+[(x1,y-h*.68),(x1+3,y-h*.35),(x1,y+2)]+[(x,y+2+2.2*math.sin(x*.13+seed)) for x in np.linspace(x1-12,x0+12,max(4,n))]); s.fill(cv,top)
    def ins():
        low=[(x,y-h*.34+3*math.sin(x*.11+seed)) for x in np.linspace(x0-12,x1+12,24)]; Shape(low+[(x1+14,y+12),(x0-14,y+12)]).fill(cv,lo)
        if warm: Shape([(x,y-h*.10+2*math.sin(x*.17)) for x in np.linspace(x0-12,x1+12,20)]+[(x1+14,y+12),(x0-14,y+12)]).fill(cv,warm,.75)
    within(cv,s,ins)
def persimmon(cv,x,y,r_,seed):
    e=Shape(wobble(ell(x,y,r_,r_*1.08),.5,20,seed,True),raw=True); e.fill(cv,['#D9601C','#E56F22','#CF5218'][seed%3]); within(cv,e,lambda:(cv.drawPath(poly(ell(x+2.5,y+3,r_*.9,r_*.8)),paint('#B5420F',.55)),cv.drawPath(poly(ell(x-2,y-2.5,r_*.55,r_*.5)),paint('#FF9A45',.85))))
def over(cv):
    r=np.random.default_rng(17)
    # ---- moonlight on the left fall of the roof, dusk on the right
    cv.save(); cv.clipRect(skia.Rect.MakeLTRB(455,150,1640,574))
    cv.drawPath(poly(np.array([(640,200),(900,215),(760,420),(600,600),(400,600),(560,400)],float)),paint('#C3D1F6',.30,blur=46,blend='SrcATop')); cv.drawPath(poly(np.array([(690,190),(1240,190),(1250,250),(960,268),(690,250)],float)),paint('#CBD8F8',.34,blur=18,blend='SrcATop')); cv.drawPath(poly(np.array([(1150,300),(1250,300),(1640,600),(1330,600)],float)),paint('#6B80BE',.30,blur=40,blend='SrcATop'))
    for pts in ([(800,600),(850,480),(930,400),(1000,470),(1030,600)],[(1090,600),(1120,520),(1180,460),(1240,540),(1260,600)]): cv.drawPath(Shape(pts).path,paint('#BECDF3',.16,blur=24,blend='SrcATop'))
    cv.restore()
    # ---- thatch: cut straw along the eave
    top=lambda x:np.interp(x,[452,500,960,1400,1600,1646],[610,588,583,581,580,598]); bot=lambda x:np.interp(x,[452,500,520,700,960,1300,1500,1610,1646],[636,664,648,646,644,640,634,632,606])
    for i in range(760):
        x=r.uniform(470,1628); y0,y1=top(x),bot(x); a=r.uniform(0,.75); L=r.uniform(.2,.5); t=(a+L*.5); c=mixc('#2b2127','#5f4a40',r.uniform(0,1)*(1-.4*t)+.1)
        if t>.62 and (780<x<970 or 1150<x<1350 or 970<x<1150): c=mixc(c,'#C98743',(t-.62)*1.5*r.uniform(.4,1))
        stroke(cv,np.array([[x,y0+(y1-y0)*a],[x+r.uniform(-2,2),y0+(y1-y0)*(a+L*.5)],[x+r.uniform(-4,4),y0+(y1-y0)*min(1.03,a+L)]]),r.uniform(2.5,6.5),jitter(c,r,dv=5,ds=3),r.uniform(.45,.9),'gou',i%6)
    for i in range(150):   # ragged cut ends
        x=r.uniform(500,1600); y=bot(x); ink(cv,np.array([[x,y-6],[x+r.uniform(-1,1),y],[x+r.uniform(-2,2),y+r.uniform(2,7)]]),r.uniform(1.5,3),'#3a2a26' if i%3 else '#7d5a3c',a=.8,taper=.4,wob=0)
    # ---- the thick lip of snow rolling over the eave
    xs=np.linspace(446,1634,44); lipb=[(x,top(x)+ (6+9*abs(math.sin(x*.021+1.3))+5*abs(math.sin(x*.057)))) for x in xs]; 
    lip=Shape([(440,600)]+lipb+[(1648,590),(1620,566)]+[(x,top(x)-24-4*math.sin(x*.015)) for x in xs[::-1]]+[(446,590)])
    s2=skia.Surface(W,H); c2=s2.getCanvas(); lip.fill(c2,'#8499D2')
    def ins():
        q=[(x,y-9-2*math.sin(x*.09)) for x,y in lipb]; Shape([(430,560)]+q+[(1660,570)]+[(x,top(x)-40) for x in xs[::-1]]).fill(c2,'#A9BAE8'); Shape([(430,560)]+[(x,y-20-3*math.sin(x*.05)) for x,y in lipb]+[(1660,560)]+[(x,top(x)-44) for x in xs[::-1]]).fill(c2,'#BECCF2')
        q=np.array([(x,y-1) for x,y in lipb if 770<x<1370]); c2.drawPath(poly(ribbon(resample(q,6),5)),paint('#F0B987',.65))
    within(c2,lip,ins)
    lg=skia.Paint(Shader=skia.GradientShader.MakeLinear([skia.Point(0,552),skia.Point(0,578)],[skia.Color4f(0,0,0,0),skia.Color4f(0,0,0,1)]),BlendMode=skia.BlendMode.kDstIn); c2.drawPaint(lg); cv.drawImage(s2.makeImageSnapshot(),0,0)
    # icicles
    for i in range(34):
        x=r.uniform(520,1590); L=r.choice([10,16,24,36],p=[.35,.35,.2,.1])*r.uniform(.8,1.2); y=bot(x)-2; w=r.uniform(3,5.5); lit=780<x<1370; ic=poly(np.array([(x-w/2,y),(x+w/2,y),(x+w*.18,y+L*.55),(x,y+L),(x-w*.25,y+L*.5)])); cv.drawPath(ic,paint('#E8C9A8' if lit else '#AFC0EA',.82)); bar(cv,x-w*.12,y+1,x-w*.05,y+L*.7,1.2,'#FFFFFF',i,.8)
    # ---- annex window
    WD,WL='#3b2216','#7a4a28'
    cv.drawPath(rect(380,694,494,768,1),paint(WD)); glow(cv,387,701,487,761)
    for x in (412,437,462): bar(cv,x,701,x,761,3.4,WL,int(x))
    bar(cv,387,731,487,731,3.4,WL,2)
    for q in ((387,701,487,701),(387,761,487,761),(387,701,387,761),(487,701,487,761)): bar(cv,*q,5,'#54301c',3)
    cv.drawPath(rect(376,768,496,792,14),paint('#5a3424')); cv.drawPath(rect(374,768,500,776,4),paint('#3f2418')); snowcap(cv,378,496,769,14,3,top='#F3E3D6',lo='#C9A9AE',warm='#E8B98C')
    # ---- the dark store-room window: just a breath of light behind the glass
    cv.drawPath(rect(608,655,748,740,5),paint('#2a1a18')); p=glow(cv,617,663,739,732,c0='#C89A58',c1='#9a6f40',c2='#5f4638')
    for x in (648,678,708): bar(cv,x,663,x,732,4,'#2f1c18',int(x))
    bar(cv,617,697,739,697,4,'#2f1c18',7); cv.drawPath(rect(602,739,756,748,6),paint('#3a241c')); snowcap(cv,606,752,741,13,8,top='#C6D2F2',lo='#8C9DD0')
    # ---- the kitchen window: paper, lattice, and somebody busy behind it
    cv.drawPath(rect(782,650,968,762,9),paint(WD)); p=glow(cv,789,657,961,755); cv.save(); cv.clipPath(p,skia.ClipOp.kIntersect,True)
    sh=Shape([(846,762),(850,728),(862,714),(880,708),(884,702),(876,694),(874,682),(880,672),(892,668),(905,672),(911,683),(909,696),(903,703),(906,709),(924,714),(938,726),(944,762)]); bl=skia.Paint(AntiAlias=True,Color=col('#B5702C'),MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,1.6)); bl.setAlphaf(.62); cv.drawPath(sh.path,bl); cv.drawPath(poly(ell(874,671,7.5,7)),bl)
    cv.restore()
    for k in range(1,8): bar(cv,789+k*21.5,657,789+k*21.5,755,2.4 if k!=4 else 7,WL if k!=4 else '#54301c',k)
    for y in (681,706,730): bar(cv,789,y,961,y,2.4,WL,int(y))
    for q in ((789,657,961,657),(789,755,961,755),(789,657,789,755),(961,657,961,755)): bar(cv,*q,6,'#54301c',3)
    cv.drawPath(rect(780,764,970,788,15),paint('#5f3826')); cv.drawPath(rect(776,762,974,772,4),paint('#3f2418')); snowcap(cv,782,968,763,15,5,top='#FBEAD2',lo='#D9AF9C',warm='#F0BC84')
    # ---- plaster and drying persimmons
    p=rect(976,650,1144,752,12); grad(cv,p,976,0,1144,0,['#D8A35C','#C08D55','#DDA65A'],[0,.5,1]); cv.save(); cv.clipPath(p,skia.ClipOp.kIntersect,True)
    for i in range(60): x=r.uniform(970,1140); y=r.uniform(650,752); stroke(cv,np.array([[x,y],[x+14,y+r.uniform(-3,3)],[x+r.uniform(24,46),y+r.uniform(-4,4)]]),r.uniform(6,16),jitter('#E2B26C' if i%2 else '#B5814B',r,dv=5),.35,'soft',i%6)
    Shape([(970,640),(1150,640),(1150,664),(1060,668),(970,664)]).fill(cv,'#6d4526',.55); cv.restore()
    bar(cv,982,660,1140,658,5,'#8a6a3a',4); n=0
    for k,x in enumerate((996,1021,1047,1072,1098,1124)):
        m=(5,4,5,5,4,5)[k]; x+=r.uniform(-2,2); bar(cv,x,660,x+1,662+m*17,1.4,'#5a3a20',k)
        for j in range(m): persimmon(cv,x+r.uniform(-1,1),672+j*17,7.2+r.uniform(-.6,.6),n); n+=1
    # ---- sliding door
    cv.drawPath(rect(1162,650,1342,846,20),paint(WD))
    for x0,x1 in ((1168,1250),(1254,1336)):
        glow(cv,x0+5,658,x1-5,800); cv.drawPath(rect(x0+4,802,x1-4,842,int(x0)),paint('#7d4a26'))
        for i in range(12): x=r.uniform(x0+6,x1-8); stroke(cv,np.array([[x,804],[x,822],[x+1,840]]),r.uniform(4,10),jitter('#96602f' if i%2 else '#643a1e',r,dv=5),.5,'gou',i%6)
        w=(x1-x0-10)/4
        for k in range(1,4): bar(cv,x0+5+k*w,658,x0+5+k*w,800,2.8,WL,k)
        for y in (686,714,743,771): bar(cv,x0+5,y,x1-5,y,2.8,WL,int(y))
        for q in ((x0+3,656,x1-3,656),(x0+3,801,x1-3,801),(x0+3,656,x0+3,843),(x1-3,656,x1-3,843),(x0+3,843,x1-3,843)): bar(cv,*q,6.5,'#5a3520',5)
    cv.drawPath(poly(ell(1246,742,3,6)),paint('#3a2012')); cv.drawPath(poly(ell(1259,742,3,6)),paint('#3a2012'))
    # ---- bench: one soft quilt of snow instead of beads
    snowcap(cv,1084,1178,831,11,21,top='#EBD6D2',lo='#B59BB4',warm='#E3AE86'); snowcap(cv,974,1004,833,9,22,top='#CBD3EE',lo='#94A2D0')
    # ---- stacked firewood
    cv.drawPath(rect(1368,764,1512,852,30),paint('#20161c'))
    for j in range(6):
        for i in range(9):
            x=1378+i*16+(8 if j%2 else 0)+r.uniform(-1.5,1.5); y=844-j*15+r.uniform(-1,1); 
            if x>1508: continue
            R=r.uniform(8.4,10.0); lit=np.clip(1-(x-1370)/110,0,1); c=mixc('#8d7a86','#D8A05E',lit); cv.drawPath(poly(wobble(ell(x,y,R,R*.95),.6,14,i*9+j,True)),paint('#33222a')); cv.drawPath(poly(wobble(ell(x-.4,y-.4,R*.80,R*.76),.5,12,i+j,True)),paint(c)); ink(cv,ell(x-.4,y-.4,R*.42,R*.40),1.0,mixc(c,'#4a2c24',.55),closed=True,wob=.2,a=.8)
    snowcap(cv,1364,1514,766,22,31,top='#B9C8EF',lo='#8396CF',warm=None)
    # ---- stone wall under its drift
    for x,y,a_,b_,c in ((1716,868,46,30,'#4f5d88'),(1792,876,40,24,'#5a6892'),(1858,872,40,28,'#4b5983'),(1916,876,34,26,'#56648e'),(1752,886,30,16,'#46547c'),(1830,890,28,14,'#46547c')):
        s=Shape(wobble(ell(x,y,a_,b_),4,40,int(x),True),raw=True); s.fill(cv,c); within(cv,s,lambda:(cv.drawPath(poly(ell(x-8,y-b_*.55,a_*.85,b_*.6)),paint('#7384b4',.8)),cv.drawPath(poly(ell(x,y+b_*.8,a_,b_*.45)),paint('#37446c',.6))))
    # (drift) a few rounded shoulders of snow over the stones
    for x,y,a_,b_ in ((1905,852,120,56),(1800,862,96,48),(1714,872,70,36)):
        th=np.linspace(math.pi,2*math.pi,40); up=np.c_[x+a_*np.cos(th),y+b_*np.sin(th)*(1+.06*np.sin(th*3+x))]; n=24; lo=np.c_[np.linspace(x+a_,x-a_,n),y+4+5*np.sin(np.linspace(0,11,n)+x)]; s=Shape(np.vstack([up,lo]),raw=True); s.fill(cv,'#A3B4E4')
        within(cv,s,lambda:(cv.drawPath(poly(ell(x-a_*.12,y-b_*.30,a_*.92,b_*.55)),paint('#B9C8EF',.9,blur=7)),cv.drawPath(poly(ell(x+a_*.25,y+b_*.15,a_*1.0,b_*.42)),paint('#8699D2',.85,blur=8))))
    cv.drawPath(poly(ell(1800,908,190,18)),paint('#8EA1D8',.9,blur=9))
    # ---- stone lantern in a snow hat, with a small light in it
    cv.drawPath(rect(1702,748,1752,790,40),paint('#56648f')); cv.drawPath(rect(1714,756,1740,782,41),paint('#2d3658')); cv.drawPath(rect(1692,740,1762,752,42),paint('#66759f')); cv.drawPath(rect(1696,788,1758,797,43),paint('#66759f'))
    h=Shape([(1662,746),(1672,722),(1696,700),(1726,684),(1756,700),(1780,722),(1790,746),(1756,752),(1726,748),(1696,752)]); h.fill(cv,'#B4C4EE'); within(cv,h,lambda:(Shape([(1735,680),(1742,710),(1746,760),(1800,760),(1800,690)]).fill(cv,'#8A9ED6'),Shape([(1655,738),(1726,742),(1795,738),(1795,760),(1655,760)]).fill(cv,'#7F93CE')))
    # ---- fence posts get honest caps
    for x,y in ((256,978),(365,964),(475,956),(577,948),(673,938),(767,927)): 
        c=Shape([(x-19,y+9),(x-20,y-2),(x-12,y-13),(x,y-17),(x+12,y-13),(x+20,y-2),(x+19,y+9),(x,y+13)]); c.fill(cv,'#B7C6EF'); within(cv,c,lambda:(Shape([(x-26,y+1),(x,y+5),(x+26,y-1),(x+26,y+20),(x-26,y+20)]).fill(cv,'#8699D1'),cv.drawPath(poly(ell(x-5,y-10,9,4)),paint('#D6E1FA'))))
    # rails carry a line of snow
    for (x0,y0,x1,y1) in ((222,1011,806,949),(222,1058,806,992)):
        q=spline([(x0,y0),((x0+x1)/2,(y0+y1)/2-2),(x1,y1)],step=8); n_=noise1(len(q),9,int(y0)); cv.drawPath(poly(ribbon(q-[0,2],np.clip(5+3.2*n_,1.2,9))),paint('#AFC0EC',.95))
def fix(A):
    """snow over the scraps of green at the foot of the hedge"""
    m=np.zeros((H,W),np.uint8)
    for x,y,a,b in ((220,893,40,24),(392,936,48,28),(460,940,34,16),(551,918,48,24),(708,902,24,12),(240,990,40,20),(195,977,50,30)): cv2.ellipse(m,(x,y),(a,b),-8,0,360,255,-1)
    a=(np.clip(A,0,1)*255).astype(np.uint8); g=a.astype(int); dark=(g.sum(2)<250)&(g[...,1]>g[...,0]+6); dark=cv2.dilate(dark.astype(np.uint8),np.ones((13,13)))*255; m=cv2.bitwise_and(m,dark)
    return cv2.inpaint(a,m,7,cv2.INPAINT_TELEA).astype(np.float32)/255
