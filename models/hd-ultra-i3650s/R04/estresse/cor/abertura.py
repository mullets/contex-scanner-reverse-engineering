"""Abertura na carta da R04, coordenadas em milímetros, origem superior esquerda."""
import argparse, csv, importlib.util, json, re
from pathlib import Path
import numpy as np
import pymupdf

EPS=1e-9
D=[2,3,4,4.5,5,5.5,6,6.5,8]
DESV=[-2,-1.5,-1,-.75,-.5,-.25,0,.25,.5,.75,1,1.5,2]
ESC=[(v,v) for v in [.98,.99,.995,.999,1.,1.001,1.005,1.01,1.02]]
ESC += [(.995,1.),(1.,.995),(.995,1.005),(1.005,.995)]

def exigir(ok,motivo):
    if not ok:
        raise ValueError(motivo)

def tabela(path,rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def num(x):
    return round(float(x),6)

def ler(args):
    spec=importlib.util.spec_from_file_location('cor00',args.cor00)
    cor=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cor)
    with args.posicoes.open(encoding='utf-8-sig') as f:
        registros=list(csv.DictReader(f))
    exigir([e['ID'] for e in registros]==cor.IDS,'Ordem dos campos inesperada')
    origem=np.array([[float(e[k]) for k in ('centro_x_mm','centro_y_mm','largura_mm','altura_mm')]
                     for e in registros])
    with pymupdf.open(args.pdf) as doc:
        p=doc[0]
        exigir(len(doc)==1 and not p.rotation and
               np.max(np.abs(np.array(list(p.rect))*25.4/72-[0,0,1105,593]))<.001,'Formato ou giro divergente')
        _,lab,wp,_=cor.ler_entradas(args.it8,args.pdf)
        raw=p.read_contents().decode('latin1')
        src=dict(re.findall(r'%CAMP_(\w+)\s+/Lab8 cs [0-9. -]+ scn\s+([0-9. -]+) re f',raw))
        x,y,w,h=np.array([list(map(float,src[k].split())) for k in cor.IDS]).T
        y=593-y-h
        centro=np.column_stack((x+w/2,y+h/2))
        exigir(np.array_equal(np.column_stack((centro,w,h)),origem),'CSV divergente dos retângulos Lab')
        # Desconta os filetes que recobrem a faixa dos cinzas.
        caixas=np.column_stack((x,y,x+w,y+h))
        pos=raw.split('%CAMP_GS23')[1].split('0 0 0 1 K')[0]
        sobre=re.findall(r'0 0 0 ([01]) k\s+n ([0-9. ]+) re f\*',pos)
        exigir(len(sobre)==5,'Verifique as divisórias da R04')
        for k,rect in sobre:
            a,b,c,d=map(float,rect.split())
            b=593-b-d
            for i,(l,t,r,g) in enumerate(caixas):
                if min(r,a+c)<=max(l,a) or min(g,b+d)<=max(t,b):
                    continue
                exigir(b<=t and b+d>=g,'Sobreposição parcial não prevista')
                if a<=l<a+c<r:
                    caixas[i,0]=a+c
                elif l<a<r<=a+c:
                    caixas[i,2]=a
                else:
                    raise ValueError('Sobreposição inesperada')
        exigir(np.array_equal(caixas[[264,265,286,287]][:,[0,2]],
                              [[45.5,51.5],[52,58.25],[188.25,194.5],[195,201]]),'Limites divergentes')
        exigir('0 0 0 0 k\nn 194.5 425.5 .5 13 re f*' in pos,'Filete branco ausente em GS23')
        raster=conferir_raster(p,centro,caixas)
    return cor,lab[:288],wp,centro,caixas,raster

def primitiva(x,y,r):
    # Integral do disco de raio r de 0 até cada coordenada, assinada por quadrante.
    a,b=np.minimum(np.abs(x),r),np.minimum(np.abs(y),r)
    def J(v):
        return (v*np.sqrt(np.maximum(r*r-v*v,0))+r*r*np.arcsin(np.clip(v/r,0,1)))/2
    c=np.minimum(a,np.sqrt(np.maximum(r*r-b*b,0)))
    return np.sign(x)*np.sign(y)*(b*c+J(a)-J(c))

def fora(l,t,r,b,raio):
    frac=(primitiva(r,b,raio)-primitiva(l,b,raio)-primitiva(r,t,raio)+primitiva(l,t,raio))/(np.pi*raio**2)
    return np.clip(1-frac,0.,1.)

def calota(d,r):
    a=np.clip(np.asarray(d)/r,-1,1)
    return (np.arccos(a)-a*np.sqrt(1-a*a))/np.pi

def conferir_raster(pg,centros,caixas):
    # 1.016 ppi equivalem a 40 px/mm.
    clip=pymupdf.Rect(40,65,206,171)*(72/25.4)
    pix=pg.get_pixmap(dpi=1016,clip=clip,colorspace=pymupdf.csRGB,alpha=False)
    rgb=np.frombuffer(pix.samples_mv,np.uint8).reshape(pix.height,pix.width,3)
    xs,ys=(centros*40-[pix.x,pix.y]).astype(int).T
    exigir(len(np.unique(rgb[ys,xs],axis=0))==288,'Centros RGB duplicados neste renderizador')
    def limites(p,idx):
        v=np.flatnonzero(np.any(p!=p[idx],axis=1))
        return v[v<idx][-1]+1,v[v>idx][0]
    med=[]
    for x,y in zip(xs,ys):
        l,r=limites(rgb[y],x)
        a,b=limites(rgb[:,x],y)
        med.append([pix.x+l,pix.y+a,pix.x+r,pix.y+b])
    erro=np.abs(np.asarray(med)/40-caixas)
    exigir(erro.max()<=.025+EPS,'Há bordas com erro maior que um pixel')
    # Contagem independente dos pixels para conferir a integral do disco.
    dif=[]
    medida=[]
    coluna=np.arange(-160,160)+.5
    u,v=np.meshgrid(coluna,coluna)
    for diam in [4,5,6,8]:
        disk=(u*u+v*v < (20*diam)**2)
        for dx,dy in [(0,0),(-.5,0),(.5,0),(.5,.5),(-1,-1),(1.5,1.5)]:
            for idx in [0,1,110,143,263,264,265,277,286,287]:
                x,y=xs[idx]+round(dx*40),ys[idx]+round(dy*40)
                patch=rgb[y-160:y+160,x-160:x+160]
                exigir(patch.shape[:2]==disk.shape,'Recorte pequeno demais')
                real=np.count_nonzero(np.any(patch!=rgb[ys[idx],xs[idx]],axis=2)&disk)/disk.sum()
                l,t,r,b=caixas[idx]-np.tile(centros[idx]+[dx,dy],2)
                dif.append(abs(real-fora(l,t,r,b,diam/2)))
                lm,tm,rm,bm=np.array(med[idx])/40-np.tile(centros[idx]+[dx,dy],2)
                medida.append(abs(real-fora(lm,tm,rm,bm,diam/2)))
    exigir(max(medida)<.003,'Revise a geometria do disco e do raster')
    return dict(ppi=1016,centros=288,bordas=int(erro.size),maior_erro_bordas_mm=num(erro.max()),
                discos=len(dif),dif_max_area_pp_pdf=num(100*max(dif)),dif_max_area_pp_bordas_raster=num(100*max(medida)))

def ensaio(cor,centros,caixas,out):
    miolo=(caixas[:,:2]+caixas[:,2:])/2
    largura,altura=(caixas[:,2:]-caixas[:,:2]).T
    tabela(out/'posicoes_uteis.csv',
          [dict(ID=k,centro_x_mm=x,centro_y_mm=y,largura_util_mm=w,altura_util_mm=h)
           for k,(x,y),w,h in zip(cor.IDS,miolo,largura,altura)])
    dxy=np.array([(x,y) for x in DESV for y in DESV])[:,None,:]
    zeros=len(dxy)//2
    faixa=np.max(abs(dxy[:,0,:]),axis=1)<=.5
    centro_carta=np.array([123.25,118.625])
    estudo=[]
    m=cont=tan=ok=0
    for sx,sy in ESC:
        esc=np.array([sx,sy])
        lts,rbs=caixas[:,:2]*esc,caixas[:,2:]*esc
        for tipo,base in [('canto',centros),('meio',centros+centro_carta*(esc-1)),('individual',miolo*esc)]:
            dist=np.minimum(base+dxy-lts,rbs-base-dxy).min(axis=-1)
            for diam in D:
                margem=dist-diam/2
                cruzou=margem < -EPS
                tocou=np.abs(margem)<=EPS
                cont+=int(cruzou.sum())
                tan+=int(tocou.sum())
                ok+=int((margem>EPS).sum())
                m+=margem.size
                estudo.append(dict(sx=sx,sy=sy,referencia=tipo,diametro_mm=diam,
                                    menor_folga_sem_desvio_mm=num(margem[zeros].min()),
                                    tangentes_sem_desvio=int(tocou[zeros].sum()),
                                    invadidos_sem_desvio=int(cruzou[zeros].sum()),
                                    invadidos_em_algum_desvio_ate_0_5_mm_por_eixo=int(cruzou[faixa].any(axis=0).sum()),
                                    invasoes_na_grade=int(cruzou.sum()),
                                    tangencias_na_grade=int(tocou.sum())))
    exigir(ok+cont+tan==m,'O particionamento não fecha')
    tabela(out/'escala.csv',estudo)
    return dict(diametros_mm=D,desvios_por_eixo_mm=DESV,escalas_xy=ESC,
                linhas_csv=len(estudo),combinacoes_por_linha=len(dxy),campos_por_combinacao=288,
                avaliacoes=m,invasao=cont,tangencia=tan,folga_positiva=ok)

def efeitos(cor,lab,wp,out):
    # Mistura linear em XYZ numa interface horizontal ou vertical.
    xyz=cor.lab_xyz(lab,wp)
    grade=np.arange(264).reshape(12,22)
    i=np.r_[grade[:,:-1].ravel(),grade[:-1,:].ravel()]
    j=np.r_[grade[:,1:].ravel(),grade[1:,:].ravel()]
    i,j=np.r_[i,j],np.r_[j,i]
    exigir(len(i)==988,'Pares inesperados')
    exigir(np.max(cor.de00(lab,cor.xyz_lab(xyz,wp)))<EPS,'Controle de ida e volta falhou')
    dados=[]
    for diam in [3,4,4.5,5,5.5,6,6.5]:
        for desloc in [0,.25,.5,.75,1,1.25,1.5,2]:
            frac=calota(3.25-desloc,diam/2)
            exigir(abs(frac-fora(-3.25-desloc,-3.25,3.25-desloc,3.25,diam/2))<EPS,'Calota incoerente')
            med=cor.xyz_lab(xyz[i]*(1-frac)+xyz[j]*frac,wp)
            de=cor.de00(lab[i],med)
            k=np.argmax(de)
            dados.append(dict(diametro_mm=diam,desvio_mm=desloc,area_vizinho_pct=num(frac*100),
                              dE00_mediana=num(np.median(de)),dE00_p95=num(np.percentile(de,95)),
                              dE00_max=num(de[k]),campo=cor.IDS[i[k]] if frac>0 else '',
                              vizinho=cor.IDS[j[k]] if frac>0 else ''))
    tabela(out/'vizinhos.csv',dados)
    # Apenas GS23 com mistura de GS22 e do filete branco à esquerda.
    gs=[]
    for diam in [4,5,6]:
        for recuo in [0,.25,.5,.75,1,1.25,1.5]:
            adj=calota(3.5-recuo,diam/2)
            branco=calota(3.-recuo,diam/2)-adj
            for L in [90,95,100]:
                X=cor.lab_xyz(np.array([[L,0.,0.]]),wp)[0]
                sim=cor.xyz_lab((xyz[-1]*(1-adj-branco)+X*branco+xyz[-2]*adj)[None,:],wp)
                gs.append(dict(diametro_mm=diam,desvio_x_mm=-recuo,filete_L=L,
                               area_filete_pct=num(100*branco),area_GS22_pct=num(100*adj),
                               L_simulado=num(sim[0,0]),dE00=num(cor.de00(lab[-1:],sim)[0])))
    tabela(out/'gs23.csv',gs)
    return dict(pares_dirigidos=len(i),amostras_pares=len(i)*len(dados),amostras_GS23=len(gs))

if __name__=='__main__':
    par=argparse.ArgumentParser(description=__doc__)
    for nome in ['pdf','posicoes','it8','cor00','saida']:
        par.add_argument('--'+nome,required=True,type=Path)
    a=par.parse_args()
    c,lab,wp,p,b,r=ler(a)
    a.saida.mkdir(parents=True,exist_ok=True)
    resumo=dict(pymupdf=pymupdf.VersionBind,raster=r,
                geometria=ensaio(c,p,b,a.saida),misturas=efeitos(c,lab,wp,a.saida))
    (a.saida/'resumo.json').write_text(json.dumps(resumo,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(resumo)
