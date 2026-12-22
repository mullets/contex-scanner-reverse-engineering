from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
import fitz,math,os
from pathlib import Path
base=Path(__file__).resolve().parent
for n,f in [('r','400Regular'),('b','700Bold')]:pm.registerFont(TTFont(n,str(Path(os.getenv('INTER_FOLDER','/usr/share/fonts/truetype/artifacts/inter'))/('Inter_'+f+'.ttf'))))
pm.registerFont(TTFont('m',os.getenv('MONO_TTF','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf')))
W,H=A4;L=42;R=W-L;D=R-L
c=canvas.Canvas('M03base.pdf',pagesize=A4,invariant=1)
c.setTitle('815-M03  |  HP Designjet 815mfp  |  Manual de bancada');c.setAuthor('CAMP')
nav='#112C40';txt='#223C49';teal='#006D68';pale='#E6F3F0';gray='#496270';line='#BCD0D4';warm='#FBEEE6';brown='#933D18';white='#FFFFFF';ice='#F1F5F7'
C=HexColor
def rect(x,y,w,h,col,edge=None):
 c.setFillColor(C(col));c.setLineWidth(.65);c.setStrokeColor(C(edge or col));c.rect(x,H-y-h,w,h,stroke=int(bool(edge)),fill=1)
def seg(x,y,X,Y,col=line,w=.7):
 c.setStrokeColor(C(col));c.setLineWidth(w);c.line(x,H-y,X,H-Y)
def t(x,y,s,n=10.5,f='r',col=txt,side='l'):
 wid=pm.stringWidth(s,f,n)
 if side=='c':x-=wid/2
 if side=='r':x-=wid
 if x+wid>W-24:print('long',pg,s)
 c.setFillColor(C(col));c.setFont(f,n);c.drawString(x,H-y,s)
def para(x,y,w,s,size=10.7,step=15.1,col=txt,font='r'):
 a=''
 for v in s.split():
  if pm.stringWidth((a+' '+v).strip(),font,size)>w:
   t(x,y,a,size,font,col);y+=step;a=''
  a=(a+' '+v).strip()
 if a:t(x,y,a,size,font,col)
 return y+step
def head(num,sec,title,sub):
 global pg
 pg=num
 rect(L,30,27,5,teal)
 t(L+36,36,'CAMP    /    HP DESIGNJET 815mfp',9.6,'b',nav)
 t(R,36,'815-M03    /    '+sec.upper(),9.2,'m',teal,'r')
 seg(L,49,R,49)
 t(L,89,title,25.4,'b',nav)
 if para(L,112,D,sub,11.5,16,gray)>148:print('SUB',pg)
 seg(L,796,R,796)
 t(L,814,'CAMP    /    Ensaio de bancada    •    22.12.2026',8.5,'r',gray)
 t(R,814,'815-M03     /     '+str(num).zfill(2)+'   de   09',8.6,'m',teal,'r')
def box(y,ttl,desc,h=72,alert=False):
 a,b=(warm,brown) if alert else (pale,teal)
 rect(L,y,D,h,a);rect(L,y,3,h,b)
 t(L+14,y+19,ttl,10.8,'b',b)
 z=para(L+14,y+36,D-26,desc,10.15,14,txt)
 if z>y+h+2:print('BOX',pg,z-(y+h),ttl)
def step(y,n,ttl,body,end,red=False):
 color=brown if red else teal
 t(L,y,str(n).zfill(2),12,'m',color);t(L+31,y,ttl,12,'b',nav)
 z=para(L+31,y+18,D-31,body,10.65,15.15)
 if z>end:print('STEP',pg,n,z-end)
def url(x,y,s,u):
 t(x,y,s,9.5,'b',teal);a=pm.stringWidth(s,'b',9.5);seg(x,y+2,x+a,y+2,teal,.5)
 c.linkURL(u,(x,H-y-4,x+a,H-y+12),relative=0)
hp='https://h10032.www1.hp.com/ctg/Manual/bpp03953.pdf#page='
serv='https://www.scribd.com/document/518970983/cc800-815-4200-series'
def qr(u,x,y,d):
 w=QrCodeWidget(u,barLevel='M',barWidth=d,barHeight=d)
 obj=Drawing(d,d);obj.add(w);renderPDF.draw(obj,c,x,H-y-d);c.linkURL(u,(x,H-y-d,x+d,H-y))
def band(y,s):
 rect(L,y,D,23,nav);t(L+10,y+15.5,s,9.6,'b',white)
places=[]
def thumb(file,x,y,w,h):
 rect(x-1,y-1,w+2,h+2,white,line);places.append((pg-1,file,(x,y,x+w,y+h)))
head(1,'Visão geral','Ajuste das duas câmeras','Separe as três provas pelos códigos impressos no canto superior. A guia que o assistente pede entre as trocas é uma peça do scanner. Veja os desenhos na página 2.')
band(150,'ORDEM DA HP     /     27   •   AJUSTE DAS CÂMERAS      →      SCANNER MAINTENANCE')
for y,code,title,size,use,ht in [
 (202,'815-01-R03','Ajuste óptico','1.100 × 120 mm','Teste 27 e traçado do 10. Monte no suporte do padrão óptico. Nunca alimente esta tira solta.',22.91),
 (312,'815-02-R01','Foco fino','1.066,8 × 240 mm','Teste 27 e leitura do 9. Use a faixa B do meio, com 3,33 pares de linhas por milímetro.',47.24),
 (434,'815-03-R24','Junção e cor','1.066,8 × 600 mm','Teste 11 e Scanner Maintenance em simulação. Confira a seta central, a carta de cores e o marcador V2.',118.11)]:
 thumb(code,L+1,y+34-ht*.5,210,ht)
 t(275,y,code,12.2,'m',teal);t(275,y+20,title,14,'b',nav)
 t(275,y+37,size,10,'b',gray);para(275,y+54,R-275,use,10.2,14)
 if y<400:seg(L,y+92,R,y+92)
t(L,579,'Miniaturas para identificação. Imprima cada alvo pelo PDF de mesmo código.',9.5,'r',gray)
seg(L,595,R,595)
t(L,620,'Como usar este manual',13,'b',nav)
para(L,640,D,'Prepare o equipamento na página 3. Siga o assistente do teste 27 na página 4. As páginas 5 e 6 explicam os testes e a conferência de AB. Veja a manutenção na página 7, os resultados na página 8 e a ficha na página 9.',10.6,15)
box(697,'Limite de uso das três provas','As folhas são reproduções experimentais da CAMP. A simulação não valida a impressão física. O teste 11 e a manutenção podem salvar ajustes. Use um padrão verificado para gravar parâmetros.',77,True)
c.showPage()
head(2,'Preparação','Onde fica a guia original?','A guia é a barra que mantém o papel contra o vidro. A HP identifica o conjunto do 815mfp e do Scanner 4200 pelo código Q1278-60010. Ela faz parte do equipamento.')
catalogo='https://cdn.shopify.com/s/files/1/1083/1086/files/cc800ps_cc815mfp_4200_Service_Manuals.pdf?9878984334271461826'
photo='https://www.ebay.com/itm/225970858305'
english=False
def vistas(superior,y):
 rect(L,y,D,102,ice)
 x=L+18;w=D-36;cy=y+52
 def quad(x,y,w,h,col,edge=None):
  c.setFillColor(C(col));c.setStrokeColor(C(edge or col));c.setLineWidth(.45);c.roundRect(x,H-y-h,w,h,2,fill=1,stroke=1)
 def disc(x,y,r,col):
  c.setFillColor(C(col));c.circle(x,H-y,r,stroke=0,fill=1)
 quad(x,cy-26,w,52,'#21394A')
 rect(x+6,cy-29,w-12,3,'#536A7B')
 rect(x+6,cy+26,w-12,3,'#112B3F')
 for i in (-1,1):
  ref=x if i==1 else x+w
  def q(a,b,d,e,f):quad(ref+(a if i==1 else -a-d),cy+b,d,e,f)
  if superior:
   q(-3,-17,14,34,nav);q(3,-14,22,28,gray)
   for j in (-1,1):
    q(13,13*j-3,20,6,'#4DD3BD')
    q(31,6*j-4,62,8,'#A1B5C0')
    q(35,6*j-1,23,2,'#5F7588')
    disc(ref+77*i,cy+6*j,1.3,nav)
   q(94,-15,33,30,'#122536');q(99,-11,22,22,'#455D6B')
   q(105,-12,14,24,'#0A2432')
   for shift in (-9,9):disc(ref+112*i,cy+shift,1.45,line)
   q(119,-13,6,26,'#9DE6DB')
   for a in (10,60,147,218):
    for b in (-22,22):disc(ref+i*a,cy+b,1,'#96AAB7')
   seg(ref+i*112,cy-6,ref+i*112,cy-36,teal,.8)
   seg(ref+i*20,cy+17,ref+i*20,cy+36,teal,.8)
   t(ref+i*112,cy-38,'HANDLE' if english else 'ALÇA',7.8,'b',teal,'c')
   t(ref+i*20,cy+44,'LATCH' if english else 'TRAVA',7.8,'b',teal,'c')
  else:
   for a in (29,59,89,119,158,196,219):
    for b in (-18,18):
     q(a-7,b-5,14,10,nav)
     q(a-5,b-3,10,6,'#E3B155')
     q(a-5,b-2,10,1,'#FFDD92')
     q(a-1,b-3,2,6,gray)
   q(-2,-10,6,20,'#476374')
   for b in (-18,18):disc(ref+i*10,cy+b,1.2,'#96AAB7')
 if not superior:
  quad(x+5,cy-9,w-10,18,'#DFE9E9')
  quad(x+5,cy-6.75,w-10,13.5,white)
  for j in (-1,1):
   seg(x+w/2,cy+16*j,x+w/2,cy+34*j,teal,.8)
   t(x+w/2,cy+(44 if j==1 else -38),'ROLLERS' if english else 'ROLETES',7.8,'b',teal,'c')
 else:
  quad(x+w/2-28,cy-6,56,12,line)
  t(x+w/2,cy+2.6,'Q1278-60010',7.3,'m',nav,'c')
def detalhes(x,i):
 y=483
 rect(x,y,162,121,ice)
 def line(a,b,u,v,col=nav,width=1):
  seg(x+a,y+b,x+u,y+v,col,width)
 def path(points,color):
  c.setFillColor(C(color))
  path=c.beginPath();path.moveTo(x+points[0][0],H-y-points[0][1])
  for a,b in points[1:]:path.lineTo(x+a,H-y-b)
  path.close();c.drawPath(path,fill=1,stroke=0)
 def circ(a,b,r,cl):
  c.setFillColor(C(cl));c.circle(x+a,H-y-b,r,fill=1,stroke=0)
 if i==0:
  path([(11,75),(33,51),(152,51),(129,75)],'#C3D2D8')
  path([(11,75),(129,75),(129,94),(11,94)],'#92A9B5')
  path([(129,75),(152,51),(152,70),(129,94)],'#65828F')
  path([(23,58),(18,20),(137,20),(142,58)],'#98ADB5')
  path([(23,58),(21,24),(134,24),(139,58)],'#DCE6E7')
  path([(22,68),(31,57),(142,57),(132,68)],nav)
  for a in (31,115):line(a,63,a+10,63,'#99EFDF',2)
  for a in range(17,121,12):line(a,77,a,81,white,.5)
  path([(29,85),(34,79),(115,79),(110,85)],'#D7EEF1')
  line(30,85,110,85,teal,1)
  t(x+71,y+108,'GLASS' if english else 'VIDRO',7.6,'b',teal,'c')
  line(71,102,71,84,teal,.8)
 elif i==1:
  rect(x+15,y+18,132,82,'#99B0BC')
  rect(x+20,y+23,121,72,nav)
  rect(x+31,y+30,40,58,gray)
  for j in (42,75):
   rect(x+43,y+j-5,31,10,'#65D6C6')
   rect(x+73,y+j-3,59,6,'#BDCBD3')
   circ(123,j,1.8,gray)
   circ(58,j,12,'#E5F4EF');circ(58,j,10,'#00806F');circ(58,j,6.8,'#65D6C6')
   line(54,j,62,j,nav,1.4)
  rect(x+71,y+53,64,11,'#314C5C')
  for a in (25,136):
   for b in (28,90):circ(a,b,1.5,linecol)
 elif i==2:
  path([(10,80),(136,80),(151,64),(25,64)],'#688391')
  path([(10,80),(136,80),(136,92),(10,92)],nav)
  path([(136,92),(151,76),(151,64),(136,80)],'#193446')
  for a in (20,114):line(a,73,a+10,73,'#99E2DB',2.3)
  for a in (43,102):
   path([(a,76),(a,54),(a+6,48),(a+12,48),(a+12,70),(a+9,71),(a+9,52),(a+6,52),(a+3,55),(a+3,76)],nav)
   line(a+6,40,a+6,20,teal,1.8)
   path([(a+6,16),(a+1,23),(a+11,23)],teal)
linecol='#D2E0DB'

def janela(arq,y,h,ratio,dy): vistas(arq=='cima',y)
t(L,158,'01   Vista de cima',12,'b',nav);t(R,158,'Lado das alças e das travas',10.5,'r',gray,'r')
janela('cima',169,102,648/1600,-7)
t(L,297,'02   Vista de baixo',12,'b',nav);t(R,297,'Faixa branca e duas fileiras de roletes',10.5,'r',gray,'r')
janela('baixo',308,102,619/1570,12)
url(L,429,'Ver fotos da peça  /  Legacy Print Supplies',photo)
t(R,429,'Desenhos esquemáticos, sem escala',9,'r',gray,'r')
seg(L,446,R,446)
t(L,470,'Localização sob a tampa',12.6,'b',nav);t(R,470,'Para limpeza, desligue e desconecte antes de abrir.',9,'b',brown,'r')
for i,ttl in enumerate(['Posição sobre o vidro','Trava em cada ponta','Duas alças de retirada']):
 x=L+i*174
 detalhes(x,i)
 t(x+81,622,ttl,9.7,'b',nav,'c')
url(L,646,'Ver fotos da HP  /  Manual de serviço, págs. 3-10 e 4-5',catalogo+'#page=61')
box(670,'O que recolocar no ajuste interno do teste 27','Quando o assistente pedir Original Guide Plate, retire o gabarito da R03 e recoloque a barra completa, com a faixa branca para baixo. Confira o encaixe das duas pontas. Deixe o vidro sem papel até o próximo pedido.',89)
c.showPage()
head(3,'Antes de começar','Prepare a bancada','Faça a conferência antes de abrir o assistente. Use os desenhos da página 2 para distinguir a barra de pressão, o vidro e o suporte do alvo óptico.')
band(147,'IMPRESSÃO    /    CADA ALVO TEM UM PDF DE GRANDE FORMATO')
step(196,1,'Imprima uma prova de cada arquivo','Use tamanho real, 100%, em peça única. Desative o ajuste automático ao rolo, a expansão sem bordas e o recorte. A gráfica pode girar o arquivo inteiro para encaixá-lo no papel. Preserve todas as margens impressas.',265)
step(276,2,'Confira dimensões, cor e planicidade','Após a secagem, meça as cotas entre os eixos indicados. Confira 100 mm nas duas primeiras provas e 1.000 mm na R03 e na R24. Na R24, confira também os 200 mm laterais. Se a escala estiver errada, não compense no scanner.',348)
step(356,3,'Preserve o perfil da R24','Respeite o sRGB incorporado e use o perfil da combinação de impressora e papel uma única vez. Desative realces automáticos. Inspecione a carta, o marcador e as linhas finas. O perfil incorporado não certifica as cores impressas.',430)
band(439,'EQUIPAMENTO    /    ANTES DA SESSÃO')
step(488,4,'Limpe com o conjunto desenergizado','Desligue e desconecte o equipamento. Para a limpeza, siga a HP nas páginas 24 a 27 do guia do usuário. Use pano sem fiapos, sem borrifar no scanner. Espere vidro, guia e roletes secarem. Reinstale a barra e feche a tampa.',555)
step(567,5,'Aqueça e registre o ponto de partida','Ligue o scanner e aguarde pelo menos uma hora. Confira as luzes, a conexão FireWire, a versão dos programas e a presença das duas câmeras. Guarde uma digitalização inicial. Se houver opção, exporte também os ajustes atuais.',641)
seg(L,650,R,650)
url(L,671,'Abrir a limpeza ilustrada pela HP, págs. 24 a 27',hp+'30')
t(L,689,'O QR code abre a seção ilustrada no manual da HP.',9.7,'r',gray)
qr(hp+'31',R-87,654,87)
para(L,721,D-100,'Se a comunicação cair, pare. Resolva a falha antes de iniciar uma rotina que possa salvar parâmetros.',11.2,15.5,brown,'b')
c.showPage()
head(4,'SCANtest 02885','Teste 27  /  Ajuste das câmeras','O Camera Adjustment Wizard alterna o alvo óptico, a guia do scanner e a folha de foco. Aguarde a detecção em cada tela.')
box(149,'Procedimento de serviço para técnico qualificado','A HP prevê acesso interno com o equipamento ligado durante a regulagem. A preparação, desmontagem e montagem exigem o manual de serviço. Sem suporte correto ou com a câmera ausente, pare antes de iniciar.',84,True)
step(262,1,'Abra o assistente 27 e confira as ferramentas','Confirme a instalação das câmeras e a configuração das tampas prevista pela HP. Selecione 27 no SCANtest 6. Leia as instruções de cada tela antes de tocar em Next.',324)
step(338,2,'Monte a 815-01-R03 no suporte óptico','Ao pedido de Optical Adjustment Pattern, retire a guia da página 2. Assente o gabarito contra o lado do painel e o fundo do scanner. Aguarde a validação das câmeras. A referência da ferramenta HP é Q1261-60038.',410)
step(418,3,'Recoloque a guia do scanner','Ao pedido de Original Guide Plate, retire a R03 com o suporte. Reinstale a barra sobre o vidro. Espere o ajuste interno terminar com a passagem de papel vazia.',476)
step(490,4,'Insira a 815-02-R01 quando aparecer o pedido de foco','Na abertura frontal, entre com o canto esquerdo e acomode o direito. Posicione a faixa B central, a 120 mm do topo. Aguarde a detecção. Selecione o quadro da câmera A, a mais próxima do painel. Siga os comandos de foco na tela.',557)
step(570,5,'Volte à R03 e confira as indicações','Quando solicitado, retire a R01 e a guia. Reassente o gabarito da R03. O técnico deve conferir o centro em zero, o horizonte nas setas e a largura em 6,0 quando essa escala aparecer. O valor é uma leitura da tela. Reconfira após a fixação.',638)
step(650,6,'Selecione B e releia ambas sem mover os ajustes','Repita as trocas que o assistente pedir para B. Ao final, releia A e B sem novo movimento. Registre os dois resultados na página 9. Se uma câmera falhar, suspenda a manutenção automática.',724)
seg(L,729,R,729)
url(L,752,'HP Designjet Scanner Series  /  Manual de serviço, págs. 5-7 a 5-14',serv)
c.showPage()
head(5,'Diagnósticos','Testes 9, 10 e 11','Use estas verificações de serviço quando disponíveis. A sequência principal da HP segue do assistente 27 para o Scanner Maintenance, descrito na página 7.')
band(149,'09    /    FOCO     •     815-02-R01')
step(197,1,'Leia separadamente A, B e a transição AB','Com a guia instalada, posicione a faixa B central da R01 no percurso óptico. Use o modo de foco indicado pelo programa. Anote as três leituras. Uma indicação de falha na junção merece nova verificação mesmo com A e B em OK.',265)
step(275,2,'Repita se a transição ficar no limite','Na versão ensaiada, as referências nominais foram 0,70 em cada câmera e 0,80 na junção. Se AB estiver no limite, faça a conferência da página 6 antes de avançar. Espere dez leituras válidas para renovar a média.',345)
band(353,'10    /    TRAÇADO DO SINAL     •     815-01-R03')
step(401,3,'Compare os dois traçados no modo de serviço','Se a versão oferecer o teste 10, use a R03 no suporte na posição do padrão óptico. Compare os perfis A e B e observe perda de contraste, descontinuidades ou sinal plano. Registre a tela. Se o modo não aparecer, anote “indisponível”.',471)
box(475,'O teste 10 exige interpretação visual','Um traço plano também pode ser desenhado corretamente. O programa não dá um veredicto automático de qualidade óptica nesse teste.',68)
band(561,'11    /    ALINHAMENTO E JUNÇÃO     •     815-03-R24 NA SIMULAÇÃO')
step(610,4,'Decida se é necessário isolar a junção','O 11 pode gravar ajustes. Use-o no equipamento somente com referência compatível e procedimento de serviço definido. Remova o gabarito, reinstale a guia e a tampa. Apresente a referência pela borda marcada, quando o programa pedir.',683,True)
step(693,5,'Observe primeiro o alinhamento vertical e depois a junção','Anote os resultados de cada eixo. Se o assistente insistir em repetir ou se uma linha cruzar a emenda com um degrau, pare e registre a tela. Não some novamente os valores do teste 11 no Scanner Maintenance.',776)
c.showPage()
head(6,'Teste 9 • R01','Se AB ficar perto de 0,80','AB compara o contraste nas duas extremidades que se encontram. Mesmo com valores parecidos, as duas podem estar desfocadas. Confira sempre os três indicadores.')
band(149,'EXEMPLO    /    OS DOIS CASOS QUE MUDARAM NA SIMULAÇÃO')
for x,w in [(L,155),(L+174,155),(L+348, D-348)]:
 i=0 if x==L else 1 if x<L+348 else 2
 rect(x,186,w,100,[ice,warm,pale][i])
 t(x+10,205,['Prévia de 1.200 ppi','Leitura vetorial','Após o ajuste fino'][i],9.6,'b',nav)
 t(x+10,237,['0,8000','0,7944','0,9907'][i],20.6,'b',[gray,brown,teal][i])
 t(x+10,258,['84 / 105','85 / 107','107 / 108'][i],10,'m',txt)
 t(x+10,276,['OK no limite','Falha em AB','OK estável'][i],9.5,'b',[gray,brown,teal][i])
para(L,308,D,'O teste divide o contraste menor pelo maior. A prévia em pixels arredondou a medição. Ao integrar as barras vetoriais da mesma folha, o contraste em A era 85 e em B, 107. O ajuste elevou A a 108 e conservou B em 107.',10.45,14.5)
step(380,1,'Confira a posição e espere a leitura estabilizar','Com a R01 plana e a faixa B central posicionada, espere dez leituras válidas na mesma posição. A média do teste inclui valores anteriores. Registre A, B e AB. Repita se o sinal oscilar ou se aparecer Failed.',448)
step(460,2,'Identifique o lado com menor contraste','O técnico pode comparar as extremidades no osciloscópio em Corrected, com o canal azul e o padrão central de 3,33 pares de linhas por milímetro. O valor AB isolado não revela qual câmera precisa de ajuste.',528)
step(541,3,'Confira o foco e a largura após a intervenção','Se a regulagem for necessária, procure o maior contraste estável na extremidade mais fraca e preserve a outra. Reconfira o foco, a largura, o centro e o horizonte no 27. Volte ao 9, espere a média estabilizar e registre as três leituras.',611)
box(620,'Quando interromper','Se os dois lados estiverem fracos, o valor AB ainda pode se aproximar de 1. Se A ou B falhar ou se a leitura ficar instável, não avance para a calibração de cor. Não desloque a folha para obter um OK.',90,True)
para(L,734,D,'Os valores acima pertencem à simulação. Eles não indicam o sentido de giro nem a quantidade de voltas de uma lente no equipamento.',9.7,13.8,gray)
url(L,775,'HP  /  Foco e largura de varredura, manual de serviço, capítulo 5',serv)
c.showPage()
head(7,'Maintenance 02747','Scanner Maintenance','Depois do teste 27, o programa verifica o alinhamento vertical, a junção horizontal e as cores. Reserve cerca de 20 minutos para o ciclo automático após o aquecimento.')
box(148,'Antes de iniciar uma calibração real','O 815mfp aceita 43″ e lê 42″. A R24 cabe em escala real. A HP especifica 40″ para a folha do kit Q1261-60037. O programa pode salvar ajustes automaticamente. Use a R24 para prova de leitura e preserve a calibração até validar a impressão.',90,True)
step(263,1,'Retire o suporte e restaure o caminho do papel','Com a área limpa, recoloque a guia da página 2 e a tampa superior, conforme o procedimento de serviço. Encerre o Camera Adjustment Wizard e o SCANtest. Aguarde o reinício e confirme que apenas a luz verde está acesa.',332)
step(347,2,'Abra o assistente quando a referência estiver pronta','No painel, siga Setup → Scan Options → Scanner Maintenance. Antes de avançar, confirme a disponibilidade de um padrão adequado. Aguarde o pedido de inserção.',406)
step(418,3,'Centralize a borda de entrada','Prepare a folha com o lado impresso para baixo. Alinhe a seta central da folha com o centro do scanner. Introduza primeiro a borda da seta, sem inclinar. Avance conforme as instruções na tela.',490)
rect(L,492,D,94,ice)
thumb('815-03-R24',L+11,501,130,73.12)
t(L+157,517,'R24 vista de frente, antes de virá-la',10.8,'b',nav)
para(L+157,536,D-168,'A seta fica na borda da carta de cores. Alinhe-a com o centro do scanner. A marca 52 cm da régua fica no mesmo eixo. A borda com as linhas entra por último.',10.15,14.5)
step(615,4,'Aguarde a conclusão de todas as etapas','Não puxe o papel durante o ciclo. Registre a mensagem final e eventuais avisos. Se a identificação falhar, verifique o lado impresso, a seta, a escala e a limpeza. Não desloque o marcador nem marque a superfície da folha.',683)
step(695,5,'Faça uma digitalização de controle e guarde os padrões','Confira uma linha que atravesse a junção e examine tons neutros em toda a largura. Compare com a digitalização inicial. Guarde os padrões planos, secos e protegidos da luz. Se houver degrau ou dominante de cor, suspenda o uso no acervo.',777)
c.showPage()
head(8,'Resultados','O que passou na simulação','Oito estados iniciais de A e B foram ensaiados em dois percursos, com e sem o teste 11 separado. Cada percurso partiu do mesmo ajuste mecânico do teste 27.')
band(149,'ETAPA')
t(L+144,164.5,'RESULTADO',9.6,'b',white);t(L+277,164.5,'LEITURA PARA A BANCADA',9.6,'b',white)
for i,(a,b,d) in enumerate([
 ('27   Ajuste','8 de 8 concluídos','As duas câmeras mantiveram o OK nas releituras sem movimento.'),
 ('09   Foco','8 de 8 ao final','Após o primeiro 27, 6 passaram. O ajuste fino recuperou os outros 2.'),
 ('10   Sinal','34 traçados','As 726.240 amostras conferiram. O resultado exige inspeção visual.'),
 ('11   Junção','8 de 8 concluídos','4 pares exigiram movimento vertical. Todos precisaram de correção em X.'),
 ('SM   Identificação','16 de 16 leituras','O marcador V2 da R24 selecionou IT8DATA.it8 nas duas sequências.'),
 ('SM   Cor','16 de 16 ciclos','ALE de 2,061 em NTSC e 9,016 em sRGB. O limite aplicado foi 20.')]):
 y=172+i*49
 if i%2==0:rect(L,y,D,49,ice)
 t(L+10,y+21,a,10.1,'b',nav);t(L+144,y+21,b,10.3,'b',teal)
 end=para(L+277,y+18,D-285,d,9.75,13.25)
 if end>y+49:print('TABLE',i,end)
seg(L,466,R,466)
t(L,492,'Os ajustes chegaram à etapa seguinte?',12.3,'b',nav)
para(L,511,D,'Com o 11 prévio, o programa manteve o ajuste vertical. Partindo direto do 27, a posição de A variou até 0,061 pixel em relação à outra sequência. A correção horizontal e as duas matrizes de cor foram iguais nos dois percursos em memória simulada.',10.65,15)
box(558,'Limite encontrado no ensaio','Com o ajuste, o teste 9 passou em 520 combinações de posição e escala. O menor AB foi 0,9727. Com desfoque inicial de 0,120 mm, os quatro controles extras pararam na etapa 13 do teste 27. A simulação não corrige uma falha física de aquisição.',88,True)
t(L,672,'Condições e fontes',11.5,'b',nav)
para(L,690,D,'Rotinas originais do SCANtest 02885, Scanner Maintenance 02747 e trechos do firmware 1335. Óptica, movimento, transporte e gravação foram simulados. A curva de luz e a impressão da R24 ainda dependem de medição no equipamento.',9.9,13.6)
url(L,747,'HP  /  Guia do usuário, págs. 24 a 29',hp+'30')
url(297,747,'HP  /  Largura de entrada e de leitura','https://impredu.com/wp-content/uploads/2017/02/HP-PLOTTER-DESIGNJET-815-MFP.pdf#page=8')
url(L,768,'HP  /  Manual de serviço, capítulos 3 a 5',serv)
c.showPage()
head(9,'Ficha preenchível','Registro de bancada','Preencha no PDF ou à mão. Faça uma ficha por sessão. Anote a mensagem da tela antes de repetir um teste. Use “N/A” quando uma verificação não for realizada.')
num=0
def entry(x,y,w,title,hh=24,limit=48):
 global num
 num+=1
 t(x,y,title,9.35,'b',gray)
 c.acroForm.textfield(name='campo%02d'%num,tooltip=title,x=x,y=H-y-hh-6,width=w,height=hh,borderWidth=.55,borderColor=C(line),fillColor=C('#F8FAFB'),textColor=C(nav),fontName='Helvetica',fontSize=10,maxlen=limit,fieldFlags='multiline' if hh>31 else '',forceBorder=True)
def fields(y,labels,cols):
 x=L
 for a,w in zip(labels,cols):
  entry(x,y,w,a,limit=max(8,int(w/6.2)));x+=w+10
 assert abs(x-10-R)<1
fields(164,['Data e hora','Responsável','Nº de série do scanner'],[112,199,D-331])
fields(219,['SCANtest','Maintenance','Firmware','Aquecimento (min)','FireWire estável?'],[83,95,78,109,D-405])
band(267,'PREPARAÇÃO    /    ANOTE AS MEDIDAS IMPRESSAS E O ESTADO DA GUIA')
fields(312,['815-01-R03  /  1.000 mm','815-02-R01  /  100 mm','815-03-R24  /  1.000 e 200 mm'],[149,149,D-318])
entry(L,366,D,'Guia recolocada e travada nas duas pontas, vidro limpo e suporte conferido',limit=81)
band(416,'LEITURAS    /    REPITA A MEDIÇÃO DA JUNÇÃO SE ESTIVER NO LIMITE')
fields(460,['27  /  A e releitura','27  /  B e releitura','09  /  A','09  /  B','09  /  AB'],[114,114,75,75,D-418])
fields(515,['10  /  Observação do traçado','11  /  Vertical','11  /  Horizontal'],[237,113,D-370])
fields(570,['Referência usada no Maintenance','Mensagem final de alinhamento e cor'],[208,D-218])
entry(L,626,D,'Falha, etapa, arquivo da captura e ação tomada',60,225)
fields(726,['Teste com original de controle','Decisão do técnico e assinatura'],[217,D-227])
c.showPage();c.save()
out=fitz.open('M03base.pdf');toc=[]
for j,ti in enumerate(['As três provas','Guia original','Preparação da bancada','27 • Assistente de câmeras','9, 10 e 11 • Diagnósticos','9 • Conferência da leitura AB','Scanner Maintenance','Resultado da simulação','Ficha de registro']):toc.append([1,ti,j+1])
out.set_toc(toc)
for pg,src,b in places:
 with fitz.open(base/'kit'/(src+'.pdf')) as o:out[pg].show_pdf_page(fitz.Rect(b),o,0,overlay=True)
name='815-M03_Manual_A4.pdf'
out.save(name,garbage=4,deflate=True, no_new_id=True);out.close()
with fitz.open(name)as o:
 print(os.stat(name).st_size,len(o),sum(len(p.get_links())for p in o),len(list(o[-1].widgets())))
 for j,p in enumerate(o):
  assert abs(p.rect.width-W)<.01 and abs(p.rect.height-H)<.01
  p.get_pixmap(matrix=fitz.Matrix(1.15,1.15)).save('pv'+str(j+1)+'.png')
 assert len(list(o[-1].widgets()))==num

 print([(p.number+1, len(p.get_links()))for p in o])
 print('ok')
