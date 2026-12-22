"""Confere as evidências salvas sem exigir o executável ou os PDFs."""
import csv
from pathlib import Path

def ler(nome, n):
    with Path(nome+'.csv').open(newline='') as f:
        linhas=list(csv.DictReader(f))
    assert len(linhas)==n
    for r in linhas:
        lab=tuple(float(r[x]) for x in ('Lw','aw','bw','Lb','ab','bb'))
        ok=(r['pc']=='0x424111' and r['versao']=='2' and r['flags']=='1111'
            and r['arquivo']=='IT8DATA.it8' and lab==(95,0,0,21,0,0))
        assert int(r['V2'])==int(ok)
        assert (r['pc']=='0x424111')==(r['localizou']=='1')
        previsao=int(r['T'])>0 and int(r['T'])>=int(r['dupla_min'])
        assert previsao==(r['dupla_x86']=='1')
        if 'cantos' in r:
            assert int(r['corte_dados'])==100
            assert (r['cantos']=='4')==(r['localizou']=='1')
    return linhas

t=ler('limiar',1188)
s=ler('reamostrar',264)
for pdf in ['R20','R21','R22']:
    a=[r for r in t if r['pdf']==pdf]
    b=[r for r in s if r['pdf']==pdf]
    assert len(a)==396 and len(b)==88
    controles={r['caso']:r for r in a[:9]}
    assert controles['nominal']['V2']=='1'
    assert controles['anterior']['T']=='94'
    for c in ('anterior','anterior_inclinado','anterior_ruido'):
        assert (controles[c]['V2']=='1')==(pdf!='R20')
    for c in ('anterior_blur','branco','zerado','sem_marcador','sem_dados'):
        assert controles[c]['V2']=='0'
    assert controles['sem_dados']['pc']=='0x424111'
    preto={int(r['preto']):int(r['V2']) for r in a if r['caso']=='preto'}
    assert set(preto)==set(range(134))
    assert [k for k in preto if preto[k]]==list(range(84 if pdf=='R20' else 100))
    branco={int(r['branco']):int(r['V2']) for r in a if r['caso']=='branco_variavel'}
    assert len(branco)==96 and all(v==int(k>=100) for k,v in branco.items())
    serie=[int(r['preto']) for r in a if r['caso']=='combinado' and r['branco']=='192' and r['V2']=='1']
    assert max(serie)==(62 if pdf=='R20' else 93)
    print(pdf,'preto máximo observado com fundo 255 e 192',max(k for k in preto if preto[k]),max(serie))
    for dpi in ('200','600','1200'):
        r=[i for i in b if i['caso']=='anterior' and i['raster_ppi']==dpi]
        assert len(r)==13 and (r[0]['V2']=='1')==(pdf!='R20' or dpi!='200')
        assert r[8]['sigma_px']=='2.0' and r[8]['V2']=='0'
    if pdf!='R20':
        c={(int(i['preto']),int(i['branco'])):i for i in b if i['caso']=='fronteira'}
        assert [c[k]['celulas_pretas'] for k in [(32,99),(32,100),(99,255),(100,255)]]==['800','204','204','0']
        assert c[32,99]['flags']=='1111' and c[32,99]['V2']=='0'
        assert c[94,192]['dupla_x86']=='1' and c[94,192]['espessura_medida']=='0'
diferencas=[]
for dados in (t,s):
    for antiga,nova in zip([r for r in dados if r['pdf']=='R21'],[r for r in dados if r['pdf']=='R22']):
        for chave in antiga.keys()-{'pdf'}:
            if antiga[chave]!=nova[chave]:
                diferencas.append((nova['caso'],nova['preto'],nova['branco'],chave,antiga[chave],nova[chave]))
assert diferencas==[('preto','109','255','T','126','125')]
print('Conferidas 1.452 execuções do extrator, incluindo as repetições de controle.')
