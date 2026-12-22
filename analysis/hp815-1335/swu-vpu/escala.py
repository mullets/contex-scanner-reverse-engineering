from banco import *
def run(t):
 model,scale,origin=t
 z=raster(1200,.05,model,scale)
 samples,w,inj,steps,focus,count,diag,pc,request,events,logs,states,checks,digest=trial(z,probe_origin=origin)
 assert pc in ('0x800000','0x1000f1de')
 last=next((r for r in samples if r[1]=='0x1000cbc0'),None)
 return [model,scale,origin or 0,steps,request,diag,[*last[40:44],*last[30:34],*last[44:48]] if last else [],[r for r in logs if r[0].startswith('0x1000c')],len(inj)]
if __name__=='__main__':
 with open('escala.csv','w') as h,ProcessPoolExecutor(3) as pool:
  w=csv.writer(h);w.writerow('modelo fator origem_experimental etapas pedido diagnostico tela17 sondas intervencoes'.split())
  for r in pool.map(run,[(m,f,g) for m,f in [('ideal',1),('con',.999),('con',1.001),('con',1.0005)] for g in (None,1)]):w.writerow(r);h.flush()
