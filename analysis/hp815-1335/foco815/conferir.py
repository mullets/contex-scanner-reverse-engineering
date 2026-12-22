"""Audita os registros de simulação sem bibliotecas externas ou acesso ao equipamento."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import struct
import subprocess
import sys

if not __debug__:
    raise RuntimeError('Execute sem a opção -O.')
raiz=Path(__file__).resolve().parent
pares=('pp','pn','np','nn')
series=('050','100')
grupos=[s+n for s in series for n in pares]
vias=('hp','todos')
folhas={
    '815-01-R03':([1100,120],'66a8b1e2f4bbed80a2c2c559ebe2e9193921ce02b1d31200280f2fa627d5ad66'),
    '815-02-R01':([1066.8,240],'9370bae3278530d16a505a23ba07cedc1528ac2d78bc2063bb85c65a0badc9ff'),
    '815-03-R24':([1066.8,600],'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d')}
def sha(blob):
    return hashlib.sha256(blob).hexdigest()
def ler(nome):
    return json.loads((raiz/nome).read_text(encoding='utf-8'))
def tabela(nome):
    with (raiz/nome).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))
def planilha(via):
    dados=[json.loads(l) for l in (raiz/'kitSM'/(via+'.jsonl')).read_text(encoding='utf-8').splitlines()]
    assert [r['grupo'] for r in dados]==grupos and all(r['via']==via for r in dados)
    return {r['grupo']:r for r in dados}
def validar_kit():
    itens=ler('kit/codigos.json')
    assert [x['codigo'] for x in itens]==list(folhas)
    a=ler('kit27/insumos.json')
    b=ler('kit9/entradas.json')
    for item in itens:
        codigo=item['codigo']
        nome=codigo+'.pdf'
        mm,h=folhas[codigo]
        assert item['mm']==mm and item['pdf']==h==sha((raiz/'kit'/nome).read_bytes()),nome
        if codigo=='815-03-R24':
            assert item['icc']=='2a92d4bae450b76d8b0aa42193df974d75f62738ecebf74f01c5e75b12a95796'
        else:
            assert a[nome]=={'mm':mm,'sha256':h} and b[nome]==h
    for s in series:
        nome='direto'+s+'.json'
        assert b[nome]==sha((raiz/'kit27'/nome).read_bytes())
    print('Três PDFs conferidos por SHA-256. Conferindo os registros de cada teste.',flush=True)
    for pasta,nome in [('replica','conferir.py'),('primeiro','conferir.py'),('ab9','verificar.py'),('abopt','verificar.py'),('ab27','conferir.py'),('kit27','conferir.py'),('kit9','verificar.py'),('kit11','verificar.py')]:
        subprocess.run([sys.executable,'-B',nome],cwd=raiz/pasta,check=True)

lut=bytes(max(0,(i-2)//8) if i<2048 else 255 for i in range(4096))
lut_entrada=bytes(i//16 for i in range(4096))*3
identidade=[[256,0,0],[0,256,0],[0,0,256]]
def conferir_transporte(t,m,j):
    k=j%2+1
    ver=j>=2
    assert t['modo']==k and t['verificacao'] is ver
    assert t['eventos']==['0x43ef70' if ver else '0x440b50','0x43ddb0','0x4339a0','0x402050','0x402770','0x42dc70','0x42ed70','0x42f910']
    y=1201+j
    assert m['y2' if ver else 'y']==y
    janela=bytes.fromhex(t['janela'])
    assert len(janela)==79 and janela[6:8]==b'\x00G'
    assert struct.unpack_from('>HHIIII',janela,10)==(424,424,3960,y,9600,8400)
    assert (janela[33],janela[34],janela[60],janela[76],janela[77])==(5,24,4,0,100)
    fw=t['firmware']
    cmd=[255,276,254,276][j]
    w=(214*cmd+127)//255
    assert cmd==m['branco2' if ver else 'branco1']==fw['cmd']
    assert struct.unpack('<6I',bytes.fromhex(t['FA']))==(cmd,cmd,cmd,0,0,0)
    assert fw['branco']==w and fw['preto']==0 and fw['linhas']==103 and fw['bytes_bloco']==1048576
    assert (fw['produto'],fw['placa'],fw['ordem'],fw['modo'])==(38,0,str(j+1),str(k))
    assert t['gama']==float(fw['gamma'])==1 and t['tabela']==sha(lut_entrada)
    assert fw['lut_sha']==sha(lut) and fw['diferencas']==510
    ram=[min(4095,(255*i+w//2)//w) for i in range(4096)]
    assert fw['ram_sha']==sha(struct.pack('<4096H',*ram))
    for i in (1024,2048,3072):
        assert fw['ram_'+str(i)]==ram[i] and fw['lut_'+str(i//2)]==lut[i//2]
    assert fw['caminho'].split()==['0x4a5eac']+(['0x43ca98'] if ver else [])+['0x4762bc','0x4a67bc','0x4a6e09','0x4829ec','0x482aa2','0x48151c','0x48154c']
    # Os coeficientes lidos das portas estão ordenados por coluna e podem
    # divergir em uma unidade dos inteiros transmitidos pelo SM.
    matriz=m['portas'] if ver else identidade
    assert list(map(int,fw['matriz'].split()))==[matriz[a][b] for b in range(3) for a in range(3)]
    assert t['WB']==(struct.pack('>9h',*sum(m['Q'],[])).hex() if ver else '')

def conferir_sm(r):
    assert r['pdf']=='815-03-R24.pdf' and r['sha256']==folhas['815-03-R24'][1]
    assert [r['ppi_marcador'],r['ppi'],r['C1_3'],r['C1_44']]==[200,424,112,3]
    assert (r['contador'],r['curva'],r['branco'],r['matriz_apos'],r['canal'])==(0,'srgb','FA02',False,'A')
    assert len(bytes.fromhex(r['tag']))==32
    assert r['identificacao']==dict(classe=2,versao=2,IT8='IT8DATA.it8',Lab=[95,0,0,21,0,0],limiar=124,ok=True)
    nat=r['nativo']
    assert nat['geracao']==6 and nat['cor']==1 and nat['convertido']
    assert nat['chamadas']==[['0x4245d7',6],['0x4246b7',6]]
    assert all(220<v<226 for v in nat['branco']) and all(7<v<10 for v in nat['preto'])
    assert r['estados']==['0x1b','0x1c','0x1d','0x1e','0x1f','0x12','0x13','0x14','0x15','0x16']
    assert r['status']=='passa' and r['erro']==0 and r['limites_finais'] is True
    assert len(r['transporte'])==4 and len(r['modos'])==2
    for j,t in enumerate(r['transporte']):
        conferir_transporte(t,r['modos'][j%2],j)
    eventos=[['READ80',21]]
    memoria=bytearray()
    for j,m in enumerate(r['modos']):
        assert m['k']==j+1 and m['retorno']==1 and m['pontos']==150 and m['erro']==0
        assert m['pc1']==('0x4416b1','0x4417ee')[j] and m['pc2']==('0x43f516','0x43f5e0')[j]
        assert all(len(bytes.fromhex(m[k]))==32 for k in ('carta','grade1','releitura','grade2'))
        assert 0<=m['ALE']<=20
        assert len(m['M'])==3 and all(len(f)==3 and math.isclose(sum(f),1,abs_tol=1e-9) for f in m['M'])
        assert m['Q']==[[int(v*256+.5) for v in fila] for fila in m['M']]
        assert m['portas']==[[v+int(v<0) for v in fila] for fila in m['Q']]
        bloco=struct.pack('>9h',*sum(m['Q'],[]))
        assert bloco.hex()==r['transporte'][j+2]['WB']
        if j:eventos.append(['READ80',21])
        eventos.append(['WB0107',18*j,bloco.hex()])
        memoria.extend(bloco)
    eventos.append(['FD05','22/12-202609:00:00'])
    final=r['final']
    assert final['eventos']==eventos and len(memoria)==36
    assert final['terminal']=='0x43fb2a' and final['destino']=='RAM simulada'
    assert final['memoria_sha256']==sha(memoria)=='ad1fd988b5fee72ac37ebebdf815dcce9cf70e7d039cd8e188f7c186e1726945'

def resumo():
    validar_kit()
    sm={v:planilha(v) for v in vias}
    leitura=tabela('kit9/leituras.csv')
    saida=io.StringIO()
    csvout=csv.writer(saida,lineterminator='\n')
    csvout.writerow('grupo via teste27 teste9_antes teste9_depois foco_A foco_B transicao_AB ordenadas10 divergencias10 teste11 pulsos11 pulsos_SM dx_B dy_A erro_X erro_Y marcador IT8 ALE_1 ALE_2 limite_ALE gravacoes_RAM bytes_RAM confirmacao sha256_RAM'.split())
    for s in series:
        a=ler('kit27/direto'+s+'.json')
        sufixo='' if s=='050' else 'direto100'
        juncoes={x:ler('kit11/'+x+sufixo+'.json') for x in ('teste11','persistido','pacoteA')}
        for n in pares:
            grupo=s+n
            estado=a[n]
            assert estado['ok'] is True
            antes,depois=[next(r for r in leitura if (r['serie'],r['caso'],r['fase'],r['cenario'])==(s,n,f,'diagnostico')) for f in ('inicial','final')]
            for diag,fase in [(antes,'inicial'),(depois,'final')]:
                assert json.loads(diag['geometria'])==estado[fase]
            assert depois['A']==depois['B']==depois['AB']=='OK'
            assert depois['ordenadas10']=='21360' and depois['divergencias10']=='0'
            onze=juncoes['teste11'][n]['424']
            assert onze['ok'] and onze['entrada']==estado['final']
            for via in vias:
                r=sm[via][grupo]
                pos=juncoes['persistido' if via=='todos' else 'pacoteA'][n]['424']
                assert pos['ok'] and pos['ok_t27'] and pos['entrada']==r['geometria']==estado['final']
                assert r['anterior']==([onze[k] for k in ('dx','dy_A','dy_B')] if via=='todos' else [0,0,0])
                assert r['ajuste']==[pos[k] for k in ('dx','dy_A','dy_B')]
                assert r['ajuste']==[onze[k] for k in ('dx','dy_A','dy_B')]
                conferir_sm(r)
                ale=[round(m['ALE'],6) for m in r['modos']]
                csvout.writerow([grupo,via,'OK','OK' if antes['A']==antes['B']==antes['AB']=='OK' else 'AJUSTAR','OK',
                    *[round(float(depois[k]),6) for k in ('focoA','focoB','transicao')],depois['ordenadas10'],depois['divergencias10'],
                    'OK' if via=='todos' else 'omitido',len(onze['ava']['F8']) if via=='todos' else '',len(pos['ava']['F8']),
                    pos['dx'],round(pos['dy_A'],6),pos['residuo'],pos['erroY'],'V2',r['identificacao']['IT8'],*ale,20,2,36,'FD05',r['final']['memoria_sha256']])
            x,y=[sm[v][grupo] for v in vias]
            assert x.keys()==y.keys()
            assert {k for k in x if x[k]!=y[k]}=={'via','anterior','tag'}
    return saida.getvalue()

if __name__=='__main__':
    esperado=resumo()
    if (raiz/'resultados.csv').read_text(encoding='utf-8')!=esperado:
        raise ValueError('O resumo não corresponde aos registros.')
    print('16 percursos conferidos em 8 cenários, com 2 matrizes e 36 bytes por percurso em RAM simulada.')
    print('A conferência valida os registros salvos. Não executa os binários nem testa o scanner físico.')
