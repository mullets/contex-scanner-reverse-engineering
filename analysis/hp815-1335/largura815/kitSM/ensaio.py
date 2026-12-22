"""Trilha principal. Transporte da geometria e execução do dispatcher dos estados de cor."""
from sessao import *
from copy import deepcopy

def avancar(s,rec):
 s.base();s.set(DI,0x16)
 prev=s.r(Z+0x5aa0)
 assert prev==int(rec['estados'][-1],16) and prev!=0x16
 s.bloco(0x43530f,0x43640e)
 prox=s.r(Z+0x5aa0)
 rec['estados'].append(hex(prox))
 return prox

def identificar(s,tag,d):
 s.w(Z+0x1bf0,Z+0x60)
 s.base();s.w(F+8,0x757000);s.w(0x757000,0)
 s.write(IMAGE,tag.tobytes());s.w(G+0x14f8,tag.size,tag.size,IMAGE);s.w(G+0x1518,8*d,8*d,tag.shape[0]);s.w(G+0x1528,d,1)
 s.set(SI,G);s.bloco(0x423da3,0x424877)
 classe=s.r(0x757000)
 s.base();s.set(SI,Z+0x1950);s.w(Z+0x1950+0x2a0,s.r(Z+0x1bf0));s.w(s.get(SP)+4,classe)
 s.bloco(0x431448,0x43147d)
 ok=s.read(G+0x46d,1)==b'\x01' and s.read(Z+0x508,1)==b'\x01'
 return dict(classe=classe,versao=s.r(G+0x4f4),IT8=s.string(G+0x4fc).decode('latin1'),Lab=s.dd(G+0x560,6).tolist(),limiar=s.r(G+0x1678),ok=ok)

def cadeia(args,modelo="srgb"):
 gr,g,delta,prev,via,ultimo=args
 curva,canal,d,ini,pdf,branco,invertida=modelo,"A",424,ultimo,PDF,"FA02",False
 motor.dpi=d
 t=Transporte()
 tag=projetar_luz(pdf,200,g,1,prev,curva)(1)
 s=Memoria();s.u.mem_map(0x2f00000,0x1300000);s.abrir()
 pgs,tam=pagina(38,0)
 c1=s.r(s.dev+0x1c8);s.write(c1,pgs[0xc1])
 assert int.from_bytes(pgs[0xc3][8:12],'big')==424 and tam==4096
 reg=identificar(s,tag,200)
 assert (s.call(0x42f690,ecx=s.dev),s.read(c1+3,1)[0])==(3,112)
 rec=dict(janela_marcador=t.idwin,via=via,anterior=prev,transporte=t.log,sha256=sha(pdf.read_bytes()),ppi_marcador=200,C1_3=112,grupo=gr,geometria=g,ajuste=delta,canal=canal,curva=curva,tag=sha(tag.tobytes()),identificacao=reg,modos=[],status='identificacao')
 if not reg['ok'] or reg['versao']!=2 or reg['IT8']!='IT8DATA.it8':return rec
 t.herdar(s,ini)
 # Os DX/DY vieram do controlador AVA e da junção x86 dos registros de cadeia11.
 rec.update(ppi=d,contador=ini,pdf=pdf.name,branco=branco,matriz_apos=invertida)
 capturar=projetar_luz(pdf,d,g,0,delta,curva)
 seq=iter([(ini+i)%10 for i in range(1,5)])
 s.base();s.bloco(0x4355c0,0x4355f3);s.bloco(0x435cb3,0x435cc2);rec["C1_44"]=s.read(c1+0x44,1)[0]
 s.base();s.set(BP,Z);s.bloco(0x43fe40,0x440185);rec['nativo']=nativo.ler(s,G)
 assert s.get(AX)==G and s.read(Z+0x508,1)==b'\x01'
 s.call(0x40a0a0,G+0x4fc,1);assert s.string(o+0xcb80)==b'IT8DATA.it8'
 s.base();s.bloco(0x436539,0x436570);assert s.r(Z+0x5aa0)==0x1b;rec['estados']=['0x1b']
 for k in (1,2):
  assert avancar(s,rec)==[0x1c,0x1e][k-1]
  w=s.branco(k)
  contador=next(seq)
  assert t.capturar(s,k,w,contador).tolist()==np.diag([256]*3).tolist()
  a=capturar(contador,ganho=(w,) if branco=="FA02" else (w/255 if branco else 1))
  h=s.ler(k,a)
  if h is None:rec.update(status='localizacao'+str(k));return rec
  assert avancar(s,rec)==[0x1d,0x1f][k-1]
  rc,pc,ok=wizard(s,k,True)
  row=dict(carta=sha(a.tobytes()),y=1200+contador,k=k,branco1=w,grade1=h,pc1=pc,retorno=rc)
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
  contador=next(seq)
  emitida=t.capturar(s,k,w,contador,q);row["portas"]=emitida.tolist()
  b=capturar(contador,None if invertida else emitida,(w,) if branco=="FA02" else (w/255 if branco else 1))
  if invertida:
   for i in range(0,len(b),200):b[i:i+200]=as8(b[i:i+200].astype(float)@(emitida.astype(float)/256).T)
  row.update(y2=1200+contador,releitura=sha(b.tobytes()))
  assert avancar(s,rec)==[0x13,0x15][k-1]
  h=s.ler(k,b,True)
  if h is None:rec.update(status='releitura'+str(k));return rec
  assert s.npoints==150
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
  rec["final"]=s.terminar(rec["modos"])
  rec['limites_finais']=True
 s.check()
 rec.update(status='ALE' if err else 'passa',erro=err)
 print(gr,curva,rec['status'],rec['estados'],[x.get('ALE') for x in rec['modos']],flush=True)
 return rec

def jobs(via):
 verifica=list(csv.DictReader(open('../comum/kit9/leituras.csv')))
 for n,suf in [('050',''),('100','direto100')]:
  sm=abrir_json(str(OUT/'kit11')+'/'+('pacoteA' if via=='hp' else 'persistido')+suf)
  if via!='hp': onze=abrir_json(str(OUT/'kit11'/'teste11')+suf)
  for lab,st in abrir_json('../comum/kit27/direto'+n).items():
   r=sm[lab]['424'];g=st['final'];d=[r['dx'],r['dy_A'],r['dy_B']]
   assert st['ok'] and r['ok'] and r['entrada']==g
   diag,=[q for q in verifica if q['serie']==n and q['caso']==lab and q['fase']=='final' and q['cenario']=='diagnostico']
   assert json.loads(diag['geometria'])==g and diag['A']==diag['B']==diag['AB']=='OK' and diag['divergencias10']=='0'
   prev=[0,0,0]
   if via!='hp':
    o=onze[lab]['424'];assert o['ok']
    prev=[o['dx'],o['dy_A'],o['dy_B']]
   yield n+lab,g,d,prev,via,r['contador']
if __name__=='__main__':
 via=sys.argv[1]
 with ProcessPoolExecutor(4) as pool, open(OUT/(via+'.jsonl'),'w') as f:
  for r in pool.map(cadeia,list(jobs(via))):
   print(json.dumps(r),file=f,flush=True)
   print(r['grupo'],r['status'],flush=True)
