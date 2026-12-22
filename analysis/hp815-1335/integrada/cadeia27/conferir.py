"""Valida continuidade geométrica, etapas, retornos do assistente e dados exportados."""
import csv,json
from pathlib import Path
aqui=Path(__file__).resolve().parent
def tabela(nome):
    with (aqui/(nome+'.csv')).open() as f:return list(csv.DictReader(f))
def pares(nome):
    return json.loads((aqui/(nome+'.json')).read_text())
def avaliar(n,arq,rotas,foco):
    caso=pares(arq)[n]
    blocos=[r for r in tabela(rotas) if r['caso']==n]
    inicial=caso['inicial']
    if foco:
        medicoes=[r for r in tabela(foco) if r['caso']==n and r['leitura']!='fim']
        assert medicoes[-1]['A']==medicoes[-1]['B']==medicoes[-1]['AB']=='OK'
        assert all(v['divergencias10']=='0' for v in medicoes)
        for cam in inicial:cam[4]=float(medicoes[-1]['sigma'])
    seq=[('ajuste','A'),('ajuste','B'),('releitura','A'),('releitura','B')]
    assert [(r['modo'],r['selecao']) for r in blocos]==seq[:len(blocos)]
    atual=inicial
    for r in blocos:
        assert atual==json.loads(r['antes'])
        fim=json.loads(r['depois'])
        outra=1 if r['selecao']=='A' else 0
        assert atual[outra]==fim[outra]
        if r['movimentos']=='0':assert atual==fim and r['passos_zoom']=='0'
        ip=r['etapas'].split()
        assert ip[-1]==r['ultima']
        assert sum(json.loads(r['por_etapa']).values())==int(r['leituras'])
        if '46' in ip:
            assert r['codigo46']=='3' and r['guia']=='23' and int(r['foco'])>=2
            assert ip.index('12')<ip.index('14')<ip.index('15')<ip.index('17')<ip.index('46')
        ok=(ip[-1]=='54' and r['codigo46']=='3' and r['A']==r['B']=='0x18a6')
        assert ok==(r['ok']=='1')
        atual=fim
    assert atual==caso['final']
    assert caso['ok']==(len(blocos)==4 and all(r['ok']=='1' for r in blocos[1:]))
    if arq=='direto120':assert len(blocos)==1 and blocos[0]['ultima']=='13'
    if arq=='direto100':
        assert blocos[0]['A']=='0x18a6' and blocos[0]['B']=='0x18a7'
        assert '44' in blocos[0]['etapas'].split()
    if n=='travado':assert not caso['ok'] and blocos[-1]['ultima']=='48'
    if arq=='direto050':
        assert caso['final']==pares('estados')[n]['final'] and caso['ok']
        assert [r['sha256_sinais'] for r in blocos]==[r['sha256_sinais'] for r in tabela('rotas') if r['caso']==n]
    return caso['ok']
for arq,rotas,foco in [('estados','rotas','foco'),('controles','rotas_controle','foco_controle'),('direto050','direto050',None),('direto100','direto100',None),('direto120','direto120',None)]:
    dados=pares(arq)
    assert set(dados)==({'nominal','travado'} if arq=='controles' else {'pp','pn','np','nn'})
    aprovados=[n for n in dados if avaliar(n,arq,rotas,foco)]
    assert len(aprovados)=={'direto120':0,'controles':1}.get(arq,4)
    print(arq,'· casos aprovados',aprovados,'· percursos',len(tabela(rotas)))
