from pathlib import Path
import sys,subprocess,hashlib
p=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Use Python sem -O')
for line in (p/'SHA256SUMS').read_text().splitlines():
 h,name=line.split(None,1)
 assert hashlib.sha256((p/name).read_bytes()).hexdigest()==h,name
for line in (p/'serie9/hashes.txt').read_text().splitlines():
 h,name=line.split()
 if name.endswith('.pdf') and (p/name).exists():assert hashlib.sha256((p/name).read_bytes()).hexdigest()==h
for name in ['serie9/verificar.py','serie27/verificar.py','serie11/verificar11.py','serieSM/verificar.py']:
 subprocess.run([sys.executable,str(p/name)],cwd=p,check=True)
print('Registros íntegros. A conferência não acessa o scanner.')
