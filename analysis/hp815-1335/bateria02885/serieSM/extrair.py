from pathlib import Path
from dissect.util.compression import lznt1
import mmap,sys,zlib,hashlib,pefile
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
if __name__=='__main__':
 with open(sys.argv[1] if len(sys.argv)>1 else '../cd1.iso','rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as b:
  assert hashlib.sha256(b).hexdigest()=='914bcb428e55acbf110ac373b2145acda706a16997ed3b0b49519a6faf11e0ac'
  for filename,metadata,offset,size,sha in [('SM.exe',202700375,202700684,487424,'ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'),('it8data.it8',673355663,673355927,20231,'d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e')]:
   m=zlib.decompress(b[metadata:metadata+65536])
   assert m[:4]==b'FILE' and filename.encode('utf-16le') in m
   data=extract(b,offset,size)
   assert hashlib.sha256(data).hexdigest()==sha
   if filename.endswith('exe'):
    ver=pefile.PE(data=data).FileInfo[0][0].StringTable[0].entries
    assert (ver[b'FileVersion'],ver[b'ProductVersion'])==(b'Build 02747',b'1.1')
   else:
    assert len(data.split(b'BEGIN_DATA\r\n')[1].split(b'END_DATA')[0].splitlines())==288
   path=Path(filename)
   if path.exists():assert path.read_bytes()==data
   else:path.write_bytes(data)
   print(filename,sha)
