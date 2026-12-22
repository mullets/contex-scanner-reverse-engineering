"""Mede as duas artes vetoriais e confere separadamente as marcas em um render Poppler."""
import hashlib,fitz,numpy as np,json,subprocess,tempfile,sys
from pathlib import Path
from PIL import Image
here=Path(__file__).resolve().parent
sha=lambda v:hashlib.sha256(v).hexdigest()
def validar(pdf,L):
 d=fitz.open(pdf);p=d[0]; k=25.4/72; W=L*25.4
 n=1040 if L==42 else 1000
 start=(W-n)/2
 assert len(d)==1 and p.rect==p.mediabox==p.cropbox
 assert abs(p.rect.width*k-W)<.0005 and abs(p.rect.height*k-600)<.0005
 assert not p.rotation
 assert pdf.stem in p.get_text() and 'ENTRADA' in p.get_text()
 assert 'ICCBased' in d.xref_object(p.xref)
 icc=sha(d.xref_stream(9))
 assert icc=='2a92d4bae450b76d8b0aa42193df974d75f62738ecebf74f01c5e75b12a95796'
 if L==40:assert '/PrintScaling /None' in d.xref_object(d.pdf_catalog()) and 'R24' not in p.get_text()
 # Losangos e faixas contêm traços fora do corte, contidos por recortes vetoriais próprios.
 rects=np.array([list(a['rect']) for a in p.get_drawings()])*k
 x,y,X,Y=rects.T
 ticks=np.sort(x[(abs(x-X)<.001)&(y>504)&(Y<511)&(Y-y>1.9)])
 assert len(ticks)==n+1 and np.max(abs(ticks-start-np.arange(n+1)))<.001
 linhas=rects[(y>310)&(Y<448)&(X-x>900)]
 assert np.allclose(linhas,np.array([[start,yy,start+n,zz] for yy,zz in ((311,392),(398,413),(415,430),(432,447))]),atol=.001)
 lados=rects[(abs(Y-y-200)<.001)&(abs(X-x)<.001)]
 assert len(lados)==2 and abs(sum(lados[:,0])-W)<.001
 cruzes=rects[(abs(Y-y-12)<.001)&(abs(x-X)<.001)&(y>582)]
 assert len(cruzes)==2 and abs(np.ptp(cruzes[:,0])-1000)<.001
 words=p.get_text('words')
 for i,w in enumerate(words):
  assert p.rect.contains(fitz.Rect(w[:4]))
  for t in words[:i]:
   if fitz.Rect(w[:4]).intersects(fitz.Rect(t[:4])):
    assert (fitz.Rect(w[:4]) & fitz.Rect(t[:4])).get_area()<.2, (t,w)
 labels=sorted([(int(w[4]),(w[0]+w[2])/2*k) for w in words if 499<w[1]*k<503 and w[4].isdigit()])
 assert len(labels)==n//10+1 and all(i==j and abs(cx-start-10*i)<.001 for j,(i,cx) in enumerate(labels))
 # Segundo leitor, 254 ppi = 10 px/mm. Analisar uma linha dentro de todos os traços.
 with tempfile.TemporaryDirectory() as td:
  pre=Path(td)/'regua'
  subprocess.run(['pdftoppm','-singlefile','-r','254','-y','5030','-H','110','-gray',str(pdf),str(pre)],check=True)
  a=np.asarray(Image.open(pre.with_suffix('.pgm')))
  row=a[49]<150
  b=np.diff(np.r_[0,row,0])
  centros=(np.where(b==1)[0]+np.where(b==-1)[0])/20
  assert len(centros)==len(ticks) and np.max(abs(centros-ticks))<0.11
 subprocess.run(['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-dPDFSTOPONERROR','-sDEVICE=nullpage',str(pdf)],check=True)
 return dict(codigo=pdf.stem,sha256=sha(pdf.read_bytes()),mm=[round(W,1),600],icc=icc,regua_mm=n,marcas=len(ticks),numeros=len(labels),centro_cm=labels[len(labels)//2][0],cruzes_mm=round(float(np.ptp(cruzes[:,0])),3),laterais_mm=[round(float(b-a),3) for _,a,_,b in lados],passo_mm=round(float((ticks[-1]-ticks[0])/n),6),maior_desvio_pdf_mm=round(float(np.max(abs(ticks-start-np.arange(n+1)))),6),marcas_poppler=len(centros),sobreposicoes_texto=0,ghostscript='OK')
if __name__=='__main__':
 checks=[validar(here/'kit'/pdf,L) for pdf,L in [('815-04-R25.pdf',40),('815-03-R24.pdf',42)]]
 print(checks)
 (here/'medidas.json').write_text(json.dumps(checks,indent=2)+'\n')

