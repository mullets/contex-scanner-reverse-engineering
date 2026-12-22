from controller import *
from scipy.ndimage import rotate,shift
import csv
wri=csv.writer(sys.stdout)
for d in [200,300,400,600]:
 z=raster(d,4.2,4)
 def go(label,a,second=0):
  v=test(a,d,second=second)
  wri.writerow([d,label,*v]);sys.stdout.flush()
 go('normal',z);go('branco',np.full_like(z,255));go('reserva',raster(d,19.5,2.5),1)
 for y in [-20,-10,-5,-3,3,5,10,20]:go('mm'+str(y),raster(d,4.2-y/25.4,4))
 for angle in [-.4,-.1,.1,.4]:go('graus'+str(angle),rotate(z,angle,reshape=False,cval=255,order=1))
 for s in [.06,.14,.25]:go('blur'+str(s),gaussian_filter(z,s*d/25.4))
 for i in [30,60,90]:go('cinza'+str(i),(i+(255-2*i)*z.astype(float)/255).astype('u1'))
 for k in [1,2,4,-1,-2,-4]:
  for j in [0,1]:
   a=z.copy();m=a.shape[1]//2;a[:,m:]=shift(z[:,m:],(k*j,k*(1-j)),order=0,mode='nearest')
   go('xy'[j]+str(k),a)
 for lab,t,v in [('linha',139,141),('verticais',129,138),('diagonais',142,177)]:
  a=z.copy();a[round((t/25.4-4.2)*d):round((v/25.4-4.2)*d)]=255;go('sem_'+lab,a)
