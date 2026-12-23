"""Read-only static audit. Usage: python audit.py EXTRACTED_ROOT KIT_ROOT OUTPUT_DIR
EXTRACTED_ROOT contains folders named like original installers, with inner/ extracted via unshield.
Requires pymupdf and pefile. No execution of Windows binaries."""
from pathlib import Path
import sys, re, configparser, hashlib, json, csv, zipfile
import fitz, pefile
r,k,o=map(Path,sys.argv[1:4]);o.mkdir(exist_ok=True,parents=True)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]; profiles=[]; aliases=[]; pefail=[]
for ver in ('SCANtest793-33937','SCANtest796-44461','ScannerMaintenance21-3185','WIDEsystem363-26795','fw60079-1345'):
 p=r/ver; q=p/'inner' if (p/'inner').exists() else p
 files=[x for x in q.rglob('*') if x.is_file()]
 pe=[x for x in files if x.suffix.lower() in ('.exe','.dll','.sys','.ocx','.cpl')]
 mach={}
 for x in pe:
  try:
   z=pefile.PE(str(x),fast_load=True); machine=hex(z.FILE_HEADER.Machine);mach[machine]=mach.get(machine,0)+1;z.close()
  except Exception as e: pefail.append([ver,str(x.relative_to(q)),str(e)])
 rawfile=next((k/'software').rglob(ver+'.exe'))
 rows.append(dict(package=ver,files=len(files),PE_count=len(pe),machines=mach,sha256=sha(rawfile)))
 if ver.startswith('SCANtest'):
  ini=next(q.rglob('SCANtst6.ini')); c=configparser.ConfigParser(interpolation=None,strict=False);c.read(ini,encoding='latin1')
  names={x.name.lower() for x in files}
  for label in ('HC68A','HC68A+','HAWK-EYE G36','HAWK-EYE G36+','Nova 36e','Nova 36e+'):
   sec=c[label]; dest=sec.get('alias'); sec=c[dest]; ref=sec['OpticalAdjust_Ref']
   aliases.append(dict(package=ver,label=label,alias=dest,reference=ref,exists=ref.lower() in names,mtf=sec['MTF_Limit'].strip(),stitch='Stitch.dll' in sec['USES DLL']))
  for x in files:
   if x.suffix.lower()!='.con':continue
   b=x.read_bytes(); h=b[:2000].split(b'\x00')[0].decode('latin1'); f=dict(re.findall(r'^([^=\r\n]+)=(.*)$',h,re.M));ptr=int(f['DataPointer']);w=int(f['Width'])
   profiles.append(dict(package=ver,file=x.name,model=f['ScannerName'].strip(),cameras=f['CameraCount'],width_inches=float(f['ScannerWidth(1/1200)'])/1200,generation=f['Generation'],payload_bytes=len(b)-ptr,width_field=w,consistent=len(b)-ptr==w,sha256=sha(x)))
wide=r/'WIDEsystem363-26795'/'inner'; infs=[]
for f in wide.rglob('ctxWIA.inf'):
 infs.append(dict(path=str(f.relative_to(wide)),matches=[x.strip() for x in f.read_text(encoding='latin1').splitlines() if 'HC68A' in x]))
targets=[]
for p in sorted((k/'targets').glob('*.pdf')):
 d=fitz.open(p);g=d[0]; scale=25.4/72
 targets.append(dict(file=p.name,mm=[round(g.rect.width*scale,4),round(g.rect.height*scale,4)],paths=len(g.get_drawings()),sha256=sha(p),pages=len(d)))
fw=r/'fw60079-1345';t=next(fw.rglob('sixth.tbl')); names={x.name.lower() for x in fw.rglob('*') if x.is_file()}; refs={x.lower() for x in re.findall(r'\S+\.(?:fpg|fir)',t.read_text(encoding='latin1'),re.I)}
out=dict(packages=rows,aliases=aliases,profiles=profiles,driver_infs=infs,pe_parse_failures=pefail,firmware_missing=sorted(refs-names),targets=targets)
(o/'evidence.json').write_text(json.dumps(out,indent=2,ensure_ascii=False))
for name,data in [('aliases',aliases),('profiles',profiles)]:
 with (o/(name+'.csv')).open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
print(json.dumps(dict(packages=rows,pe_failures=pefail,profiles=len(profiles),all_payloads_consistent=all(x['consistent'] for x in profiles),firmware_missing=out['firmware_missing'],targets=targets),indent=2))
