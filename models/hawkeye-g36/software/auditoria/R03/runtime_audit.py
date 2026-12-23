"""Inventory the app runtimes and nested SM MSI CAB without running executables."""
import json,sys,hashlib,struct,re
from pathlib import Path
import pefile
from cabarchive import CabArchive
root=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=[];nested=[]
for d in ['SCANtest793-33937','SCANtest796-44461','ScannerMaintenance21-3185','WIDEsystem363-26795']:
 for f in (root/d/'inner').rglob('*'):
  if f.name not in ('SCANtst6.exe','Cam_Ajst.dll','SM.exe','WS.exe','vcredist_x86.exe'):continue
  p=pefile.PE(str(f));b=f.read_bytes()
  manifests=[m.group(0).decode('ascii') for m in re.finditer(rb'Microsoft.VC[0-9]+\.(?:CRT|MFC)" version="[^"]+"',b)]
  rows.append(dict(package=d,path=str(f.relative_to(root/d)),machine=hex(p.FILE_HEADER.Machine),sha256=hashlib.sha256(b).hexdigest(),imports=[i.dll.decode() for i in p.DIRECTORY_ENTRY_IMPORT],manifests=manifests))
p=next((root/'ScannerMaintenance21-3185').rglob('*.msi'));b=p.read_bytes();i=b.find(b'MSCF');n=struct.unpack_from('<I',b,i+8)[0];c=CabArchive(b[i:i+n])
for name,entry in c.items():
 pe=pefile.PE(data=entry.buf);v=pe.VS_FIXEDFILEINFO[0];nested.append(dict(name=name,size=len(entry.buf),machine=hex(pe.FILE_HEADER.Machine),version='.'.join(map(str,[v.FileVersionMS>>16,v.FileVersionMS&65535,v.FileVersionLS>>16,v.FileVersionLS&65535])),sha256=hashlib.sha256(entry.buf).hexdigest()))
out.write_text(json.dumps({'binaries':rows,'SM_nested_cab':{'position':i,'size':n,'entries':nested}},indent=2));print('binaries',len(rows),'nested DLLs',len(nested))
