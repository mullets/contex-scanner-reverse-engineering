"""Sondas de linearidade de RGB e da conversão CIELAB no SM.exe 02747."""
import sys,csv,json
from collections import Counter
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'cadeiaSM'))
from smcore import *
class Trace(SM):
 def __init__(s):
  super().__init__()
  s.init()
  for pc in (0x4492d0,0x448890,0x449650,0x449550,0x449120,0x445df0,0x445e30,0x448680):
   s.u.hook_add(UC_HOOK_CODE,s.ver,begin=pc,end=pc)
 def api(s,u,p,n,d):
  if p==stop+0x1500:
   t=(s.get(UC_X86_REG_FPSW)>>11)&7
   m,e=s.get(UC_X86_REG_FP0+t)
   exp=math.ldexp(float(m)*(-1 if e>>15 else 1),(e&32767)-16383-63)
   s.potencias[hex(s.r(s.get(SP))),round(exp,10)]+=1
  return super().api(u,p,n,d)
 def ver(s,u,p,n,d):
  sp=s.get(SP);arg=lambda j:s.r(sp+4*j)
  s.cont[hex(p)]+=1
  if p==0x4492d0:
   s.rgb.append(s.dd(arg(1),3));s.sel.append(arg(8))
  if p==0x448890:
   s.end.append(arg(1));s.g.append(float(s.dd(sp+8)[0]))
  if p==0x449650:
   s.xyz.append(s.dd(arg(1),3));s.white.append(s.dd(arg(3),3));s.dest=arg(2)
  if p==0x449550:s.lab.append(s.dd(s.dest,3))
 def rodar(s,k,grid,fase):
  s.potencias=Counter();s.cont=Counter()
  s.rgb=[];s.sel=[];s.end=[];s.g=[];s.xyz=[];s.white=[];s.lab=[]
  s.write(o+0xa628,grid.astype('<f8').tobytes())
  pc=0x40a980 if fase=='matriz' else 0x40ae10
  s.w(top,stop,0x780000,k,3)
  s.set(SP,top);s.set(CX,o)
  s.u.emu_start(pc,stop,timeout=180000000)
  assert s.get(PC)==stop and s.get(AX)&255==1 and s.n==302,(hex(s.get(PC)),s.n)
  s.check()
  assert len(s.xyz)==len(s.rgb)==len(s.lab)==108 and len(set(s.sel))==len(set(s.end))==len(set(s.g))==1
  assert np.array_equal(np.vstack(s.rgb),extrair(grid))
  assert s.g[0]==s.dd(o+0xca40)[0]*.01
  assert np.isclose(s.g[0],[214.,232.][k-1]/255**2,rtol=0,atol=1e-16)
  m=s.dd(s.end[0],9).reshape(3,3);rgb=np.array(s.rgb);xyz=np.array(s.xyz)
  calc=rgb@m.T*s.g[0]
  errxyz=float(np.max(abs(calc-xyz)))
  norm=xyz/np.array(s.white)
  f=np.where(norm>.008856,np.cbrt(norm),7.7867*norm+16/116)
  lab=np.column_stack((116*f[:,1]-16,500*(f[:,0]-f[:,1]),200*(f[:,1]-f[:,2])))
  errlab=float(np.max(abs(lab-np.array(s.lab))))
  rec=dict(k=k,fase=fase,pc=hex(pc),seletor=hex(s.sel[0]),base=hex(s.end[0]),ganho=s.g[0],branco=s.white[0].tolist(),erro_xyz=errxyz,erro_lab=errlab,contagem=dict(s.cont),potencias=[[a,b,c] for (a,b),c in sorted(s.potencias.items())])
  print(k,fase,rec['base'],errxyz,errlab,s.cont,flush=True)
  assert errxyz<1e-10 and errlab<1e-9
  return rec
def extrair(g):
 return np.array([g[i,j] for j in (1,2,3,5,6,7,9,10,11) for i in range(1,13)])
def montar(patches):
 g=np.zeros((16,24,3))
 for q,(j,i) in enumerate((j,i) for j in (1,2,3,5,6,7,9,10,11) for i in range(1,13)):
  g[i,j]=patches[q]
 return g
def rampa():
 t=np.arange(256,dtype=float)
 v=np.vstack((np.tile(t[:,None],(1,3)),np.eye(3)*255,np.eye(3)*128,np.random.default_rng(815).integers(0,256,size=(62,3))))
 assert v.shape==(324,3)
 rec=[]
 with open('rampa.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('modo indice R G B X Y Z L a b'.split())
  for k in [1,2]:
   s=Trace()
   for j in range(3):
    g=montar(v[j*108:(j+1)*108])
    rec.append(s.rodar(k,g,'rampa'+str(j)))
    for i,(a,b,c) in enumerate(zip(s.rgb,s.xyz,s.lab)):w.writerow([k,j*108+i,*a,*b,*c])
 Path('rampa.json').write_text(json.dumps(rec,indent=2)+'\n')
def sequencia():
 arr=Path('../alvo/R24.npy')
 assert sha(arr.read_bytes())=='86e55b492187b7401c74e67a656f972731b9eb95ad42359e41bf225c59a518f0'
 g=np.load(arr)
 s=Trace();rec=[]
 for fase in ('matriz','conferencia'):
  for k in (1,2):
   rec.append(s.rodar(k,g,fase))
   Path('sequencia.json').write_text(json.dumps(rec,indent=2)+'\n')
if __name__=='__main__':
 if '--sequencia' in sys.argv:sequencia()
 else:rampa()
