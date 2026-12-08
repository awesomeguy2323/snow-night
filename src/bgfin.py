from shot import *
from brush import stroke,jitter
import paintbg
from scipy.ndimage import label
def fin(n,gamma=.84,paint_=True,**k):
    if paint_: paintbg.paint_plate(f'bg/{n}',f'bg/plate_{n}.png',gamma=gamma,**k)
    A=plate(f'plate_{n}').astype(np.float32); m=idmask(n,['outside'])
    if m.max()>.5:
        ys,xs=np.nonzero(m>.5); x0,x1,y0,y1=xs.min()-6,xs.max()+6,ys.min()-6,ys.max()+6; x0=max(0,x0);y0=max(0,y0); x1=min(W,x1); y1=min(H,y1)
        o=cv2.GaussianBlur(plate('outside').astype(np.float32),(0,0),5)*np.array([.60,.66,.80],np.float32); w_,h_=x1-x0,y1-y0; sc=max(w_/W,h_/H)*1.0; o=cv2.resize(o,(int(W*sc),int(H*sc)),interpolation=cv2.INTER_AREA); oy=o.shape[0]-h_; ox=(o.shape[1]-w_)//2; o=o[oy:oy+h_,ox:ox+w_]
        full=A.copy(); full[y0:y1,x0:x1]=o
        # breath on the cold glass: pale bloom creeping up each pane from the sash
        lab,nl=label(m>.5); fog=np.zeros((H,W),np.float32); dist=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5)
        for i,sl in enumerate(__import__('scipy.ndimage',fromlist=['find_objects']).find_objects(lab)):
            hh=sl[0].stop-sl[0].start
            if hh<20: continue
            yy=np.arange(hh)[:,None]/hh; fog[sl]=np.maximum(fog[sl],(lab[sl]==i+1)*(.04+.34*yy**2.4))
        fog=fog+.22*np.exp(-dist/7.)*(m>.5); fog*=1+.25*vnoise(H,W,24,5,2); fog=cv2.GaussianBlur(fog,(0,0),2)
        full=full*(1-fog[...,None])+np.array([168,176,208],np.float32)*fog[...,None]
        refl=glowmap((x0+x1)/2-60,y0+30,420,.5,1.5)*.20; full=full*(1-refl[...,None])+np.array([255,214,150],np.float32)*refl[...,None]
        A=A*(1-m[...,None])+full*m[...,None]; np.save(f'bg/fin_{n}_win.npy',(m*255).astype(np.uint8))
    for nm,c in (('lampin','#FFD98E'),('bulb','#FFF6DC')):
        mm=idmask(n,[nm])
        if mm.max()>.3: A=A*(1-mm[...,None]*.92)+np.array(rgb(c),np.float32)*mm[...,None]*.92
    mm=idmask(n,['fire'])
    if mm.max()>.3:
        np.save(f'bg/fin_{n}_fire.npy',(mm*255).astype(np.uint8)); A=A*(1-mm[...,None])+np.array(rgb('#D9541A'),np.float32)*mm[...,None]
    save(np.clip(A,0,255).astype(np.uint8),f'bg/fin_{n}.png')
if __name__=='__main__':
    for n in sys.argv[1:]: fin(n)
