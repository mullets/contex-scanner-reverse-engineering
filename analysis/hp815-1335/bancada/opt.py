from focus9 import *
import fitz,csv
from scipy.ndimage import gaussian_filter1d
out=csv.writer(sys.stdout)
out.writerow('pdf y dpi sigma escala status9 minA maxA minB maxB p1 p2 p3 p4 dif10'.split())
for name,rows in [('CAMP_HP815_Foco_R01.pdf',[60,120,180]),('CAMP_HP815_Ajuste_Optico_R03.pdf',[60])]:
 with fitz.open(name) as doc:
  p=doc[0]
  for y in rows:
   for dpi in [600,1200,2400]:
    t=y*72/25.4
    im=p.get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(0,t-.4,p.rect.width,t+.4))
    z=np.frombuffer(im.samples,'u1').reshape(im.height,-1)[im.height//2]
    x=(np.arange(len(z))+.5)*25.4/dpi-p.rect.width*25.4/144
    for sigma in [.025,.06,.09,.12,.18]:
     b=gaussian_filter1d(z.astype(float),sigma*dpi/25.4)
     for k in [.998,1,1.002]:
      lines=[]
      for f,c,l,h in [(16.56730836,9579.22817,676,9713),(16.55610423,1103.26766,966,10003)]:
       v1=45+150*np.interp((np.arange(10680)-c)/(f*k),x,b)/255
       v1[:l]=0;v1[h+1:]=0;lines.append(v1)
      line=np.concatenate(lines).round().astype('u1')
      u.mem_write(q,bytes(0x1000));init(line,421)
      w(v+0x1c8,v+800);u.mem_write(v+828,st.pack('>I',50400))
      edges,ret,peaks=measure()
      ptr=0x550000;dst=0x400000
      u.mem_write(ptr,line.tobytes()+bytes(65532-len(line)));w(0x700010,ptr)
      u.reg_write(UC_X86_REG_ESI,dst);call(0x1105a670,end=0x1105a688)
      diff=np.count_nonzero(line!=np.frombuffer(u.mem_read(dst+0x401a8,len(line)),'u1'))
      out.writerow([name,y,dpi,sigma,k,ret,*edges,*peaks,diff]);sys.stdout.flush()
