"""Conferência das medições com a biblioteca padrão."""
import csv,hashlib
from pathlib import Path
if not __debug__:raise SystemExit('Execute sem otimização.')
a=Path(__file__).resolve().parent
def ler(nome,h,n):
    dados=(a/nome).read_bytes().replace(b'\r\n',b'\n')
    assert hashlib.sha256(dados).hexdigest()==h,nome
    rows=list(csv.DictReader(dados.decode().splitlines()))
    assert len(rows)==n
    return rows
p=ler('perfis.csv','b6ac308c0aaea155ed405aa94f10e6bb92d0b3f90470caea208e029ceb36f8b9',38)
assert {(int(r['produto']),int(r['placa'])) for r in p}=={(n,i) for n in (38,39) for i in range(19)}
for r in p:
    assert int(r['largura_1200'])==int(r['C1_1C'],16)==1200*int(r['SM_arredondada'])==50400
    assert r['C1_42']=='79' and r['C3_dpi']=='424'
q=ler('pedidos.csv','991d6e377f739c7b03cb861f5d97e6340edd9d629656660c8d4d231fb9c71fd4',21)
for r in q:
    if r['caso']=='sem_folha':
        assert r['termino']=='0x3a00' and r['contador']=='0' and not r['X']
        continue
    c=int(r['contador'])
    t=tuple(int(r[k]) for k in 'bytes ppiX ppiY X Y L H composicao bits'.split())
    w=int(r['largura_1200'])
    assert t==((79,200,200,w-9600,1,9600,19200,2,8) if c==1 else (79,424,424,3960 if w==50400 else 3120,1200+c,9600,8400,5,24))
for j in range(5): assert len({q[j+i]['sha256_window'] for i in (0,5,10)})==1
for r in ler('corte.csv','bd62ffeda77ba24bd339435df76b611e5b473d1cd89fbee0aaf12597e3fb4e61',6):
    h=int(r['linhas_recebidas'])
    assert int(r['linhas_busca'])==(h if h<=2600 else 1600)
pos=ler('posicoes.csv','a9b61f586858cb7a5d4259498854042d62411f8025ca2697b3e165a818386628',4)
for r in pos:
    path=a.parent/'kit'/r['arquivo']
    if path.exists():assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
    m=float(r['margem_mm'])
    assert round(float(r['largura_pol'])*25.4+2*m,3)==1066.8
    for x in ('X0','X1'):
        assert round(float(r[x+'_pdf'])+m,3)==float(r[x+'_scanner'])
for i in (0,1):
    for k in ('alvo','X0_scanner','X1_scanner','Y0_pdf','Y1_pdf'):
        assert pos[i][k]==pos[i+2][k]
f=ler('limite.csv','3d273c4a7fbb9d88f6798dca39b306b42bc02f78fbc9708fe704feaea81afd23',12)
for r in f:
    if r['curva']=='oculto':assert r['identificado']=='0' and not r['IT8']
    else:assert r['identificado']=='1' and r['classe']==r['versao']=='2' and r['IT8']=='IT8DATA.it8'
assert sum(int(r['identificado']) for r in f)==10
print('38 perfis, 20 pedidos, uma ausência de folha, seis cortes, quatro posições e 12 testes do marcador conferidos.')
