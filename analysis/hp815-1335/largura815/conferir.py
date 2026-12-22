"""Audita os registros de simulação sem bibliotecas externas ou acesso ao equipamento."""
import csv,os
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
lut=bytes(max(0,(i-2)//8) if i<2048 else 255 for i in range(4096))
lut_entrada=bytes(i//16 for i in range(4096))*3
identidade=[[256,0,0],[0,256,0],[0,0,256]]
def conferir_transporte(t,m,j,contador):
    k=j%2+1
    ver=j>=2
    assert t['modo']==k and t['verificacao'] is ver
    assert t['eventos']==['0x43ef70' if ver else '0x440b50','0x43ddb0','0x4339a0','0x402050','0x402770','0x42dc70','0x42ed70','0x42f910']
    y=1200+(contador+1+j)%10
    assert t["posicionamentos"]==1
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

folhas['815-04-R25']=([1016,600],'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422')
def conferir_sm(r,codigo,pos):
    assert struct.unpack_from('>HHIIII',bytes.fromhex(r['janela_marcador']),10)==(200,200,40800,1,9600,19200)
    assert r['contador']==pos['contador']
    assert r['pdf']==codigo+'.pdf' and r['sha256']==folhas[codigo][1]
    assert [r['ppi_marcador'],r['ppi'],r['C1_3'],r['C1_44']]==[200,424,112,3]
    assert (r['curva'],r['branco'],r['matriz_apos'],r['canal'])==('srgb','FA02',False,'A')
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
        conferir_transporte(t,r['modos'][j%2],j,r['contador'])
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


def preflight():
    itens=ler('kit/codigos.json')
    assert [i['codigo'] for i in itens]==list(folhas)
    for i in itens:
        c=i['codigo']
        assert (i['mm'],i['pdf'])==folhas[c] and i['pdf']==sha((raiz/'kit'/(c+'.pdf')).read_bytes())
    for item in ler('medidas.json'):
        c=item['codigo']
        assert (item['mm'],item['sha256'])==folhas[c] and item['icc']==itens[2]['icc']==itens[3]['icc']
        assert item['regua_mm']==(1000 if c=='815-04-R25' else 1040)
        assert item['passo_mm']==1 and item['marcas']==item['marcas_poppler']==item['regua_mm']+1
        assert item['laterais_mm']==[200,200] and item['cruzes_mm']==1000
        assert item['ghostscript']=='OK' and item['sobreposicoes_texto']==0

def pares_saida(L,controle=False):
    c='815-04-R25' if L==40 else '815-03-R24'
    sub='r'+str(L)+'/'
    marca=ler(sub+'marcas.json')
    if controle:sub+='releitura/'
    leitura=tabela('comum/kit9/leituras.csv')
    for via in (['hp'] if controle else vias):
        path=raiz/sub/(via+'.jsonl')
        regs=[json.loads(v) for v in path.read_text().splitlines()]
        assert [r['grupo'] for r in regs]==grupos and len(regs)==8
        for r in regs:
            assert r['via']==via
            grupo=r['grupo'];s,n=grupo[:3],grupo[3:]
            estado=ler('comum/kit27/direto'+s+'.json')[n]
            assert estado['ok']
            antes,depois=[next(t for t in leitura if (t['serie'],t['caso'],t['fase'],t['cenario'])==(s,n,f,'diagnostico')) for f in ('inicial','final')]
            for diag,fase in [(antes,'inicial'),(depois,'final')]:
                assert json.loads(diag['geometria'])==estado[fase]
            assert depois['A']==depois['B']==depois['AB']=='OK'
            assert depois['ordenadas10']=='21360' and depois['divergencias10']=='0'
            sufixo='' if s=='050' else 'direto100'
            def info(prefix):
                a=ler(sub+'kit11/'+prefix+sufixo+'.json')[n]['424']
                assert a['sha256']==folhas[c][1] and a['ok'] and a['ok_t27'] and a['entrada']==r['geometria']==estado['final']
                assert abs(a['erroY'])<=1 and abs(a['residuo'])<=.75 and a['ava']['ok']
                return a
            onze=info('teste11')
            pos=info('persistido' if via=='todos' else 'pacoteA')
            assert marca[grupo]['ok'] and marca[grupo]['geometria']==estado['final'] and marca[grupo]['pdf']==folhas[c][1]
            assert pos['classe']==r['identificacao']['classe']==marca[grupo]['classe']==2
            assert r['anterior']==([onze[k] for k in ('dx','dy_A','dy_B')] if via=='todos' else [0,0,0])
            if via=='todos':assert pos['inicio']==[onze['dx'],onze['dy']]
            else:assert marca[grupo]['tag']==r['tag']
            assert r['ajuste']==[pos[k] for k in ('dx','dy_A','dy_B')]
            conferir_sm(r,c,pos)
            yield [c,L,grupo,'recaptura' if controle else via,'OK',depois['A'],depois['B'],depois['AB'],round(float(depois['transicao']),6),depois['ordenadas10'],depois['divergencias10'],
                    'OK' if via=='todos' else 'omitido',*([onze['residuo'],onze['erroY'],len(onze['ava']['F8'])] if via=='todos' else ['','','']),
                    len(pos['ava']['F8']),pos['dx'],round(pos['dy_A'],6),pos['residuo'],pos['erroY'],pos['contador'],'V2',r['identificacao']['IT8'],*[round(m['ALE'],6) for m in r['modos']],20,2,36,'FD05',r['final']['memoria_sha256']]

def resumo():
    preflight()
    saida=io.StringIO()
    w=csv.writer(saida,lineterminator='\n')
    w.writerow('codigo pol grupo via teste27 teste9_A teste9_B teste9_AB transicao_AB ordenadas10 divergencias10 teste11 X11 Y11 pulsos11 pulsos_SM dx_B dy_A Xsm Ysm contador marcador IT8 ALE_1 ALE_2 limite_ALE gravacoes_RAM bytes_RAM confirmacao sha256_RAM'.split())
    for controle in [False,True]:
        for L in (40,42):
            w.writerows(pares_saida(L,controle))
    return saida.getvalue()
if __name__=='__main__':
    subprocess.run([sys.executable,'-B','conferir_comum.py'],cwd=raiz/'comum',check=True)
    subprocess.run([sys.executable,'-B','conferir.py'],cwd=raiz/'diagSM',check=True)
    for L in [40,42]:
        subprocess.run([sys.executable,'-B','kit11/verificar.py'],cwd=raiz,env=dict(os.environ,FOLHA=str(L)),check=True)
    for n in [40,42]:
        a=[json.loads(z) for z in (raiz/f'r{n}/curvas.jsonl').read_text().splitlines()]
        assert len(a)==3
        for i,r in enumerate(a):
            assert r['grupo']=='050pp' and r['via']=='todos' and r['curva']==['direto','papel','pot22'][i]
            assert r['sha256']==folhas['815-04-R25' if n==40 else '815-03-R24'][1] and r['identificacao']['ok']
            al=[round(m['ALE'],3) if 'ALE' in m else None for m in r['modos']]
            assert al==[[24.66,None],[5.699,10.597],[3.012,8.726]][i] and r['status']==['ALE','passa','passa'][i]
            if i:assert r['final']['destino']=='RAM simulada'
    atual=resumo()
    if '--salvar' in sys.argv:(raiz/'resultados.csv').write_text(atual)
    assert (raiz/'resultados.csv').read_text()==atual
    print('R24 e R25. 32 percursos principais e 16 de controle verificados. RAM virtual.')

