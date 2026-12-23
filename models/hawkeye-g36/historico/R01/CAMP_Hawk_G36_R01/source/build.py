from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor, Color, black, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import csv, math, json, hashlib, zipfile, struct, statistics
import numpy as np
import fitz

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'targets'; QA=ROOT/'qa'; OUT.mkdir(exist_ok=True); QA.mkdir(exist_ok=True)
for name,f in [('D','DejaVuSans.ttf'),('DB','DejaVuSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+f))
INK=HexColor('#192c35'); MUTED=HexColor('#5b6b73'); TEAL=HexColor('#0b7b75'); PALE=HexColor('#e9f1ef')
def tx(c,x,y,s,size=9,face='D',color=INK):
    c.setFillColor(color);c.setFont(face,size);c.drawString(x*mm,y*mm,s)
def rect(c,x,y,w,h,color=black,stroke=None):
    c.setFillColor(color)
    if stroke: c.setStrokeColor(stroke);c.setLineWidth(.15*mm)
    c.rect(x*mm,y*mm,w*mm,h*mm,fill=1,stroke=int(stroke is not None))
def line(c,x,y,x2,y2,color=INK,w=.18):
    c.setStrokeColor(color);c.setLineWidth(w*mm);c.line(x*mm,y*mm,x2*mm,y2*mm)
def ruler(c,x,y,length=100):
    line(c,x,y,x+length,y,black,.1)
    for k in range(0,length+1):
        h=4 if k%10==0 else (2.5 if k%5==0 else 1.2)
        line(c,x+k,y,x+k,y+h,black,.1)
        if k%10==0:tx(c,x+k-.8,y+5,str(k),6,color=black)
def bars(c,x,y,w,h,linewidth):
    n=int(w/(2*linewidth))
    for k in range(n):rect(c,x+2*k*linewidth,y,linewidth,h)
    return n
def staircase(c,x,y,step=.15,width=.5,heightbase=1.5,reverse=False):
    # Prototype geometry, NOT original. 16 bar heights, 15 increments.
    for k in range(16):
        i=15-k if reverse else k
        rect(c,x+k*2*width,y,width,heightbase+i*step)
def target_header(c,width,height,code,title,sub):
    tx(c,12,height-12,'CAMP  /  CONSERVAÇÃO TÉCNICA',10,'DB',TEAL)
    tx(c,12,height-22,code+'  |  '+title,15,'DB')
    tx(c,12,height-29,sub,8.5)
    tx(c,12,9,'R01  •  EXPERIMENTAL  •  NÃO É ALVO CONFORME AO OEM  •  imprimir a 100%, sem ajustar à página',8,'DB',TEAL)
    
    if width>300: tx(c,width-75,9,'22.12.2026',8)
    else: tx(c,12,5,'22.12.2026',6)
def generate_targets():
    # G01 geometry: 1000 x 150 mm, centered 914.4 field, reference marks - NOT certified OEM.
    fn=OUT/'HAWK-G01_Geometria_1000x150_R01.pdf'
    c=canvas.Canvas(str(fn),pagesize=(1000*mm,150*mm));c.setTitle('HAWK G01 - geometria experimental')
    target_header(c,1000,150,'HAWK-G01','GEOMETRIA CCD / TESTE 9','1000 × 150 mm  |  campo nominal 914,4 mm  |  fiduciais e escalas próprios da CAMP')
    left=(1000-914.4)/2; right=left+914.4
    for x in (left,right):
        line(c,x,29,x,103,black,.12)
        for y in (37,96):
            line(c,x-4,y,x+4,y,black,.12)
        tx(c,x-16,104,'X = '+('0' if x==left else '914,4')+' mm',9,'DB')
    line(c,left,100,right,100,black,.1)
    tx(c,470,102,'914,4 mm',9,'DB')
    for x,side in [(left+6,'ESQ'),(right-41,'DIR')]:
        tx(c,x,91,'A • barras de largura / '+side,8,'DB')
        for j,lw in enumerate([.25,.5,1.0]):
            y=78-j*13;bars(c,x,y,32,8,lw);tx(c,x,y-3,f'{lw:.2f} mm preto + branco',7)
        tx(c,x,34,'B • 16 barras / passo Y 0,15 mm',7,'DB')
        staircase(c,x,26,reverse=(side=='DIR'))
    for j,x in enumerate([180,410,640]):
        tx(c,x,89,'C • foco preliminar',8,'DB')
        for i,lw in enumerate([.3333333333,.4,.5]):
            bars(c,x,73-i*13,150,8,lw);tx(c,x,70-i*13,f'{lw:.3f} mm',7)
    ruler(c,450,25,100);c.showPage();c.save()
    # focus target 1020 wide flat bands on a single 914.4 field
    fn=OUT/'HAWK-F01_Foco_1020x160_R01.pdf'
    c=canvas.Canvas(str(fn),pagesize=(1020*mm,160*mm));c.setTitle('HAWK F01 - foco experimental')
    target_header(c,1020,160,'HAWK-F01','FOCO CCD / TESTE 9','1020 × 160 mm  |  4 frequências  |  testar canal azul e perfis de luz')
    x=(1020-914.4)/2
    for j,lw in enumerate([.1,.15,1/3,.4]):
        y=100-j*22;bars(c,x,y,914.4,12,lw)
        tx(c,x,y+14,f'{lw:.3f} mm preto + {lw:.3f} mm branco  |  {1/(2*lw):.3f} pares/mm',9,'DB')
    ruler(c,460,17);c.showPage();c.save()
    # SM research chart; NOT for auto calibration, unmeasured grayscale
    fn=OUT/'HAWK-C01_Pesquisa_Tonal_1066p8x220_R01.pdf'
    c=canvas.Canvas(str(fn),pagesize=(1066.8*mm,220*mm));c.setTitle('HAWK C01 - referência tonal experimental')
    target_header(c,1066.8,220,'HAWK-C01','PESQUISA TONAL / NÃO USAR NO SCANNER MAINTENANCE','1066,8 × 220 mm  |  valores digitais não são valores de reflectância medidos  |  não grava calibração')
    x=(1066.8-914.4)/2
    for j,g in enumerate([1,0,.25,.5,.75]):
        y=156-j*24
        rect(c,x,y,914.4,17,Color(g,g,g),INK if g==1 else None)
        tx(c,x,y+18,'REF DIGITAL '+str(int(g*100))+'%  •  medir reflectância; não assumir equivalência OEM',8,'DB')
    # separate designated position for genuine IT8 outside bands
    rect(c,470,19,125,32,white,INK);tx(c,479,37,'ÁREA RESERVADA AO IT8 REAL',9,'DB');tx(c,479,29,'Alvo físico e arquivo de referência próprios',7)
    ruler(c,100,24);c.showPage();c.save()
    # A4 test coupon
    fn=OUT/'HAWK-P01_Prova_Grafica_A4_R01.pdf'
    c=canvas.Canvas(str(fn),pagesize=A4)
    target_header(c,210,297,'HAWK-P01','PROVA GRÁFICA A4','Cupom de impressão; não substituir a régua óptica de largura integral.')
    for j,lw in enumerate([.1,.15,.25,1/3,.4,.5,1.0]):
        y=242-j*20;bars(c,15,y,155,11,lw);tx(c,15,y+12,f'{lw:.3f} mm / {1/(2*lw):.3f} pares/mm',8,'DB')
    tx(c,15,96,'Escada experimental: 16 barras, 15 incrementos de 0,15 mm',8,'DB')
    staircase(c,18,84,width=.8);staircase(c,60,84,width=.8,reverse=True)
    ruler(c,15,65);ruler(c,15,40)
    # 10x10 test squares
    for j,g in enumerate([0,.25,.5,.75,1]):
        rect(c,120+j*13,40,10,10,Color(g,g,g),INK if g==1 else None)
    tx(c,120,54,'Cinzas nominais; não certificados',7)
    tx(c,15,20,'Conferir com régua/padrão rastreável; não plastificar, não redimensionar.',8)
    c.showPage();c.save()

def simulate():
    # Ideal aperture integration + optional Gaussian MTF approximation, phase sweeps.
    # 200 dpi = physical pitch, model no lens aberration nor actual scanner noise.
    rows=[]
    for dpi in (200,400,600):
      pitch=25.4/dpi
      for lw in (.1,.15,.25,1/3,.4,.5,1.0):
        for blur in (0,.035,.075):
          contrasts=[]
          for phase in np.linspace(0,1,32,endpoint=False):
            centers=(np.arange(256)+phase)*pitch
            sub=centers[:,None]+(np.arange(128)/128-.5)*pitch
            sig=(np.mod(sub,2*lw)>=lw).mean(axis=1)
            if blur:
              # continuous Gaussian approximation applied to resolved fundamental, not a scanner model
              sig=.5+(sig-.5)*math.exp(-2*math.pi**2*blur**2*(1/(2*lw))**2)
            contrasts.append(float(np.quantile(sig,.95)-np.quantile(sig,.05)))
          rows.append([dpi,lw,1/(2*lw),pitch,lw/pitch,blur,min(contrasts),statistics.mean(contrasts),max(contrasts),1/(2*lw)<=dpi/50.8])
    with (QA/'HAWK_Ensaio_Amostragem.csv').open('w',newline='') as f:
      w=csv.writer(f);w.writerow(['dpi_amostragem','barra_mm','pares_mm','pitch_mm','pixels_por_barra','blur_sigma_mm_aprox','contraste_p05_p95_min','contraste_medio','contraste_max','abaixo_Nyquist']);w.writerows(rows)
    # Validations of physical file dimensions and measured vector primitives.
    checks=[]
    for p in sorted(OUT.glob('*.pdf')):
      d=fitz.open(p); pg=d[0]; actual=[round(pg.rect.width/mm,4),round(pg.rect.height/mm,4)]; drawings=pg.get_drawings()
      expected={'HAWK-G01':[1000,150],'HAWK-F01':[1020,160],'HAWK-C01':[1066.8,220],'HAWK-P01':[210,297]}[p.name[:8]]
      assert max(abs(a-b) for a,b in zip(actual,expected))<.02,(p,actual,expected)
      checks.append({'file':p.name,'dimensions_mm':actual,'vector_paths':len(drawings),'page_count':len(d),'page_size_OK':True})
      if p.name.startswith('HAWK-F01'):
        bw=[dr['rect'].width/mm for dr in drawings if dr.get('fill')==(0.0,0.0,0.0) and abs(dr['rect'].height/mm-12)<.02]
        for lw in [.1,.15,1/3,.4]:
          assert sum(abs(w-lw)<.003 for w in bw)>100,(lw,len(bw))
      if p.name.startswith('HAWK-G01'):
        # 914.4 mm reference line visible in vector geometry
        assert any(abs(dr['rect'].width/mm-914.4)<.003 for dr in drawings)
    (QA/'HAWK_Verificacao_PDF.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2))
    return rows,checks

def manual(rows,checks):
    p=ROOT/'HAWK-M01_Manual_e_Ensaios_R01.pdf'
    c=canvas.Canvas(str(p),pagesize=A4);W,H=210,297
    def head(n,k,title):
      rect(c,0,280,210,17,INK);tx(c,15,286,'CAMP  /  LABORATÓRIO DE ACERVOS',10,'DB',white)
      tx(c,15,268,k,9,'DB',TEAL);tx(c,15,256,title,17,'DB')
      line(c,15,250,195,250,TEAL,.5)
      line(c,15,16,195,16,MUTED,.15);tx(c,15,10,'HAWK-M01  •  R01  •  22.12.2026  •  HC68A',8);tx(c,180,10,f'{n:02d}',8,'DB')
    def para(y,t,size=10,x=15,width=180,color=INK):
      for a in simpleSplit(t,'D',size,width*mm):
        tx(c,x,y,a,size,color=color);y-=5
      return y-3
    def section(y,title,t):
      tx(c,15,y,title,11,'DB',TEAL);return para(y-8,t)
    def table(y,headers,rows,widths):
      x=15;rect(c,x,y-8,sum(widths),8,INK)
      for h,w in zip(headers,widths): tx(c,x+2,y-5.6,h,8,'DB',white);x+=w
      y-=8
      for i,row in enumerate(rows):
        if i%2==0:rect(c,15,y-10,sum(widths),10,PALE)
        x=15
        for t,w in zip(row,widths):tx(c,x+2,y-6.6,str(t),8);x+=w
        y-=10
      return y-5
    head(1,'ESCOPO E IDENTIFICAÇÃO','Hawk-Eye G36 — kit experimental')
    y=para(242,'Modelo HC68A, também VIDAR Nova 36e. Uma câmera digital, quatro linhas CCD (RGB + monocromático), campo nominal 914,4 mm. Resolução física informada no folheto: 200 dpi. Interface USB 2.0 ou IEEE 1394.')
    y=section(y-5,'O que está validado','Cinco ZIP obtidos do servidor Contex e verificados por CRC. Executáveis PE x86. Os alvos R01 são desenhos independentes, com medidas conhecidas ou hipóteses declaradas; não são réplicas metrologicamente certificadas.')
    y=table(y-4,['Código OEM','Uso','Estado'],[['6879A107R01','Óptica, 36 pol., 1 câmera','Geometria parcial'],['6779D216R01','Foco, 40 pol.','Frequências estudadas'],['6799D171','SM, 42 pol.','Original necessário'],['0008V354','Chave Torx T20','Dimensão não verificada'],['6775A252','Mola de tensão','Dimensão não verificada']],[48,68,64])
    y=section(y-5,'IMPORTANTE','Antes de soltar fixações, registrar perfis e posições originais. Os protótipos são para diagnóstico, não para calibração automática. Não executar firmware nem alterar DIP, EEPROM ou número de série sem diagnóstico e backup.')
    c.showPage()
    head(2,'SOFTWARE','Instalação offline em XP 32 bits')
    y=table(241,['Pacote','Versão / build','Teste estático'],[['WIDEsystem','3.6.3 / 26795','CRC + PE x86 OK'],['Scanner Maintenance','2.1 / 3185','CRC + PE x86 OK'],['SCANtest (primeiro)','7.9.3 / 33937','CRC + PE x86 OK'],['SCANtest (alternativo)','7.9.6 / 44461','CRC + PE x86 OK'],['Firmware (não instalar)','79 / 1345','CRC + PE x86 OK']],[66,60,54])
    y=section(y-5,'Preparação','Descompactar o kit em uma máquina moderna, conferir SHA-256 e copiar a pasta software por mídia offline. Instalar o WIDEsystem com scanner desconectado. Depois instalar Maintenance e uma versão do SCANtest. Reiniciar se solicitado.')
    y=section(y-4,'Teste de comunicação','Conectar primeiro por USB 2.0; depois testar FireWire separadamente, se necessário. Abrir WIDEsystem e registrar o modelo, firmware e estado. O .BAT abre somente os instaladores aprovados para esta tentativa; não configura IP, não desabilita segurança e não instala firmware.')
    y=section(y-4,'Limitação','Não existe Windows XP ou scanner conectado neste ambiente de ensaios. Não foi testada execução, carregamento de driver nem compatibilidade funcional do SCANtest com o equipamento.')
    c.showPage()
    head(3,'ALVOS DE DIAGNÓSTICO','Geometria e foco em escala real')
    y=table(241,['Arquivo','Formato físico','Função'],[['G01','1000 × 150 mm','Campo e simetria'],['F01','1020 × 160 mm','Foco / contraste'],['C01','1066,8 × 220 mm','Pesquisa tonal apenas'],['P01','A4','Prova de gráfica']],[38,70,72])
    y=section(y-4,'G01: medidas','Campo nominal 914,4 mm entre marcas. A largura e a posição das faixas A são propostas da CAMP; os SWU originais do HC68A não estão confirmados. B: 16 barras com diferença de altura de 0,15 mm entre vizinhas, total 2,25 mm; procurar oito barras em ambos os lados no alvo original.')
    y=section(y-4,'F01: frequências','0,10 e 0,15 mm produzem 5 e 3,33 pares/mm. O manual associa 0,40 mm a 1,5 pares/mm, mas o cálculo resulta 1,25; F01 oferece 0,333 e 0,400 mm para comparação. A 200 dpi, pitch ≈ 0,127 mm, limite de Nyquist ≈ 3,94 pares/mm.')
    y=section(y-4,'C01: somente pesquisa','Cinzas digitais de 0, 25, 50, 75 e 100%; não garantem densidade ou reflectância. Espaço reservado para um IT8 autêntico, com referência por lote. Não avançar no Scanner Maintenance usando C01.')
    c.showPage()
    head(4,'ENSAIO COMPUTACIONAL','Amostragem e controle dimensional')
    r=[z for z in rows if z[0]==200 and z[5]==0]
    y=table(242,['Barra (mm)','Pares/mm','px/barra','Contraste médio*'],[[f'{z[1]:.3f}',f'{z[2]:.3f}',f'{z[4]:.2f}',f'{z[7]:.3f}'] for z in r],[42,45,43,50])
    y=para(y-2,'* Modelo matemático de barras ideais: 32 fases de pixel, integração de abertura, contraste quantil 95–5. Não mede o equipamento. A planilha CSV inclui 200/400/600 dpi e duas aproximações de desfoque; 400/600 são cenários matemáticos, não resolução óptica atribuída ao Hawk.',9)
    y=table(y-4,['PDF','Largura × altura (mm)','Vetores'],[[a['file'].split('_')[0],f"{a['dimensions_mm'][0]:g} × {a['dimensions_mm'][1]:g}",a['vector_paths']] for a in checks],[48,80,52])
    y=section(y-4,'Aprovação de impressão (proposta CAMP)','Imprimir sem escala automática. Prova A4: medir 100 mm da régua e barras com microscópio; meta inicial < 0,1 mm/100 mm e erro de largura das barras < 10%. Medir também 914,4 mm no padrão integral; não corrigir a câmera para compensar erro da impressão. Metas não são tolerâncias oficiais.')
    c.showPage()
    head(5,'ROTEIRO DE BANCADA','Diagnóstico antes de intervenção')
    y=table(241,['Teste','Registrar'],[['1','Modelo HC68A, firmware, serial, sem editar'],['2 / 3 / 4','LEDs, teclado, sensores'],['5 / 6','Lâmpada, motor e transporte'],['7','Erros da placa controladora e câmera'],['9','Perfis corrigidos/não corrigidos, R/G/B/cinza'],['12','Escala Y; medir externo antes de mudar'],['13','Verificar modo de teste; sem ajustes'],['20','Ruído e linhas verticais'],['21','SCANdump antes/depois, arquivar']],[36,144])
    y=section(y-3,'Ordem do ajuste','Com o scanner desligado da rede elétrica, limpar vidro e área de leitura conforme manual. Aquecer antes de testar. Começar por perfis e posição; a troca de placa não implica automaticamente refazer foco. Se necessário, solicitar técnico para o ajuste mecânico. Não tocar circuitos energizados.')
    y=para(y-2,'Aceitação final: teste 7 sem falhas, perfis avaliados, geometria conferida com alvo original, teste visual de escala X/Y, manutenção automática apenas com folha original ou validada por referência independente. Registrar todos os resultados.',9)
    c.showPage()
    head(6,'REFERÊNCIAS E PENDÊNCIAS','Rastreabilidade')
    y=section(242,'Referências','Manual FSH/TSG/001, revisão 10/07/2006, seções 3.2, 4.1, 8 e 10. A extração textual pública confirmou as funções e códigos, mas a figura cotada original e o PDF integral não foram obtidos.')
    y=para(y,'https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm',8)
    y=para(y,'https://contex.com/support/hawkeye/',8)
    y=para(y,'https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf',8)
    y=para(y,'https://aerobasegroup.com/part-number/6799d171_01-558-4539',8)
    y=section(y-3,'Pendências para revisão R02','Obter original 6879A107R01 ou fotografias ortogonais com escala rastreável, determinar posição e SWU do HC68A; confirmar dimensões da ferramenta T20 e mola; medir material, reflectância e referências IT8; testar os instaladores em XP e o scanner físico.')
    y=section(y-4,'Registro a guardar','Capturas de cada teste, SCANdump 21 pré/pós, fotos da câmera e etiqueta, erro de escala medido, lote da impressão, instrumento de medição e identificação da pessoa responsável.')
    c.showPage()
    head(7,'FERRAMENTAS E REGISTRO','Levantamento físico das ferramentas')
    y=section(242,'0008V354 — chave de ajuste','Interface Torx T20 indicada no manual. Medir alcance, geometria da haste, espaço livre e posição do parafuso no scanner desligado. Não adotar comprimento de uma chave genérica como original.')
    # outline of generic tool, not an OEM drawing
    rect(c,23,190,40,9,PALE,INK);rect(c,63,192.5,95,4,white,INK)
    line(c,158,192.5,164,192.5);line(c,158,196.5,164,196.5)
    line(c,63,185,164,185);line(c,63,182,63,188);line(c,164,182,164,188)
    tx(c,94,179,'Alcance / medir no equipamento',8)
    y=para(170,'Comprimento útil: __________ mm     Diâmetro da haste: __________ mm\nComprimento total: __________ mm     Acesso livre: __________ mm',9)
    y=section(149,'6775A252 — mola de tensão','Não estimar força pela aparência. Medir comprimento livre, diâmetro, fio, terminais e curva força × extensão com instrumento adequado. A função é ajuste da tensão da correia; confirmar procedimento antes de substituir.')
    for i in range(13):
      x=48+i*4;line(c,x,106,x+2,113);line(c,x+2,113,x+4,106)
    line(c,36,106,48,106);line(c,100,106,112,106)
    line(c,36,98,112,98);line(c,36,95,36,101);line(c,112,95,112,101)
    tx(c,40,92,'Comprimento livre / medir',8)
    y=para(81,'L0: ______ mm    Ø externo: ______ mm    Ø fio: ______ mm    terminais: ______',9)
    y=para(y,'F(1): ______ N a ______ mm     F(2): ______ N a ______ mm',9)
    y=para(y,'As figuras são esquemáticas, não são desenhos de fabricação. Registrar fotos e medições antes de cotar ou produzir substitutos.',9)
    c.showPage();c.save()

if __name__=='__main__':
    generate_targets(); rows,checks=simulate(); manual(rows,checks)
