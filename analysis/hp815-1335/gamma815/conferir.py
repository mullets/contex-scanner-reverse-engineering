"""Conferência dos registros salvos da R24. Requer só a biblioteca padrão de Python 3."""
import csv,sys,subprocess,hashlib,json,math,struct,io
from pathlib import Path
root=Path(__file__).resolve().parent
assert __debug__, 'Execute sem -O'
def rows(n):
 return list(map(json.loads,(root/'gammaR24'/(n+'.jsonl')).read_text().splitlines()))
def js(n):
 return json.loads((root/(n+'.json')).read_text())
def sha(b):
 return hashlib.sha256(b).hexdigest()
def serie():
 for pasta in ('gammaSM','gammaFW','gamma11','gammaCalc'):
  subprocess.run([sys.executable,'-B','verificar.py'],cwd=root/pasta,check=True)
 c=js('gammaR24/c4')
 assert len(c)==38 and {(i['produto'],i['placa']) for i in c}=={(a,b)for a in (38,39)for b in range(19)}
 assert all((i['canal'],i['ppi'],i['bytes'],i['classe'])==(4096,424,12288,3)for i in c)
 p=js('gammaR24/perfil')
 assert p['mm']==[1066.8,600] and p['campos']==288 and p['424']['maximo']==1
 assert sha(next((root/'gammaR24').glob('*.pdf')).read_bytes())==p['arquivo']
 h=js('gammaR24/grafica')
 assert h['campos']==288 and h['original']['diferentes']==286 and h['incorporado']['diferentes']==h['ambos_srgb']['diferentes']==0
 ret=js('gammaFW/retorno')
 assert [(z['produto'],int(z['modo'])) for z in ret]==[(38,1),(38,2),(39,1),(39,2)]
 for z in ret:
  assert z['WB0107']==struct.pack('>9h',*z['Q']).hex()
  assert list(map(int,z['matriz'].split()))==[int(z['Q'][3*r+s]+.5)for s in range(3)for r in range(3)]
 return ret
def validar(v):
 tag=v['identificacao']
 assert tag['ok'] and tag['IT8']=='IT8DATA.it8' and tag['versao']==2 and tag['classe']==2
 assert v['ppi_marcador']==200 and v['C1_44']==3 and v['nativo']['geracao']==6
 for k in v['grupo']:
  nome=k[:3]
  a=js('gamma11/pacoteA'+('' if nome=='050' else 'direto100'))[k[3:]][str(v['ppi'])]
  assert a['ok'] and v['geometria']==a['entrada']==js('cadeia27/direto'+nome)[k[3:]]['final']
  assert [a['dx'],a['dy_A'],a['dy_B']]==v['ajuste']
 assert [m['k']for m in v['modos']]==[1,2]
 for m in v['modos']:
  k=m['k']
  assert m['branco1']==[255,276][k-1] and m['retorno']==1
  assert m['y']==1200+(k+v['contador'])%10
  if 'Q' not in m:
   assert k==2 and v['modos'][0]['ALE']>20 and 'ALE' not in m
   continue
  assert m['branco2']==[254,276][k-1] and m['pontos']==150
  assert m['y2']==1200+(k+2+v['contador'])%10
  assert m['Q']==[[max(-512,min(511,math.trunc(x*256+.5)))for x in l]for l in m['M']]
  if 'firmware' in m:
   f=m['firmware']
   assert f['branco']==(214*m['branco2']+127)//255
   assert f['lut_1024']==(185 if v.get('caso')=='fixa22' else 127)
   w=[[int(x+.5)for x in l]for l in m['Q']]
   t=list(map(list,zip(*w)))
   assert list(map(int,f['matriz'].split()))==sum(t,[])
   assert m.get('portas',m.get('usada'))==(t if v.get('caso')=='transposta' else w)
  assert all(len(m[x])==64 for x in ('grade1','grade2','carta','releitura'))
  assert m['erro']==int(m['ALE']>20)
 passed=all(0<=m.get('ALE',21)<=20 for m in v['modos'])
 assert v['erro']==int(not passed) and v['status']==('passa' if passed else 'ALE')
 assert v.get('limites_finais',False)==passed
 assert v['estados']==['0x1b','0x1c','0x1d','0x1e','0x1f','0x12','0x13']+([] if v['modos'][0]['erro'] else ['0x14','0x15'])+['0x16']
def gerar():
 ret=serie()
 p=rows('portas')
 assert len(p)==20 and len(rows('acoplada'))==12 and len(rows('variar'))==8
 for v,b in zip(p,rows('acoplada')+rows('variar')):
  assert all(v[k]==b[k]for k in ('grupo','ppi','pdf','branco','tag','geometria','ajuste','curva','contador','matriz_apos'))
  assert v['branco']=='FA02' and v['ppi']==424
  for m,a in zip(v['modos'],b['modos']):
   assert m['grade1']==a['grade1'] and m['M']==a['M'] and m.get('Q')==a.get('Q')
 for i in [0,6]:
  dados=p[i:i+6]
  assert all(('_sRGB' in v['pdf'])==bool(i) for v in dados)
  assert sorted(sum([v['grupo'] for v in dados],[]))==sorted(n+l for n in ('050','100') for l in ('pp','pn','np','nn'))
  assert all(v['status']=='passa' and v['curva']=='srgb' for v in dados)
  for m in [0,1]:
   assert all(sum(v['modos'][m]['Q'],[])==ret[m]['Q']==ret[m+2]['Q']for v in dados)
   a=[v['modos'][m]['ALE']for v in dados]
   print(dados[0]['pdf'],m+1,min(a),max(a))
 assert [v['status'] for v in p[12:]]==['ALE','ALE']+['passa']*6
 assert len(rows('sensibilidade'))==4
 f=io.StringIO()
 writer=csv.writer(f,delimiter=';',lineterminator='\n')
 writer.writerow(['Serie','Arquivo','Estados de origem','Carta ppi','Modelo','Ajuste de branco','Matriz apos LUT','Contador inicial','ALE NTSC','ALE sRGB','Resultado','Erro'])
 n=0
 for l in ('portas','sensibilidade','acoplada','variar','principal','controle'):
  for v in rows(l):
   validar(v)
   ale=[('%.6f'%m['ALE']).replace('.',',') if 'ALE' in m else '' for m in v['modos']]
   writer.writerow([l,v['pdf'],' + '.join(v['grupo']),v['ppi'],v.get('caso',v['curva']),{False:'fixo',True:'proporcional','FA02':'FA02'}[v['branco']],int(v['matriz_apos']),v['contador'],*ale,v['status'],v['erro']])
   n+=1
 assert n==64
 return f.getvalue().encode('utf-8-sig')
if __name__=='__main__':
 if sys.argv[1:]==['--gerar']:
  (root/'resultados.csv').write_bytes(gerar())
 else:
  for line in (root/'SHA256SUMS').read_text().splitlines():
   digest,nome=line.split('  ',1)
   assert sha((root/nome).read_bytes())==digest,nome
  assert (root/'resultados.csv').read_bytes()==gerar()
  print('Integridade, sequências, coeficientes e 64 registros de cor conferidos. Sem comunicação física.')
