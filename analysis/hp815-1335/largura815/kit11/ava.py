"""Alinhamento vertical automático no SM 02747 e emenda após a última medida. Sem executar a interface ou transportar dados para scanner real."""
from cadeia11 import *
from unicorn import *
from unicorn.x86_const import *
import struct
raw=Path('SM.exe').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
obj,sp,stop,buf=0x100060,0x208000,0x300000,0x600000
def ava(d,render,ganho=.00005,classe=2,x0=0,y0=0):
    u=Uc(UC_ARCH_X86,UC_MODE_32)
    for a,n in [(0,4096),(0x400000,0x90000),(0x100000,0x10000),(sp-0x8000,0x10000),(stop,4096),(buf,0x800000),(0x1000000,0x1000000)]:u.mem_map(a,n)
    u.mem_write(0x400000,raw[:0x65000]);u.mem_write(0x466000,raw[0x65000:]);u.mem_protect(0x401000,0x54000,5)
    def w(a,*vs):u.mem_write(a,struct.pack('<'+'I'*len(vs),*[v&0xffffffff for v in vs]))
    def r(a):return int.from_bytes(u.mem_read(a,4),'little')
    def si(a):return int.from_bytes(u.mem_read(a,4),'little',signed=True)
    def val(a):return round(struct.unpack('<d',u.mem_read(a,8))[0],6)
    w(obj+0x288,stop+256);w(stop+256,stop+128,stop+144)
    u.mem_write(stop+128,bytes.fromhex('b802000000c3'));u.mem_write(stop+144,bytes.fromhex('b806000000c3'))
    w(obj+0x458,obj+0x3500);u.mem_write(obj+0x3508,struct.pack('>I',d))
    w(0x455484,stop+16);u.mem_write(stop+16,bytes.fromhex('83ec08 d93c24 668b0424 660d000c 6689442402 d96c2402 db5c2404 d92c24 83c404 58 99 c3'))
    for a,b in [(0x4555f8,64),(0x455618,68),(0x4555dc,72),(0x45547c,4),(0x4550d0,8),(0x4555a8,52)]:w(a,stop+b)
    hooks={stop+64:0,stop+68:0,stop+72:0,stop+4:0,stop+8:4,stop+52:12,0x4522b8:4,0x45234e:4,0x452348:4,0x4522b2:0,0x41aff0:0,0x445c00:0,0x4326d0:0,0x452306:4,0x452150:0,0x452156:0,0x42d3e0:4,0x42d1f0:0}
    w(0x45560c,stop+80);w(stop+272,stop+160);u.mem_write(stop+160,b'\x31\xc0\xc3')
    w(obj+0x450,obj+0x3600);from janelas import dados;u.mem_write(obj+0x3600,dados()[0xc1])
    u.mem_write(obj+0xa68,struct.pack('<2d',.2,.1))
    hooks.update({stop+80:0,0x43a8f0:4,0x43a870:4,0x45233c:4,0x45227c:4,0x43ca50:0,0x452408:0,0x45230c:0,0x45251c:4,0x4523f0:4,0x452336:4,0x433780:0,0x43ca20:0,0x452516:24})
    motor=[];regs=[];leituras=[];gates=[]
    state=[0,0];caps=[];sends=[];steps=[];heap=0x1000000
    def emu(u,p,n,x):
        nonlocal heap
        s=u.reg_read(UC_X86_REG_ESP);ret=r(s);v=0
        if p==0x452516:
            assert r(s+4)==0x433a70
            w(s+20,stop+192,r(s+8));regs.append(ret)
            u.reg_write(UC_X86_REG_ESP,s+20);u.reg_write(UC_X86_REG_EIP,0x433a70)
            return
        if p==stop+80:
            assert (r(s+12),r(s+16),r(s+20))==(5,248,0)
            ch,pulse=struct.unpack('>Bi',u.mem_read(r(s+8),5))
            motor.append([r(0x464fb4),ch,pulse])
            state[1]-=pulse*ganho*d/25400
        if p==0x452156:
            v=heap;heap+=(r(s+4)+15)&~15
            assert heap<=0x2000000
        if p==stop+64:
            size=r(s+12)
            if size==24:
                assert (r(s+16),r(s+20))==(255,1)
                u.mem_write(r(s+8),struct.pack('>6i',*([-4,4]*3)))
            else:
                assert size==21
                u.mem_write(r(s+8),bytes([0,48])+bytes(19))
            w(r(s+24),size)
        if p==stop+72:
            assert (r(s+12),r(s+16),r(s+20),r(s+24))==(1,1,0,5)
            leituras.append(sends[-1][:3] if sends else [-x0,0,0])
            u.mem_write(r(s+8),struct.pack('3b',*leituras[-1])+b'\0\0')
        if p==stop+68:
            assert (r(s+12),r(s+16),r(s+20),r(s+24))==(1,1,0,3)
            sends.append([*struct.unpack('3b',u.mem_read(r(s+8),3)),si(obj+0xab8),si(obj+0xac4)])
            state[0]=-sends[-1][0]
        u.reg_write(UC_X86_REG_EAX,v)
        u.reg_write(UC_X86_REG_ESP,s+4+hooks[p]);u.reg_write(UC_X86_REG_EIP,ret)
    def thread(u,p,n,x):
        u.reg_write(UC_X86_REG_ESP,u.reg_read(UC_X86_REG_ESP)+4);u.reg_write(UC_X86_REG_EAX,1);u.reg_write(UC_X86_REG_EIP,regs.pop())
    u.hook_add(UC_HOOK_CODE,thread,None,begin=stop+192,end=stop+192)
    for x in hooks:u.hook_add(UC_HOOK_CODE,emu,x,begin=x,end=x)
    for x in [0x43e798,0x43e70b,0x43e706,0x43e77b,0x43d3d0,0x43d30b,0x43d342,0x43d366,0x43d3a1,0x43d39a,0x43d3c8]:
        u.hook_add(UC_HOOK_CODE,lambda u,*x:u.emu_stop(),x,begin=x,end=x)
    def exec1(pc,end=stop):
        try:u.emu_start(pc,end,timeout=9000000)
        except Exception:
            s=u.reg_read(UC_X86_REG_ESP)
            print(hex(u.reg_read(UC_X86_REG_EIP)),hex(r(s)),caps,sends);raise
        return u.reg_read(UC_X86_REG_EIP)
    segunda=classe_sm(u,obj,sp,classe)
    assert segunda==int(classe==2)
    def gate(u,pc,n,c):
        gates.append([hex(pc),val(obj+0xb88),hex(r(obj+8))])
    for pc in (0x43e4bd,0x43e67f,0x4053c0,0x43d150,0x43d19f,0x43d1c6):
        u.hook_add(UC_HOOK_CODE,gate,None,begin=pc,end=pc)
    for j in range(1):
        for reg,v in [(UC_X86_REG_ESP,sp),(UC_X86_REG_EBP,obj-0x60),(UC_X86_REG_ESI,obj),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
        w(obj+8,0)
        pc=exec1(0x43e01d)
        while pc==0x43d3d0:
            ctx=u.context_save()
            s=u.reg_read(UC_X86_REG_ESP)
            z=render(segunda,*state,struct.unpack('<d',u.mem_read(obj+0x1148,8))[0]);h,b=z.shape;caps.append([segunda,*state])
            u.mem_write(buf,z.tobytes());w(obj+4,z.size,buf,b//2,b//2);w(obj+32,b,0,h,0,d,1)
            u.reg_write(UC_X86_REG_ESI,obj);u.reg_write(UC_X86_REG_ECX,obj);u.reg_write(UC_X86_REG_EBX,obj+0x288)
            assert exec1(0x402738,0x402765)==0x402765
            u.reg_write(UC_X86_REG_ECX,obj);w(s-4,stop);u.reg_write(UC_X86_REG_ESP,s-4)
            assert exec1(0x404fd0)==stop and u.reg_read(UC_X86_REG_EAX)&255, (d,caps) 
            steps.append([len(motor),round(state[1],6),val(obj+0xb88)])
            u.context_restore(ctx);u.reg_write(UC_X86_REG_EAX,1)
            u.reg_write(UC_X86_REG_ESP,s+4);pc=exec1(r(s))
        assert pc==0x43e77b,(hex(pc),caps,motor)
        ok=bool(r(sp+0x10)&255)
    v=dict(pc=hex(pc),ok=ok,dy=state[1],medidas=steps,F8=motor,ganho=ganho,referencia=u.mem_read(obj+0x1140,16).hex())
    assert r(obj+8)==buf and not sends
    state[0]+=x0
    state[1]+=y0
    caps=[[segunda,*state]]
    steps=[]
    # Mesma memória de trabalho e quadro de AVA. O ramo x86 decide se solicita outra imagem.
    for j in range(3):
        for reg,z in [(UC_X86_REG_ESP,sp+36),(UC_X86_REG_ECX,obj-0x60),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,z)
        w(sp+36,stop)
        pc=exec1(0x43d0b0)
        while pc==0x43d3d0:
            ctx=u.context_save()
            s=u.reg_read(UC_X86_REG_ESP)
            z=render(segunda,state[0]-x0,state[1]-y0,struct.unpack('<d',u.mem_read(obj+0x1148,8))[0]);h,b=z.shape;caps.append([segunda,*state])
            u.mem_write(buf,z.tobytes());w(obj+4,z.size,buf,b//2,b//2);w(obj+32,b,0,h,0,d,1)
            u.reg_write(UC_X86_REG_ESI,obj);u.reg_write(UC_X86_REG_ECX,obj);u.reg_write(UC_X86_REG_EBX,obj+0x288)
            assert exec1(0x402738,0x402765)==0x402765
            u.reg_write(UC_X86_REG_ECX,obj);w(s-4,stop);u.reg_write(UC_X86_REG_ESP,s-4)
            assert exec1(0x404fd0)==stop and u.reg_read(UC_X86_REG_EAX)&255, (d,caps)
            u.context_restore(ctx);u.reg_write(UC_X86_REG_EAX,1)
            u.reg_write(UC_X86_REG_ESP,s+4);pc=exec1(r(s))
        assert pc in (0x43d342,0x43d30b),(hex(pc),caps,sends)
        assert u.reg_read(UC_X86_REG_ESP)==sp,hex(u.reg_read(UC_X86_REG_ESP))
        steps.append([hex(pc),r(obj+0xb28),r(obj+0xb80),val(obj+0xb88),si(obj+0xab8),si(obj+0xac4),val(sp+0x18),r(sp+0x14)&255])
        if pc==0x43d342:break
    assert bytes(u.mem_read(0x401000,0x54000))==raw[0x1000:0x55000]
    v['gates']=gates
    return v,steps,caps,sends,None,leituras
