"""Confere arquivos publicados com a biblioteca padrão, sem firmware."""
import csv,hashlib,json,struct
from pathlib import Path
raiz=Path(__file__).resolve().parent
r=list(csv.DictReader((raiz/'curvas.csv').open()))
assert len(r)==20 and all(x['caso']=='SM' for x in r[:16])
assert [x['caso'] for x in r[16:]]==['sem_send03','ram_curva','csc','pontos']
assert json.loads((raiz/'pontos.json').read_text())=={str(n):(214*n+127)//255 for n in (253,254,255,256,275,276,277)}
def sha(b):
    return hashlib.sha256(b).hexdigest()
def curva(tipo):
    ram=[int(255*(i/4095)**(1/2.2)) if tipo=='2.2' else i//16 for i in range(4096)]
    if tipo!='inicial':
        a=1000*ram[0]
        for i in range(1,len(ram)):
            a=max(a-156,min(a+156,1000*ram[i]))
            ram[i]=(a+500)//1000
    return bytes(ram[::2]+[255]*2048)
t=json.loads((raiz/'lut.json').read_text())
assert bytes(t)==curva('1.0') and t[:2048]==[max(0,(i-2)//8) for i in range(2048)]
for j,x in enumerate(r):
    if j<16:
        assert int(x['ordem'])==j%4+1 and int(x['cmd'])==[255,276,254,276][j%4]
        assert x['gamma']==('2.2' if j==12 else '1.0')
    assert int(x['bytes_bloco'])==1048576 and int(x['linhas'])==103
    assert x['preto']=='0'
    w=int(x['branco'])
    assert w==(214*int(x['cmd'])+127)//255
    v=[i*i//4095 if x['caso']=='ram_curva' else i for i in range(4096)]
    y=[min(4095,(255*z+w//2)//w) for z in v]
    assert sha(struct.pack('<4096H',*y))==x['ram_sha']
    assert all(int(x['ram_'+str(i)])==y[i] for i in (1024,2048,3072))
    u=curva(x['gamma'])
    assert sha(u)==x['lut_sha'] and int(x['diferencas'])==sum(a!=i//8 for i,a in enumerate(u[:2048]))
    assert all(int(x['lut_'+str(i)])==u[i] for i in (512,1024,1536))
    assert x['matriz']==('230 0 0 13 256 0 13 0 256' if x['caso']=='csc' else '256 0 0 0 256 0 0 0 256')
    assert x['caminho'].endswith('0x4a67bc 0x4a6e09 0x4829ec 0x482aa2 0x48151c 0x48154c')
print('20 casos conferidos, 7 pontos FA02. Sem execução no equipamento.')
