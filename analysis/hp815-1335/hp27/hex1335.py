from pathlib import Path
import struct as st,re,hashlib
f=Path('6G_1335.fir').read_bytes()
assert hashlib.sha256(f).hexdigest()=='fd1e4da51df1e4feb5cc7f3f74789775d7a372a633caf4d83da7cfc2a5006d42'
b=bytearray([255])*0x200000
n=0
for l in f.splitlines():
 if not l.startswith(b':'):continue
 r=bytes.fromhex(l[1:].decode());assert sum(r)%256==0 and len(r)==r[0]+5
 n+=1
 if r[3]==4:h=int.from_bytes(r[4:6],'big')<<16
 if r[3]==0:
  p=h+int.from_bytes(r[1:3],'big')-0x20000
  b[p:p+r[0]]=r[4:-1]
print('HEX',n)
Path('1335ff.bin').write_bytes(b)
