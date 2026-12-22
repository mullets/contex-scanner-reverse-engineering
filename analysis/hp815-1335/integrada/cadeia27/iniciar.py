"""Foco prévio e assistente 27, com leitura independente das duas seleções."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
from copy import deepcopy
import csv,hashlib,json,sys,os
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'re27'))
from par import Par,measure,registrar,np
assert os.environ.get('EDICAO','02885')=='02885'
for nome,sha in [('CAMP_HP815_Foco_R01.pdf','85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049'),('CAMP_HP815_Ajuste_Optico_R03.pdf','0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c')]:
    assert hashlib.sha256(Path(nome).read_bytes()).hexdigest()==sha

def norm(pair):
    return [[round(float(v),9) for v in camera] for camera in pair]

def etapa(n,pair,cam,modo,habilita):
    antes=norm(pair)
    ben=Par(pair,cam,habilita)
    imagem=ben.capture()
    guia=np.full_like(imagem,195)
    foco=ben.focus()
    pads={14:guia,40:guia,15:foco,42:foco,43:foco,44:foco,45:foco}
    r=registrar(n,cam,imagem,ben,habilita,pads,False)
    assert r['sha']=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
    assert r['exe']=='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'
    assert r['checks'] and all(z[0]==0 and z[4]-z[5]==400 for z in r['checks'])
    assert antes[1-cam]==norm(pair)[1-cam]
    if not habilita:assert antes==norm(pair)
    codigos=sorted({int(z[12+cam]) for z in r['branch'] if z[4]=='0x1000f744'})
    verdict=[z[3] for z in r['logs'] if z[0]=='verdict']
    valores=[z[2] for z in r['logs'] if z[:2]==['target',48]]
    canais=Counter(z[1] for z in r['signals'])
    ok=(r['steps'][-1]==54 and codigos==[3] and verdict==['0x18a6','0x18a6'])
    h=hashlib.sha256(json.dumps(r['signals'],separators=(',',':')).encode()).hexdigest()
    linha=[n,modo,'AB'[cam],int(habilita),int(ok),r['steps'][-1],'/'.join(map(str,codigos)),*(verdict or ['','']),
           sum(z[0]=='ajuste' for z in r['logs']),valores[0] if valores else '',valores[-1] if valores else '',
           sum(canais[t] for t in (14,40)),sum(canais[t] for t in (15,42,43,44,45)),len(r['signals']),
           ' '.join(map(str,r['steps'])),json.dumps(antes),json.dumps(norm(pair)),json.dumps(canais),h]
    return ok,linha

def executar(n):
    sinais={'pp':[1,1],'pn':[1,-1],'np':[-1,1],'nn':[-1,-1],'nominal':[0,0],'travado':[0,0]}
    pair=[[d*.30,d*.50,d*.60,1,.12] for d in sinais[n]]
    inicial=norm(pair)
    registros=[];leituras=[]
    for j,b in enumerate([.12,.1,.085,.07,.06]+[.05]*16):
        for c in pair:c[4]=b
        m=measure(pair,j==0)
        leituras.append([n,j+1,b,*m])
        if m[1:6:2]==['OK']*3:break
    ok=m[1:6:2]==['OK']*3 and m[-1]==0
    if ok:
        for modo in ['ajuste','releitura']:
            for cam in [0,1]:
                ok,row=etapa(n,pair,cam,modo,modo=='ajuste' and n!='travado')
                registros.append(row)
                if not ok:break
            if not ok:break
    if ok:
        m=measure(pair)
        leituras.append([n,'fim',pair[0][4],*m])
        ok=m[1:6:2]==['OK']*3 and m[-1]==0
    return n,{'inicial':inicial,'final':norm(pair),'ok':bool(ok)},registros,leituras

def lote(nomes,arq,suf):
    with ProcessPoolExecutor(len(nomes)) as pool:
        dados=list(pool.map(executar,nomes))
    with (here/f'rotas{suf}.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('caso modo selecao movimentos ok ultima codigo46 A B passos_zoom erro_inicial48 erro_final48 guia foco leituras etapas antes depois por_etapa sha256_sinais'.split())
        for _,_,linhas,_ in dados:w.writerows(linhas)
    with (here/f'foco{suf}.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('caso leitura sigma valorA A valorB B valorAB AB divergencias10'.split())
        for _,_,_,linhas in dados:w.writerows(linhas)
    (here/arq).write_text(json.dumps({n:d for n,d,_,_ in dados},indent=2)+'\n')

if __name__=='__main__':
    if '--controles' in sys.argv:lote(['nominal','travado'],'controles.json','_controle')
    else:lote(['pp','pn','np','nn'],'estados.json','')
