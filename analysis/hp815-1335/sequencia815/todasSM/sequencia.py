"""Verifica uma captura por vez. Nova leitura usa o mesmo modelo de sensor da inicial."""
from cor import *
from marcador import run
from scipy.ndimage import gaussian_filter,shift
def transfer(a,modelo):
 if modelo=='rgb':return a
 if modelo=='60a190':return as8(a.astype(float)*(130/255)+60)
 if modelo=='40a230':return as8(a.astype(float)*(190/255)+40)
 if modelo=='linear':
  v=a.astype(float)/255
  return as8(np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)*255)
 raise RuntimeError(modelo)
def inicial(rev,mod):
 with fitz.open('../alvo/CAMP_HP815_4200_Contex_R24.pdf') as d:
  p=d[0].get_pixmap(dpi=200,colorspace=fitz.csGRAY,clip=fitz.Rect(34*72,0,42*72,8*72))
  a=np.frombuffer(p.samples,'u1').reshape(p.height,p.width)[:1600,:1600].copy()
 return run(rev,mod,transfer(a,mod))
def reavaliar(mod):
 a=pane(24);tag=inicial(24,mod)
 assert tag[0]==24
 if not tag[-1]:return tag,[[mod,'','','','','','falha_marcador']], []
 pc,grid,*_=test(transfer(a,mod),200)
 if pc!='0x440d54':return tag,[[mod,pc,'','','','','falha_carta']], []
 s=SM();s.init()
 out=[];mats=[]
 for k,mode in enumerate(['NTSC','sRGB'],1):
  s.write(o+0xa628,grid.astype('<f8').tobytes())
  good,pg,ok=wizard(s,k,True)
  mat=s.dd(o+0x16ecd8+72*(k-1),9).reshape(3,3)
  assert not any(v[0]=='0x44aeaf' for v in s.steps)
  assert any(v[0]=='0x448680' for v in s.steps)
  assert s.n==302
  mats.append(dict(modelo=mod,modo=mode,retorno=good,pc=pg,matriz=mat.tolist()))
  if not ok:out.append([mod,pc,mode,'',pg,'','matriz_recusada']); continue
  for caso,z in [('releitura',a),('transporte',as8(shift(gaussian_filter(a.astype(float),(.4,.4,0)),(.6,-.8,0),order=1,mode='nearest')))]:
   b=as8(transfer(z,mod).astype(float)@mat.T)
   end,sec,*_=test(b,200)
   if end!='0x440d54':out.append([mod,pc,mode,caso,end,'','falha_releitura']);continue
   s.write(o+0xa628,sec.astype('<f8').tobytes())
   rc,final,accepted=wizard(s,k,False)
   ale=s.dd(o+[0xf9400,0x134318][k-1])[0]
   assert accepted==(rc and ale<=20) and s.n==302
   row=[mod,pc,mode,caso,final,ale,'dentro' if accepted else 'fora']
   print(row,flush=True);out.append(row)
 return tag,out,mats
if __name__=='__main__':
 with open('marcadores.csv','w') as f,open('cores.csv','w') as e,ProcessPoolExecutor(3) as pool:
  w=csv.writer(f); w.writerow('rev caso T versao ref Lw aw bw Lb ab bb ramo_440185'.split())
  t=csv.writer(e);t.writerow('modelo localizador modo leitura pc ALE limite20'.split())
  for rev in (1,3):
   for caso in ('nominal','comprimido','branco'):w.writerow(run(rev,caso))
  w.writerow(run(24,'branco'));f.flush()
  allmat=[]
  for tag,out,mat in pool.map(reavaliar,['rgb','linear','60a190','40a230']):
   w.writerow(tag);t.writerows(out);allmat.extend(mat);f.flush();e.flush()
 Path('coeficientes.json').write_text(json.dumps(allmat,indent=2)+'\n')
