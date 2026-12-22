from wiz import *
def measure():
 obj=0x390000
 u.mem_write(obj,bytes(0x500))
 for k,t in [(0x358,q),(0x35c,v),(0x310,30),(0x314,10),(0x68,0x5c0000)]:w(obj+k,t)
 call(0x11057dc0,ecx=q)
 edges=[get(q+k) for k in (0x1a8,0x198,0x1ac,0x19c)]
 ret=call(0x11058c60,ecx=obj)&255
 return edges,ret,[get(obj+i) for i in [0,4,16,20]]
if __name__=='__main__':
 print(go(a[:,:,1].flatten()));print(measure())
