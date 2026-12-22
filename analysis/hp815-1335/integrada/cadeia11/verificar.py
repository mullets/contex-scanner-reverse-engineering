"""Inspeção independente dos registros de junção. Não exige os programas proprietários."""
from pathlib import Path
import csv,json

def ler(nome):
    return json.loads(Path(nome+'.json').read_text())
def verificar(nome=''):
    estados=ler('../cadeia27/'+(nome or 'estados'))
    a,b=(ler(p+nome) for p in ('juncao','smvalid'))
    assert set(a)==set(b)==set(estados)=={'pp','pn','np','nn'}
    assert Path('juncao'+nome+'.csv').read_bytes()==Path('smvalid'+nome+'.csv').read_bytes()
    with open('juncao'+nome+'.csv',newline='') as f: linhas=list(csv.DictReader(f))
    assert len(linhas)==20
    visto=set()
    falhas=[]
    for item in linhas:
        k,d=item['serie'],item['ppi']
        assert d in ('200','300','400','421','600') and (k,d) not in visto
        visto.add((k,d))
        r=a[k][d]
        s=b[k][d]
        assert r['entrada']==estados[k]['final'] and r['ok_t27']==estados[k]['ok']
        assert r['camara']=='B' and '0x765d' not in r['log'] and r['log'].count('0x7160')==len(r['capturas'])
        assert {i:v for i,v in r.items() if i not in ('log','etapas')}=={i:v for i,v in s.items() if i!='etapas'}
        n=len(s['etapas'])
        assert 1<=n<=3 and len(r['etapas'])==n==int(item['tentativas'])
        assert len(r['capturas'])==3*n and r['capturas']==json.loads(item['capturas'])
        assert len(r['envios'])==2*n and r['envios']==json.loads(item['envios'])
        for i,((pc,*x),(pc2,*y)) in enumerate(zip(r['etapas'],s['etapas'])):
            assert x==y
            A,B,ey,g,f,e,retry=x
            assert retry==int(abs(e)>.75)
            assert (pc,pc2)==(('0x1aa8','0x43d30b') if retry and i<2 else ('0x1ace','0x43d342'))
            assert (i==n-1)==(pc=='0x1ace')
            p,q,t=r['capturas'][i*3:i*3+3]
            assert p==([0,0,0] if not i else r['capturas'][i*3-1])
            assert q[0]==t[0]==0 and q[1]==p[1] and q[2]==t[2] and t[1]==q[1]-f
            assert abs(f)<=4
            u,v=r['envios'][i*2:i*2+2]
            prev=r['envios'][i*2-1][0] if i else 0
            assert u==[prev+g,0,0,g,0] and v==[u[0]+f,0,0,g,f]
        assert r['capturas'][-1]==[0,r['dx'],r['dy']]==[0,int(item['dx_B']),int(item['dy_B'])]
        assert r['residuo']==e==float(item['residuo']) and ey==r['erroY']==float(item['erroY'])
        assert r['ok']==bool(r['ok_t27'] and A>=2 and B>=2 and abs(ey)<=1 and not retry)==bool(int(item['ok']))
        if not r['ok']:falhas.append((k,d,e))
    print(nome or 'estados',len(visto)-len(falhas),'de',len(visto),'válidos. Fora do critério',falhas)
if __name__=='__main__':
    verificar()
    verificar('direto100')

def verificar_ava(nome='',lado='A'):
    base=ler('../cadeia27/'+(nome or 'estados'))
    fixo=ler('avasm'+lado+nome)
    for prefixo in ('avasm','pacote'):
        arq=prefixo+lado+nome
        dados=ler(arq)
        assert set(dados)==set(base)
        with open(arq+'.csv',newline='') as f:linhas=list(csv.DictReader(f))
        assert {(r['serie'],r['ppi']) for r in linhas}=={(k,d) for k in base for d in ('200','300','400','421','600')} and len(linhas)==20
        n_ava=n_ok=n_pulsos=0
        for linha in linhas:
            k,d=linha['serie'],linha['ppi']
            r=dados[k][d];v=r['ava']
            assert r['entrada']==base[k]['final'] and r['ok_t27']==base[k]['ok']
            assert v==fixo[k][d]['ava']
            assert v['ganho']==.00005 and v['pc'] in ('0x43e4bd','0x43e77b')
            assert all(p in (2,3,4) and ch==0 and abs(dt)<=1000000 and dt%1000==0 for p,ch,dt in v['F8'])
            assert len(v['F8'])==int(linha['n_F8'])
            n_pulsos+=len(v['F8'])
            y=0.0
            tempos=[0.0]
            for _,_,dt in v['F8']:
                y-=dt*v['ganho']*int(d)/25400
                tempos.append(y)
            assert v['dy']==r['dy']==r['dy_B']-r['dy_A']==y
            assert (r['dy_A'],r['dy_B'])==((-y,0) if lado=='A' else (0,y))
            assert (r['dy_A'],r['dy_B'])==(float(linha['dy_A']),float(linha['dy_B']))
            for lim,medida,_ in v['medidas']:
                assert round(tempos[lim],6)==medida
            assert v['medidas'][0][2]==float(linha['Y_inicial'])
            assert v['medidas'][-1][2]==float(linha['Y_ava']) and v['medidas'][-1][0]==len(v['F8'])
            assert v['ok']==bool(int(linha['ok_AVA']))==(abs(float(linha['Y_ava']))<=.2)
            n_ava+=int(v['ok'])
            n=len(r['etapas'])
            assert 1<=n<=3 and len(r['envios'])==2*n and len(r['capturas'])==3*n and n==int(linha['tentativas'])
            x=prev=0
            for i,(pc,A,B,ey,g,f,e,retry) in enumerate(r['etapas']):
                assert bool(retry)==(abs(e)>.75)
                assert pc==('0x43d30b' if retry and i<2 else '0x43d342')
                assert (i==n-1)==(pc=='0x43d342')
                assert r['capturas'][3*i]==[0,x,y]
                assert abs(f)<=4
                u,w=r['envios'][2*i:2*i+2]
                assert u==[prev+g,0,0,g,0] and w==[u[0]+f,0,0,g,f]
                prev=w[0]
                if prefixo=='pacote':x=-u[0]
                assert r['capturas'][3*i+1]==[0,x,y]
                x=-w[0] if prefixo=='pacote' else x-f
                assert r['capturas'][3*i+2]==[0,x,y]
            assert r['dx']==int(linha['dx_B'])==x and r['erroY']==float(linha['erroY'])==ey and r['residuo']==float(linha['residuo'])==e
            assert r['ok']==bool(int(linha['ok']))==bool(r['ok_t27'] and v['ok'] and A>=2 and B>=2 and abs(ey)<=1 and abs(e)<=.75 and not retry)
            n_ok+=int(r['ok'])
        print(arq, 'AVA',n_ava,'junção',n_ok,'de 20. Pulsos F8',n_pulsos)
if __name__=='__main__':
    for lado in ('A',''):
        for nome in ('','direto100'):
            verificar_ava(nome,lado)
