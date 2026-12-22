from motor import trial,np
from perfis import a,raster,csv,ProcessPoolExecutor
from perfis import unpack,raster as sensor
def cases():
 r=raster(1200,.06,'con',mask=True)
 yield 'R03',r,0
 yield 'R03_FW',sensor(1200,.06,'con'),0
 yield 'HP',a.astype('u1').reshape(-1,3),0
 yield "HP496",a.reshape(-1,3),0
 for field in ("con","ideal"):
  for blur in (.03,.04,.05,.07,.09,.12):
   yield f"R03_FW_{field}_{blur}",raster(1200,blur,field),0
 for n in (1,30,-30):
  yield 'R03_shift'+str(n),np.roll(r,n,axis=0),0
 for n in (30,-30):yield 'R03_split'+str(n),r,n
 for d in (1523,1527):
  for name,x in unpack(f'SCANdump-{d}.con'):
   if x.shape[-1]==3:yield str(d)+name,x.reshape(-1,3),0
def test(case):
 name,x,n=case
 s,w,(bus,orig),steps,focus,count,diag,pc,requested,events,logs,states,checks,digest=trial(x,optical=name.startswith("R03_FW"),build=496 if name=="HP496" else 1335,lengths=(32040-n*3,32040+n*3,0,0))
 end=[i for i in s if i[1]=='0x10019d5e']
 print(name,steps,pc,len(end),end[0][10:14],end[0][20:24],logs[-3:-1],flush=True)
 return [name,steps,pc,len(end),logs,events,checks,digest],bus,orig,end
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,open('fase17/testes.csv','w') as f,open('fase17/io.csv','w') as g,open('fase17/origem.csv','w') as h,open('fase17/quadros.csv','w') as j:
  t,b,o,q=map(csv.writer,(f,g,h,j))
  t.writerow('perfil etapas pc quadros logs eventos comparacoes sha256'.split())
  b.writerow('perfil pedido cdb residual recebido'.split())
  o.writerow('perfil quadro pc valor'.split())
  q.writerow('perfil quadro estadoA estadoB SWUa1 SWUa2 blocoA fimA inicioAtivoA fimAtivoA SWUb1 SWUb2 blocoB fimB inicioAtivoB fimAtivoB'.split())
  for row,bus,orig,end in pool.map(test,cases()):
   t.writerow(row)
   for w,z in [(b,bus),(o,orig)]:
    w.writerows([[row[0],*i] for i in z])
   for i in end:q.writerow([row[0],i[0],*i[2:4],*i[6:8],*i[10:14],*i[16:18],*i[20:24]])
