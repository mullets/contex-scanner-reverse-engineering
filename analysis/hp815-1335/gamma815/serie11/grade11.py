from sim11 import *
from concurrent.futures import ProcessPoolExecutor
import json
sheets={'R20':('CAMP_HP815_4200_Contex_R20.pdf','35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'),'R03':('CAMP_HP815_Ajuste_Optico_R03.pdf','0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c'),'R01':('CAMP_HP815_Foco_R01.pdf','85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049')}
def study(case):
 d,k,x,y,fb=case
 path,h=sheets.get(k,sheets['R20']);assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h
 with fitz.open(path) as doc:z=pair(doc,d)
 if k in ('branco','reserva'):z[0][:]=255
 if k=='branco':z[1][:]=255
 if k=='sem_diagonais':z[0][round((142/25.4-4.2)*d):round((177/25.4-4.2)*d)]=255
 if k=='desfoque':z=[gaussian_filter(t,d*.14/25.4) for t in z]
 steps,caps,cmds,log=simulate(d,z,x,y,fb)
 pc,l,r,dy,av,ad,e,again=steps[-1]
 real=pc=='0x1ace' and '0x765d' not in log
 good=real and l>=2 and r>=2 and abs(dy)<=1 and abs(e)<=.75 and not again
 detail=dict(caso=case,decisoes=steps,capturas=caps,envios=cmds,log=log)
 row=[*case,pc,len(steps),len(caps),int('0x1cdd' in log),l,r,dy if real else '',e if real else '',again if real else '',int(good)]
 print(row,flush=True)
 return row,detail
def examples():
 for d in [200,300,400,421,600]:
  for k in ['R20','R03','R01','branco','reserva','sem_diagonais','desfoque']:yield d,k,0,0,0
  for x,y in [(-2,0),(2,0),(0,-2),(0,2),(2,2)]:
   for fb in [0,1]:yield d,'R20',x,y,fb
if __name__=='__main__':
 with ProcessPoolExecutor(4) as pool,open('teste11.csv','w') as f,open('rastros11.jsonl','w') as g:
  w=csv.writer(f);w.writerow('ppi folha dx_px dy_px realimentacao pc tentativas capturas reserva marcas_A marcas_B erroY_px residuo_px pede_repeticao criterio'.split())
  for row,rec in pool.map(study,examples()):
   w.writerow(row);g.write(json.dumps(rec)+'\n');f.flush();g.flush()
