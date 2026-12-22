import subprocess as sp,struct,csv,hashlib,tempfile
from arquivo import load,save
from pathlib import Path
db=load()
p=Path(__file__).parent
assert hashlib.sha256(Path("CamAdjWz.dll").read_bytes()).hexdigest()=="ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a"
with tempfile.TemporaryDirectory() as d,(p/'nativo.csv').open('w') as f:
 w=csv.writer(f)
 w.writerow('caso inicio1 ativo1 inicio2 ativo2 ecx eax estado marca'.split())
 sp.run(['as','--64',p/'nativo.S','-o',d+'/n.o'],check=True)
 sp.run(['ld','-m','elf_x86_64',d+'/n.o','-o',d+'/n'],check=True)
 for name,r in db.items():
  a=r['native']
  if not r["checks"] or a["mode"]!=2:continue
  raw=struct.pack('<6I',*[a[k] for k in ['size','count','mode','cams','delta','limit']])+bytes.fromhex(a['first']+a['second'])
  assert a["mode"]==2 and a["count"]>3 and len(raw)==24+2*a['size'] and 0<a['limit']<=200000
  with tempfile.TemporaryFile() as t:
   t.write(raw);t.seek(0)
   v=struct.unpack('<8I',sp.check_output([d+'/n'],stdin=t))
  print(name,v)
  check=r['checks'][0]
  assert v==(0,676,check[0],check[1],check[5],check[4],6,4)
  w.writerow([name,*v])
for r in db.values():
 for key in ('first','second'):
  if key in r['native']:r['native'][key+'_sha256']=hashlib.sha256(bytes.fromhex(r['native'].pop(key))).hexdigest()
save(db)
