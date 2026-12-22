from launch import dll,exports
from pathlib import Path
import hashlib
for row in Path('estados27/hashes.txt').read_text().splitlines():
 h,n=row.split()
 assert hashlib.sha256(Path(n).read_bytes()).hexdigest()==h,n
cfg=Path('SCANtst6.ini').read_text(encoding='latin1').split('[hp 815mfp]')[1].split('[')[0]
assert 'CamAdjWz.dll' in cfg and 'G6C2W42_OpticalAdjustpattern.CON' in cfg
names={}
for t in dll.DIRECTORY_ENTRY_RESOURCE.entries:
 if t.id!=6:continue
 for e in t.directory.entries:
  if e.id not in (388,395):continue
  for l in e.directory.entries:
   d=l.data.struct;b=dll.get_data(d.OffsetToData,d.Size)
   for i in range(16):
    n=int.from_bytes(b[:2],'little')*2
    names[(e.id-1)*16+i]=b[2:2+n].decode('utf-16le');b=b[2+n:]
assert names[0x1838]=='27.' and names[0x183b]=='Camera Adjustment Wizard'
print(cfg,names[0x1838],names[0x183b],exports)
import struct
assert names[0x18a6]=='Camera %c is OK' and names[0x18a7]=='Camera %C needs adjusting'
assert dll.get_data(0x34838,32).split(b'\0')[0]==b'if( m_dSWU[0] < 0.0 )'
assert [struct.unpack('<d',dll.get_data(p,8))[0] for p in [0x2fec0,0x2f880,0x2fee0]]==[25.4,0.85,1.1]
for name in ['G6C2W42_OpticalAdjustpattern.CON','SCANdump-1523.con','SCANdump-1527.con']:
 b=Path(name).read_bytes().split(b'[Oscilloscope]',1)[1][:460]
 print(name,[s.strip() for s in b.splitlines() if s.startswith((b'ScannerName=',b'FirmwareBuild=',b'CameraAPix=',b'CameraBPix='))])
