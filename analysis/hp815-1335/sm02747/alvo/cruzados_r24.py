"""Cenários adicionais para estressar a leitura de A com três perturbações simultâneas."""
from leituras_r24 import R24
from leituras import pane, test, ref, csv, np, janela
from scipy.ndimage import rotate
from itertools import product

x,y=np.array(janela()[1][:2])/1200.
dpi=200
with open('cruzados_r24.csv','w',newline='') as arq:
    w=csv.writer(arq)
    w.writerow('dpi dx_mm dy_mm giro_graus minimo maximo saida medias erro_max_rgb_escalado evento'.split())
    for dx,dy in product((-5,5),(-10,10)):
        a=pane(dpi,R24,x+dx/25.4,y+dy/25.4)
        for ang in (-.4,.4):
            b=rotate(a,ang,reshape=False,order=1,cval=255)
            for lo,hi in [(0,255),(60,190),(40,230)]:
                c=np.rint(lo+b.astype(float)*(hi-lo)/255).astype('u1')
                pc,cores,xy,cantos,log,amostras=test(c,dpi)
                desvio=''
                if amostras:
                    lido=np.vstack([cores[1:13,1:23].reshape(-1,3),cores[14:].reshape(-1,3)])
                    desvio=round(float(np.abs(lido-(lo+ref*(hi-lo)/255)).max()),7)
                w.writerow([dpi,dx,dy,ang,lo,hi,pc,len(amostras),desvio,log[-1].decode().replace('\n',' / ')])
                arq.flush()
