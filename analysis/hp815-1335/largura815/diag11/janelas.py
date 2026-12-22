"""Exercita os trechos x86 que compõem scanSetWindow do 11 e do SM. Sem acesso a hardware."""
import csv,hashlib,struct as st,sys
from pathlib import Path
from functools import lru_cache
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32
from unicorn.x86_const import *
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'kitSM'))
import paginas

@lru_cache(None)
def dados(prod=38):
    pp,_=paginas.pagina(prod,0)
    assert st.unpack_from('>I',pp[0xc1],28)[0]==50400
    assert st.unpack_from('>I',pp[0xc3],8)[0]==424
    return pp

def classe_sm(u,obj,sp,classe):
    """Trecho que usa a classe retornada pela identificação, sem gravar no flag."""
    u.mem_write(obj+0x22a0,st.pack('<I',obj))
    u.mem_write(sp+4,st.pack('<I',classe))
    u.reg_write(UC_X86_REG_ESI,obj+0x2000);u.reg_write(UC_X86_REG_ESP,sp)
    u.emu_start(0x431448,0x43147d,count=50)
    assert u.reg_read(UC_X86_REG_EIP)==0x43147d
    u.mem_write(sp-8,bytes(16))
    return u.mem_read(obj+0x4a8,1)[0]

class Janela:
    def __init__(self,sm=False,prod=38,contador=0):
        self.sm=sm
        self.u=u=Uc(UC_ARCH_X86,UC_MODE_32)
        self.obj=obj=0x100060
        self.dev=dev=obj+0x288
        self.sp=0x208000
        alvo=0x300000
        self.base=base=0x400000 if sm else 0x111e0000
        self.size=size=0x54000 if sm else 0x17000
        for a,n in [(0,4096),(base,0x90000),(0x100000,0x10000),(0x200000,0x10000),(alvo,4096)]:u.mem_map(a,n)
        self.raw=raw=(here.parent/'kit11'/('SM.exe' if sm else 'Stitch.dll')).read_bytes()
        self.hash=hashlib.sha256(raw).hexdigest()
        assert self.hash==('ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70' if sm else 'cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d')
        if sm:
            u.mem_write(base,raw[:0x65000]);u.mem_write(base+0x66000,raw[0x65000:])
        else:u.mem_write(base,raw)
        u.mem_protect(base+4096,size,5)
        self.w=w=lambda a,*x:u.mem_write(a,st.pack('<'+'I'*len(x),*x))
        self.r=lambda a:st.unpack('<I',u.mem_read(a,4))[0]
        # vtable do fabricante e página de identificação 6G como em requisicao.py.
        w(dev,0x456500 if sm else 0x111f8840)
        ident=obj+0x3800
        w(dev+0x1c0,ident,0,obj+0x3600,0,obj+0x3500,obj+0x3400)
        u.mem_write(ident+4,b'\x2d');u.mem_write(ident+0x31,b'\x06');u.mem_write(ident+0x20,b'1335')
        pp=dados(prod)
        for a,id in [(0x3600,0xc1),(0x3500,0xc3),(0x3400,0xc4)]:u.mem_write(obj+a,pp[id])
        # Somente importações externas _ftol e scanGetHardwareType (3).
        w(0x455484 if sm else 0x111f82f4,alvo+16)
        u.mem_write(alvo+16,bytes.fromhex('83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 99 c3'))
        w(0x4555f4 if sm else 0x111f8374,alvo+80);u.mem_write(alvo+80,bytes.fromhex('b803000000c3'))
        self.cont=0x464f94 if sm else 0x111fc5a0
        assert self.r(self.cont)==0 and 0<=contador<=9
        if contador:w(self.cont,contador)
    def janela(self,segunda,correcao=0.):
        u,obj,dev,sp,sm=self.u,self.obj,self.dev,self.sp,self.sm
        def trecho(a,b):
            try:u.emu_start(a,b,count=5000)
            except Exception:
                print(hex(u.reg_read(UC_X86_REG_EIP)));raise
            assert u.reg_read(UC_X86_REG_EIP)==b,hex(u.reg_read(UC_X86_REG_EIP))
        if sm:assert classe_sm(u,obj,sp,segunda+1)==segunda
        elif segunda and not u.mem_read(obj+0x4a8,1)[0]:
            u.reg_write(UC_X86_REG_ECX,obj)
            trecho(0x111e1cdd,0x111e1ce4)
        assert u.mem_read(obj+0x4a8,1)[0]==segunda
        u.mem_write(obj+0x1148,st.pack('<d',correcao))
        for reg,v in [(UC_X86_REG_ESP,sp),(UC_X86_REG_EBP,sp+0x1000),(UC_X86_REG_ESI,obj),(UC_X86_REG_EBX,dev),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
        self.w(sp+0x1008,0)
        self.w(obj+8,0x800000)
        off=0x402100 if sm else 0x111e43a0
        # 1. Resolução C3, largura C1, posição e dimensões.
        trecho(off,off+0x239)
        h,y,_,w,x=st.unpack('<5d',u.mem_read(sp+0x18,40))
        self.polegadas=(x,y,w,h)
        assert self.r(obj+0x30)==424 and (x,w)==(19,4)
        # 2. Pular registro e espera pelo dispositivo. ScanType=0.
        u.reg_write(UC_X86_REG_ESP,sp-16)
        trecho(off+0x2b3,off+0x46a)
        trecho(off+0x4ab,off+0x79d)
        # 3. Montar a solicitação a partir do ponto após o preparo da gama.
        trecho(off+0x872,0x42f2d6 if sm else 0x111ed716)
        s=u.reg_read(UC_X86_REG_ESP)
        assert self.r(s+8)==79
        self.data=bytes(u.mem_read(self.r(s+4),79))
        assert bytes(u.mem_read(self.base+4096,self.size))==self.raw[4096:4096+self.size]
        self.contador=self.r(self.cont)
        return st.unpack_from('>HHIIII',self.data,10)

def testar():
    registros=[]
    for prod in (38,39):
        for sm in (False,True):
            for sec in (0,1):
                m=Janela(sm,prod)
                for i in range(1,11):
                    t=m.janela(sec)
                    assert t==(424,424,22800,(23400 if sec else 5040)+i%10,4800,3000 if sec else 4800),t
                    registros.append([prod,('SM' if sm else '11'),sec,i%10,*t,hashlib.sha256(m.data).hexdigest()])
    with (here/'janelas.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow('produto modulo segunda contador ppi_x ppi_y x y w h sha256_setwindow'.split())
        w.writerows(registros)
    print(len(registros),'janelas OK')
if __name__=='__main__':testar()
