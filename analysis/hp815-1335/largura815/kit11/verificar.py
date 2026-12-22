"""Auditoria dos registros sem EXE, DLL ou dependências externas."""
from pathlib import Path
import csv,hashlib,json,sys
if not __debug__: raise RuntimeError('Execute sem -O.')
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from opcao import ROOT,PDF,L,OUT
def ler(arquivo): return json.loads(Path(arquivo).read_text(encoding='utf8'))
def linhas(arquivo):
    with Path(arquivo).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for caminho,h in [('Stitch.dll','cd218d259949e719b5890453a7257cba89790dad6d49d961a9189fb1748b636d'),
                  ('SM.exe','ec2e487179c9e592dfaed2f1ea43a05435c10a98427e341ca487f34bac520b70')]:
    p=ROOT/'kit11'/caminho
    if p.exists():assert sha(p)==h
S={42:'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d',40:'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422'}[L]
if PDF.exists():assert sha(PDF)==S
checagens=linhas(ROOT/'comum/kit9/leituras.csv')
marcas=ler(OUT/'marcas.json')
janelas=linhas(ROOT/'diag11/janelas.csv')
assert len(janelas)==80
esperadas={}
for item in janelas:
    p,m,z,c,d,e,x,y,w,h,q=item.values()
    assert p in ('38','39') and m in ('11','SM') and z in ('0','1') and 0<=int(c)<=9
    assert tuple(map(int,(d,e,x,y,w,h)))==(424,424,22800,(23400 if int(z) else 5040)+int(c),4800,3000 if int(z) else 4800)
    assert len(bytes.fromhex(q))==32
    esperadas[p,m,int(z),int(y)]=q
assert len(esperadas)==80

def checar(extra=False):
    base=(OUT/'releitura' if extra else OUT)/'kit11'
    n=0
    vias=['teste11','persistido','pacoteA','controle']
    pulsos=dict.fromkeys(vias,0)
    extremos={via:[0.,0.] for via in vias}
    for s,suf in [('050',''),('100','direto100')]:
        geometria=ler(ROOT/'comum/kit27'/('direto'+s+'.json'))
        dados={via:ler(base/(via+suf+'.json')) for via in vias}
        quadros=ler(base/('trilha'+suf+'.json'))
        assert all(set(q)==set(geometria)=={'pp','pn','np','nn'} for q in [quadros,*dados.values()])
        resumo=linhas(base/('resumo'+suf+'.csv'))
        assert len(resumo)==16
        for k in geometria:
            registro,=[r for r in checagens if (r['serie'],r['caso'],r['fase'],r['cenario'])==(s,k,'final','diagnostico')]
            marca=marcas[s+k]
            assert json.loads(registro['geometria'])==geometria[k]['final']==marca['geometria']
            assert marca['ok'] and marca['classe']==2 and marca['pdf']==S
            assert registro['A']==registro['B']==registro['AB']=='OK' and registro['divergencias10']=='0'
            t=dados['teste11'][k]['424']
            trilha=quadros[k]['424']
            for via,sufixo in zip(vias,('','_persistido','_direto','_controle')):
                r=dados[via][k]['424'];is11=via=='teste11'
                modulo='11' if is11 else 'SM'
                sec=int(via in ('persistido','pacoteA'))
                assert r['classe']==(None if is11 else sec+1)
                assert r['sha256']==S and r['entrada']==geometria[k]['final'] and r['ok_t27']==geometria[k]['ok']==True
                vr,hr=(trilha[modulo+f+sufixo] for f in ('_vertical','_horizontal'))
                v=r['ava']
                assert v['ganho']==.00005
                if is11:
                    assert v['pc']=='0x2564' and v['log'][-2:]==['0x2564','0x2579']
                    assert r['porta']==[v['medidas'][-1][2]]
                    assert r['log'][:2]==['0x7550','0x18a4'] and r['log'].count('0x5310')==2
                    assert '0x765d' not in r['log']
                elif extra:assert v['pc'] in ('0x43e4bd','0x43e77b')
                else:
                    assert v['pc']=='0x43e77b'
                    assert v['gates'][-4:]==[[pc,v['medidas'][-1][2],'0x600000'] for pc in ('0x4053c0','0x43d150','0x43d19f','0x43d1c6')]
                x0,y0=r.get('inicio',[0,0])
                if via=='persistido':
                    assert r['inicio']==[t['dx'],t['dy']] and v['F8']==[] and len(v['medidas'])==1
                    assert r['envios']==[t['envios'][-1][:3]+[0,0]]*2
                else:assert x0==y0==0
                y=0;pos=[0]
                for fase,canal,pulso in v['F8']:
                    assert fase in (2,3,4) and canal==0 and pulso%1000==0 and 0<abs(pulso)<=1000000
                    y-=pulso*.00005*424/25400
                    pos.append(y)
                pulsos[via]+=len(v['F8'])
                assert y==v['dy'] and r['dy']==r['dy_B']-r['dy_A']==y+y0 and r['dy_B']==0
                assert len(vr)==len(v['medidas'])
                for (num,yy,ey),capt in zip(v['medidas'],vr):
                    assert yy==round(pos[num],6) and capt[:3]==[sec,x0,y0+pos[num]]
                assert num==len(v['F8']) and v['ok'] and abs(ey)<=.2
                assert len(r['etapas'])==1 and len(r['envios'])==2
                pc,A,B,erro_y,g,f,e,retry=r['etapas'][0]
                assert pc==('0x1ace' if is11 else '0x43d342')
                assert r['ok'] and A==B==3-sec and abs(erro_y)<=1 and abs(e)<=.75 and retry==0
                assert abs(f)<=4 and e==r['residuo'] and erro_y==r['erroY']
                u,w=r['envios']
                assert r['leituras'][0]==[-x0,0,0]
                assert u==[-x0+g,0,0,g,0] and w==[u[0]+f,0,0,g,f] and r['dx']==-w[0]
                assert r['capturas']==[[sec,x,y0+y] for x in (x0,-u[0],-w[0])]
                assert r['capturas']==[j[:3] for j in hr]
                reuse=is11 or not extra
                if reuse:assert vr[-1]==hr[0]
                contador=0 if is11 else 1
                for z,_,_,digest,c,j,delta,q in vr+hr[int(reuse):]:
                    contador=(contador+1)%10
                    assert c==contador and len(bytes.fromhex(digest))==32 and z==sec
                    assert j==int(((19.5 if sec else 4.2)+delta)*1200)+c
                    assert q==esperadas['38',modulo,z,j]
                assert r['contador']==contador
                row,=[j for j in resumo if j['caso']==k and j['via']==via]
                assert list(row.values())==list(map(str,[s,k,via,x0,y0,v['medidas'][0][2],ey,len(v['F8']),r.get('porta',[''])[0],r['dx'],r['dy_A'],erro_y,e,-x0,u[0],w[0],1]))
                x1,y1=extremos[via]
                extremos[via]=[max(x1,abs(e)),max(y1,abs(ey),abs(erro_y))]
            n+=1
    assert n==8 and pulsos==dict(teste11=60,persistido=0,pacoteA=60,controle=60)
    print(L,'releitura' if extra else 'reuso',n,'por via, máximos absolutos X e Y em px',extremos)

checar()
if (OUT/'releitura/kit11').is_dir():checar(True)
c=ler(OUT/'kit11/controles.json')
a=c['sem_vertical']
assert a['porta']==[13091999] and a['log']==['0x7550','0x187d'] and not a['quadros'] and not a['envios']
b=c['branco']
assert b['ava']['pc']=='0x1d0a' and not b['ava']['ok'] and not b['envios'] and not b['ava']['F8']
assert [v[:4] for v in b['quadros']]==[[i,0,0,hashlib.sha256(bytes([255])*(424*4*h)).hexdigest()] for i,h in enumerate([1696,1060])]
x=c['sem_resposta_X']
assert x['ava']['ok'] and len(x['envios'])==6 and x['leituras']==[[j,0,0] for j in [0,-8,-16]]
assert [v[0] for v in x['etapas']]==['0x1aa8','0x1aa8','0x1ace']
assert x['etapas'][-1][-2:]==[-4.321069,1] and len(x['quadros'])==9
assert all(j[:3]==[0,0,0] for j in x['quadros'])
print('Controles negativos OK.')
if L==40 and (ROOT/'diag11/isolar.csv').exists():
    testes=linhas(ROOT/'diag11/isolar.csv')
    assert len(testes)==16
    for k in ('pp','pn','np','nn'):
        amostras={r['sinal']:list(map(float,list(r.values())[2:])) for r in testes if r['caso']==k}
        assert amostras['numeros']==amostras['R25']!=amostras['R24']==amostras['graduacao']
        for l,r in [(42,'R24'),(40,'R25')]:
            f=ROOT/f'r{l}/kit11/pacoteA.json'
            if f.exists():
                a=ler(f)[k]['424']
                assert amostras[r]==[a['dx'],a['dy_A'],a['ava']['medidas'][-1][2],a['erroY'],a['residuo']]
    print('Isolamento da numeração em 4/4 pares confirmado.')
