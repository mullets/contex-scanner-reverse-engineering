"""Conferência dos relatórios salvos, sem DLL ou pacotes externos."""
from pathlib import Path
from itertools import groupby
import csv,hashlib
if not __debug__:raise RuntimeError('Ative as asserções')
base=Path(__file__).resolve().parent
def ler(nome):
    with (base/(nome+'.csv')).open(encoding='utf8',newline='') as f:
        return list(csv.DictReader(f))
pdf=base.parent/'kit'/'815-02-R01.pdf'
if pdf.exists():
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff'
amostras=ler('leituras')
assert len(amostras)==707
for r in amostras:
    A,B=(int(r[c]) for c in ['ultimo_A','primeiro_B'])
    assert round(min(A,B)/max(A,B),8)==float(r['AB'])
    for c,l in [('A',.695),('B',.695),('AB',.795)]:
        assert int(r['ok_'+c])==int(float(r['AB' if c=='AB' else 'foco_'+c])>=l)
    assert r['ok_A']==r['ok_B']=='1'
    if r['sigma_A']=='0.05':assert r['ok_AB']=='1'
res=ler('resumo')
assert len(res)==55
for row,(key,group) in zip(res,groupby(amostras,lambda r:tuple(list(r.values())[:5])),strict=True):
    lista=list(group)
    assert key==tuple(list(row.values())[:5]) and len(lista)==int(row['n'])
    for c in ('A','B','AB'):
        vals=[float(r['AB' if c=='AB' else 'foco_'+c]) for r in lista]
        assert float(row['menor_'+c])==min(vals)
        assert int(row['ok_'+c])==sum(int(r['ok_'+c]) for r in lista)
        if c=='AB':assert float(row['maior_AB'])==max(vals)
    if key[2]=='0.06' and key[3]=='CDF':
        n_ok={'posicao':28,'escala':10,'combinado':34,'nominal':0,'margem':6}
        assert int(row['ok_AB'])==n_ok[key[0]]
    if key[2]=='0.06' and key[0]=='fase':
        assert int(row['ok_AB'])=={('MuPDF','1200'):6,('area','1200'):9,('MuPDF','4800'):0,('area','9600'):0}[key[3:]]
blocos=ler('janelas')
assert len(blocos)==20
for r in blocos:
    nominal,=[x for x in amostras if x['grupo']=='nominal' and x['caso']=='pp' and all(x[c]==r[c] for c in ['sigma_A','metodo','ppi'])]
    assert nominal['ultimo_A' if r['lado']=='A' else 'primeiro_B']==r['contraste']
    assert int(r['inicio'])<int(r['fim_exclusivo'])
    if r['metodo']=='CDF':assert r['n_diferencas_continuo']==r['erro_max']=='0'
bordas=ler('bordas')
assert len(bordas)==22
for r in bordas:
    assert int(r['inicio_util_B'])==11646+int(r['delta_px'])==int(r['borda_DLL_B'])+250
    assert (float(r['AB']),r['decisao'])==((.79439252,'Failed') if r['sigma_A']=='0.06' else (.99074074,'OK'))
print('707 leituras, 55 resumos, 20 blocos e 22 controles de borda conferidos.')
