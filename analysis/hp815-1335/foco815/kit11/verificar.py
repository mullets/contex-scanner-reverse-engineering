"""Auditoria de resultados salvos. Só usa a biblioteca padrão, sem executar DLL ou EXE."""
from pathlib import Path
import csv,hashlib,json

if not __debug__: raise RuntimeError('Execute sem -O.')
base=Path(__file__).resolve().parent
def ler(arquivo):
    return json.loads((base/arquivo).read_text(encoding='utf8'))
def linhas(arquivo):
    with (base/arquivo).open(encoding='utf8',newline='') as f: return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for caminho,h in [('Stitch.dll','cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d'),
                  ('SM.exe','ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70'),
                  ('../kit/815-03-R24.pdf','7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d')]:
    if (base/caminho).exists(): assert sha(base/caminho)==h
checagens=linhas('../kit9/leituras.csv')
n=pulsos=0
max_x=max_y=0.0
for s,suf in [('050',''),('100','direto100')]:
    geometria=ler('../kit27/direto'+s+'.json')
    vias=['teste11','persistido','pacoteA']
    dados={via:ler(via+suf+'.json') for via in vias}
    quadros=ler('trilha'+suf+'.json')
    assert all(set(q)==set(geometria)=={'pp','pn','np','nn'} for q in [quadros,*dados.values()])
    resumo=linhas('resumo'+suf+'.csv')
    assert len(resumo)==12
    for k in geometria:
        registro,=[r for r in checagens if (r['serie'],r['caso'],r['fase'],r['cenario'])==(s,k,'final','diagnostico')]
        assert json.loads(registro['geometria'])==geometria[k]['final']
        assert registro['A']==registro['B']==registro['AB']=='OK' and registro['divergencias10']=='0'
        t,p,a=[dados[via][k]['424'] for via in vias]
        trilha=quadros[k]['424']
        for via,r,vr,hr in zip(vias,(t,p,a),('11_vertical','SM_vertical_persistido','SM_vertical_direto'),('11_horizontal','SM_horizontal_persistido','SM_horizontal_direto')):
            assert r['entrada']==geometria[k]['final'] and r['ok_t27']==geometria[k]['ok']==True
            v=r['ava']
            assert v['ganho']==.00005
            if via=='teste11':
                assert v['pc']=='0x2564' and v['log'][-2:]==['0x2564','0x2579']
                assert r['porta']==[v['medidas'][-1][2]]
                assert r['log'][:2]==['0x7550','0x18a4'] and r['log'].count('0x5310')==2
                assert '0x765d' not in r['log']
                pulsos+=len(v['F8'])
            else: assert v['pc'] in ('0x43e4bd','0x43e77b')
            x0,y0=r.get('inicio',[0,0])
            if via=='persistido':
                assert r['inicio']==[t['dx'],t['dy']] and v['F8']==[]
                assert len(v['medidas'])==1 and v['medidas'][0][2]==t['erroY']
            else: assert x0==y0==0
            y=0
            pos=[0]
            for fase,canal,pulso in v['F8']:
                assert fase in (2,3,4) and canal==0 and pulso%1000==0 and 0<abs(pulso)<=1000000
                y-=pulso*.00005*424/25400
                pos.append(y)
            assert y==v['dy'] and r['dy']==r['dy_B']-r['dy_A']==y+y0 and r['dy_B']==0
            assert len(trilha[vr])==len(v['medidas'])
            for (num,yy,ey),capt in zip(v['medidas'],trilha[vr]):
                assert yy==round(pos[num],6) and capt[:3]==[0,x0,y0+pos[num]]
            assert num==len(v['F8']) and v['ok'] and abs(ey)<=.2
            assert len(r['etapas'])==1 and len(r['envios'])==2
            pc,A,B,erro_y,g,f,e,retry=r['etapas'][0]
            assert pc==('0x1ace' if via=='teste11' else '0x43d342')
            assert r['ok'] and A==B==3 and abs(erro_y)<=1 and abs(e)<=.75 and retry==0
            assert abs(f)<=4 and e==r['residuo'] and erro_y==r['erroY']
            u,w=r['envios']
            assert r['leituras'][0]==[-x0,0,0]
            assert u==[-x0+g,0,0,g,0] and w==[u[0]+f,0,0,g,f] and r['dx']==-w[0]
            assert r['capturas']==[[0,x,y0+y] for x in (x0,-u[0],-w[0])]
            assert r['capturas']==[j[:3] for j in trilha[hr]]
            assert trilha[vr][-1]==trilha[hr][0]
            for j in trilha[vr]+trilha[hr]: assert len(bytes.fromhex(j[3]))==32
            row,=[j for j in resumo if j['caso']==k and j['via']==via]
            assert list(row.values())==list(map(str,[s,k,via,x0,y0,v['medidas'][0][2],ey,len(v['F8']),r.get('porta',[''])[0],r['dx'],r['dy_A'],erro_y,e,-x0,u[0],w[0],1]))
            max_x=max(max_x,abs(e))
            max_y=max(max_y,abs(ey),abs(erro_y))
        for campo in ('dx','dy','dy_A','dy_B','entrada','erroY','residuo'): assert t[campo]==p[campo]==a[campo]
        for campo in ('F8','medidas','dy','ganho'): assert t['ava'][campo]==a['ava'][campo]
        assert t['envios']==a['envios'] and t['capturas']==a['capturas']
        assert p['envios']==[t['envios'][-1][:3]+[0,0]]*2
        assert trilha['11_horizontal'][-1]==trilha['SM_vertical_persistido'][0]
        assert trilha['11_horizontal']==trilha['SM_horizontal_direto']
        assert trilha['11_vertical']==trilha['SM_vertical_direto']
        assert trilha['SM_horizontal_persistido']==[trilha['11_horizontal'][-1]]*3
        n+=1
assert n==8 and pulsos==60 and max_x==.338601 and max_y==.039174
c=ler('controles.json')
a=c['sem_vertical']
assert a['porta']==[13091999] and a['log']==['0x7550','0x187d'] and not a['quadros'] and not a['envios']
b=c['branco']
assert b['ava']['pc']=='0x1d0a' and not b['ava']['ok'] and not b['envios'] and not b['ava']['F8']
assert b['quadros']==[[i,0,0,hashlib.sha256(bytes([255])*(424*4*h)).hexdigest()] for i,h in enumerate([1696,1060])]
x=c['sem_resposta_X']
assert x['ava']['ok'] and len(x['envios'])==6 and x['leituras']==[[j,0,0] for j in [0,-8,-16]]
assert [v[0] for v in x['etapas']]==['0x1aa8','0x1aa8','0x1ace']
assert x['etapas'][-1][-2:]==[-4.298841,1] and len(x['quadros'])==9
assert all(j==ler('trilha.json')['pp']['424']['11_vertical'][0] for j in x['quadros'])
print('8/8 no 11, 8/8 no SM após o 11 e 8/8 no SM direto. 60 comandos F8 no 11, zero adicionais no SM. Três controles negativos confirmados.')
