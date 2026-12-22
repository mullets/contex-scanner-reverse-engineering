import sys,hashlib,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Execute sem -O')
for line in (root/'SHA256SUMS').read_text().splitlines():
 h,p=line.split(None,1)
 assert hashlib.sha256((root/p).read_bytes()).hexdigest()==h,p
for d in ('todas9','todas27','todas11','todasSM'):
 subprocess.run([sys.executable,'-B','conferir.py' if d=='todas27' else 'verificar.py'],cwd=root/d,check=True)
