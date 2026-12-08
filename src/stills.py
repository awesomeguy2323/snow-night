"""pull frames out of a film: python src/stills.py film.mp4 one|grid f1 f2 ..."""
import cv2,sys,os,numpy as np
os.makedirs('preview',exist_ok=True)
c=cv2.VideoCapture(sys.argv[1]); fs=[int(x) for x in sys.argv[3:]]; out={}
n=0
while True:
    ok,a=c.read()
    if not ok: break
    if n in fs: out[n]=a
    n+=1
if sys.argv[2]=='grid':
    ims=[cv2.resize(out[f],(960,540),interpolation=cv2.INTER_AREA) for f in fs]
    if len(ims)%2: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite('preview/g.jpg',np.vstack([np.hstack(ims[k:k+2]) for k in range(0,len(ims),2)]),[1,88])
else:
    for f in fs: cv2.imwrite(f'preview/f{f:04d}.png',out[f])
