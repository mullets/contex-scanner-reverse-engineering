"""Confere os resultados arquivados e sua ligação com a folha de impressão."""
import csv, hashlib, json
from pathlib import Path
root=Path(__file__).resolve().parent
def j(name):
    return json.loads((root/(name+'.json')).read_text(encoding='utf8'))
def tab(name):
    with (root/(name+'.csv')).open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))
if not __debug__:
    raise RuntimeError("Usar Python sem -O.")
pdf=root.parent/'CAMP_HD_Ultra_Full_Calibration_R08.pdf'
h=hashlib.sha256(pdf.read_bytes()).hexdigest()
assert h=='2af4aca94c16b14668b2563de621c2ff0f09f37929595e337fe05879216cf966'
manifest=(root/'SHA256SUMS').read_text().splitlines()
for line in manifest:
    sha,name=line.split('  ',1)
    assert hashlib.sha256((root/name).read_bytes()).hexdigest()==sha,name
for f in root.rglob('*.json'):
    json.loads(f.read_bytes())
s=j('identificacao/seta')
assert s['sha256_pdf']==h and s['marcador_emulado']==dict(retorno=0,it8='R220702.it8',modulos=800,erros=0)
v=j('identificacao/resultados')['total']
assert (v['casos'],v['exatos'],v['aceitos_com_bits_diferentes'])==(103,74,0)
t=tab('identificacao/transporte')
assert len(t)==86 and sum(int(x['exato']) for x in t)==78
cent=tab('identificacao/centros')
assert len(cent)==4320 and all(x['dentro']=='1' for x in cent)
assert len(tab('impressao/centros_mm'))==290
assert j('impressao/ciede2000')['validacao_dE00']['iguais_a_quatro_decimais']==34
a=j('basico/resumo')
assert a['pdf_sha256']==h and a['diferencas_funcionais']==0 and a['ciclos']==10
for nome,n in [('assimetrico',475),('nominal',465)]:
    g=a['alinhamento'][nome]
    assert g['leituras']==g['emendas_validas_em_todas']==n and g['retorno']=='0x0'
assert a['alinhamento']['desfoque']['retorno']=='0x80370401'
s=j('cor/resumo')
assert s['cadeia']['etapas']==dict(fim_cor=40,deteccao_1=5)
assert s['ampliada']['etapas']==dict(fim_cor=93,deteccao_1=21,deteccao_2=2,media_108=9)
for ppi in [200,300,400,600,1200]:
    rs=j('cor/cadeia_'+str(ppi))
    assert len(rs)==9 and all(x['sha256_pdf']==h for x in rs)
    base=next(x for x in rs if x['caso']=='base')
    assert abs(base['verificacao']['ale']-1.53226021)<1e-6
    assert [x['caso'] for x in rs if x['codigo']!='0x0']==['preto_10']
m=j('classicos/resultados/testes/motores')['motores']
assert len(m)==15 and all(x['modulos']==800 and x['seta_iou']>.95 for x in m)
l=j('classicos/resultados/validacao/localizador')
assert l['total']==966 and l['exato']['matriz_exata']==82 and sum(l['rejeitar'].values())==827
r=tab('impressao/rip')
assert len(r)==144 and sum(o['integra_128']=='True' for o in r)==138
assert all(int(o['contagem'])==3625 for o in r if o['setor']=='inteiro' and o['ppi'] in ['600','720'])
g=j('impressao/comparar_rgb')
assert len(g)==16 and sum(o['retorno']=='0x0' for o in g)==8
assert j('impressao/faixas')['estacoes']==110
assert len(tab('impressao/icc_resumo'))==50
print(f'R08 verificada. {len(manifest)} arquivos íntegros. Os resultados numéricos conferem com o relatório.')
