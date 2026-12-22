from bus import *
class FW:
 def __init__(self):
  u=self.u=Uc(UC_ARCH_X86,UC_MODE_32)
  b=Path('1335ff.bin').read_bytes()
  assert hashlib.sha256(b).hexdigest()=="0372b6cfd1e70e23b997348962ade8cc94c47f322149af9242fdb3215258dcb1"
  u.mem_map(0,0x100000,3)
  u.mem_map(0x420000,0x200000,5)
  u.mem_write(0x420000,b)
  u.mem_write(0x48a28,b[0xa9fdc:0xaa014])
  put(u,0x49398,2)
  for k in [0,1]:
   for r,v in [(UC_X86_REG_EBX,k),(UC_X86_REG_ESI,k),(UC_X86_REG_EBP,0x81000),(UC_X86_REG_ESP,0x80000)]:u.reg_write(r,v)
   run(u,0x4a98d5,0x4a9914)
  assert S.unpack('<4H',u.mem_read(0x57640,8))==(2220,29334,3090,30204)
 def send(self,t,q,data):
  u=self.u
  assert (t,q,len(data))==(131,4,1)
  put(u,0x35c14,0x90000)
  u.mem_write(0x90000,bytes([0,0,42,0,t,0,0,q,0,0,1,0]))
  run(u,0x42bde8,0x42be2b)
  u.mem_write(0x3746c,data)
  u.reg_write(UC_X86_REG_ESP,0x80000)
  run(u,0x42fb8e,0x4302b7)
  assert get(u,0x1a498)==data[0]
  return self.bounds()
 def sizes(self,lengths,ready=True):
  u=self.u
  assert all(x%3==0 for x in lengths)
  u.mem_write(0x81000-0x74,S.pack('<4H',*(x//3 for x in lengths)))
  put(u,0x81014,2)
  put(u,0x59b14,0)
  put(u,0x57834,0)
  for r,v in [(UC_X86_REG_ESI,0),(UC_X86_REG_EBP,0x81000),(UC_X86_REG_ESP,0x80000)]:u.reg_write(r,v)
  run(u,0x47d188,0x47d327)
  assert get(u,0x5df54)==sum(lengths),(get(u,0x5df54),u.mem_read(0x575a8,8).hex())
  if ready:run(u,0x47d35d,0x47d367)
  put(u,0x35c14,0x90000)
  u.mem_write(0x90000,bytes.fromhex('0000 2800ff00000200000800'))
  run(u,0x42bde8,0x42be2b)
  u.reg_write(UC_X86_REG_ESI,1)
  u.reg_write(UC_X86_REG_EDX,255)
  run(u,0x42d139,0x42dd0c if ready else 0x42dd4e)
  return bytes(u.mem_read(0x3746c,8))
 def bounds(self):
  u=self.u
  put(u,0x80000,0x70000,0x90000,0x90100)
  u.reg_write(UC_X86_REG_ESP,0x80000)
  run(u,0x47b8cc,0x70000)
  result=[]
  for k in (0,1):
   for a in (0x47ae5c,0x47ae8c):
    put(u,0x80000,0x70000,k)
    u.reg_write(UC_X86_REG_ESP,0x80000)
    run(u,a,0x70000)
    result.append(u.reg_read(UC_X86_REG_EAX)-get(u,0x48a44))
  return result+list(S.unpack('<2H',u.mem_read(0x90000,4)))+list(S.unpack('<2H',u.mem_read(0x90100,4)))
if __name__=='__main__':
 f=FW()
 for k in (0,1,0):
  z=f.send(131,4,bytes([k]))
  print(k,z)
  assert z==[676,9714,966,10004+30*k,0,9038,9038,18076+30*k]
