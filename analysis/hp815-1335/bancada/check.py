from run import *
import numpy as np
w(0x1002f280,0x810000)
def limits(a,b,c,d):
 for j,v in enumerate([a,b,c,d]): w(0x580000+16+j*8,v,'d')
 return [call(p,ecx=0x580000)&255 for p in [0x10013720,0x100137b0]]
def focus(arr,wizard=False):
 esp=0x700000;data=0x310000;obj=0x320000;edi=obj+32
 u.mem_write(data,np.asarray(arr,'u1').tobytes())
 for p,v in [(esp+0x14,obj),(esp+0x1c,data),(esp+0x20,edi),(esp+0x2c,1),(esp+0x3c,len(arr)-1),(obj+0x310,30),(obj+0x314,10),(obj+0x68,0x400000),(obj,0),(obj+16,255),(esp+0x1b,1)]:w(p,v,'B' if p==esp+0x1b else 'I')
 for k,v in [(UC_X86_REG_EBP,0),(UC_X86_REG_EDI,edi),(UC_X86_REG_EBX,1)]:u.reg_write(k,v)
 call(0x10021340 if wizard else 0x11058fb0,end=0x10021510 if wizard else 0x11059180,ecx=0)
 return get(obj),get(obj+16)
if __name__=='__main__':
 for j in [(3,3,8,8),(3,3,4,12),(2,3,8,8)]:print(j,limits(*j))
 print(focus([30,30,180,180,60]*100))
