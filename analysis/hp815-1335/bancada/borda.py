import controller as c
import numpy as np,csv,sys
out=csv.writer(sys.stdout)
for d in [200,300,400,600]:
 z=c.raster(d,4.2,4);m=z.shape[1]//2
 for k in [1,2,4]:
  for edge in ['vizinho','replica','branco','preto']:
   a=z.copy()
   a[:,m+k:]=z[:,m:-k]
   a[:,m:m+k]={'vizinho':z[:,m-k:m],'replica':z[:,m:m+1],'branco':255,'preto':0}[edge]
   t=c.test(a,d)
   out.writerow([d,k,edge,*t,'|'.join(c.log)]);sys.stdout.flush()
