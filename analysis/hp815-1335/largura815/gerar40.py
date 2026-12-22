"""R25 a 40 pol, largura transversal. Coordenadas em mm, exceto MediaBox e translação inicial."""
import fitz,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parent/'kit'
arq=base/'815-03-R24.pdf'
cod='815-04-R25'
new=base/(cod+'.pdf')
def sha(b):return hashlib.sha256(b).hexdigest()
reg=json.loads((base/'codigos.json').read_text())[2]
assert sha(arq.read_bytes())==reg['pdf']
doc=fitz.open(arq); page=doc[0]
s=page.read_contents().decode('latin1').splitlines()
assert len(s)==9850 and s[4360].endswith('-406.4 cm')
s[1]='2.834646 0 0 2.834646 -72 0 cm'
def mover(a,b,dx):
 s[a]=f'q 1 0 0 1 {dx} 0 cm\n'+s[a]
 s[b-1]+='\nQ'
s[9]=s[9].replace('815-03-R24',cod)
for i in (11,888,9848):s[i]=s[i].replace("R24","R25")
s[11]=s[11].replace('1.066,80','1.016,00')
for i in (9,13,9846):mover(i,i+1,25.4)
for i in (11,15,9848):mover(i,i+1,-25.4)
for i in (890,893,896,899,6654,6657,6916):
 assert '13.4 ' in s[i] and ' 1040 ' in s[i]
 s[i]=s[i].replace('13.4 ','33.4 ').replace(' 1040 ',' 1000 ')
mover(6879,6897,25.4);mover(6897,6915,-25.4)
# A régua original tem 1040 divisões de 1 mm. Usar as primeiras 1000 divisões e o traço terminal.
mover(4361,4361+22*100+4,20)
assert '(100)' in s[4361+22*100+3]
del s[4361+22*100+4:6653]
doc.update_stream(page.get_contents()[0],('\n'.join(s)+'\n').encode('latin1'))
page.set_mediabox(fitz.Rect(0,0,2880,page.rect.height))
doc.xref_set_key(doc.pdf_catalog(),'ViewerPreferences','<</PrintScaling /None>>')
doc.set_metadata({'title':f'CAMP | {cod} | 40 pol | Alinhamento e cor | sRGB','author':'CAMP','subject':'Prova experimental para HP 815mfp | 1016 x 600 mm | Escala 100%'})
doc.save(new,deflate=True,no_new_id=True);doc.close()
doc=fitz.open(new);p=doc[0]
assert sha(doc.xref_stream(9))==reg['icc']
assert abs(p.rect.width*25.4/72-1016)<.001 and abs(p.rect.height*25.4/72-600)<.001
print(sha(new.read_bytes()))

