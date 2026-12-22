from motor import trial,np
from audit import a,raster,csv,ProcessPoolExecutor
from dumps import unpack
def inputs():
 h=a.astype('u1').reshape(-1,3)
 r=raster(1200,.06,'con')
 for z,name in [(r,'R03'),(h,'HP')]:
  for guard in [None,1]:yield name,z,guard,1335
 for blur in [.045,.05,.055,.07,.12]:
  z=raster(1200,blur,'con')
  for guard in [None,1]:yield f'R03_{blur}',z,guard,1335
 for g in [None,1]:yield 'HP496',h,g,496
 for d in (1523,1527):
  for name,x in unpack(f'SCANdump-{d}.con'):
   if x.shape[-1]==3:yield str(d)+name,x.reshape(-1,3),None,1335
def execute(t):
 name,x,g,build=t
 s,w,inj,steps,focus,count,diag,pc,requested,events,logs,states,checks,digest=trial(x,probe_origin=g,build=build)
 key=[name,g or 0,build]
 assert not inj if g==None else len(inj)>0
 assert pc in ('0x800000','0x1000f1de'),pc
 return key+[steps,pc,requested,diag,focus,logs,states,events,checks,inj,digest],s,w
if __name__=='__main__':
 with open('percurso.csv','w') as h,open('campos.csv','w') as j,open('escritas.csv','w') as k,ProcessPoolExecutor(3) as pool:
  c,b,d=[csv.writer(f) for f in (h,j,k)]
  cols='perfil origem_experimental build '
  c.writerow((cols+'etapas pc pedido diagnostico foco sondas status comandos comparacoes alteracoes_origem sha256').split())
  b.writerow((cols+'analise pc estadoA estadoB edi ppi '+ ' '.join(x+y for x in 'AB' for y in 'sw0 sw1 alt0 alt1 base fim iniAtivo fimAtivo iniPadrao fimPadrao'.split())+' Araw0 Araw1 Braw0 Braw1 Avpu0 Avpu1 Bvpu0 Bvpu1 externo interno Af0 Af1 Bf0 Bf1 Aswu0 Aswu1 Bswu0 Bswu1 Afoco0 Afoco1 Bfoco0 Bfoco1').split())
  d.writerow((cols+'analise pc offset bytes valor').split())
  for r,s,w in pool.map(execute,inputs()):
   c.writerow(r);b.writerows([r[:3]+a for a in s]);d.writerows([r[:3]+a for a in w]);h.flush();j.flush();k.flush()
