import hashlib,subprocess,re,csv
from pathlib import Path
p=Path('/tmp/sc')
mods=(p/'SCANtst6.ini').read_text('latin1').split('[hp 815mfp]')[1].split('USES DLL=')[1].splitlines()[0].split(',')
paths={f.name.lower():f for f in p.iterdir()}
w=csv.writer(open('modulos.csv','w'))
w.writerow(['arquivo','sha256','fabrica','chamadas_importadas','ocorrencias_textuais'])
for f in [paths[n.lower()] for n in mods+['SCANtst6.exe','ctx_scan_2000.dll']]+[Path('/tmp/orig/SM.exe')]:
 t=subprocess.check_output(['objdump','-p',f]).decode('latin1')
 s=f.read_bytes()
 r=[a for a in ['focus','camera','optical','adjustment','calibration sheet','stitch','reference','oscilloscope','it8','firmware','motor','lamp','sensor','paper','noise','Y-Axis','test pattern'] if a.encode() in s.lower() or a.encode('utf-16le') in s.lower()]
 w.writerow([f.name,hashlib.sha256(s).hexdigest(),'MakeInstanceOfDerrivedClass' in t,' '.join(sorted(set(re.findall(r'<none>\s+\w+\s+(scan\w+)',t)))),','.join(r)])
