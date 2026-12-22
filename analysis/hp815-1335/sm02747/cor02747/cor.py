"""Reprodução em blocos das duas etapas do Scanner Maintenance 02747."""
from entrada import *
import csv,json
from concurrent.futures import ProcessPoolExecutor
def wizard(s,k,calc):
 z=0x710000; frame=0x790000
 s.w(z+0x1bf4,o)
 defaults=[float(s.string(a)) for a in [0x45e558,0x45e548,0x45e550]]
 assert defaults==[214,232,20]
 s.write(z+0x12a0,st.pack('<3d',*defaults));s.w(z+0x4644,3)
 s.w(frame+8,k);s.w(frame+16,k)
 fmt=s.r(0x45547c)
 for reg,v in [(UC_X86_REG_EBP,frame),(UC_X86_REG_ESI,0x735000 if calc else z),(UC_X86_REG_EBX,z if calc else fmt),(UC_X86_REG_EDI,fmt),(SP,top)]:s.set(reg,v)
 if calc:endpoints=[(0x4416b1,0x4416bb,0x4418d9),(0x4417ee,0x4417f8,0x4418d9)][k-1]
 else:endpoints=[(0x43f516,0x43f4e9,0x43f5c2),(0x43f5e0,0x43f593,0x43f5c2)][k-1]
 rc=[]
 hh=[s.u.hook_add(UC_HOOK_CODE,lambda u,*_:u.emu_stop(),begin=t,end=t) for t in endpoints]
 t=0x441613 if calc else 0x43f47a
 hh.append(s.u.hook_add(UC_HOOK_CODE,lambda u,*_:rc.append(s.get(AX)&255),begin=t,end=t))
 s.u.emu_start(0x4414f2 if calc else 0x43f38e,stop,timeout=110000000)
 pc=s.get(PC)
 for h in hh:s.u.hook_del(h)
 s.check()
 assert pc in endpoints and len(rc)==1,(hex(pc),rc)
 return rc[0],hex(pc),int(pc==endpoints[0])
def process(job):
 rev,g=job
 a=sensor(pane(rev),g)
 pc,grid,*_=test(a,dpi)
 rows=[];mats=[]
 if pc!='0x440d54':return [[rev,g,'ambos','inicial',pc,'','','','','','']],mats
 s=SM();s.init()
 for k,mode in enumerate(['NTSC','sRGB'],1):
  s.write(o+0xa628,grid.astype('<f8').tobytes())
  good,pg,ok=wizard(s,k,True)
  mat=s.dd(o+0x16ecd8+72*(k-1),9).reshape(3,3)
  addr=o+[0xf9400,0x134318][k-1]
  ale0=s.dd(addr)[0]

  guards=sum(v[0]=='0x44aeaf' for v in s.steps)
  assert any(v[0]=='0x448680' for v in s.steps)
  assert s.n==302 and not guards and np.allclose(mat.sum(axis=1),1)
  mats.append(dict(rev=rev,gamma=g,modo=mode,matriz=mat.tolist(),ale_inicial=ale0,guardas_invalidas=guards,leituras=s.n,pc=pg))
  print(rev,g,mode,pg,ale0,mat,flush=True)
  if not ok:
   rows.append([rev,g,mode,'matriz',pc,good,pg,ale0,'','','']);continue
  # Transformação da segunda captura é um modelo de bancada, não firmware.
  corr=as8(a.astype(float)@mat.T)
  for caso,rgb in [('sem_matriz',a),('com_matriz',corr),('matriz_ruido',as8(corr+np.random.default_rng(815).normal(0,3,a.shape))),('matriz_faixa',(60+.52*corr).astype('u1')),('matriz_60a190',as8(60+130./255*corr))]:
   end,sec,*_=test(rgb,dpi)
   if end!='0x440d54':
    rows.append([rev,g,mode,caso,end,'',pg,ale0,'','','']);continue
   s.write(o+0xa628,sec.astype('<f8').tobytes())
   rc,final,accepted=wizard(s,k,False)
   ale=s.dd(addr)[0]

   assert accepted==(rc and ale<=20) and s.n==302
   rows.append([rev,g,mode,caso,end,rc,pg,ale0,ale,final,accepted])
   print(rows[-1],flush=True)
 return rows,mats
def salvar(revs,c,j,n):
 entries=[];matrices=[]
 with ProcessPoolExecutor(n) as pool:
  for r,m in pool.map(process,[(rev,g) for rev in revs for g in (1,1.6,2.2)]):
   entries.extend(r);matrices.extend(m)
 with open(c,'w') as f:
  w=csv.writer(f);w.writerow('rev expoente modo caso localizacao retorno pc_matriz ale_inicial ale_verificacao pc_ale limite20'.split());w.writerows(entries)
 Path(j).write_text(json.dumps(matrices,indent=2)+'\n')

if __name__=='__main__':
 salvar((20,23,22),'cor.csv','matrizes.json',2)
 salvar((24,),'cor24.csv','mat24.json',3)
