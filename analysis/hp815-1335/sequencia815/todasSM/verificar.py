import json,csv
def ler(nome):
 with open(nome) as f:return list(csv.DictReader(f))
a=ler('marcadores.csv');b=ler('cores.csv');c=ler('larguras.csv')
m=json.load(open('coeficientes.json'))
assert (len(a),len(b),len(c),len(m))==(11,15,12,8)
for x in a:
 ok=x['rev']=='24' and x['caso']!='branco'
 assert int(x['ramo_440185'])==ok
 if ok:assert x['versao']=='2' and x['ref']=='IT8DATA.it8'
for x in c:
 ok=x['folha']!='reduzida'
 assert (x['pc']=='0x440d54')==ok and int(x['medias'])==312*ok
 if x['dpi']=='200':assert x['marcador200']=='1'
for x in m:
 rec=x['pc']=='0x4417f8'
 assert rec==(x['modelo']=='60a190' and x['modo']=='sRGB')
 assert rec==(max(abs(z) for row in x['matriz'] for z in row)>2)
for x in b:
 assert x['localizador']=='0x440d54'
 if x['limite20']=='matriz_recusada':
  assert x['pc']=='0x4417f8' and not x['ALE']
 else:
  ok=x['limite20']=='dentro'
  assert ok==(float(x['ALE'])<=20)==(x['modelo']=='linear')
  assert x['pc']=={'NTSC':['0x43f4e9','0x43f516'],'sRGB':['0x43f593','0x43f5e0']}[x['modo']][int(ok)]
print('SM 02747 • 11 identificações e controles, 12 janelas, 8 matrizes, 14 verificações de ALE')
