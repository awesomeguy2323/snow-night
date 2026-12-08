from fx import *
N=108
cam=None
import blob
from toon3d import Cam
cam=Cam((4.55,-.85,1.50),(2.25,4,1.10),31,2)
GP=(2.74,3.02,0); GY=.12
P0=plate('fin_s2').astype(np.float32); P0=ironed(P0,'s2'); P0=np.array(cv2.inpaint(np.clip(P0,0,255).astype(np.uint8),cv2.circle(np.zeros((H,W),np.uint8),(61,341),26,255,-1),5,cv2.INPAINT_TELEA),np.float32); WIN=np.load('bg/fin_s2_win.npy').astype(np.float32)/255; FIRE=np.load('bg/fin_s2_fire.npy').astype(np.float32)/255
fy,fx_=np.nonzero(FIRE>.4); FX0,FX1,FY0,FY1=fx_.min(),fx_.max(),fy.min(),fy.max()
def hairlines(cv):
    """combed back into the bun"""
    for pts in (((948,446),(944,436),(949,424)),((956,438),(957,426),(966,416)),((968,435),(975,424),(984,417)),((979,438),(990,430),(1000,430)),((985,448),(996,446),(1006,450)),((984,460),(994,464),(1003,470)),((950,464),(948,474),(954,482)),((962,472),(964,480),(970,486))): line(cv,pts,1.5,'#6f6268',taper=(.05,.7),wob=.1,a=.85)
    line(cv,[(957,448),(966,443),(976,448),(978,457)],1.4,'#6f6268',taper=.4,wob=.1,a=.8)
LIGHT=(-.25,-.45,.85)
_ref={}
def gstudy(arm,nod):
    p,x=blob.granny_stand(sway=.25*arm,armR=arm,nod=nod); return blob.put(p,GP,GY),x
def ref():
    """her shadows are drawn once, from the resting pose, and simply carried along"""
    if not _ref:
        parts,x=gstudy(0,.2); res,_,_=blob.study(cam,[(V,F,i) for V,F,i,*_ in parts],LIGHT,nsig=16,thr=.10,linethr=.012); _ref.update(res=res,hc=x['hc'])
    return _ref
def w2(p): R=blob.rotz(GY); return cam.pr((R@np.asarray(p,float)+np.array(GP))[None])[0,:2]
HEAD=(13,14,15,21,23)
def granny(arm,nod):
    def f(cv):
        parts,x=gstudy(arm,nod); R0=ref(); dh=w2(x['hc'])-w2(R0['hc'])
        el=lambda a:np.array([.235+.25*a*.03*.485,.05+.0035,.985+a*.03]); de=w2(el(arm))-w2(el(0))
        def shades(res):
            out={}
            for i,r in R0['res'].items():
                q=skia.Path(blob.path_of(r['shade']))
                if i in HEAD: q.offset(float(dh[0]),float(dh[1]))
                if i==11:      # skirt of the apron stays put; the sleeve's shadow rides with the elbow
                    lo,hi=skia.Path(),skia.Path(); lo.addRect(skia.Rect.MakeLTRB(0,646,W,H)); hi.addRect(skia.Rect.MakeLTRB(1040,0,W,646)); s_=skia.Path(q); s_.offset(float(de[0]),float(de[1])); hi.offset(float(de[0]),float(de[1])); q=skia.Op(skia.Op(q,lo,skia.PathOp.kIntersect_PathOp),skia.Op(s_,hi,skia.PathOp.kIntersect_PathOp),skia.PathOp.kUnion_PathOp); q=skia.Op(q,poly(np.array([(1018,664),(1026,648),(1037,630),(1062,630),(1062,664)],float)),skia.PathOp.kUnion_PathOp)
                out[i]=q
            return out
        _,Z=blob.draw_parts(cv,cam,parts,LIGHT,lw=2.5,thr=.10,nsig=16,shades=shades); blob.detail(cv,cam,Z,x['lines'],GP,GY,1.7); cv.save(); cv.translate(float(dh[0]),float(dh[1])); hairlines(cv); cv.restore()
    return cache_img(f's2h_gr_{arm:.1f}_{nod:.1f}',f)
_cs={}
def catim(b):
    def f(cv):
        kw=dict(k=0.06,hyaw=.30,hpitch=-.12); L=(-.45,-.65,.6); h=blob.cat_shadow(cam,(1.31,2.97,.105),1.15,.90,L,8,.10,breath=1.0,**kw); blob.draw_cat(cv,cam,(1.31,2.97,.105),1.15,.90,eyes='closed',light=L,nsig=8,thr=.10,hold=h,lw=2.1,breath=b,**kw)
    return cache_img(f's2d_cat_{b:.1f}',f)
GR=[(0,.2),(1,.2),(.5,.2),(0,.4),(1,.4),(.5,.2)]
def gseq(d):
    c=d%5; arm=[0,1,.5,0,0][c]; nod=.2 if (d//15)%2==0 else .4; return granny(arm,nod)
ST=steamcache('s2',N//2+60,lambda F,i:(F.emit(392,575,16,8,.16,1.0,rough=.8),F.emit(440,602,8,5,.10+.1*(i%9<3),1.0,rough=.8),F.step(2,wind=.004*math.sin(i*.13)))[-1],seed=5,buoy=.11,eps=.22,diss=.975)
def art(f):
    d=f//2; fk=flick(d//1)
    a=P0.copy()
    # snow beyond the glass
    sn=flakes(d,260,(1.0,3.0),4.2,.15,seed=3,x0=760,x1=1680,y0=230,y1=580,sway=8); a=over(a,sn*WIN*.85,'#DCE6FF')
    # fire behind the grate
    fr=np.zeros_like(a); x0,x1,y0,y1=FX0-4,FX1+5,FY0-4,FY1+5; fr[y0:y1,x0:x1]=cv2.resize(fire(d,(x1-x0)*2,(y1-y0)*2,seed=5),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); a=a*(1-FIRE[...,None])+fr*FIRE[...,None]
    s=skia.Surface(W,H); cv=s.getCanvas(); cv.drawImage(skim(np.clip(a,0,255).astype(np.uint8)),0,0)
    # contact shadows, then the cels
    q=cam.pr([[GP[0],GP[1],0]])[0]; cv.drawPath(poly(ell(q[0]+18,q[1]+4,120,26,-.05)),paint('#3a1420',.45,blend='Multiply',blur=5))
    q=cam.pr([[1.31,2.97,.10]])[0]; cv.drawPath(poly(ell(q[0]+6,q[1]+6,82,20)),paint('#3a1420',.5,blend='Multiply',blur=4))
    cv.drawImage(catim([0,.5,1,1,.5,0][(d//5)%6]),0,0); cv.drawImage(gseq(d),0,0)
    a=to_np(s)[...,:3].astype(np.float32)
    st=steam_alpha(dens(ST[d+50]),levels=((.04,.10,.20),(.16,.28,.18)),soft=2.2); a=over(a,st*1.1,'#FFF0DA')
    # light: evening gathers in the corners, the lamp pushes it back
    dark=1-glowmap(930,520,1350,.80,.8); a=a*(1-dark[...,None]*np.array([.58,.62,.40],np.float32))
    a=blend_screen(a,'#FFCB7E',glowmap(968,196,560,.95,2.0)*.42); a=blend_screen(a,'#FFF0C8',glowmap(968,194,120,.7,1.5)*.75)
    a=blend_screen(a,'#FF8A3A',glowmap(325,760,430,.8,1.8)*.26*fk); a=blend_screen(a,'#7FA4F0',glowmap(1220,420,560,.5,1.6)*.14)
    return np.clip(a,0,255).astype(np.uint8)
def frame(f):
    a=hold(f//2,lambda:art(f//2*2))
    z=1.0+.045*ease(f/(N*1.15)); a=zoom(a,z,900,600)
    return finish(a,f,bloom=.20,vig=.16,grain=1.0,contrast=1.05,sat=1.06)
if __name__=='__main__': main('s2',N,frame)
