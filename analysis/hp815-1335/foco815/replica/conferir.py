"""Validação independente sem Unicorn, DLL ou manipulação do equipamento."""
import csv,hashlib,json
from pathlib import Path
aqui=Path(__file__).resolve().parent
sha=lambda arquivo:hashlib.sha256(arquivo.read_bytes()).hexdigest()
def jsonlocal(nome):
    return json.loads((aqui/(nome+'.json')).read_text())
def tabela(nome):
    with (aqui/(nome+'.csv')).open() as f:return list(csv.DictReader(f))
insumos=jsonlocal('insumos')
assert {k:v['sha256'] for k,v in insumos.items()}=={
    '815-01-R03.pdf':'66a8b1e2f4bbed80a2c2c559ebe2e9193921ce02b1d31200280f2fa627d5ad66',
    '815-02-R01.pdf':'9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff'}
for nome,info in insumos.items():
    arquivo=aqui.parent/'kit'/nome
    if arquivo.exists():assert sha(arquivo)==info['sha256']
manifesto=aqui.parent/'kit'/'codigos.json'
if manifesto.exists():
    for linha in json.loads(manifesto.read_text()):
        nome=linha['codigo']+'.pdf'
        if nome in insumos:assert insumos[nome]==dict(sha256=linha['pdf'],mm=linha['mm'])
# Referências da bancada anterior com títulos originais.
for arq,digest in {
    'direto050.csv':'45d1ab3097c726c77b8c61ab9eea93fcb49e8ec9aa166545cadac770868bc7bb',
    'direto100.csv':'39725f70211aa01f1c6a52676483e6754617b38a7a031684c3952a065b79b2f2',
    'direto120.csv':'d5e19111fde479e0abf0836136eb595f6b8303237e51f5f0ee4e822c8a3a72f6',
    'direto050.json':'f761621130c46c652cac02f7233b25ed3baee71d4214d8efc93facccb2914927',
    'direto100.json':'55698ce7df807467744f8c88099c4c814aa6fefa94069b69306c100d166c8525',
    'direto120.json':'e096b392ab22cc35d98dd73809fa0c7a6c5ee0c03ea281d2650c36a2992b3c4d',
}.items():
    assert sha(aqui/arq)==digest,arq
def avaliar(caso,n,dados,linhas):
    r=[x for x in linhas if x['caso']==n]
    ordem=[('ajuste','A'),('ajuste','B'),('releitura','A'),('releitura','B')]
    assert r and [(x['modo'],x['selecao']) for x in r]==ordem[:len(r)]
    atual=dados['inicial']
    for x in r:
        assert atual==json.loads(x['antes'])
        fim=json.loads(x['depois'])
        outra=1 if x['selecao']=='A' else 0
        assert atual[outra]==fim[outra]
        if x['movimentos']=='0':
            assert atual==fim and x['passos_zoom']=='0'
        if x['modo']=='releitura':assert x['movimentos']=='0'
        caminho=x['etapas'].split()
        assert caminho[-1]==x['ultima']
        counts=json.loads(x['por_etapa'])
        assert sum(counts.values())==int(x['leituras']) and len(x['sha256_sinais'])==64
        if '46' in caminho:
            assert x['guia']=='23' and int(x['foco'])>=2
            assert caminho.index('12')<caminho.index('14')<caminho.index('15')<caminho.index('17')<caminho.index('46')
        ok=(x['ultima']=='54' and x['codigo46']=='3' and x['A']==x['B']=='0x18a6')
        assert ok==(x['ok']=='1')
        atual=fim
    assert atual==dados['final']
    assert dados['ok']==(len(r)==4 and r[0]['A']=='0x18a6' and all(x['ok']=='1' for x in r[1:]))
    if dados['ok']:assert r[-2]['sha256_sinais']==r[-1]['sha256_sinais']
    if caso=='direto120':assert len(r)==1 and r[0]['ultima']=='13'
    if caso=='direto100':
        assert r[0]['A']=='0x18a6' and r[0]['B']=='0x18a7'
        assert all('44' in x['etapas'].split() for x in r[:2])
    if n=='travado':assert not dados['ok'] and r[-1]['ultima']=='48'
    if n=='branco':assert r[-1]['ultima']=='13'
    if n=='troca':assert r[-1]['ultima']=='46' and r[-1]['codigo46']=='4'
    return dados['ok']
for arq in ['direto050','direto100','direto120','controles']:
    dados=jsonlocal(arq)
    linhas=tabela(arq)
    aprovados=[n for n,d in dados.items() if avaliar(arq,n,d,linhas)]
    assert aprovados=={'direto120':[],'controles':['nominal']}.get(arq,['pp','pn','np','nn'])
    print(arq,aprovados,len(linhas),'seleções',sum(int(r['leituras']) for r in linhas),'aquisições')
