from banco import cases,ProcessPoolExecutor,csv
from pathlib import Path
import ast
# Remove only observation hooks around the branch in the Python harness.
p=Path(__file__).parent
src=(p/'motor.py').read_text()
src=src.replace('0x1001a5d6,0x1001a5dc,0x1001a89e,0x1001a5e2,0x10019d5e','0x10019d5e,').replace('0x1001a5dc,','').replace('0x1001a89e,','')
src=src.replace('  if p==0x1000cc22:',"""  if p==0x1000cc22:
   i=reg(UC_X86_REG_EBP)
   logs.append(['vertical',i,*[u.mem_read(q+k+i,1)[0] for k in (0x178,0x17c,0x180,0x184)],*pair(o+4000*i+0xe8)])""")
env={'__name__':'controle'}
exec(compile(src,'motor_sem_sondas','exec'),env)
def check(t):
 name,x,n=t
 s,_,(bus,orig),steps,_,_,_,pc,_,events,logs,_,checks,digest=env['trial'](x,optical=name.startswith('R03_FW'))
 assert not checks
 ref=next(i for i in csv.DictReader((p/'testes.csv').open()) if i['perfil']==name)
 assert ast.literal_eval(ref['logs'])==[r for r in logs if r[0]!='vertical']
 assert ref['pc']==pc and ref['etapas']==str(steps) and ref['sha256']==digest
 return [[name,*r[1:]] for r in logs if r[0]=='vertical']
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool,(p/'controle.csv').open('w') as f:
  w=csv.writer(f);w.writerow('perfil indice posR posB baixoR baixoB intensidadeL intensidadeR'.split())
  for z in pool.map(check,[c for c in cases() if c[0] in ['HP','R03_FW','R03_FW_con_0.05']]):w.writerows(z)
