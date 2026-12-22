import numpy as np,glob
a=np.fromfile(glob.glob('G6C2W42*')[0],'u1')[481:].reshape(2,10680,3).astype(float)
if __name__=='__main__':
 for s in a.mean(2):
  print([(i,round(v.min()),round(v.mean()),round(v.max())) for i,v in enumerate(np.array_split(s,20))])
  for th in [45,110]:
   k=np.flatnonzero(np.diff((s>th).astype(int)))
   print(th,len(k),k[:25],k[-25:],[(int(i),int(j-i)) for i,j in zip(k,k[1:]) if j-i>80][:15])
