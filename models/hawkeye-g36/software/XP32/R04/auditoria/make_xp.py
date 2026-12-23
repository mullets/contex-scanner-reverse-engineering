import csv,hashlib,pefile,sys,json
from pathlib import Path
r=Path(sys.argv[1]);out=Path(sys.argv[2]);rows=[]
for d in sorted(r.iterdir()):
 for x in sorted((d/'inner').rglob('*')):
  if not x.is_file():continue
  if x.name.lower() not in ('scantst6.exe','ws.exe','sm.exe','ctxwia.dll','ctx_ldr.dll','cam_ajst.dll','vcredist_x86.exe','delta_e.dll','usbscan.sys','scsiscan.sys','scsimap.sys'):continue
  if 'Port_Drivers' in str(x) and 'Win_XP' not in str(x):continue
  if 'Win_ME' in str(x):continue
  p=pefile.PE(str(x));a=p.OPTIONAL_HEADER
  rows.append(dict(path=str(x.relative_to(r)),machine=hex(p.FILE_HEADER.Machine),pe_magic=hex(a.Magic),subsystem=f'{a.MajorSubsystemVersion}.{a.MinorSubsystemVersion}',xp32_header_eligible=p.FILE_HEADER.Machine==0x14c and a.Magic==0x10b and (a.MajorSubsystemVersion,a.MinorSubsystemVersion)<=(5,1),sha256=hashlib.sha256(x.read_bytes()).hexdigest()))
with (out/'xp_binaries.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
p=next((r/'WIDEsystem363-26795').rglob('Ctx_Inf_(Win_XP)/ctxWIA.inf'))
ini=p.read_text(encoding='latin1')
models=[l.strip() for l in ini.splitlines() if l.strip().lower().startswith(('%shc68a.usb%','%shc68ap.usb%','%shc68a.1394%','%shc68ap.1394%'))]
assert len(models)==4
assert all(any(s.lower() in l.lower() for l in models) for s in ('USB\\Vid_0CEF&Pid_0027','USB\\Vid_0CEF&Pid_0028','SBP2\\Contex__&HC68A___________&CmdSetId104d8','SBP2\\Contex__&HC68A+__________&CmdSetId104d8'))
(out/'xp_inf_evidence.json').write_text(json.dumps(dict(file=str(p.relative_to(r)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),models=models),indent=2))
print('XP header',sum(x['xp32_header_eligible'] for x in rows),'/',len(rows),'INF',len(models))
