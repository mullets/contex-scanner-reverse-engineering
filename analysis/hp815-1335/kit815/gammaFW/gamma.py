"""Reconstrói SET WINDOW e SEND do SM na configuração RGB das placas HP 815."""
from pathlib import Path
import hashlib,json,struct,sys
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_PROT_READ,UC_PROT_EXEC,UC_HOOK_INSN,UC_HOOK_CODE
from unicorn.x86_const import *
here=Path(__file__).resolve().parent
fw=(Path(sys.argv[1]) if __name__=="__main__" and len(sys.argv)>1 else here.parent/'1335ff.bin').read_bytes()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(fw)=='0372b6cfd1e70e23b997348962ade8cc94c47f322149af9242fdb3215258dcb1'
import csv
registros=Path(sys.argv[2]) if __name__=="__main__" and len(sys.argv)>2 else here.parent/'gammaSM'/'capturas.csv'
rows=list(csv.DictReader(registros.open()))
send=bytes(i//16 for i in range(4096))*3
send22=bytes(int(255*(i/4095)**(1/2.2)) for i in range(4096))*3
id9=(256,0,0,0,256,0,0,0,256)
def run(row,ctrl="SM",transporte=0x4d4f90):
    idx,board=int(row['produto']),int(row['placa'])
    win=bytes.fromhex(row['janela'])
    buf=send if row['gamma']=='1.0' else send22
    assert len(win)==79 and sha(buf)==row['SEND03_sha256']
    nivel=bytes.fromhex(row['FA02'])
    assert len(nivel)==24
    wb=bytes.fromhex(row['WB0107'])
    if ctrl=='csc':
        wb=struct.pack('>9h',230,13,13,0,256,0,0,0,256)
    if ctrl=='sem_send03':
        buf=None
    # Uma rampa sintética fornecida ao registrador de leitura da RAM de linearidade.
    base=list(range(4096)) if ctrl!='ram_curva' else [(i*i)//4095 for i in range(4096)]
    leituras=[]
    u=Uc(UC_ARCH_X86,UC_MODE_32)
    u.mem_map(0,0x100000,3)
    u.mem_map(0x420000,len(fw),UC_PROT_READ|UC_PROT_EXEC)
    u.mem_write(0x420000,fw)
    def d(a,v):u.mem_write(a,struct.pack('<I',v))
    def r(a):return int.from_bytes(u.mem_read(a,4),'little')
    def trecho(a,b):
        try: u.emu_start(a,b,count=4000000)
        finally:
            if u.reg_read(UC_X86_REG_EIP)!=b:print(hex(u.reg_read(UC_X86_REG_EIP)),'!=',hex(b))
        assert u.reg_read(UC_X86_REG_EIP)==b
    def pilha(*args):
        u.reg_write(UC_X86_REG_ESP,0x80000)
        for i,v in enumerate(args):d(0x80000+i*4,v)
    def chamada(pc,*args):
        pilha(0x90000,*args)
        trecho(pc,0x90000)
        return u.reg_read(UC_X86_REG_EAX)
    io={};out=[];events=[]
    def saida(u,p,n,v,_):
        io[p]=v
        out.append((p,v))
    def log(u,pc,n,arg):
        if pc==0x420f48:
            sp=u.reg_read(UC_X86_REG_ESP)
            u.reg_write(UC_X86_REG_EIP,r(sp))
            u.reg_write(UC_X86_REG_ESP,sp+4)
        else:events.append(pc)
    tick=iter(range(5000000))
    def readio(u,p,n,_):
        if p in (0x8017,0x8018) and u.reg_read(UC_X86_REG_EIP) in (0x4a6efb,0x4a6f02):
            assert p==0x8017+len(leituras)%2
            i=(len(leituras)//2)%4096
            leituras.append(p)
            return (base[i] >> (8*(p-0x8017))) & 255
        if p==0xf040:
            a=next(tick); return (a//2)%64 if a%2==0 else 0
        return io.get(p,0)
    u.hook_add(UC_HOOK_INSN,readio,None,1,0,UC_X86_INS_IN)
    u.hook_add(UC_HOOK_INSN,saida,None,1,0,UC_X86_INS_OUT)
    for a in (0x420f48,0x4a5eac,0x43ca98,0x4762bc,0x4a67bc,0x4a6e09,0x4829ec,0x48151c,0x48154c,0x4815b2,0x481ac1,0x482aa2,0x482c37):
        u.hook_add(UC_HOOK_CODE,log,None,a,a)
    d(0x1033c,0x62000); d(0x57528,1)
    d(0x35bbc,0x67000); d(0x67000,0x4d4f34);d(0x35b8c,0xffffffff);d(0x47c90,1)
    d(0x678b0,0x69000); d(0x69000,transporte)
    for offset in (0xbc2a9,0xbc56c,0xbc584):
        op,dest,n=struct.unpack_from('<BIH',fw,offset)
        assert op==6
        u.mem_write(dest,fw[offset+7:offset+7+n])
    for start in (0x4362b8,0x436e78,0x436f38):chamada(start)
    u.reg_write(UC_X86_REG_EDI,board)
    trecho(0x4379a3,0x4379b6)
    u.reg_write(UC_X86_REG_ESI,idx)
    trecho(0x437da3,0x437ff1)
    trecho(0x438323,0x438374)
    assert r(0x48648)==6050
    assert r(0x488b4)==0x4ca5e0 and bytes(u.mem_read(0x4887c+29,9))==b'hp 815mfp'
    assert r(0x485a8)==4096 and r(0x485b0)==2500 and r(0x48a2c)==1
    chamada(0x43be18)
    assert struct.unpack('<18h',u.mem_read(0x48694,36))==id9*2
    chamada(0x4a854c)
    assert u.mem_read(0x544a0,len(send))==send
    out.clear(); events.clear()
    def snd(tipo,sub,raw):
        d(0x35c2a,tipo);d(0x35c2c,sub);d(0x35c34,len(raw))
        u.mem_write(0x3746c,raw)
        return chamada(0x42fa98)
    if ctrl=='pontos':
        for i in (253,254,255,256,275,276,277):
            assert snd(250,2,struct.pack("<6I",i,i,i,0,0,0))==0
            w=struct.unpack('<4H',u.mem_read(0x59df0,8))
            assert w==((214*i+127)//255,)*4
            pontos[str(i)]=w[0]
    assert snd(250,2,nivel)==0
    w,b=[struct.unpack('<4H',u.mem_read(a,8)) for a in (0x59df0,0x5df04)]
    cmd=struct.unpack('<6I',nivel)
    assert cmd==(cmd[0],)*3+(0,0,0) and b==(0,)*4 and w==((214*cmd[0]+127)//255,)*4
    if wb:
        d(0x35c27,1);d(0x35c28,7);d(0x35c30,0);d(0x35c34,len(wb))
        u.mem_write(0x3746c,wb)
        assert chamada(0x431df8)==0
        assert struct.unpack('<9h',u.mem_read(0x48694,18))==struct.unpack('>9h',wb)
    if buf:
        assert snd(3,0,buf)==0
    lut=bytes(u.mem_read(0x544a0,len(send)))
    u.mem_write(0x3746c,win)
    d(0x35c34,len(win))
    assert chamada(0x431098)==0
    desc=bytes(u.mem_read(0x574a4,71))
    assert desc[:44]==win[8:52] and desc[52:]==win[60:]
    linhas,tam=struct.unpack_from('>II',desc,44)
    # Entrada do despachante SCAN após a criação de tarefas do RTOS.
    pilha(0,0,0x100)
    u.reg_write(UC_X86_REG_EBP,0x80000)
    u.reg_write(UC_X86_REG_ESI,1)
    d(0x4bbb8,0x65000)
    trecho(0x4aac5b,0x48413f)
    assert r(0x577dc)==2 and r(0x577c0)==0 and u.mem_read(0x577f1,2)==bytes([0,100])
    assert 0x482aa2 in events and 0x4a6e09 in events
    raw=bytes(v for p,v in out if p in (0x8017,0x8018))
    assert len(raw)==len(leituras)==r(0x49398)*4*4096*2
    assert raw==raw[:8192]*8
    lin=struct.unpack('<4096H',raw[:8192])
    assert lin==tuple(min(4095,max(0,((x-base[0])*255+w[0]//2)//w[0])) for x in base)
    tone=bytes(v for p,v in out if p==0x801a)
    assert len(tone)==12288 and tone==tone[:4096]*3 and tone[:4096]==lut[:4096:2]+bytes([255])*2048
    mat=bytes(v for p,v in out if 0x8020<=p<=0x8025)
    csc=tuple(x//2 for x in struct.unpack('<9h',mat)) if mat else ()
    if ctrl=='csc':
        assert csc!=id9 and csc
    elif ctrl=='R24':
        assert csc==tuple(int(struct.unpack('>9h',wb)[i+3*j]+.5) for i in range(3) for j in range(3))
    else:assert csc==id9
    if buf==send:
        assert tone[:2048]==bytes(max(0,(i-2)//8) for i in range(2048))
    if buf is None:assert tone[:2048]==bytes(i//8 for i in range(2048))
    if buf==send22:assert tone[1024]>160
    assert u.mem_read(0x420000,len(fw))==fw
    info=dict(produto=idx,placa=board,transporte=hex(transporte),hw=row['hw'],controle=row['controle'],ordem=row['ordem'],
              caso=ctrl,modo=row['modo'],gamma=row['gamma'] if buf else 'inicial',cmd=cmd[0],branco=w[0],preto=b[0],
              linhas=linhas,bytes_bloco=tam,ram_1024=lin[1024],ram_2048=lin[2048],ram_3072=lin[3072],ram_sha=sha(raw[:8192]),
              lut_512=tone[512],lut_1024=tone[1024],lut_1536=tone[1536],lut_sha=sha(tone[:4096]),
              diferencas=sum(x!=i//8 for i,x in enumerate(tone[:2048])),matriz=' '.join(map(str,csc)),
              caminho=' '.join(map(hex,events)))
    print(idx,ctrl,row['ordem'],w[0],lin[2048],tone[1024],csc,flush=True)
    return info,tone[:4096]
pontos={}
if __name__=='__main__':
    res=[]
    for row in rows:
        dados,l=run(row,transporte=0x4d4f90 if row['produto']=='38' else 0x4d5008)
        res.append(dados)
        if len(res)==1:normal=l
    for caso in ('sem_send03','ram_curva','csc','pontos'):
        dados,l=run(rows[1],caso)
        res.append(dados)
        if caso!='sem_send03':assert l==normal
    with (here/'curvas.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=res[0],lineterminator='\n')
        w.writeheader();w.writerows(res)
    (here/'lut.json').write_text(json.dumps(list(normal))+'\n')
    (here/'pontos.json').write_text(json.dumps(pontos,indent=2)+'\n')
