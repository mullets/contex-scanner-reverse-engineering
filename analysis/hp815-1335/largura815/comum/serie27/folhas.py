from perfis import *
def foco(blur):
 sheet=Path("CAMP_HP815_Foco_R01.pdf")
 assert hashlib.sha256(sheet.read_bytes()).hexdigest()=='85141b9762e13de557f55a46f309d8a14af2132cebcc54137d56b572e5320049'
 with fitz.open(sheet) as doc:
  p=doc[0];y=120*72/25.4;dpi=1200
  z=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(0,y-.4,p.rect.width,y+.4))
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/dpi-533.4
  g=gaussian_filter1d(row.astype(float),blur*dpi/25.4)/255
 out=[]
 for k,b in [(16.56730836,9579.22817),(16.55610423,1102.26766)]:
  out.append(45+150*np.interp((np.arange(10680)-b)/k,x,g))
 return np.repeat(np.concatenate(out).round().astype('u1')[:,None],3,axis=1)
def kit(mode,cam,trial,render):
 hp='HP' in mode
 ref=a.reshape(-1,3).copy() if hp else raster(1200,.05,'con')
 blur=float(mode.split('_')[-1])
 f=foco(blur)
 g=foco(.12) if 'lente' in mode else foco(.060) if 'ajuste' in mode else f
 patterns={14:np.full_like(ref,195),15:g,42:g,43:g,44:f,45:f}
 return trial(ref,policy='replay' if hp else 'model',cam=cam,select=True,plate_delay=2,patterns=patterns,feedback=None if hp or 'fixo' in mode else render)
