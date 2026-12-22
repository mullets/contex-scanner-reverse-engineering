"""Matrizes NTSC e sRGB em um objeto, sem reiniciar o leitor entre os modos."""
from executar import *
def run(args):
 gr,g,d,curva,k,branco=args
 a0=pane(24)
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as doc:
  p=doc[0].get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(34*72,0,42*72,8*72))
  t0=np.frombuffer(p.samples,'u1').reshape(1600,1600)
 lut=resposta(curva)
 a=lut[projetar(a0,g,0,d)]
 tag=lut[projetar(t0,g,1,d)]
 s=Assistente();s.abrir()
 reg,ok=s.marcador(tag);assert ok
 rec=dict(grupo=gr,curva=curva,ganho=branco,tag=sha(tag.tobytes()),carta=sha(a.tobytes()),modos=[],status='matriz')
 def ganho(a,b):
  return as8(a.astype(float)*b/255) if branco else a
 for k in (1,2):
  w=s.branco(k)
  h=s.ler(k,ganho(a,w));assert h
  rc,pc,ok=wizard(s,k,True)
  row=dict(k=k,branco1=w,grade1=h,pc1=pc,retorno=rc)
  rec['modos'].append(row)
  assert s.n==302 and not any(v[0]=='0x44aeaf' for v in s.steps)
  if not ok:
   if pc in ('0x4416bb','0x4417f8'):s.bloco(int(pc,16),int(pc,16)+18)
   rec['erro']=s.read(Z+0x1284,1)[0]
   return rec
  row['M']=s.dd(o+0x16ecd8+72*(k-1),9).reshape(3,3).tolist()
  assert s.read(Z+0x1284,1)==bytes(1)
 for row in rec['modos']:
  k=row['k'];w=s.branco(k,True)
  m,q=s.matriz(k)
  assert row['M']==m.tolist(),(k,row['M'],m.tolist())
  b=as8(ganho(a,w).astype(float)@(q.astype(float)/256).T)
  h=s.ler(k,b,True);assert h and s.npoints==150
  rc,pc,ok=wizard(s,k,False)
  ale=float(s.dd(o+[0xf9400,0x134318][k-1])[0])
  assert ale==float(s.dd(Z+[0x1c20,0x1c30][k-1])[0])
  assert rc==1 and ok==int(ale<=20) and s.n==302
  row.update(grade2=h,branco2=w,Q=q.tolist(),ALE=ale,pc2=pc)
  if not ok:s.bloco(int(pc,16),[0x43f4fd,0x43f5a7][k-1])
  row['erro']=s.read(Z+0x1284,1)[0]
  assert row['erro']==1-ok
  if not ok:
   rec.update(status='ALE',erro=row['erro']);return rec
 s.check()
 rec.update(status='passa',erro=0)
 return rec
if __name__=='__main__':
 jobs=[(*j,ganho) for j in tarefas() if j[-1]==1 and '050ppapos' in j[0] for ganho in (False,True)]
 with ProcessPoolExecutor(3) as pool,open('dupla.jsonl','w') as f:
  for item in pool.map(run,jobs):
   print(json.dumps(item),file=f,flush=True)
   print(item['curva'],item['ganho'],item['status'],[m.get('ALE') for m in item['modos']],flush=True)
