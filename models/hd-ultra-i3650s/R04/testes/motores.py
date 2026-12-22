"""Audita os pixels renderizados e o recorte comum, independentemente do gerador.
O arquivo PDF é a entrada. Nem um pixel renderizado é regravado no arquivo.
Exige PyMuPDF, pypdfium2, NumPy, Pillow, Ghostscript, pdftoppm e Inkscape.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import csv
import json
import subprocess
import numpy as np
import pymupdf
import pypdfium2
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def visualizacao(lab):
    L, a, b = lab.T
    f=(L+16)/116
    xyz=np.stack([f+a/500,f,f-b/200],axis=1)
    xyz=np.where(xyz>6/29,xyz**3,(xyz-4/29)*3*(6/29)**2)*[.9642,1,.8249]
    matriz=np.array([[3.1338561,-1.6168667,-.4906146],[-.9787684,1.9161415,.033454],
                     [.0719453,-.2289914,1.4052427]])
    rgb=xyz@matriz.T
    gamut=np.all((rgb>=0)&(rgb<=1),axis=1)
    rgb=np.clip(rgb,0,1)
    return np.round(255*np.where(rgb>.0031308,1.055*rgb**(1/2.4)-.055,12.92*rgb)),gamut


def render(file,dpi,folder):
    with pymupdf.open(file) as doc:
        pix=doc[0].get_pixmap(dpi=dpi,alpha=False)
        yield 'MuPDF',np.frombuffer(pix.samples_mv,'u1').reshape(pix.height,pix.width,3)
        del pix
    with pypdfium2.PdfDocument(file) as d:
        bitmap=d[0].render(scale=dpi/72,rev_byteorder=True)
        yield 'PDFium',bitmap.to_numpy()[:,:,:3]
        bitmap.close()
    for motor,command,filename in [
        ('Poppler',['pdftoppm','-singlefile','-r',str(dpi),str(file),'pagina'],'pagina.ppm'),
        ('Ghostscript',['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-dPDFSTOPONERROR','-sDEVICE=ppmraw',
         '-sOutputFile=gs.ppm',f'-r{dpi}',str(file)],'gs.ppm'),
        ('Inkscape-SVG',['inkscape',str(file.with_suffix('.svg')),'--export-background=white',
                       '--export-background-opacity=1',f'--export-dpi={dpi}','--export-filename=pagina.png'],'pagina.png')]:
        subprocess.run(command,cwd=folder,check=True,capture_output=True)
        # Os rasters integrais locais a 300 ppi têm cerca de 91,4 milhões de pixels.
        limite=Image.MAX_IMAGE_PIXELS
        try:
            Image.MAX_IMAGE_PIXELS=92000000
            with Image.open(folder/filename) as img:
                yield motor,np.asarray(img)[:,:,:3]
        finally:
            Image.MAX_IMAGE_PIXELS=limite
        (folder/filename).unlink()


def linha(z):
    p=np.flatnonzero(np.diff(np.r_[False,z,False])).reshape(-1,2)
    return p.mean(1)


def main(root,folder,it8):
    root=root.resolve()
    folder.mkdir(exist_ok=True,parents=True)
    file,=root.glob('*Full_Calibration*.pdf')
    marker=np.array([list(map(int,x)) for x in (root/'dados/marcador.txt').read_text().split()])
    table=it8.read_text(encoding='ascii').split('BEGIN_DATA\n')[1].split('END_DATA')[0]
    ref={r[0]:list(map(float,r[4:7])) for r in map(str.split,table.splitlines()) if r}
    ids=[r+str(i) for r in 'ABCDEFGHIJKL' for i in range(1,23)]+['GS'+str(i) for i in range(24)]
    pos=np.array([[55+6.5*j,73+6.5*i,6.5] for i in range(12) for j in range(22)]+
                 [[48.5+6.5*i,161.00,6.5] for i in range(24)])
    assert len(ref)==288 and set(ref)==set(ids)
    rgb,valid=visualizacao(np.array([ref[k] for k in ids]+[[95.4,-.5,2.3],[24,0,-.8]]))
    out={'pdf':file.name,'fora_srgb':int(sum(~valid[:288])),'janelas_mm':[],'motores':[]}
    for w in [914.,914.4,1066.8,1067.,1105.]:
        left=(1105-w)/2
        right=1105-left
        center=pos[:,0]
        covered=(center-3.25>=left)&(center+3.25<=right)
        cols=np.arange(40)*1.5+955.5
        out['janelas_mm'].append(dict(largura=w,margem=round(left,3),
            centros=int(((center>=left)&(center<right)).sum()),campos_completos=int(sum(covered)),
            colunas_marcador_inteiras=int(sum((cols>=left)&(cols+1.5<=right))),
            perda_marcador_mm=round(max(0,1015.5-right),3)))
    for dpi in (100,200,300):
        scale=dpi/25.4
        xi,yi=(np.vstack([pos[:,:2],[552.5,245.25],[552.5,348.75]])*scale).astype(int).T
        m,n=np.mgrid[:20,:40]
        xm=((955.5+1.5*(n+.5))*scale).astype(int)
        ym=((64.5+1.5*(m+.5))*scale).astype(int)
        with TemporaryDirectory() as temp:
            for engine,pix in render(file,dpi,Path(temp)):
                h,w=pix.shape[:2]
                z=pix[yi,xi,:].astype(float)
                dev=np.abs(z-rgb).max(axis=1)
                gs=z[264:288]@[.2126,.7152,.0722]
                coincident=int(np.sum((pix[ym,xm,:].mean(axis=2)<128)==marker))
                nums=linha(pix[int(scale*456.5),:,:].mean(axis=1)<145)/scale
                nums=nums[(nums>95)&(nums<1104)]
                ruler=(nums[-1]-nums[0]) if len(nums)==101 else None
                trama=pix[int(scale*428),:,:].mean(axis=1)
                lines=len(linha(trama<128))
                drift=float(np.max(np.abs(nums-np.arange(100,1101,10)))) if len(nums)==101 else None
                spread=[]
                for y in [245.25,348.75]:
                    samples=pix[int(y*scale),np.rint(np.linspace(15,1090,101)*scale).astype(int)].astype(float)
                    spread.append(float(np.ptp(samples,axis=0).max()))
                stats=dict(motor=engine,ppi=dpi,largura_px=w,altura_px=h,
                     tamanho_ok=bool(max(abs(w-scale*1105),abs(h-scale*593))<=1.1),
                     modulos=coincident,cinzas_distintos=len(np.unique(gs)),cinzas_ordenados=bool(np.all(np.diff(gs)<0)),
                     campos_constantes=max(spread)==0,WB_rgb=z[-2:].astype(int).tolist(),
                     dif_max_canal_rgb=int(dev.max()),mediana_dif_rgb=float(np.median(dev)),
                     ate_3_rgb_em_290=int((dev<=3).sum()),maior_desvio=(ids+['W','B'])[int(dev.argmax())],
                     marcas_10_a_110=len(nums),regua_mm=None if ruler is None else round(float(ruler),4),
                     desvio_max_regua_mm=round(drift,4) if drift is not None else None,
                     linhas_trama_limiar_128=lines)
                print(engine,dpi,'cores',stats['ate_3_rgb_em_290'],stats['dif_max_canal_rgb'],
                      stats['maior_desvio'],stats['cinzas_distintos'],'marcador',coincident,
                      'régua',stats['regua_mm'],'trama',lines,flush=True)
                out['motores'].append(stats)
                del pix
    dest=folder/'motores.json'
    dest.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(out['janelas_mm'],out['fora_srgb'])
    for row in out['motores']:
        assert row['modulos']==800 and row['tamanho_ok'] and row['campos_constantes'],row


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('it8',type=Path)
    p.add_argument('--raiz',type=Path,default=ROOT)
    p.add_argument('--saida',type=Path,default=ROOT/'testes')
    args=p.parse_args()
    main(args.raiz,args.saida,args.it8)

