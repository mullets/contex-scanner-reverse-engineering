from check import *
from raw import a
u.mem_map(0,65536)
u.mem_write(0x820000,bytes.fromhex('83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 c3'))
w(0x1002f2b4,0x820000)
q=0x280000;v=0x290000;data=0x300000
def init(line,ppi=420):
 u.mem_write(o,bytes(0x10000));u.mem_write(data,line.astype('u1').tobytes())
 for j,val in enumerate([2,6,50400,0,0,0,0,0,0,0,0]):
  p=0x830000+16*j;w(v+100+4*j,p);u.mem_write(p,b'\xb8'+st.pack('I',val)+b'\xc3')
 w(v,v+100);w(v+0x1d0,v+500);w(v+508,0xa5010000)
 for j in range(2):call(0x10019990,ecx=o+32+4000*j)
 for j,x in [(0x3fb8,0x370000),(4,data),(12,2),(16,1),(20,1),(0x3ea0,q),(0x3ea4,v),(0x3ea8,0),(0x3fb0,1),(0x3fbc,30),(0x3fc0,4)]:w(o+j,x)
 for j,x in [(0x1c,64080),(0x154,1),(0x18c,21360),(0x194,21360),(0x188,0x520000),(0x14,v),(0x15c,data),(0x164,data),(0x24,32040),(0x28,32040),(0x38,21360),(0x48,ppi),(0x4c,2),(0x160,data)]:w(q+j,x)

def go(line,ppi=421,cam=0):
 u.mem_write(q,bytes(0x1000));u.mem_write(0x370000,bytes(0x500));u.mem_write(0x5a0000,bytes(100000))
 init(line,ppi)
 w(v+0x1c8,v+800);u.mem_write(v+828,st.pack('>I',50400))
 w(q+0x158,cam)
 for k,t in [(0x358,q),(0x35c,v),(0x310,30),(0x314,10),(0x68,0x5a0000)]:w(0x370000+k,t)
 ret=call(0x10019b00)
 return ret,get(o+0x3ea8),[get(o+16+4*i) for i in range(2)],[(get(o+0x34+i),get(o+0x3c+i),get(o+0x44+i),get(o+0x4c+i,'i'),get(o+0x228+i,'d')) for i in [0,4000]]
if __name__=='__main__':
 def record(u,t,ad,n,val,aux):print(hex(u.reg_read(UC_X86_REG_EIP)),hex(ad-o),val)
 for x in [o+16,o+0x34]:u.hook_add(UC_HOOK_MEM_WRITE,record,begin=x,end=x+3)
 for cam in [0,1]:print(go(a[:,:,1].flatten(),421,cam))
