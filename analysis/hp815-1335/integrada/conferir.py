"""Reproduz os totais e a ligação entre etapas só com a biblioteca padrão."""
from pathlib import Path
import csv,hashlib,io,json,os,sys,subprocess
base=Path(__file__).resolve().parent
os.chdir(base)
if not __debug__:raise SystemExit('Ative as asserções.')
if '--csv' not in sys.argv:
 for line in Path('SHA256SUMS').read_text().splitlines():
  h,name=line.split('  ',1)
  assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==h,name
for pasta,script in [('cadeia27','conferir.py'),('cadeia11','verificar.py')]:
 subprocess.run([sys.executable,'-B',script],cwd=pasta,check=True)
def arquivo(nome):return json.loads(Path(nome+'.json').read_text())
def lista(nome):return [json.loads(x) for x in Path('cadeiaSM/'+nome+'.jsonl').read_text().splitlines()]
def cmp(r):return {k:v for k,v in r.items() if k not in ('C1_3','C1_44','limites_finais')}
c1=arquivo("cadeiaC1/c1")
assert [r["indice"] for r in c1]==[38,39]
assert all((r["campos"]["0x03"],r["campos"]["0x44"],r["campos"]["0x08"],r["sm_42f690"],r["sm_42f6d0"])==(112,3,1,3,1)for r in c1)
fw=lista('firmware');mini=lista('integrada')
assert len(fw)==len(mini)==14
assert list(map(cmp,fw))==list(map(cmp,mini))
isolados=lista('sequencia');duplos=lista('dupla')
assert len(isolados)==80 and len(duplos)==8
assert all(r['marcador']['versao']==2 for r in isolados)
assert {x for r in isolados if r['status']=='localizacao1' for x in r['grupo']}=={'120ppantes','120pnantes'}
assert all((r['status']=='passa')==(r['curva']=='linear') for r in duplos)
for linha in csv.DictReader(open('cadeiaSM/capacidade.csv')):
 n=int(linha['tamanho_C1_3']);cap=int(linha['C1_44'])
 assert bool(int(linha['retorno_41DCA0']))==(n>=61 and cap>=2)
lookup={}
for i,r in enumerate(fw,1):
 assert r['C1_3']==112 and r['C1_44']==3 and mini[i-1]['C1_44']==2
 ident=r['identificacao']
 assert ident['ok'] and ident['classe']==ident['versao']==2 and ident['IT8']=='IT8DATA.it8'
 assert ident['Lab']==[95,0,0,21,0,0] and r['nativo']['convertido']
 curva=r['curva'];nt,sr=r['modos'];est=r['estados']
 assert nt['k']==1 and sr['k']==2 and nt['grade1']==sr['grade1']
 for m in (nt,sr):
  if 'ALE' in m:
   assert m['pontos']==150 and m['erro']==int(m['ALE']>20)
   assert m['Q']==[[max(-512,min(511,int(x*256+.5)))for x in row]for row in m['M']]
   assert m['pc2']=={(1,0):'0x43f516',(1,1):'0x43f4e9',(2,0):'0x43f5e0',(2,1):'0x43f593'}[(m['k'],m['erro'])]
 head=['0x1b','0x1c','0x1d','0x1e','0x1f']
 if curva=='linear':
  assert est==head+['0x12','0x13','0x14','0x15','0x16']
  assert nt['ALE']<=20 and sr['ALE']<=20 and not r['erro'] and r['limites_finais']
 elif curva=='60a190':
  assert est==head+['0x16'] and r['erro'] and sr['M'][0][0]>2
  assert sr['pc1']=='0x4417f8' and 'ALE' not in nt and 'ALE' not in sr
 else:
  assert est==head+['0x12','0x13','0x16'] and r['erro'] and nt['ALE']>20 and 'ALE' not in sr
 for caso in r['grupo']:
  assert (caso,curva) not in lookup
  lookup[caso,curva]=(i,r)
buf=io.StringIO()
w=csv.writer(buf,delimiter=';',lineterminator='\n')
w.writerow('partida par resposta teste27 marcador vertical_px juncao_px X_B Y_A Y_B ALE_NTSC ALE_sRGB resultado linha_firmware'.split())
def fmt(v):return '' if v is None else str(round(v,6)).replace('.',',')
def ale(v):return fmt(v.get('ALE'))
for grupo in ['050','100','120','rec']:
 pares=arquivo('cadeia27/'+('estados' if grupo=='rec' else 'direto'+grupo))
 for par,orig in pares.items():
  if grupo=='120':
   assert not orig['ok']
   w.writerow([grupo,par,'','parou na etapa 13']+['']*8+['interrompido',''])
   continue
  assert orig['ok']
  sufixo='direto100' if grupo=='100' else ''
  sm=arquivo('cadeia11/pacoteA'+sufixo)[par]['200']
  ctrl=arquivo('cadeia11/avasmA'+sufixo)[par]['200']
  assert all(sm[key]==ctrl[key] for key in ['ok','entrada','dx','dy_A','dy_B'])
  assert sm['ok'] and sm['ava']['ok'] and sm['entrada']==orig['final']
  v=sm['ava']['medidas'][-1][-1];h=sm['residuo']
  assert abs(v)<=.2 and abs(h)<=.75
  ajuste=[sm['dx'],sm['dy_A'],sm['dy_B']]
  for cur in ['rgb','linear']+(['40a230','60a190'] if par=='pp' and grupo!='100' else []):
   i,r=lookup[grupo+par,cur]
   assert r['geometria']==orig['final'] and r['ajuste']==ajuste
   nt,sr=r['modos']
   if grupo!='rec':
    antes=next(z for z in isolados if grupo+par+'antes' in z['grupo'] and z['modo']=='NTSC' and z['curva']==cur)
    assert antes['geometria']==orig['inicial']
    if 'ALE' in nt:assert abs(antes['ALE']-nt['ALE'])<1e-10
   w.writerow([grupo,par,cur,'OK','V2',fmt(v),fmt(h),*map(fmt,ajuste),ale(nt),ale(sr),{'matriz':'matriz sRGB recusada','passa':'passou na simulação','ALE':'erro NTSC'}[r['status']],i])
assert len(lookup)==28
if '--csv' in sys.argv:Path('resultados.csv').write_bytes(buf.getvalue().encode('utf-8-sig'))
else:assert Path('resultados.csv').read_bytes()==buf.getvalue().encode('utf-8-sig')
for cur in ['rgb','linear','40a230','60a190']:
 rr=[r for r in fw if r['curva']==cur]
 print(cur, len(rr),'estados distintos, ALE por modo',sorted(set(tuple(m.get('ALE') for m in r['modos'])for r in rr)))
print('Conferência concluída.')
