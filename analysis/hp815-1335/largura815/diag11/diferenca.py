"""Diferenças dos rasters de aquisição, em mm da página (X relativo ao centro)."""
from pathlib import Path
import csv,sys,fitz,numpy as np
here=Path(__file__).resolve().parent
sys.dont_write_bytecode=True
sys.path.insert(0,str(here.parent/'kit11'))
from recorte import raster
d=424
d42,d40=(fitz.open(here.parent/'kit'/f'815-{p}.pdf') for p in ('03-R24','04-R25'))
def faixas(indices):
    if not len(indices):return []
    return np.split(indices,np.flatnonzero(np.diff(indices)>1)+1)
def diferenca(Y,h):
    a,b=[raster(doc,d,Y/1200,h) for doc in (d42,d40)]
    dif=np.abs(a.astype('i2')-b)
    for t in [0,8,64,127]:
        z=dif>t
        if not z.any():
            yield [Y,t,0,'','','','',0]
        for rows in faixas(np.where(z.any(axis=1))[0]):
            cols=np.where(z[rows].any(axis=0))[0]
            X=lambda c:round((c/d-2)*25.4,3)
            y=lambda l:round((Y/1200+l/d)*25.4,3)
            yield [Y,t,int(z[rows].sum()),X(cols[0]),X(cols[-1]+1),y(rows[0]),y(rows[-1]+1),int(dif[rows].max())]
with (here/'diferencas.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('y_1200 limiar pixels x_min_mm x_max_mm y_min_mm y_max_mm max_niveis'.split())
 for base,h in [(5040,4),(23400,2.5)]:
    for y in range(base,base+10):w.writerows(diferenca(y,h))
