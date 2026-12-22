"""Com --gerar, lê o registro de cada emulação e gera os CSVs. Sem opção, confere os CSVs."""
import csv,sys,json,hashlib
from collections import Counter
from pathlib import Path
p=Path(__file__).resolve().parent
familias=('R20','R23','R24')
cortes=('preto','regua','diag','malha')
estados={'0x18a6':'OK','0x18a7':'Ajustar'}
def ler(nome):
    with (p/nome).open(newline='') as f:
        return list(csv.DictReader(f))

def gravar(nome,linhas):
    with (p/nome).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(linhas)

def gerar():
    data={f.stem:json.loads(f.read_text()) for f in sorted(p.glob('*.json'))}
    assert len(data)==104,len(data)
    tab=['caso camera ultima codigo46 comandos_ampliacao erro_inicial48 erro_final48 estadoA estadoB x_mm y_mm inclinacao_mm_em_205mm ampliacao sigma_mm etapas pc leituras origemA deslocamento_busca sha256_sinais'.split()]
    mov=['caso camera ordem x_mm y_mm inclinacao_mm_em_205mm ampliacao sigma_mm'.split()]
    for key,r in data.items():
        cam=r['cam']
        nom=r['name']
        letra='AB'[cam]
        assert key==nom+'_'+letra
        assert r['sha']=='2f9e734e07d9e7e021f2031c507e854494421bc58134e13741ccfb93044cd057'
        assert r['exe']=='dac5f2ff1a55f6d0599c6aecf187ac870e80b9e4c617717ef6dabd582c6e16b7'
        assert r['origin'] and len(r['origin'])%3==0
        for i,(n,ip,v) in enumerate(r['origin']):
            assert (ip,v)==[('0x100199c8',4294967295),('0x10019e9f',0),('0x1001a105',0)][i%3]
        assert r['checks'] and all(z[0]==0 and z[4]==z[5]+400 for z in r['checks'])
        c={z[12+cam] for z in r['branch'] if z[4]=='0x1000f744'}
        assert len(c)<=1
        a=[v for v in r['logs'] if v[0]=='ajuste']
        e=[v[2] for v in r['logs'] if v[:2]==['target',48]]
        ver=[z for z in r['logs'] if z[0]=='verdict']
        if ver:
            assert [(z[1],z[2]) for z in ver]==[(54,0),(54,1)]
        if nom.startswith(('fino','releitura')):
            assert r['antes']==r['depois'] and not a
        sig=hashlib.sha256(json.dumps(r['signals'],separators=(',',':')).encode()).hexdigest()
        tab.append([nom,letra,r['steps'][-1],next(iter(c),''),len(a),round(e[0],7) if e else '',round(e[-1],7) if e else '',
                    *([estados[z[3]] for z in ver] if ver else ['','']),*[round(x,7) for x in r['moves'][-1]],
                    ' '.join(map(str,r['steps'])),r['pc'],len(r['signals']),r['checks'][0][0],r['checks'][0][4]-r['checks'][0][5],sig])
        for i,m in enumerate(r['moves']):
            mov.append([nom,letra,i,*[round(x,7) for x in m]])
    for s in ['pp','pn','np','nn']:
        runs=[data[m+s+'_'+cam] for m in ('par','releitura') for cam in 'AB']
        assert all(a['depois']==b['antes'] for a,b in zip(runs,runs[1:]))
        for a in runs:assert a['antes'][1-a['cam']]==a['depois'][1-a['cam']]
        for cam in 'AB':
            g=data['fino'+s+'_'+cam]
            before=runs[-1]['depois']
            assert before[0]==g['antes'][0] and before[1][1:]==g['antes'][1][1:]
            assert g['passo']=={'pp':0,'pn':.1,'np':-.1,'nn':0}[s]
            assert abs(before[1][0]+g['passo']-g['antes'][1][0])<1e-9
    gravar('resultados.csv',tab)
    gravar('movimentos.csv',mov)

if '--gerar' in sys.argv:gerar()
tab=ler('resultados.csv')
mov=ler('movimentos.csv')
idx={(r['caso'],r['camera']):r for r in tab}
assert len(idx)==len(tab)==104
assert {r['caso'] for r in tab}=={r['caso'] for r in mov}
for (n,c),r in idx.items():
    fim=int(r['ultima'])
    etapas=list(map(int,r['etapas'].split()))
    assert fim==etapas[-1]
    assert r['origemA']=='0' and r['deslocamento_busca']=='400'
    codigo='' if 46 not in etapas else '4' if n=='R01' else '3'
    assert r['codigo46']==codigo
    if fim==54:
        assert [r['estadoA'],r['estadoB']]==(['OK','Ajustar'] if (n,c)==('menor','A') else ['OK','OK'])
        if r['erro_final48']:assert abs(float(r['erro_final48']))<.1
    else:assert not r['estadoA'] and not r['estadoB']
    if n in ('mecanica','inverso','nominal','centro','vertical') or n.startswith(('par','releitura','fino','pos','neg')):assert fim==54
    if n.startswith('par') and c=='B':
        assert int(r['comandos_ampliacao'])==6 and .083<float(r['erro_final48'])<.085
    if n.startswith(('releitura','fino')):assert r['comandos_ampliacao']=='0'
    if n=='controle':assert fim==(37 if c=='A' else 48)
    if n in ('acoplado','reverso','branco') or n.startswith(familias):assert fim==13
    if n=='R01':assert fim==46
    if n=='HP':assert fim==(52 if c=='A' else 48)
    registros=[t for t in mov if (t['caso'],t['camera'])==(n,c)]
    assert [int(t['ordem']) for t in registros]==list(range(len(registros)))
    assert all(r[k]==registros[-1][k] for k in ('x_mm','y_mm','inclinacao_mm_em_205mm','ampliacao','sigma_mm'))
for corte in cortes:
    for cam in 'AB':
        assert len({idx[(f+corte,cam)]['sha256_sinais'] for f in familias})==1
for s in ('pp','pn','np','nn'):
    rows=ler('par_'+s+'.csv')
    assert len(rows) in (15,16)
    assert all(r['divergencias10']=='0' for r in rows)
    assert [all(r[k]=='OK' for k in ('A','B','AB')) for r in rows]==[False]*(len(rows)-5)+[True]*5
extra=ler('refino.csv')
assert len(extra)==8 and all([v['A'],v['B'],v['AB'],v['divergencias10']]==['OK','OK','OK','0'] for v in extra)
tot=Counter(int(r['ultima']) for r in tab)
assert tot=={54:67,13:30,46:2,48:3,37:1,52:1},tot
print('104 percursos. Etapas finais',dict(tot),'· 8 releituras de R03 sem movimentos adicionais, todas com A e B OK.')
