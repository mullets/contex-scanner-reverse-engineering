"""Confere integridade, controles e resultados resumidos sem arquivos HP."""
import sys,subprocess,hashlib
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError('Inicie sem -O')
for line in (root/'SHA256SUMS').read_text().splitlines():
 h,n=line.split(None,1)
 assert hashlib.sha256((root/n).read_bytes()).hexdigest()==h,n
scripts=['re9/verificar.py','re27/verificar.py','limiar/verificar.py','limiar/marcador_r23.py --verificar','limiar/marcador_r24.py --verificar','alvo/verificar.py','alvo/verificar_r23.py','alvo/verificar_r24.py','corcontrole/verificar.py','cor02747/verificar.py']
for command in scripts:
 p,*args=command.split()
 file=root/p
 subprocess.run([sys.executable,'-B',file.name,*args],cwd=file.parent,check=True)
print('Integridade e 10 verificadores concluídos.')
