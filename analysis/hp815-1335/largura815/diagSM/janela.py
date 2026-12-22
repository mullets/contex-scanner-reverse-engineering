"""Mede a seleção da largura no SM 02747 e captura comandos até scanScan."""
from pathlib import Path
from hashlib import sha256
import csv,os,sys,struct
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
base=Path(sys.argv[1]).resolve() if __name__=='__main__' and len(sys.argv)==2 else here.parent
sys.path[:0]=[str(base/'kitSM'),str(base/'cadeiaSM')]
os.chdir(base/'kitSM')
from requisicao import Coleta,DEV,PIC,Z,paginas,UC_X86_REG_EBP,UC_X86_REG_ESI,UC_HOOK_CODE,SP,PC,AX

G=0x730000
class Ensaio(Coleta):
    def alloc(s,n):
        if n<40000000:return super().alloc(n)
        s.u.mem_map(0x4000000,(n+4095)&~4095,3)
        return 0x4000000
    def api(s,u,p,n,d):
        sp=s.get(SP)
        if p==0x301614: # scanTestUnitReady, transporte emulado pronto.
            s.set(PC,s.r(sp));s.set(SP,sp+4);s.set(AX,0);return
        if p==0x3015f8 and s.r(sp)==0x42d22f:
            arg=s.r(sp+8)
            super().api(u,p,n,d)
            s.write(arg+1,bytes([s.presenca])) # Resposta ao pedido 0x80 do estado.
            return
        super().api(u,p,n,d)
def gravar(nome,campos,reg):
    with (here/nome).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(campos.split())
        w.writerows(reg)
def perfis():
    for n in (38,39):
        for i in range(19):
            p,N=paginas.pagina(n,i)
            c=p[0xc1]
            s=Ensaio();s.w(DEV+0x1c8,0x760200);s.write(0x760200,c)
            w=s.call(0x42d100,ecx=DEV)
            largura=s.call(0x430010,ecx=DEV)
            dpi=int.from_bytes(p[0xc3][8:12],'big')
            assert w==50400 and largura==42 and N==4096 and dpi==424 and c[0x42]==79
            yield [n,i,c[28:32].hex(),w,largura,c[0x42],c[0x44],dpi,N,sha256(c).hexdigest()]
def obter(nome,n=38,i=0,controle=False,presenca=0x12):
    s=Ensaio()
    s.preparar(n,i)
    s.presenca=presenca
    c=s.r(DEV+0x1c8)
    if controle:s.write(c+28,(40*1200).to_bytes(4,'big'))
    w=s.call(0x42d100,ecx=DEV)
    assert w==(48000 if controle else 50400)
    s.w(G+0x1638,DEV)
    s.w(G+0x152c,1) # Identificação em cinza na instância do assistente.
    assert s.r(0x464f94)==0 and not s.read(DEV+0x3c,1)[0]
    args=[]
    def observar(u,p,*a):
        if p==0x41e5f3:
            bp=s.get(UC_X86_REG_EBP)
            args.append((*s.dd(bp+8,4).tolist(),s.r(bp+40),s.r(bp+44)))
    s.u.hook_add(UC_HOOK_CODE,observar,begin=0x41e5f3,end=0x41e5f3)
    if not presenca:
        ret=s.call(0x423a00,0x757000,ecx=G)
        assert ret==0x3a00 and not s.cmd and not args
        yield [nome,n,i,presenca,w,'sem_folha',hex(ret),0,*(['']*10)]
        return
    s.call(0x423a00,0x757000,ecx=G,until=0x41e9b5)
    assert args==[(w/1200-8.,0.,8.,16.,9,200)]
    h=s.heap
    for k,nome_pedido in enumerate(('identificar','captar1','captar2','reler1','reler2')):
        if k:
            # Cada comando termina no SCAN. A área reservada aos pixels pode ser reutilizada.
            s.heap=h
            s.run(1+(k-1)%2,k>2)
        assert s.cmd[-1]==('scanScan',1,b'\0')
        (registro,)=[z for z in s.cmd if z[0]=='scanSetWindow']
        _,tam,dados=registro
        assert tam==len(dados)==79
        ret=struct.unpack_from('>HHIIII',dados,10)
        assert ret==((424,424,3120 if controle else 3960,1201+k,9600,8400) if k else (200,200,w-9600,1,9600,19200)),ret
        assert s.r(0x464f94)==k+1
        yield [nome,n,i,presenca,w,nome_pedido,'SCAN',k+1,tam,*ret,dados[33],dados[34],sha256(dados).hexdigest()]
def cortes():
    s=Ensaio();s.preparar()
    for altura in [1599,1600,2599,2600,2601,3200]:
        s.set(UC_X86_REG_ESI,G);s.set(UC_X86_REG_EBP,0x747000)
        s.w(0x747008,0x757000)
        s.w(G+0x14fc,1600*altura);s.w(G+0x1518,1600,1600);s.w(G+0x1528,200,1)
        s.call(0x423da3,ecx=G,until=0x423e3a)
        h=s.r(G+0x1520)
        assert h==(1600 if altura>2600 else altura) and s.r(G+0x14fc)==1600*h
        yield [altura,h]
def run():
    gravar('perfis.csv','produto placa C1_1C largura_1200 SM_arredondada C1_42 C1_44 C3_dpi C4_n sha256_C1',perfis())
    gravar('corte.csv','linhas_recebidas linhas_busca',cortes())
    reg=[]
    for cond in [('hp38',),('hp39',39,18),('outra_presenca',38,0,False,1),('C1_sintetica40',38,0,True),('sem_folha',38,0,False,0)]:
        reg.extend(obter(*cond))
    gravar('pedidos.csv','caso produto placa estado_80_1 largura_1200 pedido termino contador bytes ppiX ppiY X Y L H composicao bits sha256_window',reg)
if __name__=='__main__':run()
