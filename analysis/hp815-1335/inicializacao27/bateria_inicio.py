from inicio import trial
from dumps import unpack,raster,np,csv
from raw import a
from concurrent.futures import ProcessPoolExecutor
def cases():
 yield 'HP',a.astype('u1')
 for name in ['1523','1527']:
  for src,z in unpack('SCANdump-'+name+'.con'):
   if z.shape[-1]==3:yield name+src,z
 for model in ['con','ideal']:
  for dpi in [600,1200,2400]:
   for blur in [.035,.06,.12]:
    z=raster(dpi,blur,model).reshape(2,10680,3)
    z[1]=np.roll(z[1],1,axis=0)
    yield 'R03_%s_%d_%.3f'%(model,dpi,blur),z
 x=raster(1200,.06,'con').reshape(2,10680,3)
 x[1]=np.roll(x[1],1,axis=0)
 x[1,10004:10034]=dict(unpack('SCANdump-1523.con'))['Oscil_adjust.con'][1,10004:10034]
 yield 'R03_caudaB',x.copy()
 for delta in [-64,-1,1,64]:
  y=x.copy();y[0]=np.roll(x[0],delta,axis=0)
  yield 'controle_A_%d'%delta,y
def work(t):
 name,z,route,cam=t
 return [name,route,cam,*trial(z.reshape(-1,3),cam=cam,route=route)]
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('inicio.csv','w') as h:
  w=csv.writer(h);w.writerow('perfil modo camera chamadas comparacoes chegou_a8b0 capacidadeBytes capacidadeCanal recebidoBytes amostras bytesAlteradosAntesAnalise rastreio campo170 hostA hostB estadoA estadoB padrao inicioA ativoA inicioB ativoB comparou erro continuou sha256text'.split())
  for row in pool.map(work,[(n,z,m,c) for n,z in cases() for m in ['padrao','assistente'] for c in [0,1]]):w.writerow(row);h.flush()
