"""Recalcula as razões e confronta a matriz nativa com o controle linear."""
from pathlib import Path
import math,csv,json
def ler(p):
 return json.loads(Path(p+'.json').read_text())
rampa,seq=ler('rampa'),ler('sequencia')
assert len(rampa)==6 and len(seq)==4
assert [(i['k'],i['fase'],i['seletor'],i['base']) for i in seq]==[
 (1,'matriz','0xf','0x4577b0'),(2,'matriz','0x19','0x4577f8'),
 (1,'conferencia','0xf','0x4577b0'),(2,'conferencia','0xf','0x4577b0')]
for i in rampa+seq:
 assert i['contagem']['0x449650']==i['contagem']['0x4492d0']==i['contagem']['0x449550']==108
 assert i['erro_xyz']<1e-10 and i['erro_lab']<1e-9
 assert i['branco']==[.9642,1.,.8249] and abs(i['ganho']-[214.,232.][i['k']-1]/65025)<1e-16
 for p,exp,n in i['potencias']:
  assert n>0 and exp in (.3333333333,.6666666667)
with open('rampa.csv',newline='') as f:rows=list(csv.DictReader(f))
assert len(rows)==648
for k in (1,2):
 a=[r for r in rows if int(r['modo'])==k]
 assert len(a)==324
 for t,r in enumerate(a):
  assert t==int(r['indice'])
  if t<256:assert all(float(r[c])==t for c in 'RGB')
 y=[float(r['Y'])/float(a[255]['Y']) for r in a[:256]]
 x=[v/255 for v in range(256)]
 srgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in x]
 assert max(abs(i-j) for i,j in zip(x,y))<1e-12
 print('modo',k,'Y128/Y255',y[128],'RMSE contra inversa sRGB',math.sqrt(sum((i-j)**2 for i,j in zip(y,srgb))/256))
with open('referencia.csv',newline='') as f:rs=list(csv.DictReader(f))
assert [i['entrada'] for i in rs]==['direto','potencia_2.2','sRGB_inversa']
for c in ('rmse_Y_corpo_pdf','rmse_XYZ_corpo_pdf','rmse_XYZ_apos_ganho'):
 a,b,d=[float(r[c]) for r in rs]
 assert a>b>d>0
 print(c,a,b,d)
