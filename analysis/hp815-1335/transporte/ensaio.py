from dumps import unpack,raster,np,csv
from transport import trial
from raw import a
def cases():
 for name in ['SCANdump-1523.con','SCANdump-1527.con']:
  for src,z in unpack(name):
   if z.shape[-1]==3:yield name,src,z.copy()
 yield 'HP','ref',a.astype('u1')
 for mode in ['ideal','con']:
  for dpi in [600,1200,2400]:
   z=raster(dpi,.06,mode).reshape(2,10680,3)
   z[1]=np.roll(z[1],1,axis=0)
   for case in ['normal','branco','rampa','dump','repetido','deslocado']:
    r=z.copy();tail=r[1,10004:10034]
    if case=='branco':tail[:]=255
    if case=='rampa':tail[:]=np.arange(1,91).reshape(30,3)
    if case=='dump':tail[:]=dict(unpack('SCANdump-1523.con'))['Oscil_adjust.con'][1,10004:10034]
    if case=='repetido':tail[:]=r[1,9974:10004]
    if case=='deslocado':r[1]=np.roll(z[1],30,axis=0)
    yield 'R03_'+mode+str(dpi),case,r
with open('replay.csv','w') as h:
 w=csv.writer(h);w.writerow('origem variante rota bytesA bytesB EAX hostA hostB estadoA estadoB padrao inicioA ativoA inicioB ativoB comparacao erro continua sha256_text'.split())
 for name,case,r in cases():
  for route in ['wrapper','second','direct']:
   for n in [32040,31950,32130]:
    out=trial(r.reshape(-1,3),route=route,lengths=(n,64080-n,0,0))
    w.writerow([name,case,route,n,64080-n,*out])
