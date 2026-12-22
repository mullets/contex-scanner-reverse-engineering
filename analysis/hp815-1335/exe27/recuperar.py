from pathlib import Path
from dissect.util.compression import lznt1
import mmap,hashlib,zlib,sys
folder=Path(__file__).parent
check={Path(n).name:h for h,n in [l.split() for l in (folder/'hashes.txt').read_text().splitlines()]}
dest=Path('orig');dest.mkdir(exist_ok=True)
with open(sys.argv[1],'rb') as f:
 b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
 assert hashlib.sha256(b).hexdigest()=='914bcb428e55acbf110ac373b2145acda706a16997ed3b0b49519a6faf11e0ac'
 for name,i,size,lz in [('6G_1335.fir',181010721,2164046,0),('ctx_scan_2000.dll',192244428,212992,0),('ohci1394.sys',171947101,37680,0),('1394bus.sys',171971375,40752,1),('CtxScsi.dll',195060110,81920,1),('ctxhp.inf',199455497,9068,1),('sbp2port.sys',220495158,35760,1),('scsiscan.sys',262618591,10576,1),('CamAdjWz.dll',259890381,262144,1)]:
  raw=bytearray()
  while len(raw)<size+5000:
   obj=zlib.decompressobj();raw.extend(obj.decompress(b[i:i+65536]));assert obj.eof
   i+=65536-len(obj.unused_data)+2
  data=raw[:size]
  if lz:
   data=b'';j=0;start=0
   while len(data)<size:
    if data and len(data)%65536==0:
     j=start+((j-start+4095)//4096)*4096
     while raw[j]==14:j+=16
     if raw[j]==15:j+=10
     start=j
    if raw[j+1]>>4 not in [3,11]:break
    z=j+3+(int.from_bytes(raw[j:j+2],'little')&4095)
    data+=lznt1.decompress(bytes(raw[j:z]));j=z
   data=data[:size]
  print(name,len(data),hashlib.sha256(data).hexdigest()==check[name])
  assert hashlib.sha256(data).hexdigest()==check[name]
  path=dest/name
  if path.exists():assert path.read_bytes()==data
  else:path.write_bytes(data)
