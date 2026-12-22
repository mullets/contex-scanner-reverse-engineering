"""Trilha principal. Transporte da geometria e execução do dispatcher dos estados de cor."""
from executar import *
from copy import deepcopy

def avancar(s,rec):
 s.base();s.set(DI,0x16)
 prev=s.r(Z+0x5aa0)
 assert prev==int(rec['estados'][-1],16) and prev!=0x16
 s.bloco(0x43530f,0x43640e)
 prox=s.r(Z+0x5aa0)
 rec['estados'].append(hex(prox))
 return prox

def identificar(s,tag):
 s.w(Z+0x1bf0,Z+0x60)
 s.base();s.w(F+8,0x757000);s.w(0x757000,0)
 s.write(IMAGE,tag.tobytes());s.w(G+0x14f8,tag.size,tag.size,IMAGE);s.w(G+0x1518,1600,1600,1600);s.w(G+0x1528,200,1)
 s.set(SI,G);s.bloco(0x423da3,0x424877)
 classe=s.r(0x757000)
 s.base();s.set(SI,Z+0x1950);s.w(Z+0x1950+0x2a0,s.r(Z+0x1bf0));s.w(s.get(SP)+4,classe)
 s.bloco(0x431448,0x43147d)
 ok=s.read(G+0x46d,1)==b'\x01' and s.read(Z+0x508,1)==b'\x01'
 return dict(classe=classe,versao=s.r(G+0x4f4),IT8=s.string(G+0x4fc).decode('latin1'),Lab=s.dd(G+0x560,6).tolist(),limiar=s.r(G+0x1678),ok=ok)

def cadeia(args):
 gr,g,delta,curva,canal=args
 dx,ya,yb=delta
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as doc:
  p=doc[0].get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(34*72,0,42*72,8*72))
  t0=np.frombuffer(p.samples,'u1').reshape(1600,1600)
 lut=resposta(curva)
 tag=lut[projetar(t0,g,1,[0,0])]
 s=Assistente();s.abrir()
 c1=s.r(s.dev+0x1c8);s.write(c1+3,b"\x70");s.write(c1+0x44,b"\x03")
 reg=identificar(s,tag)
 assert (s.call(0x42f690,ecx=s.dev),s.read(c1+3,1)[0])==(3,112)
 rec=dict(C1_3=112,grupo=gr,geometria=g,ajuste=delta,canal=canal,curva=curva,tag=sha(tag.tobytes()),identificacao=reg,modos=[],status='identificacao')
 if not reg['ok'] or reg['versao']!=2 or reg['IT8']!='IT8DATA.it8':return rec
 # Os DX/DY vieram do controlador AVA e da junção x86 dos registros de cadeia11.
 novo=deepcopy(g);novo[0][1]-=ya*25.4/dpi
 a=lut[projetar(pane(24),novo,0,[dx,yb])]
 rec['carta']=sha(a.tobytes())
 s.base();s.bloco(0x4355c0,0x4355f3);s.bloco(0x435cb3,0x435cc2);rec["C1_44"]=s.read(c1+0x44,1)[0]
 s.base();s.set(BP,Z);s.bloco(0x43fe40,0x440185);rec['nativo']=nativo.ler(s,G)
 assert s.get(AX)==G and s.read(Z+0x508,1)==b'\x01'
 s.call(0x40a0a0,G+0x4fc,1);assert s.string(o+0xcb80)==b'IT8DATA.it8'
 s.base();s.bloco(0x436539,0x436570);assert s.r(Z+0x5aa0)==0x1b;rec['estados']=['0x1b']
 for k in (1,2):
  assert avancar(s,rec)==[0x1c,0x1e][k-1]
  w=s.branco(k)
  h=s.ler(k,a);assert h
  assert avancar(s,rec)==[0x1d,0x1f][k-1]
  rc,pc,ok=wizard(s,k,True)
  row=dict(k=k,branco1=w,grade1=h,pc1=pc,retorno=rc)
  rec['modos'].append(row)
  assert s.n==302 and not any(v[0]=='0x44aeaf' for v in s.steps)
  row['M']=s.dd(o+0x16ecd8+72*(k-1),9).reshape(3,3).tolist()
  if not ok:
   assert pc in ('0x4416bb','0x4417f8')
   s.bloco(int(pc,16),int(pc,16)+18)
   assert avancar(s,rec)==0x16
   rec.update(erro=s.read(Z+0x1284,1)[0],status='matriz')
   return rec
  assert s.read(Z+0x1284,1)==bytes(1)
 # 1F conduz a 12. Em 13, o dispatcher decide se alcançará 14.
 for row in rec['modos']:
  k=row['k']
  assert avancar(s,rec)==[0x12,0x14][k-1]
  w=s.branco(k,True)
  m,q=s.matriz(k)
  assert row['M']==m.tolist()
  b=as8(a.astype(float)@(q.astype(float)/256).T)
  assert avancar(s,rec)==[0x13,0x15][k-1]
  h=s.ler(k,b,True);assert h and s.npoints==150
  rc,pc,ok=wizard(s,k,False)
  ale=float(s.dd(o+[0xf9400,0x134318][k-1])[0])
  assert ale==float(s.dd(Z+[0x1c20,0x1c30][k-1])[0])
  assert rc==1 and ok==int(ale<=20) and s.n==302
  row.update(grade2=h,branco2=w,Q=q.tolist(),ALE=ale,pc2=pc,pontos=s.npoints)
  if not ok:s.bloco(int(pc,16),[0x43f4fd,0x43f5a7][k-1])
  row['erro']=s.read(Z+0x1284,1)[0]
  assert row['erro']==1-ok
  if not ok:break
 assert avancar(s,rec)==0x16
 err=s.read(Z+0x1284,1)[0]
 if not err:
  # Verificar limites e rejeição de matrizes vazias. Sem gravar a flash.
  s.base();s.bloco(0x43f811,0x43f986)
  assert s.get(DI)==o+0x16ecd8
  s.bloco(0x43f9b3,0x43faa4)
  assert s.get(DI)==o+0x16ed20 and s.read(Z+0x1284,1)==bytes(1)
  rec['limites_finais']=True
 s.check()
 rec.update(status='ALE' if err else 'passa',erro=err)
 print(gr,curva,rec['status'],rec['estados'],[x.get('ALE') for x in rec['modos']],flush=True)
 return rec
def gerar():
 groups={}
 for n,suf in [('050',''),('100','direto100')]:
  mapa=abrir_json('../cadeia11/pacoteA'+suf)
  for label,state in abrir_json('../cadeia27/direto'+n).items():
   r=mapa[label]['200'];g=state['final'];d=[r['dx'],r['dy_A'],r['dy_B']]
   assert state['ok'] and r['ok'] and r['ava']['ok'] and r['entrada']==g
   key=json.dumps([g,d])
   if key not in groups:groups[key]=([],g,d)
   groups[key][0].append(n+label)
   if n=='050':
    assert g==abrir_json('../cadeia27/estados')[label]['final']
    groups[key][0].append('rec'+label)
 for gr,g,d in groups.values():
  for cur in ['rgb','linear']+(['40a230','60a190'] if '050pp' in gr else []): yield gr,g,d,cur,'A'
if __name__=='__main__':
 jobs=list(gerar())
 if 'teste' in sys.argv:print(cadeia(jobs[0]));exit()
 with ProcessPoolExecutor(5) as pool,open('firmware.jsonl','w') as f:
  for item in pool.map(cadeia,jobs):
   print(json.dumps(item),file=f,flush=True)
