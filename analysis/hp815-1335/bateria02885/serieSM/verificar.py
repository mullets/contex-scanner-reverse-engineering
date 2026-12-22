import csv
from pathlib import Path
from collections import Counter
def load(name):
 with Path(__file__).with_name(name).open() as f:return list(csv.DictReader(f))
m=load('marcador.csv')
c=load('cores.csv')
assert len(m)==78 and len({(x['pdf'],x['caso'],x['dx'],x['altura']) for x in m})==78
assert Counter(x['caso'] for x in m)==dict(normal=15,blur=9,zoomB=9,ruido=9,inclinado=9,escala=9,contraste=9,branco=9)
for x in m:
 ok=x['pdf']=='R20' and x['caso'] not in ('contraste','branco')
 if ok:
  assert (x['extrator'],x['assistente'],x['versao'],x['it8'])==('0x424111','0x440185','2','IT8DATA.it8')
  assert [float(x[j]) for j in ['Lw','aw','bw','Lb','ab','bb']]==[95,0,0,21,0,0]
  assert all(x['f'+str(j)]=='1' for j in range(4))
 else:assert (x['extrator'],x['assistente'])==('0x424877','-')
assert len(c)==len(set(x['amostra'] for x in c))==288
assert sum(int(x['fora_gama']) for x in c)==34
assert max(float(x['diferenca_max_RGB']) for x in c)<1e-6
assert max(float(x['diferenca_max_mm']) for x in c)<.001
print('SM 02747. Conferidos 78 casos do marcador e 288 amostras digitais.')
extra=load('refinoSM.csv')
assert len(extra)==36 and len({(x['caso'],x['dx'],x['altura']) for x in extra})==36
assert all((x['extrator'],x['assistente'],x['versao'],x['it8'])==('0x424111','0x440185','2','IT8DATA.it8') for x in extra)
print('SM 02747. Marcador após o ajuste óptico em 36 de 36 janelas.')
