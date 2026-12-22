"""Mede pontos no PDF da bobina e exercita o avaliador com controles sintéticos."""
import argparse
import csv
import hashlib
import io
import itertools
import json
import math
from pathlib import Path
import random
from collections import Counter
import numpy as np
import pymupdf
from scipy.optimize import linprog
from medir import PONTOS, PARES, CABECALHO, NOM, M, ler, avaliar

A = 'indistinguivel_do_nominal_nos_pontos'
B = 'desvio_compativel_com_modelo_afim'
C = 'incompativel_com_modelo_afim'


def pdf(arquivo):
    with pymupdf.open(arquivo) as d:
        p=d[0]
        assert len(d)==1 and p.rotation==0
        f=25.4/72
        assert np.allclose(np.array(p.rect)*f,[0,0,609.6,1145],atol=.0002,rtol=0)
        L = []
        for dr in p.get_drawings():
            if dr['type']!='s':continue
            for item in dr['items']:
                if item[0]!='l':continue
                a,b=np.array([list(item[1]),list(item[2])])*f
                if min(a[0],b[0])>8 and max(a[0],b[0])<602 and min(a[1],b[1])>=18 and max(a[1],b[1])<=1127.01:
                    continue
                L.append((np.minimum(a,b),np.maximum(a,b)))
        # Localizar junções geométricas reais fora da caixa de corte.
        horizontais=[(a,b) for a,b in L if abs(a[1]-b[1])<.0002]
        verticais=[(a,b) for a,b in L if abs(a[0]-b[0])<.0002]
        inter=[(u[0],a[1]) for a,b in horizontais for u,v in verticais
               if a[0]-.0002<=u[0]<=b[0]+.0002 and u[1]-.0002<=a[1]<=v[1]+.0002]
        assert len(inter)==8,len(inter)
        js={}
        for k,alvo in PONTOS.items():
            pt=min(inter,key=lambda t:math.dist(alvo,t))
            assert math.dist(alvo,pt)<.0002
            # Confirmar três braços impressos e uma direção vazia a 0,7 mm da junção.
            x,y=alvo
            pix=p.get_pixmap(dpi=508,clip=pymupdf.Rect(x-1.5,y-1.5,x+1.5,y+1.5)*(1/f),
                             colorspace=pymupdf.csGRAY)
            img=np.frombuffer(pix.samples,dtype='u1').reshape(pix.height,pix.width)
            def ativo(dx,dy):
                i=round(20*(y+dy))-pix.y
                j=round(20*(x+dx))-pix.x
                return int(img[i-3:i+3,j-3:j+3].min()<128)
            bracos=[ativo(dx,dy) for dx,dy in [(-.7,0),(.7,0),(0,-.7),(0,.7)]]
            ausente={'A':2,'B':2,'C':3,'D':3,'E':0,'F':1,'G':1,'H':0}[k]
            assert sum(bracos)==3 and bracos[ausente]==0
            js[k]={'x_y_mm':[round(float(t),6) for t in pt], 'bracos_esq_dir_cima_baixo':bracos}
    return dict(sha256=hashlib.sha256(arquivo.read_bytes()).hexdigest(),ppi=508,juncoes=js)


def distancias(pontos,e=.2):
    return {k:(math.dist(pontos[k[0]],pontos[k[1]]),e) for k in PARES}


def projeto(sx=1.,sy=1.,ang=90.):
    rad=math.radians(ang)
    return {k:(x*sx+y*sy*math.cos(rad),y*sy*math.sin(rad)) for k,(x,y) in PONTOS.items()}


def exemplo(p,dados=None):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter=';',lineterminator='\n')
        w.writerow(CABECALHO)
        for k in PARES:
            w.writerow([k]+([f'{v:.3f}'.replace('.',',') for v in dados[k]] if dados else ['','']))


def simular(saida):
    exemplo(saida/'ficha.csv')
    diag=distancias(projeto(ang=89.9))
    exemplo(saida/'exemplo_89_9.csv',diag)
    with (saida/'exemplo_89_9.csv').open() as arq:
        exemplo_lido=avaliar(ler(arq))
    assert exemplo_lido['efeitos_isolados']==['desvio de esquadro']
    shift={k:(x+int(k in 'EFGH'),y) for k,(x,y) in PONTOS.items()}
    delta=distancias(shift)
    assert all(math.isclose(delta[k][0],n) for k,n in zip(PARES[:12],NOM))
    assert avaliar(delta)['diagnostico']==C
    exemplo(saida/'exemplo_deslocamento.csv',delta)
    torto=projeto()
    torto['B']=(604.15,72.5)
    assert avaliar(distancias(torto))['diagnostico']==C
    # Desvio interno de 1 mm, nulo nos pontos das réguas por construção.
    def curvar(x,y):
        t=max(0,1-((x-304.8)/200)**2-((y-572.5)/400)**2)
        return (x+t*t,y)
    assert curvar(304.8,572.5)==(305.8,572.5)
    assert avaliar(distancias({k:curvar(x,y) for k,(x,y) in PONTOS.items()}))['diagnostico']==A
    ruido=random.Random(3650)
    desvios=[-.5,-.2,-.1,-.05,0,.05,.1,.2,.5]
    angulos=[89.5,89.8,89.9,89.95,89.98,89.99,90,90.01,90.02,90.05,90.1,90.2,90.5]
    erros=[.05,.1,.2,.5]
    cont=Counter()
    ang_puro=Counter()
    for a,b,ang,e,j in itertools.product(desvios,desvios,angulos,erros,range(2)):
        d=distancias(projeto(1+a/100,1+b/100,ang),e)
        if j:d={k:(v+ruido.uniform(-e,e),e) for k,(v,e) in d.items()}
        r=avaliar(d)
        assert r['diagnostico'] in [A,B]
        for k,t in [('desvio_transversal_pct',a),('desvio_longitudinal_pct',b),
                    ('angulo_direita_baixo_graus',ang)]:
            lo,hi=r[k]
            assert lo-1e-8<=t<=hi+1e-8,(a,b,ang,e,j,k,t,lo,hi)
        assert (a!=0 or b!=0 or ang!=90 or r['diagnostico']==A)
        cont[r['diagnostico']]+=1
        if a==b==0 and ang!=90:
            assert not set(PARES[:4]).intersection(r['pares_afastados_do_nominal'])
            ang_puro[r['diagnostico']]+=1

    # Validação independente da interseção de planos com scipy.optimize.linprog.
    lp=Counter()
    for i in range(300):
        e=ruido.choice(erros)
        pts=projeto(ruido.uniform(.99,1.01),ruido.uniform(.99,1.01),ruido.uniform(89,91))
        d=distancias(pts,e)
        if i%3:
            k=ruido.choice(PARES)
            d[k]=(d[k][0]+ruido.uniform(-5,5)*e,e)
        v=np.array([d[k][0] for k in PARES])
        ub=((v+e)/NOM)**2
        lb=((v-e)/NOM)**2
        busca=linprog([0]*3,A_ub=np.r_[M,-M],b_ub=np.r_[ub,-lb],
                      bounds=(None,None),method='highs',options={'primal_feasibility_tolerance':1e-9})
        assert busca.status in (0,2)
        assert busca.success==(avaliar(d)['diagnostico']!=C)
        lp['com_solucao' if busca.success else 'sem_solucao']+=1
    assert min(lp.values())>0 and len(lp)==2

    base=(saida/'exemplo_89_9.csv').read_text()
    linha=base.splitlines()[1]
    invalidos=['',base.replace(linha+'\n',''),base+linha,base.replace('AD;', 'DA;'),
                base.replace('AD;', 'XY;'),base.replace(';',','),base.replace(linha,linha+';x'),
                base.replace('erro_maximo_mm','erro')]
    for m in ['','0','-2','NaN','1e3','inf','1.000,0','3 mm','+5','0,002']:
        invalidos.append(base.replace(linha,'AD;'+m+';0,2'))
    for err in ['','0','-1','NaN','inf','1001','1000']:
        invalidos.append(base.replace(linha,'AD;1000;'+err))
    for texto in invalidos:
        try:avaliar(ler(io.StringIO(texto)))
        except (ValueError,csv.Error):pass
        else:raise AssertionError(texto)
    assert avaliar({k:(d,.9*d) for k,(d,e) in distancias(PONTOS).items()})['diagnostico']=='inconclusivo'
    return dict(desvios_pct=desvios,angulos_graus=angulos,erros_maximos_mm=erros,semente=3650,
                grade=dict(cont),total_grade=sum(cont.values()),intervalos_contendo_valor_real=3*sum(cont.values()),
                subconjunto_esquadro_puro=dict(ang_puro),comparacao_linprog=dict(lp),invalidos_rejeitados=len(invalidos),
                deslocamento_1mm_entre_quadros=avaliar(delta)['diagnostico'],
                deformacao_interna_1mm='invisível aos pontos externos',exemplo=exemplo_lido)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bobina',type=Path)
    parser.add_argument('--saida',type=Path,required=True)
    a=parser.parse_args()
    if not __debug__:raise RuntimeError('Use Python sem otimização -O para executar as asserções.')
    a.saida.mkdir(parents=True,exist_ok=False)
    rel=dict(pdf=pdf(a.bobina),simulacao=simular(a.saida))
    (a.saida/'resultados.json').write_text(json.dumps(rel,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    print('Ensaios concluídos',rel['simulacao']['total_grade'],rel['simulacao']['comparacao_linprog'])
