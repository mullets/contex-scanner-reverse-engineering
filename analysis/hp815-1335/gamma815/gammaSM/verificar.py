"""Auditoria independente dos registros. Não executa firmware ou SM."""
import csv,hashlib,struct
from pathlib import Path

def dados(nome):
 with Path(__file__).with_name(nome+'.csv').open(encoding='utf8',newline='') as f:
  return list(csv.DictReader(f))
def ints(r,*keys):
 return tuple(int(r[k]) for k in keys)
def sha(b):
 return hashlib.sha256(b).hexdigest()

def conferir():
 perf=dados('perfis')
 assert len(perf)==38 and {ints(p,'produto','placa') for p in perf}=={(i,j) for i in (38,39) for j in range(19)}
 assert {ints(p,'janela','classe','dpi','canal') for p in perf}=={(79,3,424,4096)}
 v=dados('variacao')
 assert [ints(r,'controle','chamada','y') for r in v]==[(ctrl,i,1200+(0 if ctrl else i%10)) for ctrl in (0,1) for i in range(1,13)]
 c=dados('capturas')
 assert len(c)==16
 assert [ints(r,'produto','placa','hw','controle','ordem') for r in c]==[(*t,i) for t in ((38,0,3,0),(39,18,3,0),(38,0,1,0),(38,0,3,1)) for i in range(1,5)]
 for r in c:
  h,ctrl,i=ints(r,'hw','controle','ordem')
  g=2.2 if ctrl and i==1 else 1.0
  assert float(r['gamma'])==g and int(r['A81'])==int(g!=1)
  assert r['rotina']==('0x440b50' if i<=2 else '0x43ef70') and int(r['modo'])==1+(i-1)%2
  tab=bytes(k//16 if g==1 else int(255*(k/4095)**(1/g)) for k in range(4096))
  assert sha(tab)==r['canal_sha256'] and sha(tab*3)==r['SEND03_sha256'] and int(r['bytes'])==12288
  assert bytes.fromhex(r['FA02'])==struct.pack('<I',(255,276,254,276)[i-1])*3+bytes(12)
  assert bytes.fromhex(r['WB0107'])==(b'' if i<=2 else struct.pack('<9H',1,0,0,0,1,0,0,0,1))
  w=bytes.fromhex(r['janela'])
  assert len(w)==79 and w[:10]==bytes(7)+bytes([71,0,0])
  assert struct.unpack_from('>HHIIII',w,10)==ints(r,'dpi_x','dpi_y','x','y','largura','altura')==(424,424,3960,1200+i,9600,8400)
  assert tuple(w[33:35])==ints(r,'composicao','bits')==(5,24)
  assert w[68]==(25 if h==3 else 100) and r['scan']=='00'
  assert w[:21]+w[22:68]+w[69:]==bytes.fromhex(c[0]['janela'])[:21]+bytes.fromhex(c[0]['janela'])[22:68]+bytes.fromhex(c[0]['janela'])[69:]
 print('OK • 38 perfis, 16 capturas até SCAN, 24 origens Y. Nenhum pixel adquirido.')
if __name__=='__main__':conferir()
