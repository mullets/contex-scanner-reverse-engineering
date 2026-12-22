"""Alinhamento vertical automático no SM 02747 e emenda após a última medida. Sem executar a interface ou transportar dados para scanner real."""
from cadeia11 import *
from unicorn import *
from unicorn.x86_const import *
import struct
raw=Path('SM.exe').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
obj,sp,stop,buf=0x100060,0x208000,0x300000,0x600000
def ava(d,render,ganho=.00005):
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
    w(obj+0x450,obj+0x3600);u.mem_write(obj+0x3603,b'\x50')
    u.mem_write(obj+0xa68,struct.pack('<2d',.2,.1))
    hooks.update({stop+80:0,0x43a8f0:4,0x43a870:4,0x45233c:4,0x45227c:4,0x43ca50:0,0x452408:0,0x45230c:0,0x45251c:4,0x4523f0:4,0x452336:4,0x433780:0,0x43ca20:0,0x452516:24})
    motor=[];regs=[]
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
        assert p not in (stop+64,stop+68,stop+72)
        u.reg_write(UC_X86_REG_EAX,v)
        u.reg_write(UC_X86_REG_ESP,s+4+hooks[p]);u.reg_write(UC_X86_REG_EIP,ret)
    def thread(u,p,n,x):
        u.reg_write(UC_X86_REG_ESP,u.reg_read(UC_X86_REG_ESP)+4);u.reg_write(UC_X86_REG_EAX,1);u.reg_write(UC_X86_REG_EIP,regs.pop())
    u.hook_add(UC_HOOK_CODE,thread,None,begin=stop+192,end=stop+192)
    for x in hooks:u.hook_add(UC_HOOK_CODE,emu,x,begin=x,end=x)
    for x in [0x43e4bd,0x43e67f,0x43e70b,0x43e706,0x43e77b,0x43d3d0,0x43d30b,0x43d342,0x43d366,0x43d3a1,0x43d39a,0x43d3c8]:
        u.hook_add(UC_HOOK_CODE,lambda u,*x:u.emu_stop(),x,begin=x,end=x)
    def exec1(pc,end=stop):
        try:u.emu_start(pc,end,timeout=9000000)
        except Exception:
            s=u.reg_read(UC_X86_REG_ESP)
            print(hex(u.reg_read(UC_X86_REG_EIP)),hex(r(s)),caps,sends);raise
        return u.reg_read(UC_X86_REG_EIP)
    for j in range(1):
        for reg,v in [(UC_X86_REG_ESP,sp),(UC_X86_REG_EBP,obj-0x60),(UC_X86_REG_ESI,obj),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
        w(obj+8,0)
        pc=exec1(0x43e01d)
        while pc==0x43d3d0:
            ctx=u.context_save()
            s=u.reg_read(UC_X86_REG_ESP)
            z=render(0,*state);h,b=z.shape;caps.append([0,*state])
            u.mem_write(buf,z.tobytes());w(obj+4,z.size,buf,b//2,b//2);w(obj+32,b,0,h,0,d,1)
            u.reg_write(UC_X86_REG_ESI,obj);u.reg_write(UC_X86_REG_ECX,obj);u.reg_write(UC_X86_REG_EBX,obj+0x288)
            assert exec1(0x402738,0x402765)==0x402765
            u.reg_write(UC_X86_REG_ECX,obj);w(s-4,stop);u.reg_write(UC_X86_REG_ESP,s-4)
            assert exec1(0x404fd0)==stop and u.reg_read(UC_X86_REG_EAX)&255, (d,caps) 
            steps.append([len(motor),round(state[1],6),val(obj+0xb88)])
            u.context_restore(ctx);u.reg_write(UC_X86_REG_EAX,1)
            u.reg_write(UC_X86_REG_ESP,s+4);pc=exec1(r(s))
        assert pc in (0x43e4bd,0x43e77b),(hex(pc),caps,motor)
        ok=bool(r(sp+0x10)&255)
    assert bytes(u.mem_read(0x401000,0x54000))==raw[0x1000:0x55000]
    return dict(pc=hex(pc),ok=ok,dy=state[1],medidas=steps,F8=motor,ganho=ganho)
from smvalid import sm
modoA='--A' in sys.argv
pacote='--pacote' in sys.argv
sufixo=('A' if modoA else '')+nome
if pacote:anteriores=json.loads(Path('avasm'+sufixo+'.json').read_text())
def integrado(job):
    k,d=job
    geom,z,render=configurar(k,d)
    if modoA:
        with fitz.open(pdf) as doc: orig=pair(doc,d)
        def render(second,x,y):
            deslocada=[geom[0].copy(),geom[1].copy()]
            deslocada[0][1]+=y*25.4/d
            return project(orig[second],deslocada,d,x,0)
    if pacote:
        anterior=anteriores[k][str(d)]
        assert geom==anterior['entrada']
        v=anterior['ava']
    else:
        v=ava(d,render)
    t,c,q=sm(d,render,v['dy'],pacote)
    pc,a,b,ey,g,f,e,retry=t[-1]
    ok=bool(entrada[k]['ok'] and v['ok'] and pc=='0x43d342' and a>=2 and b>=2 and abs(ey)<=1 and abs(e)<=.75 and not retry)
    _,x,y=c[-1]
    return k,d,dict(ok=ok,dx=x,dy=y,dy_A=-y if modoA else 0,dy_B=0 if modoA else y,entrada=geom,ok_t27=entrada[k]['ok'],ava=v,erroY=ey,residuo=e,capturas=c,envios=q,etapas=t)
if __name__=='__main__':
    out={k:{} for k in entrada}
    name=('pacote' if pacote else 'avasm')+sufixo
    with ProcessPoolExecutor(4) as pool,open(name+'.csv','w',newline='') as f:
        w=csv.writer(f)
        w.writerow('serie ppi dx_B dy_A dy_B Y_inicial Y_ava n_F8 ok_AVA erroY residuo tentativas ok'.split())
        for k,d,r in pool.map(integrado,[(k,d) for d in (200,421,300,400,600) for k in entrada]):
            out[k][str(d)]=r
            v=r['ava']
            w.writerow([k,d,r['dx'],r['dy_A'],r['dy_B'],v['medidas'][0][2],v['medidas'][-1][2],len(v['F8']),int(v['ok']),r['erroY'],r['residuo'],len(r['etapas']),int(r['ok'])])
            f.flush()
            Path(name+'.json.tmp').write_text(json.dumps(out,indent=2)+'\n')
            Path(name+'.json.tmp').replace(name+'.json')
