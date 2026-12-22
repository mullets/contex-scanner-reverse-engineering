"""Executa seletores e página C1 do firmware 6G e os dois consumidores no SM."""
from pathlib import Path
import hashlib,json,struct,sys
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESI,UC_X86_REG_EIP,UC_X86_REG_ESP
here=Path(__file__).resolve().parent
def original(nome,sha):
    raw=nome.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    return raw
fw=original(here.parent/'1335ff.bin','0372b6cfd1e70e23b997348962ade8cc94c47f322149af9242fdb3215258dcb1')
sm=original(Path(sys.argv[1]) if len(sys.argv)>1 else here.parent/'serieSM'/'SM.exe','ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70')

def criar(base,tamanho,raw):
    u=Uc(UC_ARCH_X86,UC_MODE_32)
    u.mem_map(0,0x100000,3)
    u.mem_map(base,tamanho,UC_PROT_READ|UC_PROT_EXEC)
    u.mem_write(base,raw)
    return u

def trecho(u,a,b):
    u.emu_start(a,b,count=200000)
    assert u.reg_read(UC_X86_REG_EIP)==b

def chamada(u,pc,*args):
    sp,ret=0x80000,0x90000
    u.reg_write(UC_X86_REG_ESP,sp)
    u.mem_write(sp,struct.pack('<'+'I'*(1+len(args)),ret,*args))
    trecho(u,pc,ret)
    return u.reg_read(UC_X86_REG_EAX)

def pagina(idx):
    u=criar(0x420000,0x200000,fw)
    # Dois registros de inicialização contidos no firmware, antes da escolha do perfil.
    for offset in (0xbc56c,0xbc584):
        op,dest,n=struct.unpack_from('<BIH',fw,offset)
        assert (op,n)==(6,17) and dest in (0xd718,0xd770)
        u.mem_write(dest,fw[offset+7:offset+7+n])
    # Índice da linha do produto. Não há inicialização de equipamento.
    u.reg_write(UC_X86_REG_ESI,idx)
    trecho(u,0x437da3,0x437de7)
    perfil=int.from_bytes(u.mem_read(0x488b4,4),'little')
    assert perfil==0x4ca5e0
    assert bytes(u.mem_read(0x4887c+29,9))==b'hp 815mfp'
    buf=0x3746c
    assert chamada(u,0x43a318,0xc1,buf)==1
    pg=bytes(u.mem_read(buf,116))
    assert pg[:4]==bytes.fromhex('06c10070')
    assert pg[8]==u.mem_read(0x488f8,1)[0]==1
    assert int.from_bytes(pg[0x10:0x14],'big')==2
    assert pg[0x44]==3 and pg[0x55]==1
    assert int.from_bytes(pg[0x1c:0x20],'big')==50400
    assert u.mem_read(0x420000,len(fw))==fw
    return pg,perfil

def ler_sm(pg):
    u=criar(0x400000,0xb0000,sm[:0x65000])
    obj=0x60000
    u.mem_write(obj+0x1c8,struct.pack('<I',0x70000))
    u.mem_write(0x70000,pg)
    vals=[]
    for pc in (0x42f690,0x42f6d0):
        u.reg_write(UC_X86_REG_ECX,obj)
        vals.append(chamada(u,pc)&255)
    return vals

itens=[]
for idx in (38,39):
    pg,perfil=pagina(idx)
    vals=ler_sm(pg)
    assert vals==[3,1]
    controles=[]
    for offset,test in ((3,60),(0x44,1),(0x44,2),(0x44,4),(0x44,5)):
        alterado=bytearray(pg)
        alterado[offset]=test
        v=ler_sm(bytes(alterado))
        assert v==([1,0] if offset==3 or test<2 else [test,1])
        controles.append(dict(offset=hex(offset),valor=test,sm=v))
    itens.append(dict(indice=idx,entrada=hex(0x4cb0e8+92*idx),perfil=hex(perfil),produto='hp 815mfp',
                      tamanho=pg[3]+4,campos={'0x03':pg[3],'0x08':pg[8],'0x13':pg[0x13],'0x1c_be32':int.from_bytes(pg[28:32],'big'),'0x44':pg[0x44],'0x55':pg[0x55]},
                      sm_42f690=vals[0],sm_42f6d0=vals[1],controles=controles))
(here/'c1.json').write_text(json.dumps(itens,indent=2)+'\n')
print('C1',itens[0]['campos'],'SM',vals)
