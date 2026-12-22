"""Verifica as pastas das duas builds HP V8.0 e o destino do atalho. Sem montar os discos.
Uso: python pairing.py cd1.iso cd2.iso
"""
from pathlib import Path
import hashlib, zlib, sys
from struct import unpack_from
hashes=['914bcb428e55acbf110ac373b2145acda706a16997ed3b0b49519a6faf11e0ac',
        '9eed49ac3feab176c956ad479605513fa0e5d652a1a23928897b192c96f97fcd']
# CD, bloco de identificação Ghost, bloco de registro FILE do NTFS
offsets=[(1, 259890067, 259890105), (1, 619894682, 619894720), (1, 631759741, 631759779), (1, 178853017, 178853055), (1, 260165792, 260165830), (1, 698932003, 698932041), (1, 698568626, 698568664), (1, 327318316, 327318354), (1, 181010436, 181010474), (1, 199345272, 199345310), (1, 645165401, 645165439), (1, 645164946, 645164984), (1, 176490570, 176490608), (1, 176489746, 176489784), (1, 173593146, 173593184), (1, 173590809, 173590847), (2, 88264497, 88264535), (2, 88552504, 88552542), (2, 179257197, 179257235), (2, 177262756, 177262794)]
def block(f,offset):
 f.seek(offset)
 return zlib.decompress(f.read(8192))
def entry(f,header,record):
 h=block(f,header)
 b=block(f,record)
 assert h[:2]==bytes([14,4]) and b[:4]==b'FILE' and len(b)==1024
 key=(int.from_bytes(h[7:11],'little'),unpack_from('<H',b,16)[0])
 t=unpack_from('<H',b,20)[0]
 while t<1016:
  tag,n=unpack_from('<II',b,t)
  if tag==0xffffffff:break
  assert n>=24
  if tag==0x30:
   v=t+unpack_from('<H',b,t+20)[0]
   parent=(int.from_bytes(b[v:v+6],'little'),unpack_from('<H',b,v+6)[0])
   name=b[v+66:v+66+2*b[v+64]].decode('utf-16le')
  t+=n
 return key,parent,name
def check(paths):
 assert len(paths)==2
 nodes={}
 for number,path in enumerate(paths,1):
  with Path(path).open('rb') as f:
   assert hashlib.file_digest(f,'sha256').hexdigest()==hashes[number-1]
   for disc,header,record in offsets:
    if disc!=number:continue
    key,parent,name=entry(f,header,record)
    nodes[key]=parent,name
   if number==1:link=block(f,645165722)
 for key,(parent,name) in nodes.items():
  if not name.lower().endswith(('.exe','.dll','.fir','.lnk')):continue
  while parent[0]!=5:
   parent,d=nodes[parent]
   name=d+'/'+name
  print(key[0],name)
  if key[0]==25230:
   target='C:\\'+name.replace('/','\\')
   assert all(target.encode(enc) in link for enc in ('ascii','utf-16le'))
 print('SCANtest6.lnk ->',target)
if __name__=='__main__':check(sys.argv[1:] or ['cd1.iso','cd2.iso'])
