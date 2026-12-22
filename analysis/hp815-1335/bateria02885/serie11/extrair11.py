import hashlib,mmap,sys,zlib
from pathlib import Path
from dissect.util.compression import lznt1
def extract(b,i,size):
 raw=bytearray()
 while len(raw)<size+5000:
  obj=zlib.decompressobj()
  raw.extend(obj.decompress(b[i:i+65536]))
  if not obj.eof:raise ValueError(i)
  i+=65536-len(obj.unused_data)+2
 data=bytearray()
 j=start=0
 while len(data)<size:
  if data and len(data)%65536==0:
   j=start+((j-start+4095)//4096)*4096
   while raw[j]==14:j+=16
   if raw[j]==15:j+=10
   start=j
  if raw[j+1]>>4 not in [3,11]:raise ValueError(j)
  z=j+3+(int.from_bytes(raw[j:j+2],'little')&4095)
  data.extend(lznt1.decompress(bytes(raw[j:z])))
  j=z
 return bytes(data[:size])
with open(sys.argv[1],'rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
 assert hashlib.sha256(b).hexdigest()=='9eed49ac3feab176c956ad479605513fa0e5d652a1a23928897b192c96f97fcd'
 m=zlib.decompress(b[87304367:87304582])
 assert m[:4]==b'FILE' and m[234:254].decode('utf-16le')=='Stitch.dll'
 assert int.from_bytes(m[168:174],'little')==22438
 v=extract(b,87304630,172032)
 assert hashlib.sha256(v).hexdigest()=='cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d'
 p=Path('Stitch.dll')
 if p.exists():assert p.read_bytes()==v
 else:
  with p.open('xb') as h:h.write(v)
 print(p,len(v),hashlib.sha256(v).hexdigest())
