from perfis import *
from bus import *
class Capture:
 def __init__(self,d):
  b=Path('SCANdump-%d.con'%d).read_bytes()
  assert hashlib.sha256(b).hexdigest()=={1523:'4fc7ec60f578da9146cea07035638dd5ebc329da76cd2a9bbcd94ddea425b294',1527:'fbb864b313b8decf893428f22527446b5a4867dbc7f10910de643dbfc11f1aa5'}[d]
  get=lambda s,k:int(re.search(k+b'= *(\\d+)',s)[1])
  n=get(b,b'DataPointer');self.parts={}
  for name,sz in re.findall(rb'([\w.]+)= *(\d+)',b[:n])[1:]:
   z=b[n:n+int(sz)];n+=int(sz)
   if not name.startswith(b'Oscil'):continue
   p=get(z,b'DataPointer');h=z[:p]
   sizes=tuple(get(h,b'Camera'+bytes([j])+b'Pix') for j in b'ABCD')
   assert len(z)-p==get(h,b'Width')==sum(sizes) and get(h,b'FirmwareBuild')==1335
   x=np.frombuffer(z[p:],'u1').reshape(2,10680,-1)
   assert x.shape[2] in (1,3) and sizes==(10680*x.shape[2],)*2+(0,0)
   self.parts[name.decode()]=x,sizes
  assert n==len(b) and len(self.parts)==4
