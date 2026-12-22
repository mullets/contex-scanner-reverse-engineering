"""Inspeção independente dos registros de junção. Não exige os programas proprietários."""
from pathlib import Path
import csv,json

def ler(nome):
    return json.loads(Path(nome+'.json').read_text())
def verificar_ava(nome='',lado='A'):
    base=ler('../cadeia27/'+(nome or 'estados'))
    fixo=ler('avasm'+lado+nome)
    for prefixo in ('avasm','pacote'):
        arq=prefixo+lado+nome
        dados=ler(arq)
        assert set(dados)==set(base)
        antigo=ler('../base421/'+arq)
        for k in dados:assert antigo[k]['421']==dados[k]['421']
        for i in ('ava.py','smvalid.py','cadeia11.py'):
            assert Path(i).read_bytes()==Path('../base421',i).read_bytes().replace(b'(200,421,300,400,600)',b'(421,424)') if i=='ava.py' else Path(i).read_bytes()==Path('../base421',i).read_bytes()

        with open(arq+'.csv',newline='') as f:linhas=list(csv.DictReader(f))
        assert {(r['serie'],r['ppi']) for r in linhas}=={(k,d) for k in base for d in ('421','424')} and len(linhas)==8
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
        print(arq, 'AVA',n_ava,'junção',n_ok,'de 8. Pulsos F8',n_pulsos)
if __name__=='__main__':
    for lado in ('A',):
        for nome in ('','direto100'):
            verificar_ava(nome,lado)
