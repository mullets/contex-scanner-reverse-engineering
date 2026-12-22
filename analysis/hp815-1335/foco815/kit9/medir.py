"""Medição antes e depois do teste 27, sem gravar ou ajustar parâmetros."""
from pathlib import Path
from functools import lru_cache
import csv,hashlib,json
import fitz,numpy as np
from scipy.ndimage import gaussian_filter1d
from original import focus,scope,verify,dll
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import vetorial

if not __debug__:raise RuntimeError('Executar com asserções ativas')
KIT=Path('../kit')
ESTADOS=Path('../kit27')
R03='815-01-R03.pdf'
R01='815-02-R01.pdf'
DPI=1200
def sha(data):
 return hashlib.sha256(data).hexdigest()

@lru_cache(384)
def faixa(nome,dy,sigma):
 with fitz.open(KIT/nome) as doc:
  p=doc[0]
  w,h=(1100,120) if nome==R03 else (1066.8,240)
  assert len(doc)==1 and abs(p.rect.width*25.4/72-w)<.001 and abs(p.rect.height*25.4/72-h)<.001
  y=p.rect.height/2+dy*72/25.4
  clip=fitz.Rect(0,y-.4,p.rect.width,y+.4)
  z=p.get_pixmap(dpi=DPI,colorspace=fitz.csGRAY,clip=clip)
  row=np.frombuffer(z.samples,'u1').reshape(z.height,-1)[z.height//2]
  x=(np.arange(len(row))+.5)*25.4/DPI-w/2
  return x,gaussian_filter1d(row.astype(float),sigma*DPI/25.4)/255

@lru_cache(256)
def canal(i,nome,vetor,cenario):
 # Mesma projeção do teste 27, inclusive a inclinação residual de A.
 dx,dy,inclin,z,sigma=vetor
 k,b,l,h=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)][i]
 axis=((l+h)/2-b)/k
 local=((np.arange(10680)-b)/k-axis)/z
 x=axis+local+dx
 bins=np.rint((dy+inclin*local/205)*20).astype(int)
 if cenario=='desfoque_B' and i==1:sigma=.10
 if nome==R01:
  a=vetorial.linha(i,(dx,dy,inclin,z,sigma))
  if cenario=='emenda':
   b1=vetorial.linha(i,(dx,dy,inclin,z,.120))
   a=a+(b1-a)*np.clip((18-abs(x))/5,0,1)
  return np.rint(45+150*a).astype('u1')
 g=np.empty_like(local)
 for j in np.unique(bins):
  mask=bins==j
  g[mask]=np.interp(x[mask],*faixa(nome,j/20,sigma))
  if cenario=='emenda':
   suave=np.interp(x[mask],*faixa(nome,j/20,.12))
   g[mask]+=(suave-g[mask])*np.clip((18-abs(x[mask]))/5,0,1)
 return (45+150*g).round().astype('u1')

def linha(geo,nome,cenario):
 if cenario=='uniforme':return np.full(21360,162,'u1')
 if cenario=='nulo':return np.zeros(21360,'u1')
 t=np.concatenate([canal(i,nome,tuple(v),cenario) for i,v in enumerate(geo)])
 t[:676]=0
 t[9714:11646]=0
 t[20684:]=0
 return t

def medir(serie,caso,fase,geo,cenario):
 antes=json.dumps(geo,separators=(',',':'))
 t=linha(geo,R01,cenario)
 ret,bordas,avisos=focus(t,True)
 verify()
 d={c:(v,m) for c,v,m in avisos}
 focos=[z for key in ['A','B','AB'] for z in d.get(key,('','sem_medida'))]
 u=linha(geo,R03,cenario)
 dif=scope(u)
 verify()
 assert antes==json.dumps(geo,separators=(',',':'))
 assert dif==0
 trans=[int(np.count_nonzero(np.diff(u[a:b]>110))) for a,b in [(676,9714),(11646,20684)]]
 return [serie,caso,fase,cenario,antes,ret,*bordas,*focos,sha(t.tobytes()),len(u),dif,*trans,sha(u.tobytes())]

def margem():
 # Controle de sensibilidade em uma cópia dos vetores finais. Sem retorno ao 27.
 estados=json.loads((ESTADOS/'direto100.json').read_text())
 with Path('margem9.csv').open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow('caso sigma_A focoA A focoB B transicao AB sha256_9'.split())
  for c in ['pp','pn']:
   for sigma in [.050,.058,.059,.060,.061,.062,.065]:
    geo=[cam.copy() for cam in estados[c]['final']]
    geo[0][4]=sigma
    t=linha(geo,R01,'diagnostico')
    ret,_,avisos=focus(t,True)
    verify()
    d={k:(v,m) for k,v,m in avisos}
    assert ret==1 and len(d)==3
    w.writerow([c,sigma,*d['A'],*d['B'],*d['AB'],sha(t.tobytes())])

def executar():
 paths=[KIT/R03,KIT/R01,dll]+[ESTADOS/f'direto{s}.json' for s in ['050','100']]
 hashes={p.name:sha(p.read_bytes()) for p in paths}
 cabe='serie caso fase cenario geometria retorno9 iniA fimA iniB fimB focoA A focoB B transicao AB sha256_9 ordenadas10 divergencias10 bordasA10 bordasB10 sha256_10'.split()
 dados=[]
 for s in ['050','100']:
  orig=json.loads((ESTADOS/f'direto{s}.json').read_text())
  for caso in ['pp','pn','np','nn']:
   r=orig[caso]
   assert r['ok']
   for fase in ['inicial','final']:
    dados.append(medir(s,caso,fase,r[fase],'diagnostico'))
   for ctrl in ['desfoque_B','emenda']:
    dados.append(medir(s,caso,'final',r['final'],ctrl))
 for ctrl in ['uniforme','nulo']:
  dados.append(medir('controle','--','--',[],ctrl))
 margem()
 assert hashes=={p.name:sha(p.read_bytes()) for p in paths}
 with Path('leituras.csv').open('w',newline='',encoding='utf8') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(cabe)
  w.writerows(dados)
 Path('entradas.json').write_text(json.dumps(hashes,indent=2)+'\n')
 for row in dados:print(*row[:4],*row[10:16],*row[17:21])

if __name__=='__main__':executar()
