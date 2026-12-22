"""Executa seletores e páginas C1 e C4 do firmware 6G e os dois consumidores no SM."""
from pathlib import Path
import hashlib,json,struct,sys
from unicorn import Uc,UC_ARCH_X86,UC_MODE_32,UC_PROT_READ,UC_PROT_EXEC
from unicorn.x86_const import UC_X86_REG_EAX,UC_X86_REG_ECX,UC_X86_REG_ESI,UC_X86_REG_EDI,UC_X86_REG_EIP,UC_X86_REG_ESP
here=Path(__file__).resolve().parent
def original(nome,sha):
    raw=nome.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==sha
    return raw
fw=original(here.parent/'1335ff.bin','0372b6cfd1e70e23b997348962ade8cc94c47f322149af9242fdb3215258dcb1')
sm=original(here/"SM.exe",'ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70')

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

def pagina(idx,placa):
    u=criar(0x420000,0x200000,fw)
    # Dois registros de inicialização contidos no firmware, antes da escolha do perfil.
    for offset in (0xbc56c,0xbc584):
        op,dest,n=struct.unpack_from('<BIH',fw,offset)
        assert (op,n)==(6,17) and dest in (0xd718,0xd770)
        u.mem_write(dest,fw[offset+7:offset+7+n])

    # Ligações das tabelas da versão 1335 para os dois registros do HP 815mfp.
    trecho(u,0x436ea3,0x436ead)
    trecho(u,0x436f63,0x436f6d)
    u.reg_write(UC_X86_REG_EDI,placa)
    trecho(u,0x4379a3,0x4379b6)
    u.reg_write(UC_X86_REG_ESI,idx)
    trecho(u,0x437da3,0x437e7e)
    assert bytes(u.mem_read(0x4887c+29,9))==b'hp 815mfp'
    assert int.from_bytes(u.mem_read(0x493bc,4),'little')==0x4c96b0
    assert int.from_bytes(u.mem_read(0x48538,4),'little')==4096
    assert int.from_bytes(u.mem_read(0x485a8,4),'little')==4096
    pages={}
    for id in (0xc1,0xc3,0xc4):
        buf=0x3746c
        assert chamada(u,0x43a318,id,buf)==1
        head=bytes(u.mem_read(buf,4));assert head[:3]==bytes([6,id,0])
        pages[id]=bytes(u.mem_read(buf,4+head[3]))
    pg=pages[0xc4]
    assert pg[3]==54 and int.from_bytes(pg[36:40],'big')==4096
    assert pages[0xc1][0x44]==3
    v=criar(0x400000,0xb0000,sm[:0x65000])
    v.mem_write(0x60000+0x1d4,struct.pack('<I',0x68000))
    v.mem_write(0x68000,pg)
    v.reg_write(UC_X86_REG_ECX,0x60000)
    n=chamada(v,0x42cb80)
    assert n==4096
    return pages,n
if __name__=='__main__':
    out=[]
    for idx in (38,39):
        for placa in range(19):
            pages,n=pagina(idx,placa)
            assert int.from_bytes(pages[0xc3][8:12],"big")==424
            out.append(dict(produto=idx,placa=placa,canal=n,ppi=424,bytes=3*n,classe=pages[0xc1][0x44]))
    (here/'c4.json').write_text(json.dumps(out,indent=2)+'\n')
    print(len(out),'combinações, 4096 posições por canal, 12 288 bytes')
