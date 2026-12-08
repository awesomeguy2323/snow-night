from trees import *; import paintbg
pre='s1'
A,I2,names=paintbg.paint_plate(f'bg/{pre}','preview/s1_h.png',gamma=.86,sat=1.08,warp=2.0,shadow=(.0,.008,.05),merge=('snowground','bush','wallsnow','roofsnow','ridgesnow','annexsnow'))
m=(I2>0).astype(np.float32); m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.2),(W,H),interpolation=cv2.INTER_AREA)
# the far snowfield melts into the mist
I=I2[::2,::2]; 
np.save('bg/s1_A.npy',A); np.save('bg/s1_m.npy',m); np.save('bg/s1_I.npy',I)
