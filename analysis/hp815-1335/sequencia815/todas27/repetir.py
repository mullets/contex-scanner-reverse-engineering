"""Teste 27 com montagens normais e controles de substituição. Executar na raiz."""
from pathlib import Path
import sys,os,hashlib,csv,json
from concurrent.futures import ProcessPoolExecutor
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'re27'))
from par import Par,registrar,execute,measure,np
assert os.environ.get('EDICAO','02885')=='02885'
R24=Path('alvo/CAMP_HP815_4200_Contex_R24.pdf')
for file,digest in [(R24,'aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23'),
    (Path('CAMP_HP815_Foco_R01.pdf'),'85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049'),
    (Path('CAMP_HP815_Ajuste_Optico_R03.pdf'),'0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c')]:
    assert hashlib.sha256(file.read_bytes()).hexdigest()==digest
with (here.parent/'re27'/'resultados.csv').open() as f:
    prior={(r['caso'],r['camera']):r for r in csv.DictReader(f)}
def pair(side):
    return [[float(prior['fino'+side,c][k]) for k in ['x_mm','y_mm','inclinacao_mm_em_205mm','ampliacao','sigma_mm']] for c in 'AB']

def run(args):
    num,case,cam=args
    letra='AB'[cam]
    foco='R01';opt='R03';geo='nominal';dados=['']*7
    if case in ['nominal','fixo','R01','R24diag','R24malha','R24regua','R24preto','branco']:
        if case not in ('nominal','fixo'):opt=case
        r=execute(cam,case)
        k=case
    else:
        geo=case if len(case)==2 else 'pp'
        pares=pair(geo)
        bancada=Par(pares,cam,False)
        rgb=bancada.capture()
        g=bancada.focus()
        k='fino'+geo if len(case)==2 else ''
        if k:
            dados=measure(pares)
        elif case=='troca':
            rgb,g=g,rgb
            opt,foco='R01','R03'
        elif case=='R03duplo':
            g=rgb.copy()
            foco='R03'
        elif case=='R24foco':
            from optica import optics
            g=np.concatenate([optics(i,x,y+228,t,z,sheet=R24,linked=b)[i*10680:(i+1)*10680] for i,(x,y,t,z,b) in enumerate(pares)])
            foco='R24diag'
        elif case=='semfoco':
            g=np.full_like(rgb,195);foco='branco'
        else:raise ValueError(case)
        p={14:np.full_like(rgb,195),40:np.full_like(rgb,195),15:g,42:g,43:g,44:g,45:g}
        r=registrar(case,cam,rgb,bancada,False,p,False)
        assert pares==pair(geo)
    assert r['sha']=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
    assert r['exe']=='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'
    assert r['checks'] and all(z[0]==0 and z[4]-z[5]==400 for z in r['checks'])
    h=hashlib.sha256(json.dumps(r['signals'],separators=(',',':')).encode()).hexdigest()
    igual=int(h==prior[k,letra]['sha256_sinais']) if k else ''
    ver=[z[3] for z in r['logs'] if z[0]=='verdict']
    assert len(ver) in (0,2)
    codigos={z[12+cam] for z in r['branch'] if z[4]=='0x1000f744'}
    alvos=[z[2] for z in r['logs'] if z[:2]==['target',48]]
    n_foco=sum(z[1] in [15,42,43,44,45] for z in r['signals'])
    return [f'T27-{num:02d}{letra}',case,letra,geo,foco,opt,n_foco,r['steps'][-1],'/'.join(map(str,sorted(codigos))),*(ver or ['','']),
        sum(z[0]=='ajuste' for z in r['logs']),alvos[0] if alvos else '',alvos[-1] if alvos else '',*dados,igual,h,' '.join(map(str,r['steps']))]

if __name__=='__main__':
    casos=['pp','pn','np','nn','nominal','fixo','R01','R24preto','R24regua','R24diag','R24malha','branco','troca','R03duplo','R24foco','semfoco']
    with ProcessPoolExecutor(5) as pool,(here/'teste27.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id caso selecao geometria foco optica leituras_foco ultima codigo46 recurso_A recurso_B comandos_zoom erro_inicial48 erro_final48 valorA focoA valorB focoB valorAB focoAB divergencias10 mesmo_sinal_re27 sha256_sinais etapas'.split())
        for row in pool.map(run,[(i,c,cam) for i,c in enumerate(casos,1) for cam in (0,1)]):
            w.writerow(row);f.flush()
