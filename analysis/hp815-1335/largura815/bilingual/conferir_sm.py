"""Executa a tradução da R24 na bancada x86 e compara com o registro original PT."""
from pathlib import Path
import os,sys,json,csv,hashlib,struct
from concurrent.futures import ProcessPoolExecutor
sys.dont_write_bytecode=True
if not __debug__:raise RuntimeError('Ative os asserts do Python.')
local=Path(__file__).resolve().parent
raiz=local.parent
os.environ['FOLHA']='42'
os.environ.pop('RELEITURA',None)
os.chdir(raiz/'kitSM')
sys.path.insert(0,str(raiz/'kitSM'))
import ensaio as sm
pdf,=[p for p in (raiz/'en').glob('*R24*_EN.pdf')]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def carregar(via):
    return {j['grupo']:j for j in (json.loads(l) for l in (raiz/f'r42/{via}.jsonl').read_text().splitlines())}
def testar(args):
    grupo,geom,delta,prev,via,contador=args
    pt=carregar(via)[grupo]
    assert all(pt[k]==v for k,v in [('geometria',geom),('ajuste',delta),('anterior',prev),('contador',contador),('sha256',sha(raiz/'kit/815-03-R24.pdf'))])
    # A única substituição é o arquivo de entrada da bancada local.
    sm.PDF=pdf
    en=sm.cadeia(args)
    assert en['sha256']==sha(pdf)
    return en
def comparacao(pt,en):
    grupo=en['grupo']
    idok=pt['identificacao']==en['identificacao']
    mesmatr=pt['transporte']==en['transporte'] and pt['janela_marcador']==en['janela_marcador']
    print('Marcador',grupo,en['via'],idok,mesmatr,en['status'])
    assert idok and mesmatr and pt['estados']==en['estados'] and pt['status']==en['status']=='passa'
    assert pt['final']==en['final'] and len(pt['modos'])==len(en['modos'])==2
    for a,b in zip(pt['modos'],en['modos']):
        nomes=['grade1','grade2','Q','M','portas','pc1','pc2','pontos','ALE','retorno','erro','y','y2']
        assert all(a[t]==b[t] for t in nomes),(grupo,[t for t in nomes if a[t]!=b[t]])
        yield [grupo,en['via'],b['k'],en['identificacao']['classe'],en['identificacao']['versao'],en['identificacao']['IT8'],b['y'],b['y2'],int(pt['tag']==en['tag']),int(a['carta']==b['carta']),int(a['releitura']==b['releitura']),b['grade1'],b['grade2'],b['ALE'],en['final']['memoria_sha256'],en['status']]
if __name__=='__main__':
    jobs=[args for via in ('hp','todos') for args in sm.jobs(via) if args[0] in ('050pp','100np')]
    assert len(jobs)==4
    with ProcessPoolExecutor(2) as pool:
        registros=list(pool.map(testar,jobs))
    (local/'sm_en.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in registros),encoding='utf8')
    with (local/'sm.csv').open('w',newline='') as arq:
        w=csv.writer(arq,lineterminator='\n')
        w.writerow('grupo via modo classe versao IT8 y1 y2 marcador_bruto_igual carta_bruta_igual releitura_bruta_igual grade1 grade2 ALE hash_memoria status'.split())
        for en in registros:w.writerows(comparacao(carregar(en['via'])[en['grupo']],en))
