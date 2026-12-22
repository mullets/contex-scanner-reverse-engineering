from pathlib import Path
import fitz,numpy as np,hashlib,csv
f=Path('it8data.it8')
assert hashlib.sha256(f.read_bytes()).hexdigest()=='d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e'
texto=f.read_text()
assert 'SERIAL "5x7 C40209xx"' in texto
d={v[0]:np.array(list(map(float,v[1:4])))/100 for v in map(str.split,texto.split('BEGIN_DATA\n')[1].split('END_DATA')[0].splitlines())}
path=Path('../CAMP_HP815_4200_Contex_R20.pdf')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='35b27be2ea3787b577a17cee67ea45b697afbe5aa1463509888b54c740c439b0'
doc=fitz.open(path);b=doc[0].read_contents().decode('latin1').splitlines()
rows=[(list(map(float,line.split()[:3])),list(map(float,b[i+1].split()[1:5]))) for i,line in enumerate(b) if line.endswith(' rg')]
assert len(rows)==len(d)==288
a=np.array([[3.1338561,-1.6168667,-.4906146],[-.9787684,1.9161415,.033454],[.0719453,-.2289914,1.4052427]])
errors=[];outside=0;eps=[]
with open('cores.csv','w') as f:
 w=csv.writer(f);w.writerow('amostra diferenca_max_RGB fora_gama diferenca_max_mm'.split())
 for i,(rgb,xywh) in enumerate(rows):
  j,k=divmod(i,22)
  if i<264:
   label=chr(65+j)+str(k+1);box=[49.5+7.5*k,530-7.5*j,7.5,7.5]
  else:
   label='GS'+str(i-264);box=[49.5+165*(i-264)/24,432.5,165/24,12]
  v=a@d[label];clip=bool(np.any((v<0)|(v>1)));outside+=clip
  v=np.clip(v,0,1)
  pred=np.where(v<=.0031308,v*12.92,1.055*v**(1/2.4)-.055)
  errors.append(max(abs(pred-rgb)));eps.append(max(abs(np.array(box)-xywh)))
  w.writerow([label,errors[-1],int(clip),eps[-1]])
print(len(rows),max(errors),outside,max(eps))
assert max(errors)<1.e-6 and max(eps)<1.e-4
