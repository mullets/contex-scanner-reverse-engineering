"""Mede a moldura IT8, campos GS, marcas e marcador no TIFF e na prova PDF.
A origem local é o canto superior esquerdo da grade colorida A1. Os eixos
são ajustados independentemente, antes da conversão para passo local de 6,5 mm.
A grade da régua é uma segunda referência, para estimar posição na página.
"""
from pathlib import Path
import argparse
import csv
import json
import sys
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'testes'))
from geometria import abrir
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.ndimage import map_coordinates
import pymupdf as fitz
S=600/25.4
def trechos(b):
 return np.flatnonzero(np.diff(np.r_[False,b,False])).reshape(-1,2)

def fit(arr,n,m,x0,y0,dist):
 points=[]
 for j in range(m):
  y=round((y0+6.5*(j+.5))*S)
  strip=arr[y-30:y+30].mean(0)
  for i in range(n+1):
   x=round((x0+i*6.5)*S)
   z=gaussian_filter1d(strip[x-dist:x+dist],1.55)
   g=abs(np.diff(z))
   k=np.argmax(g)
   if g[k]<3.5 or min(k,len(g)-k)<5:continue
   integral=np.arange(k-4,k+5)
   center=np.average(integral,weights=g[integral])+x-dist+1
   points.append([1,i,j+.5,center])
 points=np.array(points)
 good=np.ones(len(points),bool)
 for threshold in [13,8,5,4,4]:
  beta=np.linalg.lstsq(points[good,:3],points[good,3],rcond=None)[0]
  e=points[:,:3]@beta-points[:,3]
  good=abs(e)<threshold
 return beta,len(e[good]),np.std(e[good])

def chart(a):
 bx,nx,ex=fit(a,22,12,51.9,69.75,39)
 by,ny,ey=fit(a.T,12,22,69.75,51.9,39)
 M=np.array([[bx[1],bx[2]],[by[2],by[1]]])/6.5
 t=np.array([bx[0],by[0]])
 def p(u,v):
  return t+M@[u,v]
 def profile(fixed,cent,r,sense):
  ds=np.arange(-r,r,.01)+cent
  q=np.arange(-.2,.2,.04)+fixed
  x,y=np.meshgrid(ds,q)
  inputs=np.array([x.ravel(),y.ravel()])[::sense]
  pixels=M@inputs+t[:,None]
  sig=map_coordinates(a.astype('u1',copy=False),pixels[::-1]-.5,order=1)
  return ds,sig.reshape(len(q),len(ds)).mean(0)
 def interval(fixed,cent,r,sense=1,th=65,white=False):
  ds,v=profile(fixed,cent,r,sense)
  runs=trechos(v>th if white else v<th)
  if not len(runs):return np.array([np.nan]*2)
  i,j=runs[np.argmin(abs(runs.mean(1)-len(ds)/2))]
  return np.array([ds[i]-.005,ds[j-1]+.005])
 def med(arr):
  return np.nanmedian(np.array(arr),axis=0)
 # A borda inferior e a separação superior GS só são medidas nos campos claros.
 ucoord=np.arange(1.,62.,2)
 vcoord=np.arange(1.,77.,2)
 topo=med([interval(u,-6.75,1.15,-1) for u in np.arange(1.,143.,2)])
 esquerda=med([interval(u,-6.75,1.15) for u in vcoord])
 direita=med([interval(u,149.75,1.15) for u in vcoord])
 base=med([interval(u,97.9,1.25,-1) for u in ucoord])
 limite=med([interval(u,84.5,1.25,-1) for u in ucoord])
 preto=med([interval(v,0,1.,1,100) for v in np.arange(86.,97.,.5)])
 branco=med([interval(v,143,1.,1,117,True) for v in np.arange(86.,97.,.5)])
 ref=[('A1_canto',t),('L22_canto_oposto',p(143,78)),('moldura_SE',p(esquerda[0],topo[0])),
      ('moldura_ID',p(direita[1],base[1])),('centro_separador_preto',p(preto.mean(),(limite[1]+base[0])/2)),
      ('centro_separador_branco',p(branco.mean(),(limite[1]+base[0])/2))]
 for x in [-3.25,146.25]:
  for y in [-3.25,81.25]:
   xx=interval(y+(-1 if y<0 else 1),x,.95,1,180,True).mean()
   yy=interval(x+(-1 if x<0 else 1),y,.95,-1,180,True).mean()
   ref.append(('marca_branca_'+('S' if y<0 else 'I')+('E' if x<0 else 'D'),p(xx,yy)))
 for x in [-17.9,163.6]:
  y=-13.9
  xx=interval(y+1,x,2.6,1,180).mean()
  yy=interval(x+(1 if x<0 else -1),y,2.6,-1,180).mean()
  ref.append(('marca_preta_'+('E' if x<0 else 'D'),p(xx,yy)))
 # Três limites internos verticais são anotados diretamente. As divisões
 # intermediárias são derivadas da grade, pois os tons escuros saturam no TIFF.
 gs=[esquerda[1]]+[i*6.5 for i in range(23)]+[direita[0]]
 gs[1]=preto.mean()
 gs[23]=branco.mean()
 for j in range(24):
  lo,hi=gs[j],gs[j+1]
  if j==0:hi=preto[0]
  if j==1:lo=preto[1]
  if j==22:hi=branco[0]
  if j==23:lo=branco[1]
  ref.append(('GS'+str(j),p((lo+hi)/2,(limite[1]+base[0])/2)))
 # Fundo externo. Bordas por limiar nos corredores vazios.
 ip=lambda v: round(v*S)
 idx=np.arange(ip(73),ip(148),15)
 cl=np.median([np.flatnonzero(a[i,ip(31):ip(40)]<180)[0] for i in idx])+ip(31)
 cr=np.median([np.flatnonzero(a[i,ip(207):ip(220)]<180)[-1]+1 for i in idx])+ip(207)
 idx=np.arange(ip(43),ip(205),20)
 ct=np.median([np.flatnonzero(a[ip(55):ip(61),i]<180)[0] for i in idx])+ip(55)
 cb=np.median([np.flatnonzero(a[ip(179):ip(187),i]<180)[-1]+1 for i in idx])+ip(179)
 ref.extend([('fundo_SE',np.array([cl,ct])),('fundo_ID',np.array([cr,cb]))])
 def valor(x):
  return np.asarray(x,dtype=float).round(5).tolist()
 info={'bordas_x':nx,'bordas_y':ny,'residuo_rms_x_mm':valor(ex/S),'residuo_rms_y_mm':valor(ey/S),
  'passo_x_px':valor(6.5*np.linalg.norm(M[:,0])),'passo_y_px':valor(6.5*np.linalg.norm(M[:,1])),
  'angulo_grade_graus':valor(np.rad2deg(np.arctan2(M[1,0],M[0,0]))),
  'moldura_externa_xyxy_mm':valor([esquerda[0],topo[0],direita[1],base[1]]),
  'moldura_interna_xyxy_mm':valor([esquerda[1],topo[1],direita[0],base[0]]),
  'barra_superior_GS_y_mm':valor(limite),'base_GS_y_mm':valor(base),
  'altura_util_GS_mm':valor(base[0]-limite[1]),'centro_util_GS_y_mm':valor((base[0]+limite[1])/2),
  'separador_preto_x_mm':valor(preto),'separador_branco_x_mm':valor(branco),
  'largura_preto_mm':valor(np.ptp(preto)),'largura_branco_mm':valor(np.ptp(branco))}
 return info,ref,M,t


def extrair(a=None,pg=None):
 def roi(l,t,r,b):
  if pg is not None:
   pix=pg.get_pixmap(dpi=600,clip=fitz.Rect(l,t,r,b)*(72/25.4),colorspace=fitz.csGRAY,alpha=False)
   return np.frombuffer(pix.samples,'u1').reshape(pix.height,pix.width),pix.x,pix.y
  return a[int(t*S):int(b*S),int(l*S):int(r*S)],int(l*S),int(t*S)
 f,u,v=roi(0,455,1105,461.95)
 mask=f<140
 xc=trechos(mask.sum(0)>75).mean(1)
 if len(xc)!=110:raise ValueError('Régua fora do enquadramento')
 yc=np.array([np.flatnonzero(mask[:,round(c)]).mean()+.5+v for c in xc])
 ix=np.arange(1,111)*10
 sx,baseX=np.polyfit(ix,xc,1)
 dy,bY=np.polyfit(xc,yc,1)
 raw,_,_=roi(0,0,222,190)
 data,refs,M,t=chart(raw)
 f,x0,y0=roi(948,61,1024,96.5)
 center=np.arange(round(14*S),round(64*S),7)
 top=np.array([np.flatnonzero(f[:,i]<138)[0] for i in center])
 bot=np.array([np.flatnonzero(f[:,i]<138)[-1]+1 for i in center])
 yy,yy2=np.median(top),np.median(bot)
 indexes=np.r_[int(yy+12):int(yy+50),int(yy2-50):int(yy2-12)]
 left,right=np.median(np.array([[np.flatnonzero(f[i]<138)[0],np.flatnonzero(f[i]<138)[-1]+1] for i in indexes]),0)
 x1,x2,y1,y2=x0+left,x0+right,y0+yy,y0+yy2
 refs.extend([('marcador_SE',np.array([x1,y1])),('marcador_ID',np.array([x2,y2]))])
 rows={}
 for key,xy in refs:
  x,y=xy
  nx,ny=np.linalg.solve(M,xy-t)
  # Duas hipóteses de propagação do eixo X até a régua. Em Y,
  # a transformação usa o centro da régua como datum e o avanço nominal.
  cy=np.interp(x,xc,yc)
  xx=np.interp(x,xc,ix)
  yy=458.3+(y-cy)/S
  xu=np.interp(x+(y-cy)*dy,xc,ix)
  # Sensibilidade da posição vertical à escolha de uma escala independente.
  ygrade=458.3+(y-cy)/np.linalg.norm(M[:,1])
  rows[key]={'x_bruto_mm':x/S,'y_bruto_mm':y/S,'x_regua_mm':xx,'y_regua_mm':yy,
             'x_regua_rotacao_global_mm':xu,'y_regua_escala_grade_mm':ygrade,'x_grade_mm':nx,'y_grade_mm':ny}
 data.update({'escala_regua_px_mm':round(sx,6),'inclinacao_regua_graus':round(np.rad2deg(np.arctan(dy)),5),
              'residuo_x_regua_rms_mm':round(np.std((xc-baseX)/sx-ix),5),
              'marcador_largura_regua_mm':round(np.interp(x2,xc,ix)-np.interp(x1,xc,ix),5),
              'marcador_altura_nominal_mm':round((y2-y1)/S,5),
              'inclinacao_marcador_graus':round(np.rad2deg(np.arctan(np.polyfit(center,top,1)[0])),5)})
 data['distancias_mm']={}
 for name,k1,k2 in [('separacao_L','marca_preta_E','marca_preta_D'),('marcador_menos_L_direito','marca_preta_D','marcador_SE'),('marcador_menos_A1','A1_canto','marcador_SE'),('GS23_menos_GS0','GS0','GS23')]:
  data['distancias_mm'][name]={q:round(float(rows[k2][q]-rows[k1][q]),5) for q in ['x_regua_mm','y_regua_mm','x_regua_rotacao_global_mm','y_regua_escala_grade_mm']}
 data['posicoes_mm']={key:{s:round(float(v),5) for s,v in row.items() if s in ['x_regua_mm','y_regua_mm','x_bruto_mm','y_bruto_mm','x_regua_rotacao_global_mm','y_regua_escala_grade_mm']}
                        for key,row in rows.items() if not key.startswith('GS')}
 return data,rows


if __name__=='__main__':
 cli=argparse.ArgumentParser(description=__doc__)
 cli.add_argument('referencia',type=Path)
 cli.add_argument('--pdf',type=Path)
 cli.add_argument('--saida',type=Path,default=Path.cwd())
 args=cli.parse_args()
 pdf=args.pdf or sorted(ROOT.glob('CAMP_HD_Ultra_Full_Calibration_R*.pdf'))[-1]
 args.saida.mkdir(exist_ok=True,parents=True)
 with TemporaryDirectory() as temp:
  a=abrir(args.referencia,temp)
  t,rt=extrair(a=a)
  del a
 with fitz.open(pdf) as doc:
  p,rp=extrair(pg=doc[0])
 resumo={'pdf':pdf.name,'TIFF':t,'PDF':p}
 teste={}
 for nome,tipo,cols in [('L_externo','marca_preta',['x_regua_mm','y_regua_mm']),('L_branco','marca_branca',['x_grade_mm','y_grade_mm']),('centros_GS','GS',['x_grade_mm','y_grade_mm'])]:
  erros=[[rp[k][q]-rt[k][q] for q in cols] for k in rt if k.startswith(tipo)]
  teste[nome]={'n':len(erros),'RMS_xy_mm':np.sqrt(np.mean(np.array(erros)**2,axis=0)).round(5).tolist(),
               'max_abs_xy_mm':np.max(np.abs(erros),axis=0).round(5).tolist()}
 for k in ['moldura_externa_xyxy_mm','moldura_interna_xyxy_mm','altura_util_GS_mm','centro_util_GS_y_mm']:
  teste[k+'_PDF_menos_TIFF']=(np.array(p[k])-t[k]).round(5).tolist()
 resumo['comparacao']=teste
 with (args.saida/'alvos.csv').open('w',encoding='utf8',newline='') as f:
  w=csv.writer(f)
  w.writerow(['ponto','grandeza','TIFF_mm','PDF_mm','PDF_menos_TIFF_mm'])
  for key,values in rt.items():
   for col,value in values.items():
    if key.startswith('marcador') and 'grade' in col:continue
    other=rp[key][col]
    w.writerow([key,col,round(value,5),round(other,5),round(other-value,5)])
 (args.saida/'alvos.json').write_text(json.dumps(resumo,ensure_ascii=False,allow_nan=False,indent=2)+'\n',encoding='utf8')
