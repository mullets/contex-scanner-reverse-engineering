"""Captura em luz linear usando a tabela emitida pelo firmware 1335."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cadeiaSM'))
import motor
from integrar import *
from c4 import pagina
from functools import lru_cache

PDF=Path('../kit/815-03-R24.pdf')
assert sha(PDF.read_bytes())=='7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d'
LUT=np.asarray(abrir_json('../gammaFW/lut'),dtype='u1')
assert len(LUT)==4096 and np.all(LUT[2048:]==255)
assert all(int(LUT[i])==max(0,(i-2)//8) for i in range(2048))
def renderizar(p,d,j):
 # Partida de 3960/1200 polegadas na câmera A e janela do marcador à direita.
 x,y,w,h=(34,0,8,8) if j else (3.3,1,8,7)
 with fitz.open(p) as doc:
  clip=fitz.Rect(x*72,y*72,(x+w)*72,(y+h)*72)
  pix=doc[0].get_pixmap(dpi=d,clip=clip,colorspace=fitz.csGRAY if j else fitz.csRGB)
  a=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,pix.n)
  return a[:,:,0] if j else a,x*d-pix.x
def curva(nome):
 v=np.arange(256,dtype='f8')/255
 lin=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)
 if nome=='direto':lin=v
 elif nome=='pot22':lin=v**2.2
 elif nome=='dupla':lin=np.where(lin<=.04045,lin/12.92,((lin+.055)/1.055)**2.4)
 elif nome=='papel':lin=.03245+(.8763-.03245)*lin
 elif nome=='menos10':lin*=.90
 elif nome=='mais10':lin*=1.10
 elif nome!='srgb':raise KeyError(nome)
 return lin.astype('f')
def projetar_luz(p,d,g,j,ajuste,modelo):
 a,frac=renderizar(p,d,j)
 dx,dy,t,z,sigma=g[j]
 k,b,l,r=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)][j]
 scale=d/25.4;axis=((l+r)/2-b)/k
 c=([3.3,34][j]-21)*25.4+.5/scale-axis
 u,v=(ajuste[0]*d/424,ajuste[2]*d/424) if j else (0,ajuste[1])
 ox=(c*(1/z-1)+dx)*scale-u/z+frac
 oy=(dy+t*c/z/205)*scale-v-t*u/205/z
 mat=[[1,t/205/z],[0,1/z]]
 h,w=(8*d,8*d) if j else (7*d,8*d)
 v=curva(modelo)
 filt=np.empty(a.shape,dtype='f')
 if j:gaussian_filter(v[a],sigma*scale,output=filt)
 else:
  for i in range(3):gaussian_filter(v[a[:,:,i]],sigma*scale,output=filt[:,:,i])
 def capturar(contador=0,q=None,ganho=1.0):
  offset=[oy+d*contador/1200,ox]
  if j:
   luz=affine_transform(filt,mat,offset=offset,output_shape=(h,w),order=1,mode='nearest')
   return LUT[np.rint(luz*2047).clip(0,2047).astype('u2')]
  if isinstance(ganho,tuple):
   cmd=ganho[0]
   branco=(214*cmd+127)//255
   assert branco=={254:213,255:214,276:232}[cmd]
  out=np.empty((h,w,3),dtype='u1')
  for yy in range(0,h,192):
   block=np.empty((min(h-yy,192),w,3),dtype='f')
   for i in range(3):
    affine_transform(filt[:,:,i],mat,offset=[offset[0]+yy,offset[1]],output=block[:,:,i],order=1,mode='nearest')
   if isinstance(ganho,tuple):
    # RAM de linearidade virtual L, endereços úteis 0 a 2047.
    L=np.rint(block*2047).astype('i4')
    V=np.clip((255*L+branco//2)//branco,0,4095)
    if q is not None:V=((V@q.astype('i4').T)+128)//256
    out[yy:yy+len(block)]=LUT[np.clip(V,0,4095)]
    continue
   if q is not None:block=block@(q.astype('f')/256).T
   out[yy:yy+len(block)]=LUT[np.rint(block*(2047*ganho)).clip(0,2047).astype('u2')]
  return out
 return capturar
