from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
for f,n in [('b','Bold'),('r','Regular'),('e','ExtraBold')]:
 fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/open-sans/OpenSans-'+n+'.ttf'))
W,H=A4
c=Canvas('CAMP_HP815_Sequencia_de_Bancada.pdf',pagesize=A4,invariant=True)
c.setTitle('HP 815mfp  /  Ordem de ajuste das câmeras');c.setAuthor('CAMP')
ink='#152D37';sl='#465E65';teal='#00685B';warn='#8A400D'
def txt(x,y,s,f='r',size=10,col=ink):
 c.setFillColor(HexColor(col));c.setFont(f,size)
 assert x+fm.stringWidth(s,f,size)<W-22, s
 c.drawString(x,H-y,s)
def line(y,x=36,x2=W-36,col='#BFCFCE'):
 c.setStrokeColor(HexColor(col));c.setLineWidth(.6);c.line(x,H-y,x2,H-y)
def wrap(x,y,w,t,size=10,step=14,col=ink,font='r'):
 for s in simpleSplit(t,font,size,w):
  txt(x,y,s,font,size,col);y+=step
 return y
def bar(y,h,col):
 c.setFillColor(HexColor(col));c.rect(36,H-y-h,W-72,h,fill=1,stroke=0)
txt(36,37,'CAMP    /    DIGITALIZAÇÃO DE ACERVOS','b',9,teal)
txt(414,37,'HP 815mfp     /     22.12.2026','b',9,sl)
line(49,col=teal)
txt(36,84,'Ordem de ajuste das câmeras','e',24)
txt(36,105,'SCANtest 6 · 02885     /     Scanner Maintenance · 02747     /     Roteiro de serviço','r',10,sl)
bar(124,69,'#E6F2EF')
txt(48,143,'ANTES DE COMEÇAR','b',9,teal)
wrap(48,161,493,'Limpe a área de leitura com o scanner desligado e desconectado. Religue e deixe aquecer por pelo menos uma hora antes do alinhamento. Confirme a conexão estável e o estado pronto. Para manutenção de rotina, vá direto ao assistente de manutenção com o padrão original.',9.3,12.6)
txt(36,218,'Quando as câmeras precisam de ajuste mecânico','b',13)
txt(36,236,'Abra o teste 27, Camera Adjustment Wizard. A troca do material segue os avisos na tela.','r',9.6,sl)
def step(i,y,tag,title,t):
 line(y)
 c.setLineWidth(.8);c.setStrokeColor(HexColor(teal));c.rect(37,H-y-25,10,10)
 txt(56,y+24,i,'b',10,sl);txt(83,y+24,tag,'e',10.5,teal)
 txt(159,y+19,title,'b',10.3)
 e=wrap(159,y+33,400,t,9.15,12.4,sl)
 assert e<y+67,(i,e-y)
step('01',249,'R03','Verificar a posição inicial','Na etapa de serviço, retire a guia original e posicione o padrão óptico no gabarito. A R03 é um molde experimental para o suporte Q1261-60038. Nunca a alimente solta.')
step('02',315,'GUIA','Deixar o scanner fazer o ajuste interno','Retire o padrão óptico e recoloque a guia original quando solicitado. Aguarde o fim da operação antes de colocar a folha de foco.')
step('03',375,'R01','Conferir o foco','Use a faixa central da R01. Aguarde o reconhecimento e selecione a câmera indicada. A e B devem ser avaliadas separadamente.')
step('04',435,'R03','Voltar ao gabarito óptico','Retire a R01 e a guia. Reposicione o padrão óptico. Siga o assistente para centralização, nível e largura. Confira o nível e o centro após o ajuste. Reavalie a outra câmera.')
step('05',501,'REINÍCIO','Remontar e sair do SCANtest','Retire o gabarito, confira a limpeza e restaure a guia e a tampa. Feche o assistente e o SCANtest. Aguarde o reinício e apenas a luz verde.')
step('06',560,'PADRÃO HP','Concluir no Scanner Maintenance','Use a folha de manutenção compatível, face impressa para baixo e setas centrais alinhadas. O assistente cuida do alinhamento vertical, da junção horizontal e da calibração de cor.')
line(626)
bar(638,94,'#FCF0E3')
txt(48,658,'ONDE ENTRA A R24','b',9,warn)
wrap(48,676,494,'A R24 é uma prova experimental para o teste 11. Se precisar isolar a junção, verifique primeiro o alinhamento vertical e depois a junção horizontal. O teste pode gravar valores na memória do scanner. Não grave correção de cor com a R24 sem validar a referência da cópia impressa.',9.5,13)
txt(48,719,'Impressão a 100%     /     1.066,8 × 600 mm     /     Sem redimensionar para 40 polegadas','b',9.5,warn)
txt(36,752,'Os testes 9 e 10 auxiliam o diagnóstico. O teste 27 é a via guiada preferida pela HP.','b',9.3)
txt(36,769,'Ajuste interno por técnico habilitado. Resultados de emulação, sem validação no equipamento.','r',8.9,sl)
line(782)
for y,title,url in [(798,'HP Designjet Scanner Series · Service Manual, cap. 1 e 5, pp. 5-6 a 5-13','https://www.scribd.com/document/518970983/cc800-815-4200-series'),(812,'HP Support · Scanner Maintenance, documento bpp03637','https://support.hp.com/us-en/document/bpp03637')]:
 txt(36,y,title,'r',8.1,teal);c.linkURL(url,(36,H-y-2,398,H-y+9),relative=0,thickness=0)
c.save()
