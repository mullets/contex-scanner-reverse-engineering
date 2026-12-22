"""Check saved evidence using the standard library. This does not rerun the x86 code."""
import csv,json,hashlib
from pathlib import Path
from collections import Counter
if not __debug__:raise RuntimeError('Run Python without -O.')
here=Path(__file__).resolve().parent
root=here.parent
def csv_rows(name):
    with (here/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def docs(f):
    return [json.loads(s) for s in f.read_text(encoding='utf8').splitlines()]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
g=csv_rows('geometria.csv')
assert len(g)==3
for r,key,n,c in zip(g,['815-01-R03','815-02-R01','815-03-R24'],[118,17,4595],[14,15,9]):
    assert r['folha']==key and int(r['desenhos'])==n and int(r['legendas_alteradas'])==c
    assert len(bytes.fromhex(r['sem_texto']))==32
    assert digest(root/'kit'/(key+'.pdf'))==r['pt']
    assert digest(root/'en'/(key+'_EN.pdf'))==r['en']
assert g[-1]['icc']=='2a92d4bae450b76d8b0aa42193df974d75f62738ecebf74f01c5e75b12a95796'
rows=csv_rows('rasters.csv')
assert len(rows)==24
assert all(r['diferencas']=='0' and r['sha_pt']==r['sha_en'] for r in rows[:22])
assert [(r['janela'],r['diferencas']) for r in rows[-2:]]==[('marcador','31158'),('IT8','35121')]
traces={}
for via,folder in [('principal',root/'r42'),('releitura',root/'r42/releitura')]:
    for seq,suf in [('050',''),('100','direto100')]:
        data=json.loads((folder/'kit11'/('trilha'+suf+'.json')).read_text())
        for k,o in data.items():
            for phase,frames in o['424'].items():
                for idx,item in enumerate(frames):traces[(via,seq,k,phase,str(idx))]=item
proj=csv_rows('projecoes.csv')
assert len(traces)==len(proj)==312
count=Counter()
for r in proj:
    item=traces.pop(tuple(r[f] for f in ['via','serie','caso','fase','indice']))
    assert item[:6]==[int(r['segunda']),float(r['x']),float(r['y']),r['en'],int(r['contador']),int(r['y_1200'])]
    assert r['pt']==r['en']
    count[r['y_1200']]+=1
assert not traces and count==Counter({r['janela']:int(r['usos']) for r in rows[2:22] if int(r['usos'])})
orig={(r['via'],r['grupo']):r for v in ['hp','todos'] for r in docs(root/'r42'/(v+'.jsonl'))}
markers=csv_rows('marcadores.csv')
checks={(r['via'],r['grupo']):r for r in markers}
assert len(checks)==len(markers)==16 and set(checks)==set(orig)
for pair,m in checks.items():
    pt=orig[pair];info=pt['identificacao']
    assert pt['tag']==m['quadro_pt']!=m['quadro_en'] and pt['sha256']==g[-1]['pt']
    assert int(m['classe'])==info['classe']==2 and int(m['versao'])==info['versao']==2
    assert info['ok'] and int(m['ok'])==1 and int(m['limiar'])==info['limiar'] and m['IT8']==info['IT8']=='IT8DATA.it8'
records=docs(here/'sm_en.jsonl')
assert len(records)==4 and {(e['via'],e['grupo']) for e in records}=={(via,k)for via in ('hp','todos')for k in ('050pp','100np')}
compact=csv_rows('sm.csv')
assert len(compact)==8
for en in records:
    key=(en['via'],en['grupo'])
    pt=orig[key]
    assert en['tag']==checks[key]['quadro_en'] and en['sha256']==g[-1]['en']
    assert en['status']==pt['status']=='passa' and en['estados'][-1]=='0x16' and en['erro']==0
    assert all(pt[k]==en[k] for k in pt if k not in ('pdf','sha256','tag','modos'))
    assert len(en['modos'])==len(pt['modos'])==2
    for p,e in zip(pt['modos'],en['modos']):
        assert all(p[k]==e[k] for k in p if k not in ('carta','releitura'))
        assert p['carta']!=e['carta'] and p['releitura']!=e['releitura']
        r,=[c for c in compact if (c['via'],c['grupo'],int(c['modo']))==(*key,e['k'])]
        assert r['grade1']==e['grade1'] and r['grade2']==e['grade2']
        assert float(r['ALE'])==e['ALE']<=20 and r['hash_memoria']==en['final']['memoria_sha256']
print('Matched 3 master pairs, 312 frame references, 16 decoded markers and 8 color-mode results from 4 SM runs.')
