"""Propaga estados geométricos e calcula a matriz e a verificação nativas."""
from motor import *
from scipy.ndimage import affine_transform,gaussian_filter
import time
def abrir_json(nome):
 return json.loads(Path(nome+'.json').read_text())
def estados():
 for serie,comp in [('050',''),('100','direto100'),('120','')]:
  direta=abrir_json('../cadeia27/direto'+serie)
  foco=abrir_json('../cadeia27/estados')
  sm=abrir_json('../cadeia11/smvalid'+comp)
  stc=abrir_json('../cadeia11/juncao'+comp)
  for lab,et in direta.items():
   if serie=='120':
    assert not et['ok']
    et=foco[lab]
   elif serie=='050':
    assert et['final']==foco[lab]['final']
   x=sm[lab]['200'];y=stc[lab]['200']
   assert x['entrada']==et['final'] and et['ok'] and x['ok'] and x['camara']=='B'
   assert all(x[m]==y[m] for m in ('dx','dy','entrada','ok','residuo','erroY'))
   for fase,geom,delta in [('apos',et['final'],[x['dx'],x['dy']]),('antes',et['inicial'],[0,0])]:
    yield serie+lab+fase,geom,delta
def projetar(a,geom,j,delta):
 dx,dy,t,z,sigma=geom[j]
 k,b,l,r=[(16.56730836,9579.22817,676,9713),(16.55610423,1102.26766,965,10002)][j]
 scale=dpi/25.4;axis=((l+r)/2-b)/k
 c=([3.3,34][j]-21)*25.4+.5/scale-axis
 u,v=delta if j else (0,0)
 ox=(c*(1/z-1)+dx)*scale-u/z
 oy=(dy+t*c/z/205)*scale-v-t*u/205/z
 mat=np.eye(a.ndim);mat[1,1]=1/z;mat[0,1]=t/205/z
 g=gaussian_filter(a.astype('f'),[sigma*scale]*2+[0]*(a.ndim-2))
 return as8(affine_transform(g,mat,offset=[oy,ox]+[0]*(a.ndim-2),order=1,mode='nearest'))
def resposta(nome):
 v=np.arange(256)/255.
 if nome=='rgb':return np.arange(256,dtype='u1')
 if nome=='linear':return as8(255*np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4))
 if nome=='40a230':return as8(40+190*v)
 if nome=='60a190':return as8(60+130*v)
 raise KeyError(nome)
def executar(args):
 grupo,geom,delta,curva,k=args
 start=time.monotonic()
 a0=pane(24)
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as d:
  p=d[0].get_pixmap(dpi=dpi,colorspace=fitz.csGRAY,clip=fitz.Rect(34*72,0,42*72,8*72))
  t0=np.frombuffer(p.samples,'u1').reshape(1600,1600)
 lut=resposta(curva)
 a=lut[projetar(a0,geom,0,delta)]
 tag=lut[projetar(t0,geom,1,delta)]
 s=Assistente();s.abrir()
 reg,ok=s.marcador(tag)
 out=dict(grupo=grupo,geometria=geom,ajusteB=delta,curva=curva,modo=['NTSC','sRGB'][k-1],marcador=reg,tag=sha(tag.tobytes()),carta=sha(a.tobytes()),status='marcador')
 if not ok:return out
 out['branco1']=s.branco(k)
 out['grade1']=s.ler(k,a);out['status']='localizacao1'
 if not out['grade1']:return out
 rc,pc,ok=wizard(s,k,True)
 out.update(rc1=rc,pc1=pc,status='calculo',linhas=s.n)
 assert s.n==302 and not any(v[0]=='0x44aeaf' for v in s.steps) and any(v[0]=='0x448680' for v in s.steps)
 if not ok:return out
 m,q=s.matriz(k);out.update(M=m.tolist(),Q=q.tolist())
 out['branco2']=s.branco(k,True)
 b=as8(a.astype(float)@(q.astype(float)/256).T)
 out['releitura']=sha(b.tobytes())
 out['grade2']=s.ler(k,b,True);out['status']='localizacao2'
 if not out['grade2']:return out
 out['registros']=s.npoints
 rc,pc,ok=wizard(s,k,False)
 ale=float(s.dd(o+[0xf9400,0x134318][k-1])[0])
 assert rc==1 and ok==int(ale<=20) and s.n==302,(rc,pc,ale,s.n)
 assert not any(v[0]=='0x44aeaf' for v in s.steps)
 s.check()
 out.update(rc2=rc,pc2=pc,ALE=ale,status='passa' if ok else 'ALE')
 print(grupo,k,curva,out['status'],ale,round(time.monotonic()-start,1),flush=True)
 return out
def tarefas():
 pares={}
 for nome,g,d in estados():
  chave=json.dumps([g,d])
  if chave not in pares:pares[chave]=([],g,d)
  pares[chave][0].append(nome)
 for cur in ['rgb','linear','40a230','60a190']:
  for gr,g,d in pares.values():
   if cur not in ('rgb','linear') and not any(t.startswith('050pp') for t in gr):continue
   for k in [1,2]:yield (gr,g,d,cur,k)
if __name__=='__main__':
 jobs=list(tarefas());print(len(jobs),flush=True)
 if 'check' in sys.argv:print(executar(jobs[0]));exit()
 with ProcessPoolExecutor(6) as pool,open('sequencia.jsonl','w') as f:
  for item in pool.map(executar,jobs):
   print(json.dumps(item,ensure_ascii=False),file=f,flush=True)
