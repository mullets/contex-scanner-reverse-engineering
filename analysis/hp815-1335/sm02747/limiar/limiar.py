from concurrent.futures import ProcessPoolExecutor
from gerar_r21 import SHA20,R20,R21
import sys,struct,fitz,numpy as np,csv
from unicorn import *
from unicorn.x86_const import *
from scipy.ndimage import gaussian_filter
u=Uc(UC_ARCH_X86,UC_MODE_32)
o=0x100000;st=0x208000;end=0x300000;arr=0x110000;buf=0x120000;out=0x119000
for a,n in [(o,0x40000),(st-0x8000,0x10000),(end,4096),(0x400000,0xb0000)]:u.mem_map(a,n)
from pathlib import Path
import hashlib
data=Path('SM.exe').read_bytes()
assert hashlib.sha256(data).hexdigest()=='ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'
# .text, .rdata, .data. O espaço da BSS começa zerado, os recursos não são usados.
u.mem_write(0x400000,data[:0x65000])
assert not any(u.mem_read(0x465000,0x1000))
R22=Path('../alvo/CAMP_HP815_4200_Contex_R22.pdf')

def w(a,*v):u.mem_write(a,struct.pack('<'+'I'*len(v),*[x&0xffffffff for x in v]))
def r(a):return int.from_bytes(u.mem_read(a,4),'little')
w(0x45547c,end+4);u.mem_write(end+4,b'\xc3')
def ftol(u,pc,size,data):
 status=u.reg_read(UC_X86_REG_FPSW);t=(status>>11)&7
 mant,exp=u.reg_read(UC_X86_REG_FP0+t)
 value=int((-1 if exp>>15 else 1)*mant*2.**((exp&32767)-16383-63))
 u.reg_write(UC_X86_REG_FPSW,(status&~0x3800)|(((t+1)%8)<<11))
 u.reg_write(UC_X86_REG_EAX,value&0xffffffff);u.reg_write(UC_X86_REG_EDX,(value>>32)&0xffffffff)
w(0x455484,end+16);u.mem_write(end+16,b'\xc3')
u.hook_add(UC_HOOK_CODE,ftol,begin=end+16,end=end+16)
img=0x500000
u.mem_map(img,0x2000000)
def stub(u,a,n,data):
 sp=u.reg_read(UC_X86_REG_ESP)
 u.reg_write(UC_X86_REG_ESP,sp+4);u.reg_write(UC_X86_REG_EIP,r(sp))
for pc in [0x41aff0,0x425b00]:u.hook_add(UC_HOOK_CODE,stub,begin=pc,end=pc)
u.mem_protect(0x401000,0x54000,5)
def trace(u,a,size,unused):
 events.append(hex(a))
 if a==0x424111:u.emu_stop()
for a in [0x424111,0x423f1e,0x423f67,0x423fc0,0x423ff7,0x424019,0x424863,0x424875]:
 u.hook_add(UC_HOOK_CODE,trace,begin=a,end=a)
def test(label,A):
 global events
 events=[]
 h,b=A.shape
 u.mem_write(o,bytes(0x4000));u.mem_write(st-0x1000,bytes(0x3000));u.mem_write(img,A.tobytes()+bytes(200000))
 w(st,end);u.reg_write(UC_X86_REG_ESP,st);u.reg_write(UC_X86_REG_ECX,o+0x4f0);u.emu_start(0x40c370,end,count=20000);assert u.reg_read(UC_X86_REG_EIP)==end
 ebp=st+0x1800
 w(ebp+8,out);w(out,0);w(o+0x14f8,A.size,A.size,img);w(o+0x1518,b,b,h);w(o+0x1528,200,1);w(o+0x1678,100)
 for reg,v in [(UC_X86_REG_ESP,st),(UC_X86_REG_ESI,o),(UC_X86_REG_EBP,ebp),(UC_X86_REG_FPCW,0x37f),(UC_X86_REG_FPTAG,65535),(UC_X86_REG_FPSW,0)]:u.reg_write(reg,v)
 u.ctl_flush_tb()
 try:u.emu_start(0x423da3,0x424877,timeout=10000000)
 finally:
  pc=u.reg_read(UC_X86_REG_EIP)
 assert pc in (0x424877,0x424111)
 return hex(pc)
def ler(path, sha):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
    with fitz.open(path) as doc:
        pix=doc[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY)
        assert (pix.height,pix.width)==(4725,8400)
        return np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width)[:1600,6800:8400].copy()

def carga():
    global imagens
    imagens={'R22':ler(R22,'e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420'),
             'R20':ler(Path('..')/R20,SHA20),
             'R21':ler(Path(R21),'c3861da6ded0cc9d9c8b1e6d54a36b83f79910842a05209e579f04e8b53528d7')}

    # A revisão muda letras na janela superior direita, mas mantém o marcador.
    antigo,novo=imagens['R21'],imagens['R22']
    assert np.array_equal(antigo[500:760,560:1070],novo[500:760,560:1070])
    assert np.count_nonzero(antigo!=novo)==514

def dupla(a):
    # Menor limiar para obter dois segmentos de 100 px em x e x+20.
    # As duas buscas podem escolher linhas diferentes.
    assert a.shape == (1600,1600)
    j=a.reshape(1600,80,20).max(axis=2)
    seg=np.lib.stride_tricks.sliding_window_view(j,5,axis=1).max(axis=2)
    col=seg.min(axis=0)
    return int(np.maximum(col[1:],col[:-1]).min())

def transformar(a,caso,B,W):
    if caso=='nominal':return a
    if caso=='zerado':return np.zeros_like(a)
    if caso=='branco':return np.full_like(a,255)
    if caso=='sem_marcador':
        z=a.copy();z[510:751,575:1060]=255;return z
    if caso=='sem_dados':
        z=a.copy();z[536:723,575:1060]=255;return z
    if caso.startswith('anterior'):
        z=a
        if caso=='anterior_blur': z=gaussian_filter(a,2)
        if caso=='anterior_ruido':z=np.clip(a+np.random.default_rng(815).normal(0,9,a.shape),0,255).astype('u1')
        if caso=='anterior_inclinado':
            from scipy.ndimage import rotate
            z=rotate(a,.4,reshape=False,order=1,cval=255)
        return (60+.52*z).astype('u1')
    assert 0<=B<W<=255
    lut=((np.maximum(0,np.arange(256)-32)*(W-B)+111)//223+B).astype('u1')
    return lut[a]

def executar(param):
    pdf,caso,B,W=param
    z=transformar(imagens[pdf],caso,B,W)
    pred=dupla(z)
    pc=test(caso,z)
    T=r(o+0x1678)
    assert T==int(z.sum())//(2*z.size)
    assert not any(u.mem_read(0x465000,0x1000))
    assert u.mem_read(0x401000,0x54000)==data[4096:0x55000]
    versao=r(o+0x4f4)
    it8=bytes(u.mem_read(o+0x4fc,12)).split(b'\0')[0].decode('ascii','replace')
    lab=struct.unpack('<6d',u.mem_read(o+0x560,48))
    flags=''.join(str(i) for i in u.mem_read(o+0x4f8,4))
    ok=(pc=='0x424111' and versao==2 and it8=='IT8DATA.it8' and flags=='1111' and lab==(95,0,0,21,0,0))
    pares=int('0x423f1e' in events)
    assert pares==int(T>0 and T>=pred),(param,T,pred,pares)
    return [pdf,caso,int(z.min()),int(z.max()),T,pred,pares,int('0x423f67' in events),
            int('0x423fc0' in events),int('0x424019' in events),pc,versao,it8,flags,*lab,int(ok)]

def casos():
    for pdf in ('R22','R20','R21'):
        for c in ['nominal','anterior','anterior_blur','anterior_ruido','anterior_inclinado',
                  'zerado','branco','sem_marcador','sem_dados']:
            yield (pdf,c,None,None)
        # Varredura unitária de preto com o fundo branco fixo.
        for b in range(0,134):
            yield (pdf,'preto',b,255)
        # Varredura unitária de branco com a tinta fixa no piso da renderização.
        for w in range(52,120):
            yield (pdf,'branco_variavel',32,w)
        for w in range(120,256,5):
            yield (pdf,'branco_variavel',32,w)
        for w in (96,128,160,192,224):
            limites=[w//3,w//2]
            for b in sorted(set(range(0,w//2+6,8))|{m+d for m in limites for d in range(-5,6)}|{76}):
                yield (pdf,'combinado',b,w)

if __name__=='__main__':
    with open('limiar.csv','w') as arquivo, ProcessPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv)>1 else 3, initializer=carga) as pool:
        escritor=csv.writer(arquivo,lineterminator='\n')
        escritor.writerow('pdf caso preto branco T dupla_min dupla_x86 espessura_medida espessura_ok localizou pc versao arquivo flags Lw aw bw Lb ab bb V2'.split())
        for linha in pool.map(executar,casos()):
            escritor.writerow(linha)
            arquivo.flush()
