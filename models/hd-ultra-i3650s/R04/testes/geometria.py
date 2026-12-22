"""Compara perfis da digitalização de referência e do PDF rasterizado a 600 ppi.

O binário é uma imagem uint8 (R+2*G+B)//4, sem cabeçalho, com 26322 x 13992.
A opção TIFF usa libtiff e uma linha RGB por vez. Use apenas o TIFF conhecido.
As diferenças servem para diagnóstico geométrico, não definem tolerâncias da Contex.
"""
import argparse
import csv
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np
import pymupdf as fitz
from scipy.signal import savgol_filter
from scipy.ndimage import uniform_filter1d

S = 600/25.4
W, H = 26322, 13992
P = np.sqrt(8)
ROOT = Path(__file__).resolve().parents[1]


def abrir(path, temp):
    if path.suffix.lower() in ['.tif', '.tiff']:
        from ctypes import CDLL, c_void_p, c_char_p, c_uint32, c_int, c_long, create_string_buffer
        from ctypes.util import find_library
        import os
        h = hashlib.sha256()
        with path.open('rb') as src:
            for b in iter(lambda: src.read(2**20), b''):
                h.update(b)
        if h.hexdigest() != 'cb641f65d2ecefc9c8deaf18e6b6e47cb73b5e2fe54b5fdb57c7964311eb131d':
            raise ValueError('O ensaio usa exclusivamente o TIFF de referência a 600 ppi.')
        lib = find_library('tiff')
        if not lib:
            raise RuntimeError('Use libtiff ou o arquivo .bin.')
        t = CDLL(lib)
        t.TIFFOpen.argtypes, t.TIFFOpen.restype = [c_char_p, c_char_p], c_void_p
        t.TIFFReadScanline.argtypes = [c_void_p, c_void_p, c_uint32, c_int]
        t.TIFFScanlineSize.argtypes, t.TIFFScanlineSize.restype = [c_void_p], c_long
        t.TIFFClose.argtypes, t.TIFFClose.restype = [c_void_p], None
        fp = t.TIFFOpen(os.fsencode(path), b'r')
        if not fp:
            raise ValueError('Erro ao abrir o TIFF.')
        try:
            if t.TIFFScanlineSize(fp) != W*3:
                raise ValueError('Tamanho de linha incorreto.')
            buf = create_string_buffer(W*3)
            path = Path(temp)/'perfil.bin'
            with path.open('wb') as out:
                for row in range(H):
                    if t.TIFFReadScanline(fp, buf, row, 0) != 1:
                        raise ValueError('Erro de leitura do TIFF.')
                    rgb = np.frombuffer(buf,dtype=np.uint8).reshape(-1,3).astype(np.uint16)
                    out.write(((rgb[:,0]+2*rgb[:,1]+rgb[:,2])//4).astype(np.uint8))
        finally:
            t.TIFFClose(fp)
    if path.stat().st_size != W*H:
        raise ValueError('O binário deve ter 26322 × 13992 amostras.')
    return np.memmap(path, mode='r', dtype='u1', shape=(H,W))


def recorte(pdf, top, bottom):
    rect = fitz.Rect(0, top*72/25.4, pdf.rect.width, bottom*72/25.4)
    pix = pdf.get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=rect, alpha=False)
    return np.frombuffer(pix.samples,dtype='u1').reshape(pix.height,pix.width), pix.y


def trechos(mask):
    return np.flatnonzero(np.diff(np.r_[False,mask,False])).reshape(-1,2)


def maior(mask):
    t=trechos(mask)
    if len(t)==0:
        raise ValueError('Faixa não encontrada.')
    return t[np.argmax(t[:,1]-t[:,0])]


def borda_branca(perfil, yy, yregua):
    q=uniform_filter1d(perfil,7)
    def borda(y):
        a,b=round(yregua+(y-1)*S)-yy, round(yregua+(y+1)*S)-yy
        t=q[a+5:b+5]-q[a-5:b-5]
        return np.argmax(abs(t))+a+yy+.5
    return borda(-258),borda(-168)


def medir(referencia=None, pdf=None):
    def regiao(y1,y2):
        if pdf is not None:
            return recorte(pdf,y1,y2)
        return referencia[int(y1*S):int(y2*S)],int(y1*S)

    a, y0 = regiao(414,525)
    y1,y2=int(455*S)-y0,int(461.8*S)-y0
    mask=a[y1:y2]<138
    cm=trechos(mask.sum(axis=0)>78)
    if len(cm)!=110:
        raise ValueError(f'Esperadas 110 marcas de centímetro, encontradas {len(cm)}.')
    cx=cm.mean(axis=1)
    cy=np.array([maior(mask[:,round(c)]).mean()+y1 for c in cx])
    ux=np.arange(1,111)*10
    sx,tx=np.polyfit(ux,cx,1)
    slope=savgol_filter(cy,9,2,deriv=1,delta=10*sx)
    # Perfil vertical da régua. A altura das marcas curtas é próxima de 47 px.
    ticks=trechos(mask.sum(axis=0)>25)
    tt=ticks.mean(axis=1)
    hh=np.array([np.ptp(maior(mask[:,int(c)])) for c in tt])
    tune=np.interp(tt,cx,ux)
    ix=(tt>cx[0]+5)&(tt<cx[-1]-5)
    mm=np.rint(tune[ix]).astype(int)
    vv=np.setdiff1d(np.arange(11,1100),mm)
    zk=trechos((a[int(499*S)-y0:int(520*S)-y0]<138).sum(axis=0)>400)
    zp=zk.mean(axis=1)
    if len(zp)<218:
        raise ValueError('Poucas barras verticais na malha de zigue-zague.')
    topo={}
    topo['marcas_cm']=len(cm)
    topo['marcas_totais']=len(ticks)
    topo['marcas_ausentes_entre_10_e_1100_mm']=vv.tolist()
    topo['marcas_duplicadas_entre_10_e_1100_mm']=int(len(mm)-len(np.unique(mm)))
    topo['largura_marca_mm']=np.mean(np.diff(ticks))/sx
    topo['altura_marca_curta_mm']=np.median(hh[hh<=78])/S
    topo['altura_marca_longa_mm']=np.median(hh[hh>78])/S
    topo['rms_regua_ajuste_global_mm']=np.std((cx-tx)/sx-ux)
    topo['escala_x_px_mm']=sx
    topo['altura_regua_centro_mm']=(cy[54]+y0)/S
    topo['barras_zigue']=len(zp)
    topo['largura_barra_zigue_mm']=np.mean(np.diff(zk))/sx
    topo['passo_zigue_mm']=np.polyfit(np.arange(len(zp)),zp,1)[0]/sx
    trama=trechos(a[round(428*S)-y0]<138)
    topo['linhas_trama']=len(trama)
    topo['passo_trama_mm']=np.polyfit(np.arange(len(trama)),trama.mean(1),1)[0]/sx
    topo['largura_linha_trama_mm']=np.mean(np.diff(trama))/sx
    diag=trechos(a[round(474*S)-y0]<138)
    # Numa fileira horizontal de pixels, a fase das diagonais muda com a
    # curvatura da régua. Corrigir o avanço aparente para uma linha a 45°.
    dx=diag.mean(1)
    dreal=(dx-tx)/sx + (np.interp(dx,cx,cy)-np.median(cy))/S
    topo['passo_horizontal_diagonal_mm']=np.polyfit(np.arange(len(dx)),dreal,1)[0]
    topo['passo_normal_diagonal_mm']=topo['passo_horizontal_diagonal_mm']/np.sqrt(2)
    topo['largura_diagonal_mm']=np.mean(np.diff(diag[1:-1]))/sx/np.sqrt(2)
    perfis=[]
    for j,(x,y,grau) in enumerate(zip(cx,cy,slope)):
        # Remoção de distorções locais por referência às duas marcas vizinhas.
        sc=(cx[min(109,j+1)]-cx[max(0,j-1)])/(20 if j not in [0,109] else 10)
        perfil=a[:,round(x)-102:round(x)+102].mean(axis=1)
        d={}
        def faixa(nome,lo,hi,cut):
            i,k=round(y+lo*S),round(y+hi*S)
            p,r=maior(perfil[i:k]<cut)+i
            d[nome+'_inicio_rel_regua_mm']=(p-y)/S
            d[nome+'_altura_mm']=(r-p)/S
        faixa('trama',-44,-14,195)
        faixa('separador',4,6,165)
        faixa('diagonais',6,29,230)
        # Altura da barra do zigue-zague no centro da estação.
        zind=int(np.argmin(abs(zp-x)))
        prox=zp[zind]
        sl=a[round(y+37*S):round(y+66*S),round(prox)-3:round(prox)+4].mean(1)
        p,r=maior(sl<174)+round(y+37*S)
        d['zigue_inicio_rel_regua_mm']=(p-y)/S
        d['zigue_altura_mm']=(r-p)/S
        d['zigue_desvio_horizontal_mm']=(prox-x+grau*(p+0.5*(r-p)-y))/sc
        # Posições horizontais ao longo da primeira célula após cada marca de cm.
        # O pico do espectro de x(y) dá o número de ciclos em 25 mm.
        if zind+1<len(zp):
            ww=zp[zind+1]-prox
            rows=np.arange(round(25*S))
            yi=rows+p
            left,right=round(prox+sc*.20),round(prox+ww-sc*.20)
            blk=a[yi,left:right]<138
            total=blk.sum(axis=1)
            valid=total>0
            if np.count_nonzero(valid)<.90*len(yi):
                raise ValueError('Traço interno do zigue-zague incompleto.')
            xs=np.arange(left,right)+.5
            profile=(blk@xs/np.maximum(total,1)-prox)/sc
            fft=np.fft.rfft(np.where(valid,profile-np.mean(profile[valid]),0))
            d['zigue_ciclos_em_25_mm']=int(np.argmax(abs(fft[1:]))+1)
            d['zigue_fase_ciclos']=np.angle(-fft[3])/(2*np.pi)
            d['zigue_largura_interna_mm']=np.mean(total[valid])/sc/np.sqrt(2)
        def centros(alt):
            yi=round(y+alt*S-.5)
            xx=x-grau*(yi+.5-y)
            z=round(xx)-103
            runs=trechos(a[yi,z:z+206]<138)[1:-1]
            return (runs.mean(1)+z-xx)/sc+ux[j],(yi+.5-y)/S
        tr,_=centros(-29)
        d['trama_fase_x_mm']=np.median(tr%.3048)
        f=[]
        for v in [8.5,10.5,14.5,19.5,24.5,26.5]:
            c,z=centros(v)
            f.extend((c-z+7.5)%P)
        d['diagonais_fase_x_mm']=np.median(f)
        perfis.append(d)
    # As quatro bordas são medidas em faixas estreitas da página.
    for branco,ylo,yhi in [(True,196,296),(False,300,399)]:
        img,yd=regiao(ylo,yhi)
        for j,(x,y) in enumerate(zip(cx,cy)):
            p=img[:,round(x)-110:round(x)+110].mean(1)
            if branco:
                ini,fim=borda_branca(p,yd,y+y0)
                tag='branco'
            else:
                ini,fim=maior(p<135)+yd
                tag='preto'
            perfis[j][tag+'_inicio_rel_regua_mm']=(ini-y-y0)/S
            perfis[j][tag+'_altura_mm']=(fim-ini)/S
        del img
    for col in perfis[0]:
        topo[col]=np.median([row[col] for row in perfis if col in row])
    return topo,perfis


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('referencia',type=Path)
    cli.add_argument('--pdf',type=Path)
    cli.add_argument('--saida',type=Path,default=Path.cwd())
    args=cli.parse_args()
    pdf=args.pdf or sorted(ROOT.glob('CAMP_HD_Ultra_Full_Calibration_R*.pdf'))[-1]
    with tempfile.TemporaryDirectory() as tmp:
        ref=abrir(args.referencia,tmp)
        t,rt=medir(referencia=ref)
        del ref
    with fitz.open(pdf) as doc:
        p,rp=medir(pdf=doc[0])
    out=args.saida
    out.mkdir(exist_ok=True,parents=True)
    def num(v):
        return round(float(v),6) if isinstance(v,(float,np.floating)) else v
    dados={'pdf':pdf.name,'estacoes':110,'ppi':600,
           'medidas':{k:{'TIFF':num(t[k]),'PDF':num(p[k])} for k in t}}
    (out/'geometria.json').write_text(json.dumps(dados,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    with (out/'geometria.csv').open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f)
        w.writerow(['x_regua_mm','grandeza','TIFF','PDF','PDF_menos_TIFF'])
        for j,(r,u) in enumerate(zip(rt,rp),1):
            for k,v in r.items():
                if k not in u: continue
                delta=u[k]-v
                if 'fase_x' in k:
                    passo=P if 'diagonais' in k else .3048
                    delta=(delta+passo/2)%passo-passo/2
                w.writerow([j*10,k,num(v),num(u[k]),num(delta)])
    print(json.dumps(dados,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
