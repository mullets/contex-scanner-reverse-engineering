"""Comparação de interpretação dos campos em 2 PDFs x 2 padrões de entrada RGB."""
from perfil import src,dst,fitz,re,Path,sha,json
import tempfile,subprocess
from PIL import Image
with fitz.open(src) as doc:
 op=doc[0].read_contents()
 campos=re.findall(rb'(?m) rg\nn ([.0-9]+) ([.0-9]+) ([.0-9]+) ([.0-9]+) re f',op)
 assert len(campos)==288
icc=Path('/usr/share/color/icc')
padrao=[icc/'sRGB.icc',icc/'compatibleWithAdobeRGB1998.icc']
def ler(doc,entrada):
 with tempfile.TemporaryDirectory() as tmp:
  arq=Path(tmp)/'pag.ppm'
  subprocess.run(['gs','-q','-dSAFER','-dBATCH','-dNOPAUSE','-sDEVICE=ppmraw','-r60','-sDefaultRGBProfile='+str(entrada),'-sOutputICCProfile='+str(padrao[0]),'-sOutputFile='+str(arq),str(doc)],check=True)
  with Image.open(arq) as img:
   return [img.getpixel((int((x+w*.5)*60/25.4),img.height-1-int((y+h*.5)*60/25.4))) for x,y,w,h in (map(float,p) for p in campos)]
def diff(a,b):
 return dict(diferentes=sum(u!=v for u,v in zip(a,b)),delta_max=max(abs(x-y) for u,v in zip(a,b) for x,y in zip(u,v)))
a,b,c,d=(ler(p,i) for p in [src,dst] for i in padrao)
r=dict(gs=subprocess.check_output(['gs','--version']).decode().strip(),campos=len(campos),perfis={p.name:sha(p.read_bytes()) for p in padrao},original=diff(a,b),incorporado=diff(c,d),ambos_srgb=diff(a,c))
print(r)
Path('grafica.json').write_text(json.dumps(r,indent=2)+'\n')
