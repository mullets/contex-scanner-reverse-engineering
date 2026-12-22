from launch import dll,exports
from pathlib import Path
import hashlib
for row in Path('exe27/hashes.txt').read_text().splitlines():
 h,n=row.split()
 assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h,n
cfg=Path('SCANtst6.ini').read_text(encoding='latin1').split('[hp 815mfp]')[1].split('[')[0]
assert 'CamAdjWz.dll' in cfg and 'G6C2W42_OpticalAdjustpattern.CON' in cfg
names={}
for t in dll.DIRECTORY_ENTRY_RESOURCE.entries:
 if t.id!=6:continue
 for e in t.directory.entries:
  if e.id!=388:continue
  for l in e.directory.entries:
   d=l.data.struct;b=dll.get_data(d.OffsetToData,d.Size)
   for i in range(16):
    n=int.from_bytes(b[:2],'little')*2
    names[(e.id-1)*16+i]=b[2:2+n].decode('utf-16le');b=b[2+n:]
assert names[0x1838]=='27.' and names[0x183b]=='Camera Adjustment Wizard'
print(cfg,names[0x1838],names[0x183b],exports)
