from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
import io,fitz,json,sys
from pathlib import Path
import conferir
for n,f in [('r','400Regular'),('b','700Bold')]:
 pm.registerFont(TTFont(n,'/usr/share/fonts/truetype/artifacts/inter/Inter_'+f+'.ttf'))
W,H=A4
ink='#142F3A';pet='#00675F';mut='#425968';lined='#CAD9DA';green='#E4F3EC';grey='#F0F5F5';red='#88361F'
x0=38;x1=W-x0;w=x1-x0
final='--final' in sys.argv
if final:
 assert Path('resultados.csv').read_text()==conferir.resumo()
c=Canvas('815-R24_Comparativo_A4.pdf' if final else 'borrador.pdf',pagesize=A4)
c.setTitle('HP 815mfp | R25 e R24 | Ensaio de largura e impressão');c.setAuthor('CAMP')
def texto(x,y,s,sz=10,font='r',cor=ink,dir=False):
 c.setFillColor(HexColor(cor));c.setFont(font,sz)
 assert (x-pm.stringWidth(s,font,sz)>=x0-.5 if dir else x+pm.stringWidth(s,font,sz)<=x1+.5),(x,y,s)
 (c.drawRightString if dir else c.drawString)(x,H-y,s)
def par(x,y,s,lim=w,sz=10,lh=14,cor=mut,f='r'):
 lin=''
 for palavra in s.split():
  if pm.stringWidth((lin+' '+palavra).strip(),f,sz)>lim:
   texto(x,y,lin,sz,f,cor);lin='';y+=lh
  lin=(lin+' '+palavra).strip()
 if lin:texto(x,y,lin,sz,f,cor)
 return y
def caixa(x,y,larg,alt,cor):
 c.setFillColor(HexColor(cor));c.rect(x,H-y-alt,larg,alt,stroke=0,fill=1)
def regua(y):
 caixa(x0,y,w,.65,lined)
def cab(i,titulo,categ):
 texto(x0,39,'CAMP     /     DIGITALIZAÇÃO DE ACERVOS',9,'b',pet)
 texto(x1,39,'HP DESIGNJET 815mfp     /     4200',9,'b',mut,True)
 regua(51)
 texto(x0,80,categ,9,'b',pet)
 texto(x0,112,titulo,24,'b')
 regua(788)
 texto(x0,810,'22 DE DEZEMBRO DE 2026      /      SCANtest 02885      /      SM 02747      /      FW 1335',8,'b',mut)
 texto(x1,810,f'{i}   /   2',9,'b',pet,True)
def link(x,y,s,uri):
 texto(x,y,s,8.7,'b',pet)
 c.linkURL(uri,(x,H-y-3,x+pm.stringWidth(s,'b',8.7),H-y+10),relative=0,thickness=0)
cab(1,'R24 de 42″ e R25 de 40″','01    /    RESULTADOS DA SIMULAÇÃO')
caixa(x0,131,w,74,green)
texto(50,154,'Escolha para a prova física   /   R24 em escala de 100%',12,'b',pet)
par(50,174,'O 815mfp aceita originais de até 43″ e lê até 42″. A R24 cabe com folga nominal de 12,7 mm por lado se estiver centralizada. A largura lida coincide com a da folha.',w-24,10,14,ink)
texto(x0,232,'Por que existem duas larguras',14,'b')
par(x0,252,'O manual da HP indica 40″ para a folha de manutenção. A R24 usa os 42″ da área de leitura. Para comparar, a R25 retira 25,4 mm de cada lado e preserva o centro, o marcador V2 e a carta com perfil sRGB. Ambas são provas da CAMP com altura de 600 mm.',sz=10.1)
texto(x0,314,'Comparação com os mesmos oito estados de câmera',13,'b')
rows=[
('Verificação','R25  /  40″','R24  /  42″'),
('Largura e altura de corte','1.016 × 600 mm','1.066,8 × 600 mm'),
('Régua graduada a cada 1 mm','0 a 100 cm','0 a 104 cm'),
('Teste 11 com a folha centralizada','8 de 8','8 de 8'),
('Maior resíduo do 11 em X e Y, em pixels','0,4453   /   0,0924','0,4453   /   0,0924'),
('Scanner Maintenance sem o 11 prévio','8 de 8','8 de 8'),
('Scanner Maintenance com o ajuste do 11','8 de 8','8 de 8'),
('Erro ALE em NTSC e sRGB, limite 20','2,061   /   9,016','2,061   /   9,016')]
for i,row in enumerate(rows):
 y=328+i*25
 if i==0 or i%2==0:caixa(x0,y,w,25,ink if i==0 else grey)
 for j,a in enumerate((row[0],row[2],row[1])):texto([48,314,440][j],y+16.5,a,9.25,'b' if not i or j==1 else 'r','#FFFFFF' if not i else pet if j==1 else ink)
regua(528)
par(x0,552,'Antes da comparação, o teste 27 usou a R03 no ajuste óptico e a R01 no foco. Dois casos exigiram refinamento de foco em A e nova verificação. Os oito passaram no teste 9 final, com AB de 0,990741. O teste 10 reproduziu os traçados de referência. A avaliação desse teste é visual.',sz=9.8,lh=13.8)
par(x0,614,'A alteração dos números da régua afetou o resíduo horizontal da junção em até 0,0125 pixel nos quatro casos isolados. Nenhum comando horizontal mudou. Na R25, a identificação funcionou com quatro tons de guia externa e duas respostas de luz. Ocultar o marcador levou à rejeição.',sz=9.8,lh=13.8)
caixa(x0,669,w,77,grey)
texto(50,691,'O alcance destes resultados',11,'b')
par(50,709,'Trechos dos programas originais processaram imagens simuladas. Os comandos de gravação terminaram em memória virtual. Os resultados dependem da luz, da tinta e do papel. O erro ALE mede o critério interno do programa e não certifica a cor da impressão.',w-24,9.3,13.2)
link(x0,769,'Ficha HP, pág. 8 do PDF','https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-815-MFP.pdf#page=8')
link(200,769,'Manual de serviço, pág. 5-14','https://www.scribd.com/document/518970983/cc800-815-4200-series')
link(375,769,'Guia HP, pág. 35 do PDF','https://h10032.www1.hp.com/ctg/Manual/bpp03953.pdf#page=35')
c.showPage()
cab(2,'Conferência da primeira impressão','02    /    PROVA DE BANCADA     •     815-03-R24')
texto(x0,137,'Arquivo para a gráfica    /    815-03-R24.pdf',11,'b',pet)
par(x0,157,'Imprimir somente uma unidade de 1.066,8 × 600 mm. Usar o PDF no tamanho real, preservar o perfil sRGB da carta e desativar o ajuste à página, a expansão sem borda e as correções automáticas. Se precisar girar a página para o rolo, manter as duas dimensões.',sz=10)
d=fitz.open('kit/815-03-R24.pdf');p=d[0]
pic=p.get_pixmap(dpi=43);pw=309;ph=pw*p.rect.height/p.rect.width
caixa(x0,204,pw+2,ph+2,lined)
c.drawImage(ImageReader(io.BytesIO(pic.tobytes('png'))),x0+1,H-205-ph,width=pw,height=ph)
texto(365,216,'Orientação',11,'b',pet)
par(365,236,'A seta marca a borda de entrada. Alinhe-a com o centro do scanner e mantenha a impressão virada para baixo.',x1-365,9.6,14)
texto(365,320,'Leitura da régua',11,'b',pet)
par(365,340,'A marca de 52 cm fica no centro. A régua vai de 0 a 104 cm. As cruzes inferiores medem 1 metro entre si.',x1-365,9.6,14)
texto(x0,405,'Vista reduzida para identificação. Use o arquivo de grande formato na impressão.',8.4,'r',mut)
texto(x0,438,'Após a secagem',14,'b')
for i,(t,v) in enumerate([('Medir entre os centros das duas cruzes inferiores','1.000 mm'),('Medir cada referência lateral de ponta a ponta','200 mm'),('Conferir cada um dos dois segmentos laterais','100 mm'),('Verificar a nitidez dos traços, da carta e do marcador','Sem falhas ou manchas')]):
 yy=464+25*i
 c.setStrokeColor(HexColor(pet));c.setLineWidth(.8);c.rect(x0,H-yy,9,9,stroke=1,fill=0)
 texto(57,yy,t,9.7);texto(x1,yy,v,9.7,'b',pet,True);regua(yy+9)
texto(x0,582,'O que pode mudar o resultado',14,'b')
curvas=[json.loads(t) for t in Path('r42/curvas.jsonl').read_text().splitlines()]
if final:
 assert len(curvas)==3
 assert curvas[0]['status']=='ALE' and curvas[1]['status']=='passa'
fmt=lambda x:f'{x:.3f}'.replace('.',',')
p1=fmt(curvas[0]['modos'][0]['ALE']) if curvas else 'pendente'
p2=fmt(curvas[1]['modos'][1]['ALE']) if len(curvas)>1 else 'pendente'
par(x0,604,f'Num ensaio adicional com uma faixa de reflexão simulada para o papel, o erro ALE em sRGB foi {p2}. Ao tratar os códigos de cor do arquivo diretamente como luz, o erro em NTSC chegou a {p1} e o programa interrompeu a calibração. O papel da gráfica ainda precisa ser medido.',sz=9.8)
caixa(x0,660,w,84,'#F9ECE7')
texto(50,682,'Antes de iniciar qualquer rotina que grave ajustes',11,'b',red)
par(50,701,'A R24 é experimental. O programa pode gravar ajustes automaticamente. Faça primeiro uma digitalização comum, confira a união das câmeras e valide a cor com uma referência física medida. Preserve a calibração atual até concluir essas verificações.',w-24,9.65,13.7,ink)
texto(x0,768,'Identificação do PDF    /    SHA-256    7e354c5a083eefe4…3a15b602de9b154d',8.5,'b',mut)
c.showPage();c.save()

