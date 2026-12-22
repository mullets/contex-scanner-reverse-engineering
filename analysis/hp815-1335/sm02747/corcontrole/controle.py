"""R20, controle colorimétrico independente sem perfil em disco."""
import csv
import ctypes as ct
import ctypes.util
import hashlib
import io
import json
import sys
from pathlib import Path
import fitz
import numpy as np
import scipy
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DLL = ct.CDLL(ctypes.util.find_library('lcms2') or 'liblcms2.so.2')
P, U, D = ct.c_void_p, ct.c_uint32, ct.c_double
def fn(name, out, *args):
    f = getattr(DLL, 'cms' + name)
    f.restype, f.argtypes = out, args
    return f
version = fn('GetEncodedCMMversion', U)()
srgb = fn('Create_sRGBProfile', P)()
lab4 = fn('CreateLab4Profile', P, P)(None)
white = fn('D50_XYZ', P)()
new = fn('CreateProfilePlaceholder', P, P)
close = fn('CloseProfile', ct.c_int, P)
read = fn('ReadTag', P, P, U)
write = fn('WriteTag', ct.c_int, P, U, P)
transform = fn('CreateTransform', P, P, U, P, U, U, U)
apply = fn('DoTransform', None, P, P, P, U)
destroy = fn('DeleteTransform', None, P)
de = fn('CIE2000DeltaE', D, P, P, D, D, D)
xyz_lab = fn('XYZ2Lab', None, P, P, P)
def sig(s):
    return int.from_bytes(s.encode('ascii'), 'big')
def buf(a):
    return np.ascontiguousarray(a, np.float64)
def ptr(a):
    assert a.flags.c_contiguous and a.dtype == np.float64
    return a.ctypes.data
def delta(a,b):
    a,b = buf(a),buf(b)
    assert a.shape == b.shape and a.shape[1] == 3
    return np.asarray([de(ptr(x),ptr(y),1,1,1) for x,y in zip(a,b)])
def lab(xyz):
    xyz = buf(xyz)
    out = np.empty_like(xyz)
    for a,b in zip(xyz,out):
        xyz_lab(white,ptr(b),ptr(a))
    return out
def pcs16(v):
    enc = fn('Float2LabEncoded',None,P,P)
    dec = fn('LabEncoded2Float',None,P,P)
    out = np.empty_like(v)
    triplet = (ct.c_uint16*3)()
    for a,b in zip(v,out):
        enc(triplet,ptr(a))
        dec(ptr(b),triplet)
    return out
def icc(rgb,profile=srgb):
    rgb = buf(rgb)
    out = np.empty_like(rgb)
    rgb_dbl, lab_dbl = (1<<22 | v<<16 | 3<<3 for v in [4,10])
    # Intenção colorimétrica relativa, sem otimização nem cache.
    t = transform(profile,rgb_dbl,lab4,lab_dbl,1,0x0140)
    assert t and np.all((rgb>=0) & (rgb<=1))
    apply(t,ptr(rgb),ptr(out),len(rgb))
    destroy(t)
    assert np.all(np.isfinite(out))
    return out
def linear(rgb):
    return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
def predict(x,y,test):
    # Perfil de entrada matricial de diagnóstico. TRCs do sRGB. Não salvar.
    mat, _, rank, _ = np.linalg.lstsq(linear(x),y,rcond=None)
    assert rank==3 and np.linalg.det(mat)>0
    p = new(None)
    assert p
    try:
        fn('SetProfileVersion',None,P,D)(p,4.3)
        for method,value in [('DeviceClass','scnr'),('ColorSpace','RGB '),('PCS','XYZ ')]:
            fn('Set'+method,None,P,U)(p,sig(value))
        assert write(p,sig('wtpt'),white)
        for ch,col in zip('rgb',mat):
            assert write(p,sig(ch+'XYZ'),ptr(col))
            tag = sig(ch+'TRC')
            assert write(p,tag,read(srgb,tag))
        out = icc(test,p)
        # Verificação independente do caminho ICC contra a matriz recém-ajustada.
        assert np.max(abs(out-lab(linear(test)@mat)))<.003
        return out
    finally:
        close(p)
def inputs():
    src = ROOT/'serieSM'/'it8data.it8'
    pdf = ROOT/'CAMP_HP815_4200_Contex_R20.pdf'
    hs = [hashlib.sha256(k.read_bytes()).hexdigest() for k in (src,pdf)]
    assert hs == ['d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e',
                  '35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0']
    raw = src.read_text().split('BEGIN_DATA\n')[1].split('END_DATA')[0].splitlines()
    ref = {v[0]:list(map(float,v[1:7])) for v in map(str.split,raw)}
    assert len(raw)==len(ref)==288
    doc=fitz.open(pdf)
    contents=' '.join(doc.xref_object(i) for i in range(1,doc.xref_length()))
    assert all(tag not in contents for tag in ('ICCBased','DefaultRGB','OutputIntent'))
    code=doc[0].read_contents().decode('latin1').splitlines()
    rows=[list(map(float,line.split()[:3]+code[i+1].split()[1:5])) for i,line in enumerate(code) if line.endswith(' rg')]
    assert len(rows)==288
    geom,meas=[],[]
    for i,row in enumerate(rows):
        if i<264:
            j,k=divmod(i,22)
            name=chr(65+j)+str(k+1)
            box=[49.5+7.5*k,530-7.5*j,7.5,7.5]
        else:
            name='GS'+str(i-264)
            box=[49.5+(i-264)*165/24,432.5,165/24,12]
        assert np.max(abs(np.array(row[3:])-box))<.0001
        x,y,w,h=box
        geom.append((x+w/2,600-y-h/2,w/4,h/4))
        meas.append(ref[name])
    return doc,np.array(geom),np.array(rows)[:,:3],np.array(meas)[:,:3]/100,np.array(meas)[:,3:],hs
def raster(doc,dpi):
    page=doc[0]
    pix=page.get_pixmap(dpi=dpi,clip=fitz.Rect(*[v*72/25.4 for v in (40,55,225,175)]),colorspace=fitz.csRGB,alpha=False)
    return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3),np.array([pix.x,pix.y]),dpi/25.4
def sample(r,geom,angle=0,dx=0):
    arr,origin,scale=r
    a=np.deg2rad(angle)
    rot=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
    center=[533.4,0]
    xy=(geom[:,:2]-center)@rot+center+[dx,0]
    result=[]
    for (x,y),(w,h) in zip(xy,geom[:,2:]):
        x0,y0=np.ceil(np.array([x-w,y-h])*scale-origin-.5).astype(int)
        x1,y1=np.ceil(np.array([x+w,y+h])*scale-origin-.5).astype(int)
        assert 0<=x0<x1<=arr.shape[1] and 0<=y0<y1<=arr.shape[0]
        result.append(arr[y0:y1,x0:x1].mean(axis=(0,1)))
    return np.array(result)/255
def run():
    assert abs(delta([[50,2.6772,-79.7751]],[[50,0,-82.7485]])[0]-2.0425)<.0001
    assert np.max(abs(icc([[0,0,0],[1,1,1]])-[[0,0,0],[100,0,0]]))<.001
    doc,geom,rgb,xyz,ref,hs=inputs()
    conv=np.array([[3.1338561,-1.6168667,-.4906146],[-.9787684,1.9161415,.033454],[.0719453,-.2289914,1.4052427]])
    unclipped=xyz@conv.T
    mask=((unclipped<0)|(unclipped>1)).any(axis=1)
    assert mask.sum()==34 and np.max(abs(linear(rgb)-unclipped.clip(0,1)))<.000003
    r = raster(doc,200)
    x = sample(r,geom)
    x600 = sample(raster(doc,600),geom)
    assert np.array_equal(x,x600)
    assert np.max(abs(x-rgb))*255<1.0001
    meta=dict(sha256_it8=hs[0],sha256_pdf=hs[1],lcms=version,pymupdf=fitz.VersionBind,numpy=np.__version__,scipy=scipy.__version__,
              n=288,fora=int(mask.sum()),abaixo_por_canal=(unclipped<0).sum(0).tolist(),acima_por_canal=(unclipped>1).sum(0).tolist(),
              RGB_unicos_8bits=len(np.unique(x,axis=0)),diferenca_max_digital_8bits=round(float(np.max(abs(x-rgb))*255),6),
              diferenca_max_200_600=round(float(np.max(abs(x-x600))),8))
    ii,jj=np.nonzero(np.triu((x[:,None]==x).all(-1),1))
    meta['RGB_unicos_vetor']=len(np.unique(rgb,axis=0))
    meta['pares_repetidos_DE00']=np.round(np.sort(delta(ref[ii],ref[jj])),6).tolist()
    sets={'todas':np.ones(288,bool),'dentro':~mask,'fora':mask,'cinzas':np.arange(288)>=264}
    lines=[]
    def report(name,mode,arr):
        err=delta(arr,ref)
        for key,select in sets.items():
            z=err[select]
            vals=[z.mean(),np.median(z),np.percentile(z,95),z.max()]
            lines.append([name,mode,key,len(z),*[f'{v:.5f}' for v in vals],*[int((z>t).sum()) for t in (1,2,5)]])
    report('XYZ_referencia','XYZ_Lab',lab(xyz))
    report('XYZ_referencia','Lab_PCS_16',pcs16(lab(xyz)))
    report('PDF_vetor','sRGB',icc(rgb))
    report('raster600','sRGB',icc(x600))
    folds=np.r_[np.repeat(np.arange(12),22),np.repeat(np.arange(12),2)]
    blur=gaussian_filter(r[0].astype(float),(.5*r[2],.5*r[2],0))
    scenarios={'raster200':x,'desfoque_05mm':sample((blur,*r[1:]),geom),'dx_2mm':sample(r,geom,dx=2),
               'inclinacao_04':sample(r,geom,angle=.4),'contraste52':np.rint(x*255*.52+60)/255,
               'dominante':np.rint(x*255*[1,.955,.87])/255,'gama_110':np.rint(x**1.10*255)/255}
    for name,data in scenarios.items():
        report(name,'sRGB',icc(data))
        if name!='raster200':
            fixed=np.zeros_like(ref)
            for f in range(12):
                test=folds==f
                fixed[test]=predict(x[~test],xyz[~test],data[test])
            report(name,'ICC_nominal_CV',fixed)
        for omit in [False,True]:
            use=~mask if omit else np.ones(288,bool)
            model='ICC_sem_recorte' if omit else 'ICC_todas'
            if name=='raster200':
                report(name,model+'_treino',predict(data[use],xyz[use],data))
            pred=np.zeros_like(ref)
            for f in range(12):
                test=folds==f
                fit=(~test)&use
                assert test.sum()==24 and not (fit&test).any()
                pred[test]=predict(data[fit],xyz[fit],data[test])
            report(name,model+'_CV',pred)
    doc.close()
    out=io.StringIO(newline='')
    w=csv.writer(out,lineterminator='\n')
    w.writerow('cenario,metodo,grupo,n,media_DE00,mediana_DE00,p95_DE00,max_DE00,acima_1,acima_2,acima_5'.split(','))
    w.writerows(lines)
    return {'controle.csv':out.getvalue(),'controle.json':json.dumps(meta,indent=2,ensure_ascii=False)+'\n'}
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Executar sem -O')
    for name,body in run().items():
        dst=HERE/name
        if '--verificar' in sys.argv:
            assert dst.read_text()==body,name
        else:
            dst.write_text(body)
        print(name,'OK')
    close(srgb)
    close(lab4)
