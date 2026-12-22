"""Captura em luz linear usando a tabela emitida pelo firmware 1335."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cadeiaSM'))
import motor
from integrar import *
from c4 import pagina
from functools import lru_cache

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from opcao import PDF,OUT,L
import os,math
if os.getenv('RELEITURA')=='1':OUT=OUT/'releitura'
assert sha(PDF.read_bytes())=={40:'d9b5b8085b1d825b9ee18ef2f29c0e79b60133bdc1e76444c956706181a6c422',42:'7e354c5a083eefe49140a3592721c7f89015b4b2be09ba483a15b602de9b154d'}[L]
LUT=np.asarray(abrir_json('../gammaFW/lut'),dtype='u1')
assert len(LUT)==4096 and np.all(LUT[2048:]==255)
assert all(int(LUT[i])==max(0,(i-2)//8) for i in range(2048))
@lru_cache(maxsize=3)
def renderizar(p,d,j,fundo=255,desvio=0.0):
 # Mesmas janelas absolutas para os dois papéis. Matriz de escala nominal e centralização física.
 x,y,w,h=(34,0,8,16) if j else (3.3,1,8,7)
 with fitz.open(p) as doc:
  page=doc[0]
  assert abs(page.rect.width-72*L)<0.001
  shift=(42-L)/2 + desvio/25.4
  mat=fitz.Matrix(d/72,d/72).pretranslate(shift*72,0)
  clip=fitz.Rect((x-shift)*72,y*72,(x+w-shift)*72,(y+h)*72)
  pix=page.get_pixmap(matrix=mat,clip=clip,colorspace=fitz.csGRAY if j else fitz.csRGB)
  a=np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width,pix.n)
  x0=math.floor(x*d)
  b=np.full((h*d,math.ceil((x+w)*d)-x0,pix.n),fundo,dtype='u1')
  i=pix.x-x0;k=pix.y-y*d
  assert i>=0 and k>=0,(i,k)
  reg=b[k:k+pix.height,i:i+pix.width]
  reg[:]=a[:len(reg),:reg.shape[1]]
  return b[:,:,0] if j else b,x*d-x0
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
def projetar_luz(p,d,g,j,ajuste,modelo,fundo=255,desvio=0.0):
 a,frac=renderizar(p,d,j,fundo,desvio)
 dx,dy,t,z,sigma=g[j]
 k,b,l,r=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)][j]
 scale=d/25.4;axis=((l+r)/2-b)/k
 c=([3.3,34][j]-21)*25.4+.5/scale-axis
 u,v=(ajuste[0]*d/424,ajuste[2]*d/424) if j else (0,ajuste[1])
 ox=(c*(1/z-1)+dx)*scale-u/z+frac
 oy=(dy+t*c/z/205)*scale-v-t*u/205/z
 mat=[[1,t/205/z],[0,1/z]]
 h,w=(16*d,8*d) if j else (7*d,8*d)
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
