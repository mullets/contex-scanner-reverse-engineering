from smcore import *
import fitz
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'alvo'))
from smalvo import test,janela
dpi=200
def pane(rev):
 path=Path('..')/('alvo' if rev!=20 else '.')/('CAMP_HP815_4200_Contex_R%d.pdf'%rev)
 assert sha(path.read_bytes())=={24:'aac64ad8245aef630ee2dbbcbf2d4db0b5b9c59af5634afeaf98647dbec6ba23',23:'a548a0ea17c3bf39b8475c43bd713e56cb5805920b0f4c545f21d4c55dbf3234',22:'e1deb72563d29aceabcabddbd17ba9a03df8282dfdcb5aa39266ebd567f52420',20:'35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'}[rev]
 x,y,w,h=janela(42,2)[1]
 with fitz.open(path) as d:
  p=d[0].get_pixmap(dpi=dpi,clip=fitz.Rect(*[k*72/1200 for k in (x,y,x+w,y+h)]))
  return np.frombuffer(p.samples,'u1').reshape(p.height,p.width,3)[:1400,:1600].copy()
def as8(a):return np.rint(a).clip(0,255).astype('u1')
def sensor(a,g):return as8((a.astype(float)/255)**g*255)
if __name__=='__main__':
 for rev in (20,22,23):
  a=pane(rev)
  for g in (1,2.2,1.6):
   pc,x,*_=test(sensor(a,g),200)
   print(rev,g,pc,x.shape,x[0,:2],np.load('../alvo/R22.npy').shape)
