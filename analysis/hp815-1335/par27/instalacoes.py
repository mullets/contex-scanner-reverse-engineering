"""Confere as duas instalações na mesma imagem Ghost HP V8.0. Somente leitura.
Uso: python instalacoes.py cd1.iso cd2.iso
"""
import datetime,hashlib,sys,zlib
from pathlib import Path
discos=[None]+[Path(v) for v in (sys.argv[1:] or ['cd1.iso','cd2.iso'])]
assert len(discos)==3
for num,sha in enumerate(['914bcb428e55acbf110ac373b2145acda706a16997ed3b0b49519a6faf11e0ac','9eed49ac3feab176c956ad479605513fa0e5d652a1a23928897b192c96f97fcd'],1):
 h=hashlib.sha256()
 with discos[num].open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
 assert h.hexdigest()==sha,discos[num]
def block(num,off):
 with discos[num].open('rb') as f:
  f.seek(off);return zlib.decompress(f.read(65536))
def u(b,i,n=4):return int.from_bytes(b[i:i+n],'little')
# Índices da MFT e localizações nos blocos inflados de 32 KiB.
pages={2733:(1867429,13312),2731:(1867429,11264),2798:(1877881,14336),2797:(1877881,13312),2888:(1891108,8192),4716:(2114763,12288),4719:(2114763,15360),4721:(2114763,17408),20451:(3739419,3072),20543:(3748856,31744),20851:(3788001,19456),20850:(3788001,18432),22428:(3940293,28672),22438:(3943395,6144),25224:(4228780,8192),25230:(4228780,14336),25232:(4228780,16384)}
def metadata(b):
 assert b[:4]==b'FILE' and u(b,22,2)&1
 p=u(b,20,2)
 while p<1000 and u(b,p)!=0xffffffff:
  if u(b,p)==48:
   x=p+u(b,p+20,2)
   name=b[x+66:x+66+2*b[x+64]].decode('utf-16le')
   result=(name,u(b,x,6),u(b,x+6,2),u(b,16,2),u(b,x+16,8))
  assert u(b,p+4)>0
  p+=u(b,p+4)
 return result
records={n:metadata(block(1,a)[k:k+1024]) for n,(a,k) in pages.items()}
def path(n):
 name,parent,seq,_,_=records[n]
 if parent==5:return 'C:\\'+name
 assert records[parent][3]==seq
 return path(parent)+'\\'+name
# Conferência dos metadados individuais de cada arquivo com sua entrada na MFT.
for disk,n,off in [(1,4716,259890105),(1,4719,260165830),(1,4721,260274806),(2,25224,88264535),(2,25230,88552542),(2,25232,88661495),(1,20851,645165439)]:
 assert metadata(block(disk,off))==records[n]
 t=datetime.datetime(1601,1,1)+datetime.timedelta(microseconds=records[n][4]//10)
 print(n,path(n),t,'UTC')
# Atalho do menu Iniciar. Estrutura Shell Link com lista de IDs e LinkInfo.
lnk=block(1,645165722)[:1528]
assert u(lnk,0)==76 and u(lnk,20)&3==3
start=78+u(lnk,76,2)
txt=lnk[start+u(lnk,start+16):].split(b'\0',1)[0].decode('ascii')
assert txt==path(25230) and u(lnk,44,8)==records[25230][4]
print('Destino do atalho',txt)
# Chave App Paths, subchave SCANtst6.exe e valor padrão da imagem.
hive=block(2,313430267)+block(2,313436648)
def cell(offset,kind):
 j=offset+4096
 assert hive[j+4:j+4+len(kind)]==kind
 return j+4
def key(offset):
 j=cell(offset,b'nk')
 return hive[j+76:j+76+u(hive,j+72,2)].decode('ascii'),u(hive,j+16),u(hive,j+40)
subkey=hive.index(b'SCANtst6.exe')-80-4096
name,parent,values=key(subkey)
assert name=='SCANtst6.exe' and key(parent)[0]=='App Paths'
for idx in range(2):
 item=cell(u(hive,cell(values,b'')+idx*4),b'vk')
 if u(hive,item+2,2)==0:
  j=cell(u(hive,item+8),b'')
  target=hive[j:j+u(hive,item+4)].decode('utf-16le').rstrip('\0')
  assert target==txt
  print('App Paths',target)
  break
else:raise AssertionError('Valor padrão ausente')
