"""Localizador diagnóstico da matriz 40 × 20 da folha R220702.

Não usa a posição conhecida, DPI, orientação, escala da página ou textos.
Exige a matriz de referência intacta e margem visível em todos os lados.
Não comanda o scanner e não certifica impressão ou calibração.
"""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
MAX_SIDE = 4000
HASH_REF = "5437870fe4af506998d02f45644d2fb891e8a080e72e804a9dcbe95cd75cc96c"


def matrix(root):
    import hashlib
    lines = (root/'dados'/'marcador.txt').read_text(encoding='ascii').splitlines()
    if hashlib.sha256(('\n'.join(lines)+'\n').encode('ascii')).hexdigest() != HASH_REF:
        raise ValueError('A matriz de referência diverge da revisão ensaiada.')
    return np.array([list(l) for l in lines]) == '1'


def load(path, large=False, proof=False):
    """Retorna imagem reduzida e o fator para recuperar as coordenadas originais."""
    previous = Image.MAX_IMAGE_PIXELS
    try:
        if proof:
            Image.MAX_IMAGE_PIXELS = 420000000
        elif large:
            Image.MAX_IMAGE_PIXELS = 26322*13992
        with Image.open(path) as image:
            if large and (image.size != (26322,13992) or image.format != 'TIFF'):
                raise ValueError('A opção --tiff-600 exige o TIFF de referência.')
            w,h = image.size
            if proof and (w*h>420000000 or max(w,h)>29000 or image.format!='TIFF'):
                raise ValueError('Use um TIFF local com no máximo 420 MP e 29 mil px por lado.')
            r = max(1, int(np.ceil(max(w,h)/MAX_SIDE)))
            if 'A' in image.getbands() or 'transparency' in image.info:
                rgba = image.convert('RGBA')
                image = Image.alpha_composite(Image.new('RGBA',rgba.size,'white'),rgba)
            if image.mode not in ('RGB','L','RGBA'):
                image = image.convert('L')
            small = image.reduce(r) if r > 1 else image
            return np.asarray(small.convert('L')), r
    finally:
        Image.MAX_IMAGE_PIXELS = previous


def bars(plane, level):
    """Eixo principal e comprimento de cada componente em forma de barra."""
    labels, _ = ndi.label(plane < level, structure=np.ones((3,3),int))
    for k, box in enumerate(ndi.find_objects(labels),1):
        ly,lx = box
        span=np.hypot(lx.stop-lx.start,ly.stop-ly.start)
        if span < 92 or min(lx.stop-lx.start,ly.stop-ly.start) < 3:
            continue
        area = np.count_nonzero(labels[box] == k)
        if area < .025*span**2 or area > .08*span**2:
            continue
        yy,xx=np.where(labels[box] == k)
        pts = np.column_stack((xx+lx.start, yy+ly.start))
        vals, vec = np.linalg.eigh(np.cov(pts.T))
        if not 12**2 < vals[1]/max(.1,vals[0]) < 29**2:
            continue
        ctr = pts.mean(0)
        u = vec[:,1]
        p = (pts-ctr)@u
        # É a barra isolada, situada abaixo das 16 linhas de dados.
        length = np.ptp(p)+1
        yield ctr+(p.min()+p.max())*.5*u, u, length/40


def get(a, xy):
    return ndi.map_coordinates(a, [xy[...,1],xy[...,0]], order=1, mode='constant',cval=255)


def segment(pos, values, target, level):
    """Extremos de uma barra a partir de um perfil central, sem ler os bits."""
    runs = np.flatnonzero(np.diff(np.r_[False, values<level, False])).reshape(-1,2)
    if len(runs) == 0:
        return None
    left,right = min(runs,key=lambda e:abs(pos[(e[0]+e[1]-1)//2]-target))
    if left == 0 or right == len(pos):
        return None
    return (pos[left-1]+pos[left])*.5, (pos[right-1]+pos[right])*.5


def candidate(a, c, u, pitch, cut, ref):
    v = np.array([-u[1], u[0]])
    # Medianas transversais evitam usar a matriz de referência no ajuste.
    x=np.linspace(-18,18,73)
    y=np.linspace(-23,3,261)
    uv=c+pitch*(u*x[None,:,None]+v*y[:,None,None])
    proj = np.median(get(a,uv),axis=1)
    up = segment(y,proj,-18,cut)
    low = segment(y,proj,0,cut)
    if up is None or low is None:
        return None
    if not all(1.4 <= e[1]-e[0] <= 2.8 for e in (up, low)):
        return None
    cy1,cy2 = np.mean(up),np.mean(low)
    if not 16.2 <= cy2-cy1 <= 19.8 or abs(cy2)>.5:
        return None
    cols = np.linspace(-22,22,441)
    centers=[]
    scales=[]
    for cy in (cy1,cy2):
        line = get(a, c+pitch*(cols[:,None]*u+cy*v))
        bounds = segment(cols,line,0,cut)
        if bounds is None or not 39 <= bounds[1]-bounds[0] <= 41:
            return None
        centers.append(c+pitch*(np.mean(bounds)*u+cy*v))
        scales.append(pitch*(bounds[1]-bounds[0])/40)
    dx = u*np.mean(scales)
    dy = (centers[1]-centers[0])/18
    start = centers[0]-20*dx-dy
    corners = np.array([start,start+40*dx,start+40*dx+20*dy,start+20*dy])
    if np.any(corners<.15*pitch) or np.any(corners>np.array(a.shape[::-1])-1-.15*pitch):
        return None
    yy,xx = np.mgrid[:20,:40]
    grid=start+(xx+.5)[...,None]*dx+(yy+.5)[...,None]*dy
    signals = np.mean([get(a,grid+s*dx+t*dy).astype(float)
                       for s in [-.16,0,.16] for t in [-.16,0,.16]], axis=0)
    black = np.median(signals[[0,1,18,19]])
    white = np.median(signals[13:18])
    if white-black < 35:
        return None
    level=(white+black)/2
    observed=signals<level
    ambiguous=int((np.abs(signals-level) < .12*(white-black)).sum())
    wrong=int((ref!=observed).sum())
    if wrong > 180:
        return None
    return dict(diferentes=wrong, duvidosos=ambiguous,
                angulo_graus=round(float(np.degrees(np.arctan2(u[1],u[0]))),3),
                cantos_px=corners+.5, contraste=round(float(white-black),1))


def locate(plane, ref, factor=1):
    # Filtro para estabilizar a identificação de componentes. A leitura usa a imagem sem filtro.
    smooth=ndi.gaussian_filter(plane,.55)
    lo,hi=np.percentile(smooth, [.1,99.9])
    if hi-lo<35:
        return dict(estado='sem_contraste')
    level=(lo+hi)/2
    hits=[]
    for c,u,p in bars(smooth,level):
        for sign in (1,-1):
            result=candidate(plane,c,sign*u,p,level,ref)
            if result is not None:
                result['cantos_px']=np.round(factor*result['cantos_px'],2).tolist()
                hits.append(result)
    if not hits:
        return dict(estado='nao_localizado')
    if len(hits)>1:
        return dict(estado='multiplos_candidatos', quantidade=len(hits))
    result=hits[0]
    result['estado']='divergente' if result['diferentes'] else (
        'incerto' if result['duvidosos'] else 'matriz_exata')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('imagem', type=Path)
    p.add_argument('--raiz', type=Path, default=HERE.parent)
    opts=p.add_mutually_exclusive_group()
    opts.add_argument('--prova-grande',action='store_true',help='TIFF próprio de até 420 MP, pode exigir vários GB de memória')
    opts.add_argument('--tiff-600',action='store_true',help='Apenas o TIFF conhecido de 26.322 × 13.992 px')
    args=p.parse_args()
    try:
        img,factor=load(args.imagem,args.tiff_600,args.prova_grande)
        out=locate(img,matrix(args.raiz),factor)
    except (OSError,ValueError,Image.DecompressionBombError) as ex:
        p.error(str(ex))
    print(json.dumps(out,indent=2,ensure_ascii=False))
    sys.exit(0 if out['estado']=='matriz_exata' else 1)
