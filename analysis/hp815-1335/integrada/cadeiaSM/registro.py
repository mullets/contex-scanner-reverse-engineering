"""Ensaia a escrita e releitura do relatório IT8 em memória pelas rotinas do SM."""
from smcore import SM, SP, AX, PC, stop, np, st

class SMRegistro(SM):
    def api(self, u, p, n, d):
        a=(p-stop-0x1000+0x455000) if p<0x302000 else p
        if not getattr(self,'intercambio',False) or a not in (0x45548c,0x455488,0x455498,0x455494,0x4554a8,0x4554a0,0x4554a4,0x45547c):
            return super().api(u,p,n,d)
        sp=self.get(SP)
        arg=lambda j:self.r(sp+4*j)
        v=0
        if a==0x45548c:
            assert self.string(arg(2)) in (b'w',b'r')
            v=1
        elif a==0x455494:
            v=len(self.txt)
        elif a==0x455498:
            assert arg(2)==1 and arg(3)==len(self.txt)
            self.write(arg(1),bytes(self.txt))
            v=len(self.txt)
        elif a==0x4554a0:
            fmt=self.string(arg(2))
            if fmt.startswith((b'IT8Measure',b'IT8GrayScale')):
                rgb=self.dd(sp+28,3)
                row=fmt%(arg(3),arg(4),arg(5),arg(6),*rgb)
                self.ids.append((arg(4),arg(3)))
                self.txt.extend(row)
                v=len(row)
        elif a==0x4554a4:
            line=self.string(arg(1)).split()
            assert len(line)==8
            self.write(arg(3),line[0]+b'\0')
            for i in range(4):
                self.w(arg(4+i),int(line[1+i]))
            for i in range(3):
                self.write(arg(8+i),st.pack('<f',float(line[5+i])))
            v=len(line)
        # A chamada de sprintf em 0x412898 prepara somente o diagnóstico.
        self.set(AX,v)
        self.set(SP,sp+4)
        self.set(PC,self.r(sp))
    def reler(self,grid):
        assert grid.shape==(16,24,3)
        obj=self.alloc(0x2000)
        addr=self.alloc(0x2400)
        self.w(obj+0x100,addr)
        self.write(addr,grid.astype('<f8').tobytes())
        self.txt=bytearray()
        self.ids=[]
        self.intercambio=True
        try:
            self.call(0x4121f0,obj+0x1800,ecx=obj)
            assert self.call(0x4125d0,obj+0x1800,ecx=obj)&255
        finally:
            self.intercambio=False
        return self.dd(addr,1152).reshape(16,24,3)

if __name__=='__main__':
    s=SMRegistro()
    grid=np.random.default_rng(815).uniform(0,255,(16,24,3))
    out=s.reler(grid)
    diff=(grid!=out).any(axis=2)
    mask=np.zeros((16,24),dtype=bool)
    mask[1:13,1:13]=True
    mask[14:16,:]=True
    mask[:,[4,8,12]]=False
    assert len(s.ids)==len(s.txt.splitlines())==150
    assert np.array_equal(diff,mask)
    assert abs(grid-out).max()<.00501
    print('150 posições confirmadas pelo relatório em memória.')
    print('colunas M',np.where(diff[1])[0],'colunas G',np.where(diff[14])[0],diff.sum())
    print(np.max(abs(grid-out)))
