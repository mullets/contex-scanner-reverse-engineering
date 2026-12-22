"""Conferência das leituras salvas, sem depender da DLL ou dos PDFs."""
from pathlib import Path
import csv,hashlib,json,itertools
if not __debug__:raise RuntimeError('Executar sem -O')
base=Path(__file__).resolve().parent
def ler(nome):
 with (base/nome).open(encoding='utf8') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
entradas=json.loads((base/'entradas.json').read_text())
assert entradas['Cam_Ajst.dll']=='cf27f0d4f5fde6a22b572c7d7557702ffe8f3842292195fb541e76d09d915dc5'
for nome,h in entradas.items():
 arq=base.parent/('kit27' if nome.endswith('json') else 'kit')/nome
 if nome.endswith('dll'):arq=base/'orig02885'/nome
 if arq.is_file():assert sha(arq)==h,nome
def conferir_foco(r):
 for k,v,lim in [('A','focoA',.70),('B','focoB',.70),('AB','transicao',.80)]:
  assert r[k]==('OK' if float(r[v])>=lim-.005 else 'Failed')
 assert len(bytes.fromhex(r['sha256_9']))==32
series=['050','100']
pares=['pp','pn','np','nn']
estados={}
for ser in series:
 p=base.parent/'kit27'/f'direto{ser}.json'
 if p.exists():estados[ser]=json.loads(p.read_text())
l=ler('leituras.csv')
assert len(l)==34
result={}
for r in l:
 s,c,f,cond=[r[k] for k in ['serie','caso','fase','cenario']]
 assert r['ordenadas10']=='21360' and r['divergencias10']=='0'
 assert len(bytes.fromhex(r['sha256_10']))==32
 veredito=(r['A'],r['B'],r['AB'])
 if s=='controle':
  assert cond in ('uniforme','nulo') and r['retorno9']=='0' and veredito==('sem_medida',)*3
  assert r['bordasA10']==r['bordasB10']=='0'
  assert r['sha256_9']==r['sha256_10']==hashlib.sha256(bytes([162 if cond=='uniforme' else 0])*21360).hexdigest()
  continue
 assert (s,c,f,cond) not in result
 result[s,c,f,cond]=r
 geo=json.loads(r['geometria'])
 if s in estados:assert geo==estados[s][c][f] and estados[s][c]['ok']
 assert len(geo)==2 and all(len(cam)==5 for cam in geo)
 assert r['retorno9']=='1'
 conferir_foco(r)
 if cond=='diagnostico':
  assert veredito==(('Failed','Failed','OK') if (s,f)==('100','inicial') else ('OK',)*3)
  if f=='final':assert min(int(r[k]) for k in ['bordasA10','bordasB10'])>=2789
 else:
  assert f=='final' and cond in ['desfoque_B','emenda']
  assert veredito==('OK','Failed','Failed')
  assert r['geometria']==result[s,c,f,'diagnostico']['geometria']
assert set(result)=={(s,c,f,cond) for s,c in itertools.product(series,pares) for f,cond in [('inicial','diagnostico'),('final','diagnostico'),('final','desfoque_B'),('final','emenda')]}
assert [r['cenario'] for r in l[-2:]]==['uniforme','nulo']
m=ler('margem9.csv')
assert [(r['caso'],float(r['sigma_A'])) for r in m]==list(itertools.product(['pp','pn'],[.05,.058,.059,.06,.061,.062,.065]))
for r in m:
 conferir_foco(r)
 b=float(r['sigma_A'])
 assert r['A']==r['B']=='OK'
 assert r['AB']==('OK' if b<=.06 else 'Failed')
 if b==.06:
  d=result['100',r['caso'],'final','diagnostico']
  assert all(r[k]==d[k] for k in r.keys()-{'sigma_A'})
  assert abs(float(r['transicao'])-.8)<1e-10
 if b==.061:assert round(float(r['transicao']),4)==.7714
print('Teste 9 • 4/8 antes, 8/8 depois, 16 falhas provocadas, 2 sem medida. Teste 10 • 726240 ordenadas, zero diferenças. Margem • 14 controles.')
print('Séries cotejadas com os JSONs externos do teste 27',sorted(estados))
