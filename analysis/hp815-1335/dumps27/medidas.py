from replay import *
with open('dumps27/medidas.csv','w') as f:
 w=csv.writer(f)
 w.writerow('dump perfil camera canal inicio fim zeros_internos mediana media_par media_impar'.split())
 for d in (1523,1527):
  for name,(data,l) in Capture(d).parts.items():
   for cam,x in zip('AB',data):
    for j,v in enumerate(x.T):
     i,k=np.flatnonzero(v)[[0,-1]]
     s=v[i:k+1]
     w.writerow([d,name,cam,j,i,k,(s==0).sum(),np.median(s),round(s[::2].mean(),3),round(s[1::2].mean(),3)])
