"""Emula a extração IT8 do assistente sem indicar posições dos 312 pontos."""
from pathlib import Path
import hashlib, csv, re
import fitz
import numpy as np
from scipy.ndimage import gaussian_filter, rotate

from gerar_r22 import R21, R22, SHA21
from smalvo import test, janela

R20 = 'CAMP_HP815_4200_Contex_R20.pdf'
SHA20 = '35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'
SHA22 = 'e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420'
PDF = {'R20':Path('..')/R20, 'R21':Path('../limiar')/R21, 'R22':Path(R22)}
for path, sha in zip(PDF.values(), [SHA20,SHA21,SHA22]):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
with fitz.open(PDF['R20']) as doc:
    v = [list(map(float,line.split()[:3])) for line in
         doc[0].read_contents().decode('latin1').splitlines() if line.endswith(' rg')]
    assert len(v)==288
    ref = np.vstack([v,v[-24:]])*255
with fitz.open(PDF['R22']) as doc:
    assert doc[0].rect.width==3024 and abs(doc[0].rect.height*25.4/72-600)<.001
    assert v == [list(map(float,line.split()[:3])) for line in
                 doc[0].read_contents().decode('latin1').splitlines() if line.endswith(' rg')]

def pane(dpi, path=R22, x=3.3, y=1):
    """Janela SEM informar a posição dos cantos ou das cores ao SM."""
    with fitz.open(path) as doc:
        pix=doc[0].get_pixmap(dpi=dpi,clip=fitz.Rect(x*72,y*72,(x+8)*72,(y+7)*72))
        a=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,3)
        a=a[:7*dpi,:8*dpi]
        assert a.shape==(7*dpi,8*dpi,3)
        return a

def perturbar(a, dpi):
    for ang in [-.4,.4,-.15,.15]:
        yield f'angulo_{ang}',rotate(a,ang,reshape=False,order=1,cval=255)
    for sig in [.05,.1,.2,.3]:
        yield f'desfoque_mm_{sig}',gaussian_filter(a,(sig*dpi/25.4,sig*dpi/25.4,0))
    for sig in [3,6,9]:
        z=np.random.default_rng(815).normal(0,sig,a.shape)
        yield f'ruido_{sig}',np.clip(a+z,0,255).astype('u1')
    for lo,hi in [(25,220),(40,230),(60,190)]:
        yield f'faixa_{lo}_{hi}',np.rint(lo+a.astype(float)*(hi-lo)/255.).astype('u1')
    yield 'branco',np.full_like(a,255)
    b=a.copy()
    # Controle negativo para separar reconhecimento da moldura e conteúdo.
    b[round((61.5+6.6-25.4)*dpi/25.4):round((61.5+85.8-25.4)*dpi/25.4),
      round((95.42+7.5-83.82)*dpi/25.4):round((95.42+172.5-83.82)*dpi/25.4)]=155
    yield 'sem_cores_internas',b

def ensaio(pdf,caso,dpi,x,y,a,writer,detalhe):
    pc,cor,xy,cantos,log,chamadas=test(a,dpi)
    ok=pc=='0x440d54'
    assert len(chamadas)==(312 if ok else 0)
    if ok:
        # Recupera os índices de saída a partir dos ponteiros efetivamente passados a 425CF0.
        vistas=set()
        por_janela=[]
        for y1,x1,x2,y2,r,g,b in chamadas:
            assert (g-r,b-r)==(8,16) and (r-0x120000)%24==0
            row,col=divmod((r-0x120000)//24,24)
            assert (row,col) not in vistas and 0<=row<16 and 0<=col<24
            vistas.add((row,col))
            assert tuple(xy[row,col])==((x1+x2)//2,(y1+y2)//2)
            assert 0<=x1<=x2<a.shape[1] and 0<=y1<=y2<a.shape[0]
            alt=a[y1:y2+1,x1:x2+1].mean(axis=(0,1))
            eq=np.max(np.abs(alt-cor[row,col]))
            por_janela.append(eq)
            if pdf=='R22' and caso=='normal' and dpi==200:
                idx=(row-1)*22+col-1 if row<13 else 264+(row-14)*24+col
                label=chr(64+row)+str(col) if row<13 else 'GS'+str(col)
                dif=np.max(np.abs(cor[row,col]-ref[idx]))
                detalhe.writerow([row,col,label,x1,y1,x2,y2,round(dif,7),round(eq,7)])
        assert vistas==({(i,j) for i in range(1,13) for j in range(1,23)}
                        | {(i,j) for i in (14,15) for j in range(24)})
        lidas=np.vstack([cor[1:13,1:23].reshape(-1,3),cor[14:].reshape(-1,3)])
        dif=np.max(np.abs(lidas-ref),axis=1)
        stats=[round(dif.max(),7),int(np.sum(dif<=1)),round(max(por_janela),7)]
        if caso=='normal' and pdf=='R22':
            assert dif.max()<1 and max(por_janela)<1e-8
            if dpi==200: np.save('R22.npy',cor)
    else:
        stats=['','','']
    msg=log[-1].decode('ascii').replace('\n',' / ')
    writer.writerow([pdf,caso,dpi,round(x,6),round(y,6),pc,len(chamadas),*stats,*cantos.flatten(),msg])

def main():
    with open('janelas.csv','w',newline='') as arq:
        w=csv.writer(arq)
        w.writerow('largura_pol classe sem_incremento x_bruto_pol x1200 y1200 w1200 h1200'.split())
        for largura in (36,40,42,42.4):
            for classe in (1,2):
                for flag in (True,False):
                    antes,tratada=janela(largura,classe,flag)
                    w.writerow([largura,classe,int(flag),antes[4],*tratada])
    _,cmd=janela(42,2)
    assert cmd==(3960,1200,9600,8400)
    x,y=cmd[0]/1200,cmd[1]/1200
    with open('extracao.csv','w',newline='') as arq, open('medidas.csv','w',newline='') as med:
        w=csv.writer(arq)
        m=csv.writer(med)
        w.writerow('folha caso dpi x_pol y_pol saida medicoes erro_max_canal ate_1_nivel erro_media_independente'.split()
             +[f'{tipo}{n}_{eixo}' for tipo in ('canto','fid') for n in range(4) for eixo in ('x','y')]+['ultimo_evento'])
        m.writerow('linha coluna amostra x1 y1 x2 y2 erro_max_canal erro_media_independente'.split())
        for dpi in (100,150,200,300,400,421,600):
            print('DPI',dpi,flush=True)
            for nome,path in PDF.items():
                a=pane(dpi,path,x,y)
                ensaio(nome,'normal',dpi,x,y,a,w,m)
                if nome=='R20':
                    ensaio(nome,'carta_inteira',dpi,1.2,y,pane(dpi,path,1.2,y),w,m)
            if dpi in (100,200,421):
                for caso,b in perturbar(a,dpi):
                    ensaio('R22',caso,dpi,x,y,b,w,m)
                for dx,dy in [(-5,0),(5,0),(0,-10),(0,10),(-12,0),(12,0),(0,25.4/1200)]:
                    xx,yy=x+dx/25.4,y+dy/25.4
                    ensaio('R22',f'deslocamento_{dx}_{dy:.4f}',dpi,xx,yy,pane(dpi,R22,xx,yy),w,m)
                for classe in (1,):
                    xx=janela(42,classe)[1][0]/1200
                    ensaio('R22','classe_1',dpi,xx,y,pane(dpi,R22,xx,y),w,m)
            arq.flush()
if __name__=='__main__':
    main()
