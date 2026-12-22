"""Confere a recuperação, as trilhas de ajuste e os controles de largura e foco."""
from pathlib import Path
import csv,json,math,itertools
if not __debug__:raise ValueError('Asserções necessárias')
root=Path(__file__).resolve().parent.parent
def ler(p):return json.loads((root/p).read_text())
def tab(p):return list(csv.DictReader((root/p).read_text().splitlines()))
def perto(a,b):assert math.isclose(float(a),float(b),abs_tol=2e-9),(a,b)
def medida(d):
    a,b=d['bordas'];perto(d['AB'],min(a,b)/max(a,b))
    assert d['ok']==(d['veredictos']==['OK']*3)
    assert len(d['historico_AB'])==10 and len(bytes.fromhex(d['sha']))==32
    perto(d['AB'],d['historico_AB'][-1])
malha=ler('kit9/malha.json')
assert len(malha)==8
linhas=tab('kit9/leituras.csv')
base=tab('kit9/baseline.csv')
validos=0
for s,k in itertools.product(['050','100'],['pp','pn','np','nn']):
    nome='direto'+s+'.json'
    x=ler('kit27/'+nome)[k]
    a=ler('primeiro/'+nome)[k]
    r=ler('replica/'+nome)[k]
    assert a==r and x['inicial']==a['inicial'] and x['pos27']==a['final'] and x['ok'] and a['ok']
    m,=[v for v in malha if v['caso']==k and v['serie']==s]
    assert m['aceito'] and m['origem']=='primeiro'
    probes=m['leituras']
    assert probes[0]['geometria']==x['pos27'] and probes[-1]['geometria']==x['pos9']
    assert probes[-1]['passos']==m['escolha'] and probes[-1]['ok']
    for leitura in probes:
        medida(leitura)
        assert leitura['geometria'][1]==x['pos27'][1] and leitura['geometria'][0][:4]==x['pos27'][0][:4]
        assert leitura['bordas'][1]==107
    assert max(t['bordas'][0]for t in probes)==probes[-1]['bordas'][0]==108
    critico=(s=='100' and k in ('pp','pn'))
    if critico:
        old,=[t for t in base if (t['serie'],t['caso'],t['fase'],t['cenario'])==(s,k,'final','diagnostico')]
        perto(old['transicao'],.80)
        assert probes[0]['bordas']==[85,107] and probes[0]['veredictos']==['OK','OK','Failed']
        assert m['escolha']==[-3,0] and len(probes)==7
        assert x['pos9'][0][4]==.050100151 and x['pos9'][0][2]==.36 and x['final'][0][2]==0
    else:
        assert m['escolha']==[0,0] and len(probes)==2 and x['pos27']==x['pos9']==x['final']
    z=x['pos9']
    rechecks=[t for t in tab('kit27/direto'+s+'.csv') if t['caso']==k]
    assert len(rechecks)==4
    for j,t in enumerate(rechecks):
        assert json.loads(t['antes'])==z
        depois=json.loads(t['depois'])
        assert t['selecao']=='AB'[j%2] and t['modo']==('ajuste' if j<2 else 'releitura')
        assert t['ok']=='1' and t['ultima']=='54' and t['codigo46']=='3' and t['A']==t['B']=='0x18a6'
        assert len(bytes.fromhex(t['sha256_sinais']))==32 and int(t['leituras'])==sum(json.loads(t['por_etapa']).values())
        assert depois[1-j%2]==z[1-j%2]
        if j>=2:assert z==depois and t['movimentos']=='0'
        z=depois
    assert x['final']==z and rechecks[2]['sha256_sinais']==rechecks[3]['sha256_sinais']
    d,=[v for v in linhas if (v['serie'],v['caso'],v['fase'],v['cenario'])==(s,k,'final','diagnostico')]
    assert json.loads(d['geometria'])==z and d['sha256_9']==probes[-1]['sha']
    validos+=1
for u in ler('kit9/recuperar.json'):
    assert u['origem']=='replica' and u['escolha']==[-3*u['lado'],0] and u['aceito']
    for d in u['leituras']:medida(d)
    assert u['leituras'][-1]['bordas']==[108,107]
assert len(ler('kit9/recuperar.json'))==4
larg=ler('kit27/largura.json');ctrl=ler('kit27/sem_refinar.json')
assert len(larg)==4 and len(ctrl)==2
for v in larg+ctrl:
    g=ler('kit27/direto100.json')[v['caso']]
    assert v['base']==g['pos9' if v['delta'] else 'pos27']
    assert v['ok27'] and v['ultima']==54 and len(v['releituras'])==2 and all(ok and q==54 for ok,q,h in v['releituras'])
    assert v['ok9']==all(m=='OK' for k,x,m in v['leituras'])
    if v['delta']:
        assert v['ok9'] and v['zoom']>0 and abs(v['delta'])==.001 and '48' in v['etapas'].split()
    else:
        assert not v['ok9'] and v['final']==v['base']
        perto(dict((k,x)for k,x,m in v['leituras'])['AB'],85/107)
print('Continuidade 27 → 9 → 27 → 9 validada em',validos,'pares. 4 controles de largura e 2 sem refinamento.')
e=tab('kit9/estabilidade.csv')
assert len(e)==1082
for fase,total,ok in [('antes',130,68),('depois',520,520),('continuo',240,220),('desfoque_A',96,74),('desfoque_B',96,72)]:
    l=[d for d in e if d['serie']==fase]
    assert len(l)==total and sum(int(d['passa'])for d in l)==ok
    if fase=='depois':
        assert len(set((d['grupo'],d['x_mm'],d['escala'])for d in l))==520
        perto(min(float(d['valor_AB']) for d in l),107/110)
    for d in l:
        assert int(d['passa'])==int(d['A']==d['B']==d['AB']=='OK')
        if fase!='continuo':
            a,b=int(d['borda_A']),int(d['borda_B'])
            perto(d['valor_AB'],min(a,b)/max(a,b))
for k,g in itertools.groupby([v for v in e if v['serie']=='continuo'],lambda v:v['grupo']):
    seq=list(g);assert len(seq)==30
    hist=[]
    for x in seq:
        a,b=int(x['borda_A']),int(x['borda_B'])
        nova=min(a,b)/max(a,b)
        hist=hist[1:]+[nova] if hist else [nova]*10
        perto(x['valor_AB'],sum(hist)/10)
    perto(seq[-1]['valor_AB'],107/108)
print('520/520 posições e escalas, 240 leituras com histórico e 192 perturbações de foco.')
