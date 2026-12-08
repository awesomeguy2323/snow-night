import sys; sys.argv=[sys.argv[0]]+sys.argv[1:]
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'room.py')).read(); head=src[:src.index('# =============== SHELL')]; tail=src[src.index('# =============== RENDER'):]
exec(head)
from mathutils import noise
def gz(x,y):
    z=.55*noise.noise(Vector((x*.10,y*.10,1.3)))+.22*noise.noise(Vector((x*.32,y*.32,4)))+.05*noise.noise(Vector((x*1.1,y*1.1,8)))
    d=max(abs(x)-5.2,abs(y)-3.4,0); k=min(1,d/2.5); z=z*k
    z+=max(0,(y-6))*.16+max(0,abs(x+2)-10)*.05
    # path from lower left to the door
    px=2.4+(-y-3.4)*-.42+.9*math.sin(y*.35); dd=abs(x-px)
    if y<-3.2: z-=.22*math.exp(-(dd/.75)**2)
    return z
n=170; v=[];f=[]; X0,X1,Y0,Y1=-24,24,-22,26
for j in range(n+1):
    for i in range(n+1): x=X0+(X1-X0)*i/n; y=Y0+(Y1-Y0)*j/n; v.append((x,y,gz(x,y)))
for j in range(n):
    for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
SNOW='#e8eefb'
mesh('snowground',v,f,mat(SNOW,var=.02),None,'ground',True)
# footprints along the path
random.seed(3)
for k in range(26):
    y=-4.2-k*.62; px=2.4+(-y-3.4)*-.42+.9*math.sin(y*.35)+(.16 if k%2 else -.16); ball((px,y,gz(px,y)+.02),.15,mat('#9fb2dd'),'foot',(1,1.5,.12),rot=(0,0,-.4))
# ---- walls
HX,HY=4.6,3.0
box(-HX,HX,-HY,HY,0,2.5,mat('#c9a878',var=.15),'hwall',tag='plaster',bev=0)
for i in range(38): x=-HX+i*(2*HX/38); wood(x,x+.232,-HY-.04,-HY,.0,1.0,random.choice(['#5a3a28','#4f3222','#654230']),'siding',axis=[0,0,1])
for i in range(24): y=-HY+i*(2*HY/24); wood(-HX-.04,-HX,y,y+.24,0,1.35,random.choice(['#5a3a28','#4f3222','#654230']),'siding',axis=[0,0,1])
for x in (-HX,-2.75,-.95,1.0,3.0,HX): wood(x-.09,x+.09,-HY-.08,-HY+.1,0,2.5,'#3a241a','hpost')
for z in (1.02,2.18): wood(-HX,HX,-HY-.07,-HY+.02,z-.06,z+.06,'#3a241a','hbeam')
for y in (-1,1,HY): wood(-HX-.08,-HX+.1,y-.09,y+.09,0,2.5,'#3a241a','hpost')
# kitchen window (the warm heart of the shot)
def win(x0,x1,z0,z1,y,cols,rows,c='#ffa23c',e=1.25,tag='glow',fr='#3a241a'):
    box(x0,x1,y-.02,y,z0,z1,mat(c,emit=e),'winglow',tag=tag,bev=0)
    for i in range(cols+1): x=x0+(x1-x0)*i/cols; w=.045 if i%2==0 else .02; wood(x-w,x+w,y-.07,y-.02,z0,z1,fr,'wmunt')
    for j in range(rows+1): z=z0+(z1-z0)*j/rows; w=.05 if j in(0,rows) else .018; wood(x0-.05,x1+.05,y-.075,y-.02,z-w,z+w,fr,'wmunt')
    for k in range(int((x1-x0)/.16)): ball((x0+k*.16+.08,y-.10,z0-.02),.11,mat(SNOW),'sillsnow',(1.1,.7,U(.4,.75)))
win(-2.6,-1.05,1.10,2.10,-HY-.04,8,3)
win(1.15,2.9,.12,2.06,-HY-.04,6,5,'#f09038',.95)      # sliding door, paper-lit
win(-4.2,-3.1,1.35,2.0,-HY-.04,4,2,'#8a6a4a',.25)
# dried persimmons under the eaves
for k in range(7):
    x=-.75+k*.24
    for q in range(5): ball((x,-HY-.32,2.05-q*.15),.062,mat(random.choice(['#e0702c','#c9561f','#e8823a'])),'persimmon')
# engawa and stacked wood
wood(-.9,.95,-HY-.75,-HY-.05,.36,.44,'#6b4a34','engawa'); 
for x in (-.8,.85): wood(x-.06,x+.06,-HY-.7,-HY-.6,0,.36,'#4a3022','engl')
for i in range(8): ball((-.8+i*.23,-HY-.70,.46),.12,mat(SNOW),'engsnow',(1.2,.8,.45))
random.seed(5)
for r in range(6):
    for c in range(9): lathe([(0,0),(.075,0),(.075,.45),(0,.45)],(3.28+c*.15+(.07 if r%2 else 0),-HY-.08,.10+r*.14),[(.01,'#d8ae78'),(9,'#5d4030')],'log',rot=(math.pi/2,0,0),seg=10,var=.2)
for i in range(10): ball((3.25+i*.15,-HY-.3,.98),.13,mat(SNOW),'logsnow',(1,1.2,.5))
# ---- great thatched roof
RZ,EZ,OX,OY=6.1,2.25,5.5,4.2
def roof(dx,dz,m,name,th,rag=0):
    """hipped-gable thatch: ridge along x"""
    rid=2.9+dx*.3; N=40; v=[];f=[]
    for side in (-1,1):
        base=len(v)
        for j in range(13):
            t=j/12; z=RZ+dz+(EZ-th-RZ)*(t**.92)+ (0.0 if j<12 else 0); y=side*(OY+dx)*t
            hx=rid+(OX+dx-rid)*(t**1.25)
            for i in range(N+1): s=-1+2*i/N; v.append((s*hx+U(-.02,.02)*rag, y+.06*math.sin(i*.7)*t*rag, z-.10*(1-abs(s))*0+U(-.03,.03)*rag-.10*t*math.cos(s*1.5)))
        for j in range(12):
            for i in range(N):
                a=base+j*(N+1)+i; q=(a,a+1,a+N+2,a+N+1); f.append(q if side<0 else q[::-1])
    # hip ends
    for sx in (-1,1):
        base=len(v)
        for j in range(13):
            t=j/12; z=RZ+dz+(EZ-th-RZ)*(t**.92)-.10*t*math.cos(1.5); hx=sx*(rid+(OX+dx-rid)*(t**1.25))
            for i in range(17): s=-1+2*i/16; v.append((hx+sx*.10*(1-s*s)*t,s*(OY+dx)*t,z))
        for j in range(12):
            for i in range(16): a=base+j*17+i; f.append((a,a+1,a+18,a+17))
    o=mesh(name,v,f,m,None,'roof',True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.34 if name=='thatch' else .30; s.offset=-1; return o
th=roof(0,0,mat('#6d5138',var=.35),'thatch',0,1.0)
sn=roof(-.16,.30,mat(SNOW,var=.015),'roofsnow',-.20,.0)
d=sn.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('t','CLOUDS'); tx.noise_scale=1.4; d.texture=tx; d.strength=.16
# ridge bundle and snow cap
for k in range(9): ball((-2.6+k*.65,0,RZ+.42),.42,mat(SNOW),'ridgesnow',(1.15,.85,.62))
for k in range(5): x=-2.2+k*1.1; tube([(x,-.75,RZ-.25),(x,-.1,RZ+.62),(x,.1,RZ+.62)],.09,mat('#4a3022'),'ridgepole')
# gable vent
# lean-to kitchen annex with stovepipe, left
box(-HX-2.2,-HX,-1.8,2.2,0,1.9,mat('#b99868',var=.15),'annex',tag='plaster',bev=0)
for i in range(10): x=-HX-2.2+i*.22; wood(x,x+.21,-1.84,-1.8,0,1.1,random.choice(['#5a3a28','#4f3222','#654230']),'siding',axis=[0,0,1])
o=box(-HX-2.7,-HX+.3,-2.4,2.6,2.05,2.17,mat('#5d4432',var=.3),'annexroof',rot=(0,-.22,0)); o=box(-HX-2.75,-HX+.35,-2.45,2.65,2.2,2.5,mat(SNOW),'annexsnow',rot=(0,-.22,0),bev=.14)
win(-HX-1.6,-HX-.7,1.0,1.6,-1.84,4,2,'#ffa03c',1.1)
lathe([(.10,0),(.10,1.7),(.11,1.72)],(-HX-1.2,.2,2.1),[(9,'#3d3532')],'pipe'); lathe([(.22,0),(.16,.10),(0,.2)],(-HX-1.2,.2,3.86),[(9,'#3d3532')],'pipecap'); lathe([(.2,.06),(.16,.16),(0,.26)],(-HX-1.2,.2,3.88),[(9,SNOW)],'pipesnow')
# ---- yard: lantern, fence, barrel, stone wall, pots
def lantern(x,y):
    z=gz(x,y); lathe([(0,0),(.30,0),(.28,.12),(.12,.18),(.11,.75),(.26,.85),(.28,.95),(.18,.98),(.18,1.25),(.42,1.30),(.30,1.45),(.10,1.6),(.08,1.7),(0,1.72)],(x,y,z-.1),[(9,'#7d7f86')],'lantern',seg=6,var=.2); lathe([(.45,1.34),(.40,1.48),(.22,1.68),(0,1.78)],(x,y,z-.06),[(9,SNOW)],'lansnow',seg=16)
lantern(5.0,-6.4)
for k in range(15):
    x=-9.5-k*.0+k*.62; y=-9.2+.06*k+ (0 if x<1.5 else 0)
    if x>-3.6: continue
    z=gz(x,y); wood(x-.06,x+.06,y-.06,y+.06,z-.2,z+.75,'#4a3426','fence'); ball((x,y,z+.78),.11,mat(SNOW),'fsnow',(1,1,.8))
for zz in (.3,.58): tube([(-9.5,-9.2,gz(-9.5,-9.2)+zz),(-6.5,-9.1,gz(-6.5,-9)+zz),(-3.7,-8.8,gz(-3.7,-8.8)+zz)],.05,mat('#5a4030'),'rail')
lathe([(0,0),(.30,0),(.36,.35),(.32,.75),(.30,.78),(0,.78)],(-.55,-HY-1.25,0),[(.15,'#6b4a30'),(.2,'#3a2a20'),(.55,'#6b4a30'),(.6,'#3a2a20'),(9,'#6b4a30')],'barrel'); ball((-.55,-HY-1.25,.80),.33,mat(SNOW),'bsnow',(1,1,.45))
tube([(3.1,-HY-.5,.05),(3.16,-HY-.22,1.5)],.03,mat('#a07a48'),'shovelh'); box(2.92,3.28,-HY-.62,-HY-.56,0,.42,mat('#8a6238',grain='z'),'shovel',rot=(-.16,0,0))
random.seed(11)
for k in range(44):   # low stone wall on the right
    x=4.9+U(0,4.6); y=-6.6+U(-.3,.3); z=gz(x,y)+U(-.1,.45); ball((x,y,z),U(.2,.36),mat(random.choice(['#6d7180','#5d6070','#7f8290']),var=.2),'stone',(1.25,1,.8))
for k in range(14): x=4.8+k*.36; ball((x,-6.6,gz(x,-6.6)+.66),.34,mat(SNOW),'wallsnow',(1.2,1,.55))
# bushes as snow mounds
for (x,y,s) in [(-4.2,-4.4,.75),(-5.6,-4.9,.95),(3.9,-4.5,.55),(5.8,-4.0,.9),(7.0,-3.2,1.2),(-8.5,-3.0,1.2),(-7.2,-5.6,.8)]:
    for k in range(5): ball((x+U(-.5,.5)*s,y+U(-.4,.4)*s,gz(x,y)+.25*s),.5*s,mat(SNOW),'bush',(1.1,1,U(.6,.9)))
    for k in range(6): ball((x+U(-.7,.7)*s,y-.35*s,gz(x,y)+.05*s),.25*s,mat('#2f4a4a'),'bushg',(1.1,1,.7))
# ---- light: deep blue dusk, warm spill
def light(t,loc,e,c,size=.1,rot=None,sy=None):
    l=bpy.data.lights.new(t,t); l.energy=e; l.color=c
    if t=='AREA': l.size=size
    elif t=='SUN': l.angle=.5
    else: l.shadow_soft_size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(t,l); COL.objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
light('AREA',(-1.82,-HY-.25,1.6),120,(1,.52,.20),1.5,(math.radians(74),0,0),.9)
light('AREA',(2.0,-HY-.25,1.1),95,(1,.52,.22),1.6,(math.radians(78),0,0),1.8)
light('AREA',(-HX-1.15,-2.1,1.3),24,(1,.52,.22),.8,(math.radians(72),0,0),.6)
light('POINT',(-.2,-HY-.8,1.9),16,(1,.6,.3),.3)
light('SUN',(0,0,10),.55,(.55,.66,1),1,(math.radians(38),math.radians(-22),0))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bgd=w.node_tree.nodes['Background']; bgd.inputs[0].default_value=(.24,.36,.78,1); bgd.inputs[1].default_value=.42
exec(tail.replace("WALL0=[o.name for o in COL.objects if o.name.startswith('wall.')][0]","WALL0='none'").replace("CAMS={","CAMS={'s1':((-6.6,-19.5,2.9),(-.2,0,3.35),40),").replace("if __name__=='__main__':","if True:") if False else "")
t2=tail[:tail.index("CAMS={")]+"CAMS={'s1':((-6.4,-21.5,3.1),(-.1,0,3.15),38)}\nWALL0='none'\n"+tail[tail.index("def render("):tail.index("WALL0=[")]
exec(t2)
scale=int(sys.argv[1]); spp=int(sys.argv[2]); render('s1','bg/s1' if scale==100 else 'bg/pv_s1',scale,spp)
