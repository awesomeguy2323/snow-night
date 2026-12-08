import bpy,bmesh,math,random,sys,os,json
from mathutils import Vector,Matrix
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
COL=bpy.context.collection
META={}   # index -> dict(name,axis,tag)
def lin(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [ (x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in v]
_m={}
def mat(c,emit=0,var=.0,rough=.9,spec=.1,grain=None):
    k=(c,emit,var,grain,rough)
    if k in _m: return _m[k]
    m=bpy.data.materials.new(str(k)); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    if emit:
        e=nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value=(*lin(c),1); e.inputs['Strength'].default_value=emit; nt.links.new(e.outputs[0],out.inputs[0])
    else:
        b=nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=rough; b.inputs['Base Color'].default_value=(*lin(c),1)
        if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value=spec
        if grain or var:
            tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); nz=nt.nodes.new('ShaderNodeTexNoise')
            if grain=='x': mp.inputs['Scale'].default_value=(1.2,26,26)
            elif grain=='y': mp.inputs['Scale'].default_value=(26,1.2,26)
            elif grain=='z': mp.inputs['Scale'].default_value=(26,26,1.2)
            else: mp.inputs['Scale'].default_value=(3,3,3)
            nz.inputs['Scale'].default_value=1.0; nz.inputs['Detail'].default_value=5
            oi=nt.nodes.new('ShaderNodeObjectInfo')
            hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Color'].default_value=(*lin(c),1)
            m1=nt.nodes.new('ShaderNodeMapRange'); m1.inputs['From Min'].default_value=.3; m1.inputs['From Max'].default_value=.7; v=var or .22
            m1.inputs['To Min'].default_value=1-v; m1.inputs['To Max'].default_value=1+v
            m2=nt.nodes.new('ShaderNodeMapRange'); m2.inputs['To Min'].default_value=.86; m2.inputs['To Max'].default_value=1.14
            mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'
            va=nt.nodes.new('ShaderNodeVectorMath'); va.operation='ADD'
            nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs[0],va.inputs[0]); nt.links.new(oi.outputs['Random'],va.inputs[1]); nt.links.new(va.outputs[0],nz.inputs['Vector'])
            nt.links.new(nz.outputs[0],m1.inputs['Value']); nt.links.new(oi.outputs['Random'],m2.inputs['Value']); nt.links.new(m1.outputs[0],mu.inputs[0]); nt.links.new(m2.outputs[0],mu.inputs[1])
            nt.links.new(mu.outputs[0],hs.inputs['Value']); nt.links.new(hs.outputs[0],b.inputs['Base Color'])
        nt.links.new(b.outputs[0],out.inputs[0])
    _m[k]=m; return m
def reg(o,name,axis=None,tag=''):
    i=len(META)+1; o.pass_index=i; o.name=f'{name}.{i}'; META[i]=dict(name=name,axis=list(axis) if axis else None,tag=tag); o['axis']=list(axis) if axis else [0,0,0]; return o
def mesh(name,v,f,m,axis=None,tag='',smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); COL.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return reg(o,name,axis,tag)
def box(x0,x1,y0,y1,z0,z1,m,name='box',axis=None,tag='',j=.0,bev=.004,rot=(0,0,0)):
    cx,cy,cz=(x0+x1)/2,(y0+y1)/2,(z0+z1)/2; hx,hy,hz=(x1-x0)/2,(y1-y0)/2,(z1-z0)/2
    v=[(sx*hx+random.uniform(-j,j),sy*hy+random.uniform(-j,j),sz*hz+random.uniform(-j,j)) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    if tag=='plaster' or name in('tile','brick','sink','sinkin','hearthstone','stovetop','stove','outside','doorframe','ashdoor','sleg','stovebase','grate','zabuton','cushion'): axis=[0,0,0]
    if axis is None:
        d=[hx,hy,hz]; k=d.index(max(d)); axis=[0,0,0]; axis[k]=1
    o=mesh(name,v,f,m,axis,tag); o.location=(cx,cy,cz); o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=min(bev,hx*.4,hy*.4,hz*.4); b.segments=2
    return o
def wood(x0,x1,y0,y1,z0,z1,c,name='wood',**k):
    d=[x1-x0,y1-y0,z1-z0]; g='xyz'[d.index(max(d))]
    return box(x0,x1,y0,y1,z0,z1,mat(c,grain=g),name,j=k.pop('j',.002),**k)
def planks(x0,x1,y0,y1,z0,z1,n,c,along='x',split='z',name='plank',gap=.002,**k):
    r={'x':(x0,x1),'y':(y0,y1),'z':(z0,z1)}; a,b=r[split]; cuts=[a+(b-a)*(i/n)+(random.uniform(-.12,.12)*(b-a)/n if 0<i<n else 0) for i in range(n+1)]
    for i in range(n):
        q=dict(r); q[split]=(cuts[i]+gap,cuts[i+1]-gap); box(*q['x'],*q['y'],*q['z'],mat(c,grain=along),name,axis=[float(along==t) for t in 'xyz'],j=.0015,**k)
def lathe(prof,loc,bands,name='pot',seg=40,rot=(0,0,0),scale=1,tag='',var=.10,wob=.012,spec=.25):
    """prof [(r,z)], bands [(zmax,color)]"""
    v=[];f=[];n=len(prof); sd=random.uniform(0,6)
    P=[]
    for i in range(n-1):
        (r0,z0),(r1,z1)=prof[i],prof[i+1]
        for k in range(3): t=k/3; P.append((r0+(r1-r0)*t,z0+(z1-z0)*t))
    P.append(prof[-1]); n=len(P)
    for (r,z) in P:
        for s in range(seg):
            a=2*math.pi*s/seg; w=1+wob*math.sin(2*a+sd+z*9); v.append((r*w*math.cos(a)*scale,r*w*math.sin(a)*scale,z*scale))
    for i in range(n-1):
        for s in range(seg): f.append((i*seg+s,i*seg+(s+1)%seg,(i+1)*seg+(s+1)%seg,(i+1)*seg+s))
    o=mesh(name,v,f,mat(bands[0][1],var=var,spec=spec,rough=.6),None,tag,True); o.location=loc; o.rotation_euler=rot
    for z,c in bands[1:]: o.data.materials.append(mat(c,var=var,spec=spec,rough=.6))
    for p in o.data.polygons:
        z=p.center.z/scale
        for i,(zm,c) in enumerate(bands):
            if z<=zm: p.material_index=i; break
        else: p.material_index=len(bands)-1
    return o
def tube(pts,r,m,name='tube',tag='',taper=None,cyc=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=4; cu.resolution_u=6
    sp=cu.splines.new('NURBS' if len(pts)>2 else 'POLY'); sp.points.add(len(pts)-1)
    for i,p in enumerate(pts): sp.points[i].co=(*p,1); sp.points[i].radius=1 if not taper else taper[i]
    sp.use_endpoint_u=True; sp.order_u=min(4,len(pts)); sp.use_cyclic_u=cyc; cu.use_fill_caps=True
    o=bpy.data.objects.new(name,cu); COL.objects.link(o); cu.materials.append(m); ax=Vector(pts[-1])-Vector(pts[0]); return reg(o,name,tuple(ax.normalized()) if ax.length>1e-4 else None,tag)
def ball(loc,r,m,name='ball',sc_=(1,1,1),tag='',rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=r); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    me.materials.append(m); o=bpy.data.objects.new(name,me); COL.objects.link(o); o.location=loc; o.scale=sc_; o.rotation_euler=rot; return reg(o,name,None,tag)
U=random.uniform
# palette
W_D='#4a2c1c'; W_M='#7a4c2c'; W_L='#a9743f'; W_X='#c9985c'; PLAS='#e6cfa2'; PLAS2='#d6b684'
# =============== SHELL ===============
for i in range(22):     # floor boards run toward camera
    x=-.6+i*.335
    box(x+.003,x+.332,-3.2,4.1,-.05,U(-.003,.003),mat(random.choice(['#8f5a34','#9b6439','#85522f','#a26b3e']),grain='y'),'floor',axis=[0,1,0])
box(-.6,6.8,4.05,4.15,0,3.0,mat(PLAS,var=.12),'wall',tag='plaster')
box(-.7,-.6,-3.2,4.1,0,3.0,mat(PLAS2,var=.12),'wallL',tag='plaster')
box(6.6,6.7,-3.2,4.1,0,3.0,mat(PLAS2,var=.12),'wallR',tag='plaster')
# wainscot boards low on walls
planks(-.6,6.6,4.02,4.05,0,.95,1,W_M,'x','z','wains')
for i in range(27):
    x=-.58+i*.268; wood(x,x+.262,3.995,4.03,0,.95,random.choice(['#6b4227','#744a2c','#633c23']),'wains')
# posts & beams
for x in (-.55,1.42,4.52,6.5): wood(x-.075,x+.075,3.92,4.07,0,3.0,W_D,'post')
wood(-.6,6.6,3.93,4.06,2.06,2.20,W_D,'nageshi')
wood(-.6,6.6,3.94,4.06,.94,1.00,W_D,'nageshi')
for y in (3.2,1.9,.6): box(-.6,6.6,y-.1,y+.1,2.62,2.86,mat('#3d2417',grain='x'),'beam',axis=[1,0,0],bev=.02,j=.012)
for i in range(16): x=-.5+i*.46; box(x,x+.07,-3,4.05,2.86,2.94,mat('#452a1b',grain='y'),'rafter',axis=[0,1,0])
box(-.6,6.6,-3.2,4.1,2.94,3.0,mat('#5a3a25',grain='y'),'ceil',axis=[0,1,0])
# =============== WINDOW ===============
WX0,WX1,WZ0,WZ1=1.62,4.32,1.06,2.00
bpy.data.objects[[o.name for o in COL.objects if o.name.startswith('wall.')][0]].hide_render=True
for a in [(-.6,WX0,0,3),(WX1,6.6,0,3),(WX0,WX1,0,WZ0),(WX0,WX1,WZ1,3)]:
    box(a[0],a[1],4.05,4.12,a[2],a[3],mat(PLAS,var=.14),'wall',tag='plaster',bev=0)
box(WX0-2.4,WX1+2.4,5.2,5.21,-.6,3.6,mat('#4f74b8',emit=.75),'outside',tag='outside',bev=0)
for x in (WX0,WX1): wood(x-.05,x+.05,3.95,4.14,WZ0-.05,WZ1+.06,'#5b3822','wframe')
for z in (WZ0,WZ1): wood(WX0-.1,WX1+.1,3.93,4.16,z-.04,z+.04,'#5b3822','wframe')
box(WX0-.14,WX1+.14,3.82,4.0,WZ0-.07,WZ0-.035,mat('#86542f',grain='x'),'sill',axis=[1,0,0])
n=4; sw=(WX1-WX0)/n
for i in range(n):
    a=WX0+i*sw; yy=4.03+(.03 if i%2 else 0); cc=random.choice(['#6b4329','#734a2d'])
    for x in (a+.018,a+sw-.018): wood(x-.022,x+.022,yy,yy+.03,WZ0+.03,WZ1-.03,cc,'sash')
    for z in (WZ0+.06,WZ1-.06): wood(a+.02,a+sw-.02,yy,yy+.03,z-.03,z+.03,cc,'sash')
    wood(a+sw/2-.009,a+sw/2+.009,yy+.005,yy+.025,WZ0+.06,WZ1-.06,cc,'munt')
    for z in (WZ0+.36,WZ0+.64): wood(a+.02,a+sw-.02,yy+.005,yy+.025,z-.009,z+.009,cc,'munt')
# snow on outer sill
for i in range(14):
    x=WX0+.08+i*.2; ball((x,4.24,WZ0+.0),.14,mat('#b9cdf2'),'snow',(1.2,.6,U(.5,1.0)),tag='snow')
# =============== COUNTER ===============
CX0,CX1=1.35,4.62
box(CX0,CX1,3.36,3.94,.80,.86,mat('#b27b46',grain='x'),'ctop',axis=[1,0,0],bev=.012)
for i in range(6):
    a=CX0+.03+i*.54; wood(a,a+.5,3.42,3.45,.08,.60,random.choice(['#7d9a84','#86a38a','#76927e']),'cdoor',axis=[0,0,1])
    wood(a+.0,a+.5,3.41,3.46,.62,.79,random.choice(['#84a089','#7c9882']),'cdrawer'); ball((a+.25,3.40,.70),.018,mat('#3c2a20'),'knob'); ball((a+.44,3.41,.36),.016,mat('#3c2a20'),'knob')
    for x in (a+.05,a+.45): wood(x-.04,x+.04,3.405,3.43,.08,.60,'#6b8672','cframe')
box(CX0,CX1,3.46,3.94,0,.8,mat('#4a2e1d'),'cbody')
box(CX0,CX1,3.44,3.9,0,.08,mat('#3a2216'),'ckick')
# tiles behind counter, small & worn
for i in range(22):
    for k in range(1):
        x=CX0+.06+i*.147; box(x,x+.142,3.965,3.99,.865,.945,mat(random.choice(['#dfe4dc','#cfdad8','#e9e6d6','#b9cfd6','#d9dccb','#8fb0c4']),var=.1,spec=.4,rough=.4),'tile')
# stone sink (sunk block) 
box(3.5,4.2,3.34,3.82,.70,.875,mat('#8d8a84',var=.2),'sink',bev=.02); box(3.56,4.14,3.40,3.76,.80,.879,mat('#4d4a48'),'sinkin',bev=0)
# brass tap
tube([(3.85,3.96,1.02),(3.85,3.86,1.06),(3.85,3.72,1.05),(3.85,3.68,.99)],.016,mat('#b98a3c',spec=.8,rough=.35),'tap'); tube([(3.82,3.9,1.09),(3.88,3.9,1.09)],.012,mat('#b98a3c',spec=.8),'tap'); tube([(3.85,3.9,1.05),(3.85,3.9,1.09)],.012,mat('#b98a3c'),'tap')
# ---------- profiles ----------
BOWL=[(.0,.0),(.28,.0),(.30,.10),(.34,.12),(.62,.34),(.84,.62),(.92,.86),(.96,.92),(.90,.92),(.80,.62)]
JAR=[(0,0),(.5,0),(.62,.12),(.72,.5),(.74,.9),(.66,1.22),(.48,1.36),(.46,1.44),(.54,1.48),(.54,1.54),(.42,1.54)]
TIN=[(0,0),(.5,0),(.52,.02),(.52,1.0),(.53,1.02),(.53,1.42),(.50,1.46),(0,1.46)]
CUP=[(0,0),(.36,0),(.40,.08),(.48,.5),(.50,1.0),(.46,1.0),(.42,.3)]
BOT=[(0,0),(.30,0),(.33,.06),(.33,1.5),(.28,1.8),(.13,2.1),(.12,2.6),(.16,2.62),(.16,2.72),(0,2.72)]
TOK=[(0,0),(.4,0),(.55,.2),(.62,.6),(.5,1.0),(.22,1.3),(.18,1.55),(.28,1.72),(.22,1.72)]
def bowl(x,y,z,s,c1,c2,**k): return lathe(BOWL,(x,y,z),[(.14,c2),(.70,c1),(.86,c2),(2,c1)],'bowl',scale=s,**k)
def stack(x,y,z,s,n,cols):
    for i in range(n): c=cols[i%len(cols)]; bowl(x+U(-.004,.004),y,z+i*s*.36,s*U(.97,1.03),c[0],c[1])
def jar(x,y,z,s,c1,c2,lid='#d8c7a3'):
    lathe(JAR,(x,y,z),[(.5,c1),(1.0,c1),(1.3,c2),(2,c2)],'jar',scale=s)
    if lid: lathe([(0,1.66),(.25,1.65),(.55,1.58),(.62,1.42),(.60,1.36),(.56,1.40)],(x,y,z),[(9,lid)],'jarlid',scale=s)
def tin(x,y,z,s,c1,c2): lathe(TIN,(x,y,z),[(.2,c1),(.85,c2),(1.01,c1),(2,c1)],'tin',scale=s,spec=.5)
def cup(x,y,z,s,c1,c2): lathe(CUP,(x,y,z),[(.3,c2),(2,c1)],'cup',scale=s)
def bottle(x,y,z,s,c,lab='#e8d9b5'): lathe(BOT,(x,y,z),[(.35,c),(1.15,lab),(2.4,c),(3,'#7a3b22')],'bottle',scale=s,spec=.6)
def tokkuri(x,y,z,s,c1,c2): lathe(TOK,(x,y,z),[(.5,c1),(.8,c2),(2,c1)],'tok',scale=s)
def teapot(x,y,z,s,c):
    lathe([(0,0),(.4,0),(.62,.2),(.72,.5),(.6,.82),(.34,.92),(.30,.94),(.28,.98),(.12,1.04),(.08,1.10),(.10,1.16),(0,1.2)],(x,y,z),[(9,c)],'teapot',scale=s)
    tube([(x+.6*s,y,z+.4*s),(x+.95*s,y,z+.6*s),(x+1.05*s,y,z+.85*s)],.10*s,mat(c,var=.1),'spout',taper=[1.5,1,.8])
    tube([(x-.4*s,y,z+.85*s),(x-.45*s,y,z+1.5*s),(x+.45*s,y,z+1.5*s),(x+.4*s,y,z+.85*s)],.05*s,mat('#8a5c34'),'handle')
def kettle(x,y,z,s,c='#b9772f'):
    lathe([(0,0),(.6,0),(.78,.1),(.82,.35),(.70,.62),(.40,.76),(.36,.78),(.34,.83),(.14,.88),(.07,.92),(.09,1.0),(0,1.04)],(x,y,z),[(9,c)],'kettle',scale=s,spec=.9,var=.06)
    tube([(x+.7*s,y,z+.3*s),(x+1.0*s,y,z+.5*s),(x+1.12*s,y,z+.82*s)],.11*s,mat(c,spec=.8),'spout',taper=[1.4,1,.7])
    tube([(x-.5*s,y,z+.66*s),(x-.62*s,y,z+1.35*s),(x+.62*s,y,z+1.35*s),(x+.5*s,y,z+.66*s)],.045*s,mat('#4a3020'),'handle')
def basket(x,y,z,r,h,c='#b98a4c'):
    lathe([(0,0),(r*.8,0),(r*.92,h*.4),(r,h),(r*1.05,h*1.04),(r*.96,h*1.02),(r*.85,h*.4),(0,h*.1)],(x,y,z),[(h*.2,'#8a6233'),(h*.4,c),(h*.6,'#9a6f3a'),(h*.82,c),(9,'#8a6233')],'basket',var=.25)
    for k in range(18):
        a=k*2*math.pi/18; tube([(x+r*.82*math.cos(a),y+r*.82*math.sin(a),z),(x+r*1.02*math.cos(a),y+r*1.02*math.sin(a),z+h)],.006,mat('#8a6233'),'wicker')
# counter props: left to right
jar(1.50,3.72,.86,.12,'#6b3e24','#3f2418','#cbb58a'); jar(1.72,3.80,.86,.09,'#8c9a86','#6f806f','#5b3822')
bottle(1.92,3.84,.86,.13,'#3a2016'); bottle(2.05,3.80,.86,.105,'#5d6b3a','#d9c99a')
tokkuri(2.17,3.82,.86,.085,'#d9cbb0','#4a6a8c')
basket(2.98,3.62,.86,.15,.10)
for k in range(8):
    a=k*.9; ball((2.98+.075*math.cos(a)*(k%3>0),3.62+.075*math.sin(a)*(k%3>0),.945+.02*(k%2)),.036,mat(random.choice(['#e9c9a0','#f1dcc0','#dfb488']),var=.05),'egg',(1,1,1.25),rot=(U(0,2),U(0,2),0))
# daikon lying + leaves
d=lathe([(0,0),(.02,.01),(.045,.1),(.052,.25),(.048,.36),(.03,.41),(0,.42)],(2.5,3.56,.91),[(.33,'#f3ead6'),(9,'#cfdba2')],'daikon',rot=(0,math.pi/2,.35)); 
for k in range(6): tube([(2.5+.40,3.56+.14,.91),(2.95+U(0,.1),3.68+U(-.06,.1),.95+U(0,.08)),(3.02+U(0,.15),3.72+U(-.06,.12),.90+U(0,.06))],.012,mat(random.choice(['#4f7d3a','#6a9a48'])),'leaf',taper=[.6,1.6,.5])
box(2.2,2.72,3.385,3.68,.862,.892,mat('#d8ad72',grain='x'),'board',axis=[1,0,0],rot=(0,0,.03))
stack(3.36,3.78,.86,.085,4,[('#e6d7ba','#3f5f86'),('#d6c19a','#8a5a38')])
kettle(4.38,3.66,.86,.15)
cup(3.30,3.52,.86,.07,'#6f8f82','#4d665c')
# sill props
jar(1.80,3.89,1.026,.05,'#d9b77d','#b98a4c'); lathe(BOT,(2.52,3.90,1.026),[(9,'#a9c4c6')],'milkbottle',scale=.05); 
for k in range(5): tube([(2.52,3.90,1.15),(2.52+U(-.06,.06),3.88,1.24),(2.52+U(-.13,.13),3.86,1.30)],.004,mat('#5a6b34'),'twig')
for k in range(4): ball((2.52+U(-.09,.09),3.86,1.24+U(0,.07)),.024,mat('#c8323a'),'camellia',(1,.7,.9))
for k in range(5): ball((2.52+U(-.1,.1),3.87,1.23+U(0,.08)),.024,mat('#3f6b3a'),'leafb',(1.3,.4,.7),rot=(0,U(-1,1),0))
cup(3.02,3.90,1.026,.05,'#d88a52','#b06a38'); lathe([(0,0),(.04,0),(.055,.08),(.06,.09),(.05,.09)],(3.55,3.89,1.026),[(9,'#b5643a')],'plantpot')
for k in range(12): tube([(3.55,3.89,1.11),(3.55+U(-.05,.05),3.89+U(-.03,.03),1.2),(3.55+U(-.1,.1),3.88+U(-.05,.04),1.2+U(0,.1))],.005,mat(random.choice(['#5f8f45','#7fae58','#4a7a3c'])),'sprout',taper=[.6,1.5,.4])
# =============== SHELF over window ===============
box(1.5,4.45,3.72,3.96,2.20,2.235,mat('#6d4428',grain='x'),'shelf',axis=[1,0,0])
x=1.62
random.seed(21)
while x<4.35:
    k=random.choice(['jar','tin','bowls','basket','jar2','box','tin2'])
    if k=='jar': jar(x+.07,3.84,2.235,U(.07,.10),*random.choice([('#7a4a2b','#4f2c1a'),('#93a08a','#6b7c6b'),('#d8c193','#8a5a38'),('#54708c','#3a4f66')]),lid=random.choice(['#cdb88c','#b05a3c','#5b3822'])); x+=.21
    elif k in('tin','tin2'): tin(x+.06,3.84,2.235,U(.08,.11),*random.choice([('#b23a2e','#e0c27e'),('#3f6b5a','#d9c38a'),('#c9923c','#7a3b22'),('#4a5f86','#d8c9a0')])); x+=.16
    elif k=='bowls': stack(x+.09,3.84,2.235,.085,random.randint(2,4),[('#e6d7ba','#3f5f86'),('#c9a878','#7a4a2b'),('#dfe3d3','#6a8a80')]); x+=.22
    elif k=='basket': basket(x+.11,3.84,2.235,.10,U(.1,.15)); x+=.27
    elif k=='jar2': tokkuri(x+.07,3.84,2.235,U(.09,.12),*random.choice([('#d8cbb0','#4a6a8c'),('#6b4a38','#8a6a4c')])); x+=.18
    else: box(x,x+.2,3.76,3.92,2.235,2.235+U(.1,.16),mat(random.choice(['#b98a52','#8a5a38','#a06c40']),grain='x'),'woodbox',rot=(0,0,U(-.08,.08))); x+=.25
# =============== STOVE (left) ===============
SX,SY=.42,3.35; IRON='#201c1d'; IR2='#2b2627'
box(SX-.50,SX+.50,SY-.36,SY+.44,-.0,.05,mat('#7d7468',var=.2),'hearthstone',bev=.02)
for a in (-.36,.36):
    for b in (-.24,.30): box(SX+a-.03,SX+a+.03,SY+b-.03,SY+b+.03,.05,.20,mat(IRON),'sleg')
box(SX-.42,SX+.42,SY-.30,SY+.36,.18,.66,mat(IRON,var=.12,spec=.4,rough=.6),'stove',bev=.03)
box(SX-.47,SX+.47,SY-.35,SY+.41,.66,.71,mat(IR2,var=.12,spec=.5,rough=.5),'stovetop',bev=.015)
box(SX-.45,SX+.45,SY-.32,SY+.38,.15,.19,mat(IR2),'stovebase',bev=.012)
# firebox door opening (glow) & frame & open door
box(SX-.20,SX+.20,SY-.305,SY-.28,.28,.56,mat('#ff8a2a',emit=3.0),'firebox',tag='fire',bev=0)
for (a,b,c,d) in [(-.24,-.19,.25,.59),(.19,.24,.25,.59),(-.24,.24,.555,.60),(-.24,.24,.24,.285)]: box(SX+a,SX+b,SY-.325,SY-.29,c,d,mat(IR2,spec=.5,rough=.5),'doorframe',bev=.008)
for k in range(5): x=SX-.13+k*.065; box(x-.008,x+.008,SY-.325,SY-.305,.28,.56,mat('#2a2220'),'grate',bev=0)
box(SX-.18,SX+.18,SY-.33,SY-.29,.20,.235,mat(IR2),'ashdoor',bev=.004); tube([(SX-.04,SY-.345,.218),(SX+.04,SY-.345,.218)],.009,mat('#8a6b4a',spec=.8),'ashknob')
tube([(SX+.27,SY-.33,.42),(SX+.27,SY-.37,.42),(SX+.27,SY-.37,.48)],.012,mat('#8a6b4a',spec=.8),'doorhandle')
lathe([(.09,0),(.095,.02),(.07,.03),(.07,2.4)],(SX+.02,SY+.26,.71),[(9,'#2a2526')],'pipe',spec=.5); 
for z in (1.2,1.75): lathe([(.075,0),(.082,.01),(.082,.04),(.075,.05)],(SX+.02,SY+.26,z),[(9,'#3a3433')],'pipering',spec=.6)
# heat shield wall behind stove: stone/brick
random.seed(5)
for r in range(13):
    for c in range(8):
        x=-.5+c*.235+(.117 if r%2 else 0); 
        if x+.22>1.32: continue
        box(x,x+.225,3.96,4.04,.02+r*.118,.02+r*.118+.11,mat(random.choice(['#8a4f38','#7b4632','#96593f','#6f4030','#a0664a']),var=.15),'brick',bev=.008,j=.004)
# firewood stack left of stove (toward camera)
random.seed(9)
for r in range(5):
    for c in range(4):
        y=2.55+c*.13+(.06 if r%2 else 0); lathe([(0,0),(U(.05,.062),0),(U(.05,.062),.42),(0,.42)],(-.55,y,.06+r*.108),[(.005,'#e0b67a'),(.414,random.choice(['#6b4730','#5d3d2a','#7a5238'])),(9,'#e2bb82')],'log',rot=(0,math.pi/2,U(-.05,.05)),var=.25,seg=14,wob=.08)
# rail with utensils over stove
tube([(-.35,3.90,1.78),(1.25,3.90,1.78)],.012,mat('#4a3a30'),'rail')
def ladle(x,z0,ln,c,bowlc=None):
    tube([(x,3.87,z0),(x+.01,3.87,z0-ln)],.008,mat(c),'ladleh'); ball((x+.012,3.85,z0-ln-.03),.045,mat(bowlc or c,spec=.6),'ladleb',(1,.6,1))
ladle(.70,1.77,.30,'#9a6a3c','#b07c48'); ladle(.84,1.77,.26,'#8a8f94','#a3a8ac'); ladle(1.14,1.77,.32,'#7a5030','#8f6038')
lathe([(0,0),(.16,.0),(.17,.02),(.17,.05),(.16,.05)],(.99,3.89,1.50),[(9,'#2f2a2a')],'pan',rot=(math.pi/2,0,0),spec=.4); tube([(.99,3.88,1.64),(.99,3.88,1.80)],.013,mat('#6b4329'),'panh')
# sieve on wall
lathe([(0,0),(.12,0),(.15,.02),(.16,.05),(.15,.05)],(-.18,3.90,1.46),[(.01,'#c99f5e'),(9,'#a87c40')],'zaru',rot=(math.pi/2,0,0),var=.3)
# =============== CUPBOARD (right) ===============
random.seed(33)
TX0,TX1,TY0=4.78,5.98,3.52
box(TX0,TX1,3.92,3.96,0,1.95,mat('#4a2c1c'),'tback')
for x in (TX0,TX1-.04): wood(x,x+.04,TY0,3.94,0,1.95,'#6e4226','tside')
wood(TX0-.04,TX1+.04,TY0-.04,3.96,1.95,2.0,'#7a4a2b','ttop')
for z in (.02,.62,.80,1.18,1.54): wood(TX0,TX1,TY0+.01,3.94,z,z+.035,'#74462a','tshelf')
for i in range(3):
    a=TX0+.04+i*.375; wood(a+.005,a+.36,TY0-.005,TY0+.02,.65,.80,'#85542f','tdrawer'); lathe([(0,0),(.018,0),(.022,.012),(0,.02)],(a+.18,TY0-.005,.725),[(9,'#2f2420')],'tknob',rot=(math.pi/2,0,0))
for i in range(2):
    a=TX0+.04+i*.56; wood(a,a+.56,TY0,TY0+.02,.06,.62,'#7a4a2b','tdoor',axis=[0,0,1]); 
    for q in (.0,.52): wood(a+q,a+q+.04,TY0-.01,TY0+.015,.06,.62,'#633b22','tdoorf')
    for q in (.06,.32,.58): wood(a,a+.56,TY0-.01,TY0+.015,q,q+.035,'#633b22','tdoorf')
random.seed(12)
PAIR=[('#e6d7ba','#3f5f86'),('#dfe3d3','#6a8a80'),('#c9a878','#7a4a2b'),('#e9dcc6','#b0503c'),('#8f9c8c','#5d6f62'),('#d8b98a','#8a5a38')]
for z in (.835,1.215,1.575):
    x=TX0+.15
    while x<TX1-.12:
        k=random.random(); y=U(3.70,3.78)
        if k<.4: s=U(.075,.095); stack(x,y,z,s,random.randint(2,5),[random.choice(PAIR)]); x+=s*2.2
        elif k<.55: teapot(x+.03,y,z,.11,random.choice(['#7a4a38','#4a5a50','#8a5a3c'])); x+=.27
        elif k<.75: 
            for q in range(2): cup(x+q*.085-.02,y,z,.075,*random.choice(PAIR)); 
            x+=.2
        elif k<.9: tin(x,y,z,U(.07,.1),*random.choice([('#b23a2e','#e0c27e'),('#3f6b5a','#d9c38a')])); x+=.14
        else: jar(x,y,z,U(.06,.085),*random.choice(PAIR)); x+=.18
# on top of cupboard: radio, basket, wooden box
box(4.86,5.26,3.62,3.84,2.0,2.24,mat('#8a5630',grain='x'),'radio',bev=.03); lathe([(0,0),(.075,0),(.075,.01),(0,.012)],(4.97,3.615,2.12),[(9,'#d8bf8a')],'radiospk',rot=(math.pi/2,0,0),var=.2); box(5.08,5.22,3.605,3.62,2.13,2.2,mat('#f2deb0'),'radiodial'); ball((5.11,3.61,2.07),.016,mat('#3a2a20'),'rk'); ball((5.19,3.61,2.07),.016,mat('#3a2a20'),'rk')
basket(5.5,3.72,2.0,.14,.16); box(5.68,5.94,3.6,3.86,2.0,2.14,mat('#a3703f',grain='x'),'woodbox'); box(5.70,5.92,3.62,3.84,2.14,2.2,mat('#b9463a',var=.1),'clothbundle',bev=.03)
# wall clock between post and cupboard, calendar, framed picture
box(4.60,4.74,3.94,3.98,1.35,1.36,mat(W_D),'nail')
box(6.08,6.36,3.97,4.04,1.35,1.85,mat('#5b3822',grain='z'),'clockbody',axis=[0,0,1],bev=.015); lathe([(0,0),(.11,0),(.115,.012),(.10,.016),(0,.016)],(6.22,3.965,1.71),[(9,'#f0e2c0')],'clockface',rot=(math.pi/2,0,0)); lathe([(.10,0),(.12,0),(.12,.02),(.10,.02)],(6.22,3.965,1.71),[(9,'#8a6034')],'clockring',rot=(math.pi/2,0,0)); box(6.215,6.225,3.945,3.95,1.71,1.78,mat('#2a1a12'),'hand',bev=0); box(6.22,6.27,3.945,3.95,1.705,1.715,mat('#2a1a12'),'hand',bev=0); ball((6.22,3.955,1.45),.03,mat('#c99a45',spec=.8),'pend',(1,.3,1))
# =============== HANGING THINGS ===============
random.seed(40)
def persim(x,y,z0,n):
    tube([(x,y,z0),(x+.01,y,z0-n*.115-.02)],.004,mat('#b89a68'),'string')
    for i in range(n):
        z=z0-.10-i*.115; s=U(.042,.052); ball((x+U(-.012,.012),y,z),s,mat(random.choice(['#d8662a','#c9561f','#e07a35','#b84a1c']),var=.12,spec=.2),'persimmon',(1,1,1.12),rot=(U(-.2,.2),U(-.2,.2),0)); ball((x,y,z+s*.95),.02,mat('#7a6236'),'calyx',(1.2,1.2,.35))
wood(3.2,4.35,3.60,3.64,2.10,2.13,'#8a6a3c','pole')
for i,x in enumerate((3.34,3.52,3.70,3.89,4.08,4.24)): persim(x,3.62,2.10,[5,6,5,6,4,5][i])
def garlic(x,y,z0):
    tube([(x,y,z0),(x,y,z0-.3)],.016,mat('#d6c08a'),'braid')
    for i in range(9): ball((x+U(-.035,.035),y-.02,z0-.12-i*.03),.032,mat(random.choice(['#f0e4cc','#e6d3b4','#e9d6c9']),var=.06),'garlic',(1,1,.9))
garlic(1.58,3.86,1.95)
def chili(x,y,z0):
    tube([(x,y,z0),(x,y,z0-.28)],.006,mat('#b89a68'),'string')
    for i in range(22): a=U(0,6.28); z=z0-.08-U(0,.2); tube([(x,y,z),(x+.03*math.cos(a),y+.02*math.sin(a),z-.03),(x+.035*math.cos(a),y+.02*math.sin(a),z-.08)],.010,mat(random.choice(['#b3221c','#c8382a','#8f1a18'])),'chili',taper=[1,1,.2])
chili(1.36,3.84,1.92)
# lamp over the room
LX,LY,LZ=3.05,2.35,1.98
tube([(LX,LY,2.9),(LX,LY,LZ+.20)],.008,mat('#2a1c14'),'cord',tag='lamp')
lathe([(.03,.22),(.05,.20),(.06,.14),(.20,.05),(.24,.0)],(LX,LY,LZ),[(9,'#5f8a7c')],'lampshade',tag='lamp',spec=.3); lathe([(.238,.0),(.19,.045),(.05,.12),(0,.12)],(LX,LY,LZ),[(9,'#ffd48a')],'lampin',tag='lamp'); ball((LX,LY,LZ+.0),.055,mat('#fff0c4',emit=3),'bulb',tag='lamp')
# =============== TABLE ===============
TBX,TBY=3.30,1.35
lathe([(0,.27),(.60,.27),(.62,.285),(.62,.31),(.60,.325),(0,.325)],(TBX,TBY,0),[(9,'#a9683a')],'table',tag='table',wob=.0,spec=.2,seg=64); reg(COL.objects[-1],'table',(1,0,0.0),'table')
for k in range(4): a=math.pi/4+k*math.pi/2; lathe([(.0,0),(.03,0),(.045,.27),(0,.27)],(TBX+.4*math.cos(a),TBY+.4*math.sin(a),0),[(9,'#7a4a2b')],'tleg',tag='table',seg=12)
def cushion(x,y,c,rz=0):
    o=box(x-.28,x+.28,y-.28,y+.28,0,.09,mat(c,var=.1),'zabuton',bev=.04,rot=(0,0,rz),tag='cushion')
cushion(TBX-1.0,TBY+.1,'#a8453a',.1); cushion(TBX+1.02,TBY+.0,'#3f5a7d',-.12); cushion(TBX+.05,TBY+.98,'#c08a3a',.04) 
# rug / straw mat under the table
box(TBX-1.5,TBX+1.5,TBY-1.15,TBY+1.0,.004,.014,mat('#c2a466',grain='x'),'mat',axis=[1,0,0],bev=0); 
for y in (TBY-1.16,TBY+1.0): box(TBX-1.5,TBX+1.5,y-.03,y+.03,.006,.018,mat('#4a5a46'),'matedge',axis=[1,0,0],bev=0)
# cat's cushion by the stove
lathe([(0,0),(.22,0),(.28,.012),(.315,.035),(.325,.06),(.312,.085),(.27,.105),(.20,.117),(.10,.112),(0,.106)],(1.30,2.98,0),[(9,'#b5533f')],'catcush',tag='catcush',var=.15)
# broom, bucket
tube([(1.22,3.88,1.15),(1.28,3.84,.3)],.012,mat('#b89355'),'broomh'); lathe([(.02,.3),(.05,.25),(.11,.0),(0,0)],(1.285,3.80,.03),[(9,'#c9a25e')],'broom',var=.3,seg=20)
lathe([(0,0),(.13,0),(.16,.28),(.165,.28),(.15,.28),(.12,.02)],(4.36,3.22,0),[(.06,'#b07c46'),(.09,'#6b4a2c'),(.20,'#b98850'),(.23,'#6b4a2c'),(9,'#b98850')],'bucket',var=.2,seg=28)
# towel bar on counter front
tube([(2.55,3.385,.72),(3.05,3.385,.72)],.010,mat('#4a3a30'),'towbar')
def towel(x0,x1,z0,z1,y,c,st):
    v=[];f=[];n=14;m=10
    for j in range(m+1):
        for i in range(n+1): t=i/n; v.append((x0+(x1-x0)*t+.01*math.sin(j*.6),y-.012*math.sin(t*14+j*.25)*(j/m)-.006,z1+(z0-z1)*j/m))
    for j in range(m):
        for i in range(n): f.append((j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i))
    o=mesh('towel',v,f,mat(c,var=.06),None,'',True); o.data.materials.append(mat(st,var=.05))
    for p in o.data.polygons:
        if int((p.index//n)) in (7,8): p.material_index=1
towel(2.66,2.92,.42,.725,3.37,'#efe6d2','#4a6a9a')

# =============== LIVED-IN DETAILS ===============
random.seed(77)
# donabe on the stove / on the table
def donabe(x,y,z,s,lid=True,tag='donabe'):
    lathe([(0,0),(.55,0),(.80,.12),(1.0,.36),(1.06,.60),(1.10,.64),(1.10,.70),(1.0,.70),(.98,.55),(.9,.2)],(x,y,z),[(.30,'#4a2b1d'),(.40,'#5f3926'),(.56,'#cdb08a'),(9,'#8a4f2f')],'donabe',scale=s,tag=tag,var=.12)
    for sg in(-1,1): ball((x+sg*1.12*s,y,z+.50*s),.17*s,mat('#5a3524',var=.1),'donabeh',(1.2,1,.55),tag=tag)
    if lid: lathe([(1.02,.69),(1.0,.74),(.80,.90),(.45,1.02),(.22,1.05),(.16,1.10),(.20,1.22),(.16,1.28),(0,1.30)],(x,y,z),[(.78,'#7a4529'),(.86,'#cdb08a'),(1.0,'#5a3524'),(9,'#6b3d26')],'donabelid',scale=s,tag='donabelid' if tag=='donabe' else tag,var=.12)
donabe(SX+.08,SY-.05,.71,.205)
kettle(SX-.28,SY+.14,.71,.13,'#6f6a66')
donabe(TBX,TBY,.325,.175,lid=False,tag='tabledonabe')
# table setting
for (a,b) in ((-.36,-.06),(.02,.40),(.40,-.10)): bowl(TBX+a,TBY+b,.325,.075,'#7a2a20','#3a1a14',tag='table')
for (a,b) in ((-.24,.24),(.30,.26)): cup(TBX+a,TBY+b,.325,.06,'#8fa998','#5d7a6c',tag='table') if False else lathe(CUP,(TBX+a,TBY+b,.325),[(.3,'#5d7a6c'),(2,'#a9c0aa')],'cup',scale=.06,tag='table')
lathe([(0,0),(.05,0),(.085,.02),(.09,.028),(.08,.026)],(TBX+.16,TBY-.34,.325),[(9,'#d9e0d4')],'dish',tag='table'); 
for k in range(6): ball((TBX+.16+U(-.04,.04),TBY-.34+U(-.03,.03),.357),.018,mat(random.choice(['#e0b43a','#d8a52e'])),'takuan',(1,1,.4),tag='table')
lathe(TOK,(TBX-.18,TBY-.36,.325),[(.5,'#d8cbb0'),(.8,'#4a6a8c'),(2,'#d8cbb0')],'tok',scale=.07,tag='table')
# vegetable crate on the floor by the counter
for (a,b,c_,d,e,f) in [(1.62,2.14,3.10,3.12,.02,.22),(1.62,2.14,3.34,3.36,.02,.22),(1.62,1.64,3.10,3.36,.02,.22),(2.12,2.14,3.10,3.36,.02,.22)]: 
    for k in range(2): wood(a,b,c_,d,e+k*.1,e+k*.1+.085,'#b98850','crate')
box(1.62,2.14,3.1,3.36,.02,.03,mat('#8a6236'),'crateb')
_rs=random.getstate(); random.seed(55)
for lay,(n,zz,sp) in enumerate(((40,.10,1.0),(34,.155,.95),(26,.205,.86),(12,.25,.62))):
    for k in range(n):
        gx=k%8; gy=k//8; mx=1.665+(gx+.5*((gy+lay)%2))*.058*sp+(1-sp)*.22+U(-.006,.006); my=3.135+gy*.05*sp+(1-sp)*.10+U(-.005,.005)
        if mx>2.10 or my>3.33: continue
        c=random.choice(['#f2952c','#ea8420','#f6a63c','#e67a1a']); z=zz+U(-.006,.006); ball((mx,my,z),U(.031,.035),mat(c,var=.06,spec=.25),'mikan',(1.06,1.06,.90),rot=(U(-.4,.4),U(-.4,.4),0))
        if random.random()<.6: ball((mx+U(-.012,.012),my-.010,z+.030),.007,mat('#4f7a34'),'calyx',(1.2,1.2,.6))
for (mx,my) in ((2.24,3.20),(2.31,3.26),(2.36,3.16)): ball((mx,my,.032),.034,mat('#ee8c26',var=.06,spec=.25),'mikan',(1.06,1.06,.92)); ball((mx,my-.006,.062),.007,mat('#4f7a34'),'calyx',(1.2,1.2,.6))
for k in range(4): 
    a=-.6+k*.45; tube([(1.88+a*.10,3.22,.27),(1.88+a*.17,3.19,.30),(1.88+a*.23,3.16,.285)],.014,mat('#3f7a3a',var=.1),'mleaf',taper=[.3,1.2,.15])
random.setstate(_rs)
# stool
lathe([(0,.40),(.15,.40),(.16,.42),(.16,.44),(0,.445)],(4.02,2.95,0),[(9,'#a9743f')],'stool',seg=28)
for k in range(3): a=.5+k*2.09; tube([(4.02+.09*math.cos(a),2.95+.09*math.sin(a),.41),(4.02+.16*math.cos(a),2.95+.16*math.sin(a),0)],.018,mat('#7a4a2b'),'stoolleg')
# cloth over counter edge, dish rack, ladles in a jar, rice bucket
lathe([(0,0),(.11,0),(.115,.17),(.118,.17),(.118,.2),(0,.205)],(3.18,3.80,.86),[(.05,'#c9985c'),(.065,'#b07a3a'),(.13,'#c9985c'),(.145,'#b07a3a'),(9,'#c9985c')],'ohitsu',var=.15)
lathe(CUP,(1.60,3.56,.86),[(2,'#7d6a58')],'utjar',scale=.12)
for k in range(5): tube([(1.60+U(-.02,.02),3.56,.95),(1.60+U(-.08,.08),3.56+U(-.03,.03),1.13+U(0,.06))],.008,mat(random.choice(['#b98850','#8a5a38','#c9a060'])),'utensil',taper=[.7,1.8])
bowl(2.32,3.80,.86,.10,'#dfe3d3','#5f86a0'); stack(4.10,3.86,.86,.07,3,[('#c9a878','#7a4a2b')])
lathe([(0,0),(.055,0),(.06,.11),(0,.11)],(3.45,3.60,.86),[(9,'#e9e2cf')],'mug')
box(2.75,2.98,3.80,3.95,.86,1.0,mat('#a06c40',grain='x'),'spicebox'); 
for k in range(3): lathe(TIN,(2.79+k*.07,3.87,1.0),[(.85,random.choice(['#b23a2e','#d9b45a','#3f6b5a'])),(2,'#4a3020')],'spice',scale=.035)
# wall: calendar, postcard notes, charm, apron on hook, hat
box(4.58,4.60,0,0.01,0,.01,mat(W_D),'x')
box(4.86,4.88,3.5,3.51,.0,.01,mat(W_D),'x')
for (x,z,w,h,c,rz) in [(1.10,2.36,.16,.22,'#f2e6c9',.03),(4.62,1.72,.0,.0,'#fff',0)]:
    if w: box(x-w/2,x+w/2,4.0,4.03,z-h/2,z+h/2,mat(c,var=.05),'note',bev=0,rot=(0,rz,0))
box(.52,.98,4.0,4.03,2.28,2.56,mat('#6b4329',grain='x'),'pictureframe'); box(.55,.95,3.995,4.0,2.31,2.53,mat('#9db7b4',var=.35),'picture',bev=0); box(.55,.95,3.993,3.998,2.31,2.40,mat('#7f9a6a',var=.3),'picture',bev=0)
tube([(4.63,3.9,1.66),(4.63,3.86,1.66)],.008,mat('#3a2a20'),'hook')
# left wall: window-less, hanging straw coat & tools
for k,(y,c,L) in enumerate([(2.9,'#a8834c',.55),(2.35,'#6f4a30',.7),(1.9,'#8a3f36',.5)]):
    tube([(-.58,y,1.75),(-.55,y,1.75)],.012,mat('#3a2a20'),'hookl')
# right wall: shoji-like door and small chest
for k in range(2):
    y0=1.0+k*.95
    for (a,b,c_,d) in [(y0,y0+.04,0,1.95),(y0+.9,y0+.94,0,1.95),(y0,y0+.94,0,.4),(y0,y0+.94,1.88,1.95)]: wood(6.52,6.57,a,b,c_,d,'#6b4329','shoji')
    box(6.55,6.56,y0,y0+.94,.4,1.9,mat('#e9d9b4',var=.05),'paper',bev=0)
    for q in range(1,5): wood(6.53,6.555,y0+q*.188-.008,y0+q*.188+.008,.4,1.9,'#6b4329','kumiko')
    for q in range(1,7): wood(6.53,6.555,y0,y0+.94,.4+q*.215-.008,.4+q*.215+.008,'#6b4329','kumiko')
# cobbled threshold items: geta, umbrella
for k in range(2): box(5.4+k*.16,5.5+k*.16,2.95,3.2,.03,.055,mat('#c49a60',grain='y'),'geta',rot=(0,0,U(-.15,.15)))
# hanging basket with greens from beam, herb bundles
def herbs(x,y,z,c):
    tube([(x,y,z+.16),(x,y,z)],.004,mat('#b89a68'),'string')
    for k in range(9): a=U(0,6.28); tube([(x,y,z),(x+.03*math.cos(a),y+.03*math.sin(a),z-.12),(x+U(.04,.08)*math.cos(a),y+.06*math.sin(a),z-.26+U(-.04,.04))],.010,mat(c,var=.2),'herb',taper=[.5,1.3,.6])
basket(5.35,3.1,0,.2,.26,'#b07f42')
for k in range(6): tube([(5.35+U(-.1,.1),3.1+U(-.1,.1),.2),(5.35+U(-.16,.16),3.1+U(-.12,.12),.42+U(0,.1))],.02,mat(random.choice(['#8a6a48','#6f5238','#a98658'])),'kindling')
# books & newspapers low
for k in range(4): box(5.95,6.25,2.9,3.15,.0+k*.035,.033+k*.035,mat(random.choice(['#d8c9a0','#a8453a','#4f6b7d','#c9b27a']),var=.1),'book',rot=(0,0,U(-.15,.15)),bev=.003)

# =============== LIGHTS ===============
def light(t,loc,e,c,size=.1,rot=None,sy=None):
    l=bpy.data.lights.new(t,t); l.energy=e; l.color=c
    if t=='AREA': l.size=size; 
    else: l.shadow_soft_size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new(t,l); COL.objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
    return o
light('POINT',(LX,LY,LZ-.10),120,(1,.74,.44),.12)
light('POINT',(LX-.2,LY-1.4,2.2),55,(1,.76,.52),.4)
light('AREA',((WX0+WX1)/2,4.20,1.6),30,(.42,.58,1),2.4,(math.radians(-90),0,0),.9)
light('POINT',(SX,SY-.55,.42),16,(1,.42,.12),.1)
light('POINT',(SX,SY+.0,1.15),4,(1,.6,.3),.15)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; bgd=w.node_tree.nodes['Background']; bgd.inputs[0].default_value=(.45,.36,.50,1); bgd.inputs[1].default_value=.17
# =============== RENDER ===============
CAMS={
 's2':((4.55,-.85,1.50),(2.25,4,1.10),31),
 's9':((3.55,-2.45,1.52),(3.15,3.2,.86),30),
 's5':((2.10,1.25,.56),(1.00,3.3,.50),35),
 's8':((3.15,.10,.86),(3.40,4,1.20),44),
 's3':((3.06,3.25,1.40),(2.515,3.515,.912),52),
 's4':((SX+.08,SY-.05-.95*math.cos(.62),.71+.12+.95*math.sin(.62)),(SX+.08,SY-.05,.71+.12),66),
 's6':((TBX,TBY-.95*math.cos(.62),.325+.12+.95*math.sin(.62)),(TBX,TBY,.325+.12),66),
}
def render(cam,out,scale=100,spp=64,hide=()):
    loc,tg,lens=CAMS[cam]
    cd=bpy.data.cameras.new(cam); cd.lens=lens; o=bpy.data.objects.new(cam,cd); COL.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tg)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
    for ob in COL.objects:
        ob.hide_render = ('='+ob.name.split('.')[0] in hide) or (ob.pass_index and META[ob.pass_index]['tag'] in hide) or ob.name.startswith('wall.') and ob.hide_render and False
    for ob in COL.objects:
        if ob.name==WALL0: ob.hide_render=True
    r=sc.render; r.dither_intensity=0; r.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.use_denoising=False; r.resolution_x=1920; r.resolution_y=1080; r.resolution_percentage=scale
    sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.cycles.sample_clamp_indirect=3
    sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=0; r.image_settings.file_format='PNG'; r.image_settings.color_depth='16'
    sc.cycles.samples=spp; sc.cycles.use_adaptive_sampling=False; r.filter_size=1.2; r.threads_mode='FIXED'; r.threads=2
    vl=bpy.context.view_layer; vl.material_override=None; r.filepath=out+'_beauty.png'
    if spp: bpy.ops.render.render(write_still=True)
    # id & normal passes via override (2x)
    def ov(kind):
        m=bpy.data.materials.new('ov'+kind); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); ou=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission'); nt.links.new(e.outputs[0],ou.inputs[0]); cb=nt.nodes.new('ShaderNodeCombineColor')
        if kind=='id':
            oi=nt.nodes.new('ShaderNodeObjectInfo'); md=nt.nodes.new('ShaderNodeMath'); md.operation='MODULO'; md.inputs[1].default_value=256; dv=nt.nodes.new('ShaderNodeMath'); dv.operation='DIVIDE'; dv.inputs[1].default_value=255
            fl=nt.nodes.new('ShaderNodeMath'); fl.operation='DIVIDE'; fl.inputs[1].default_value=256; fl2=nt.nodes.new('ShaderNodeMath'); fl2.operation='FLOOR'; dv2=nt.nodes.new('ShaderNodeMath'); dv2.operation='DIVIDE'; dv2.inputs[1].default_value=255
            L=nt.links.new; L(oi.outputs['Object Index'],md.inputs[0]); L(md.outputs[0],dv.inputs[0]); L(dv.outputs[0],cb.inputs[0]); L(oi.outputs['Object Index'],fl.inputs[0]); L(fl.outputs[0],fl2.inputs[0]); L(fl2.outputs[0],dv2.inputs[0]); L(dv2.outputs[0],cb.inputs[1])
            L(cb.outputs[0],e.inputs[0])
        else:
            g=nt.nodes.new('ShaderNodeNewGeometry'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='MULTIPLY_ADD'; vm.inputs[1].default_value=(.5,.5,.5); vm.inputs[2].default_value=(.5,.5,.5); nt.links.new(g.outputs['Normal'],vm.inputs[0]); nt.links.new(vm.outputs[0],e.inputs[0])
        return m
    sc.view_settings.view_transform='Raw'; sc.cycles.samples=1; r.filter_size=.01; r.resolution_percentage=scale*2; sc.cycles.max_bounces=0
    for k in ('id','nrm'):
        vl.material_override=ov(k); r.filepath=f'{out}_{k}.png'; r.image_settings.color_depth='16' if k=='nrm' else '8'; bpy.ops.render.render(write_still=True)
    vl.material_override=None
    # projected paint axes
    bpy.context.view_layer.update(); from bpy_extras.object_utils import world_to_camera_view as wc
    ax={}
    for ob in COL.objects:
        if ob.pass_index:
            a=Vector(ob['axis']); 
            if a.length<.1: continue
            R=ob.matrix_world.to_3x3() if ob.type=='MESH' else Matrix.Identity(3); d=(R@a).normalized()
            c=ob.matrix_world.translation if ob.type=='MESH' else Vector(META[ob.pass_index].get('c',ob.matrix_world.translation))
            ax[ob.pass_index]=[list(d)]
    M=o.matrix_world.inverted(); json.dump(dict(meta=META,axis=ax,M=[list(q) for q in M],lens=lens,loc=loc),open(out+'_meta.json','w'))
WALL0=[o.name for o in COL.objects if o.name.startswith('wall.')][0]
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    cam=a[0]; scale=int(a[1]); spp=int(a[2]); hide=tuple(a[3].split(',')) if len(a)>3 else ()
    render(cam,f'bg/{cam}' if scale==100 else f'bg/pv_{cam}',scale,spp,hide)
