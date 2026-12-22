"""Transporta para a janela de cor de A as geometrias aproximadas da série mecânica."""
from leituras import PDF, pane, janela, test, np, csv, ref, Path, gaussian_filter
from leituras_r24 import R24
PDF = dict(PDF,R24=R24)
from scipy.ndimage import shift
import base64, gzip, json
fonte = Path('../serie27/evidencia.json.gz.b64')
ev = json.loads(gzip.decompress(base64.b64decode(fonte.read_bytes())))
geometrias = {}
for lado in ('pp','pn','np','nn'):
    par = ev['fino'+lado+'_A']['depois']
    assert par == ev['fino'+lado+'_B']['depois']
    geom = tuple(par[0])
    geometrias.setdefault(geom,[]).append(lado)
assert len(geometrias)==2
x,y = np.array(janela()[1][:2])/1200.
with open('mecanica_r24.csv','w',newline='') as arq:
    w=csv.writer(arq)
    w.writerow('folha dpi series x_mm y_mm sigma_mm minimo maximo saida medias erro_max_rgb_escalado evento'.split())
    for dpi in (200,421):
        for pdf in ('R24',):
            a=pane(dpi,PDF[pdf],x,y)
            for (dx,dy,t,z,sigma),series in geometrias.items():
                assert t==0 and z==1
                s=dpi/25.4
                a1=gaussian_filter(a.astype('f'),(sigma*s,sigma*s,0))
                a2=shift(a1,(-dy*s,-dx*s,0),order=1,mode='constant',cval=255)
                for lo,hi in ((0,255),(45,195),(60,190),(40,230),(25,220)):
                    pix=(lo+(hi-lo)*a2/255.).round().astype('u1')
                    pc,cores,xy,corners,logs,amostras=test(pix,dpi)
                    desvio=''
                    if amostras:
                        lido=np.vstack([cores[1:13,1:23].reshape(-1,3),cores[14:].reshape(-1,3)])
                        desvio=round(float(np.abs(lido-(lo+ref*(hi-lo)/255)).max()),7)
                    w.writerow([pdf,dpi,'/'.join(series),round(dx,3),round(dy,3),sigma,lo,hi,pc,len(amostras),desvio,logs[-1].decode().replace('\n',' / ')])
                    arq.flush()
