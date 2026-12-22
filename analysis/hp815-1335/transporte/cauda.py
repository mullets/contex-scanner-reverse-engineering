from dumps import unpack,np,csv
with open('cauda.csv','w') as f:
 w=csv.writer(f);w.writerow('perfil arquivo canais primeiroB ultimoB mediana_anterior mediana_30 distintos_30 copias_no_perfil iguais_entre_dumps'.split())
 d=[dict(unpack('SCANdump-'+i+'.con')) for i in ['1523','1527']]
 for src in d[0]:
  for i,z in enumerate(d):
   a=z[src];b=a[1];k=np.flatnonzero(b.max(axis=1));x=b[10004:10034]
   t=a.tobytes();g=x.tobytes()
   w.writerow([src,i,a.shape[-1],k[0],k[-1],np.median(b[9974:10004]),np.median(x),len(np.unique(x,axis=0)),sum(t.startswith(g,j) for j in range(0,len(t),a.shape[-1]))-1,np.all(x==d[1-i][src][1,10004:10034],axis=1).sum()])
