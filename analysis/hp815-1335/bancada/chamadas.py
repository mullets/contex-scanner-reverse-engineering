import subprocess,csv,re
from pathlib import Path
w=csv.writer(open('chamadas.csv','w'));w.writerow(['modulo','importacao','iat','endereco','operacao'])
for row in list(csv.reader(open('modulos.csv')))[1:]:
 name=row[0];p=Path('/tmp/orig' if name=='SM.exe' else '/tmp/sc')/name
 pe=subprocess.check_output(['objdump','-p',p]).decode('latin1')
 base=int(re.search('ImageBase\\s+(\\w+)',pe)[1],16)
 iat={hex(base+int(a,16)):b for a,b in re.findall(r'(\w+)\s+<none>\s+\w+\s+(scan\w+)',pe)}
 code=subprocess.check_output(['objdump','-d','--no-show-raw-insn','-Mintel',p]).decode('latin1')
 for a,op,t in re.findall(r'([a-f0-9]+):\s+(call|jmp|mov)\s+[^\n]*?ds:(0x[0-9a-f]+)',code):
  if t in iat:w.writerow([name,iat[t],t,a,op])
