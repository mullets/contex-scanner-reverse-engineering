from pathlib import Path
import pefile,struct
from versao import *
for name in ['SCANtst6.exe','CamAdjWz.dll']:
 a,b=[pefile.PE(str(Path(d)/name)) for d in ['.','cd2']]
 if name=='SCANtst6.exe':
  assert a.sections[0].get_data()==b.sections[0].get_data()
  for pe,build in [(a,b'Build 02746'),(b,b'Build 02885')]:
   assert pe.FileInfo[0][0].StringTable[0].entries[b'FileVersion']==build
  continue
 l,h=[pe.sections[0].get_data() for pe in [a,b]]
 changes=[i+4096 for i,(x,y) in enumerate(zip(l,h)) if x!=y]
 assert len(l)==len(h) and min(changes)==0x1a46d and max(changes)==0x1a8af
 assert a.get_data(0x1a5b3,3)==bytes.fromhex('8b4500')
 assert b.get_data(0x1a5b5,6)==bytes.fromhex('8d8190010000')
 for pe in [a,b]:
  for r in pe.DIRECTORY_ENTRY_RESOURCE.entries:
   if r.id==6:
    g=next(e for e in r.directory.entries if e.id==0x18a6//16+1)
    t=g.directory.entries[0].data.struct
    buf=pe.get_data(t.OffsetToData,t.Size)
    for i in range(8):
     n=struct.unpack_from('<H',buf)[0]
     val=buf[2:2+n*2].decode('utf-16le')
     if i in (6,7):
      print(hex(0x18a0+i),val)
      assert val==('Camera %c is OK' if i==6 else 'Camera %C needs adjusting')
     buf=buf[2+n*2:]
print('DLL .text',len(changes),hex(min(changes)),hex(max(changes)))
