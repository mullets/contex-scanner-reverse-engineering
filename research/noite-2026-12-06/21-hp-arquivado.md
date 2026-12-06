# 21 — Páginas antigas de drivers e software da HP (815mfp / Scanner 4200) no archive.org

Pesquisa feita em 5–6/dez/2026. Só leitura. Nenhum arquivo foi baixado nem republicado.
Método: índice CDX do Wayback Machine (web.archive.org/cdx), leitura das capturas, e as páginas de documentos atuais em support.hp.com. O acesso direto ao archive.org está bloqueado neste ambiente; usei o Firecrawl para ler as páginas arquivadas.

## Resumo

- O archive.org **não tem nenhum arquivo de software ou firmware do scanner** 815mfp/4200. Nem em ftp.hp.com/pub/softlib, nem no antigo "HP Designjet Online", nem em h20000/h20564.
- As páginas da HP que listavam os arquivos por sistema (SoftwareIndex.jsp) **não foram arquivadas**. Só as páginas de "escolha o sistema operacional" foram. Por isso **não dá para recuperar nome, versão nem tamanho** de nenhum arquivo de download.
- O software do scanner nunca foi download comum: a atualização 2.4.3 ficava no "HP Designjet Online" (atrás de cadastro), e a versão para Windows XP era um **CD físico** (HP Designjet Scanner Software, citado como Q1279-61001).
- Os **documentos** da HP (versões 2.1, 2.4.3, 3.0.1, 4.0, 6.0, CD para XP, solução de problemas) ainda estão no ar em support.hp.com e estão listados abaixo.
- Para a CAMP: não vale gastar mais tempo no archive.org. O caminho é achar o CD/HD original do painel, ou seguir sem o software da HP.

## Achados

### 1. Números de produto na HP (servem para buscar qualquer página antiga)

- **FATO** — 815mfp: série `297079`, nome `297081`. Aparecem na página arquivada "HP Designjet 815mfp - Download drivers and software". https://web.archive.org/web/20120430054333/http://h20000.www2.hp.com:80/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=297081&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=297079
- **FATO** — Scanner 4200: série `298993`, nome `298995`; no site de 2016 o código era `298994`. https://web.archive.org/web/20120424174923/http://h20000.www2.hp.com:80/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=298995&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=298993

### 2. O que existe arquivado, página por página

| Página antiga | Capturas no Wayback | O que mostra | A cópia arquivada abre? |
|---|---|---|---|
| h20000 … DriverDownload.jsp, 815mfp (297081) | 6 capturas (lang=en&cc=us), de 18/09/2006 a 30/04/2012; mais 6 com `locale=en_US` (2006–2007) | Só a lista de sistemas. 2006: Windows 2000 e XP. 2007: 2000, 98, ME, Vista, Vista 64, XP. 2012: 14 sistemas (2000, 98, ME, XP, XP x64, Vista 32/64, 7 32/64, Server 2003, Server 2003 64, Server 2008 W32/x64/R2) | Sim, a página abre. Os links para as listas de arquivos não abrem |
| h20000 … DriverDownload.jsp, 4200 (298995) | 12 capturas, de 15/06/2006 a 24/04/2012 (inclui de/fr) | Só a lista de sistemas. 2012: 2000, 98, ME, Vista, Vista 64, XP | Sim, a página abre. Os links não abrem |
| h20000 … SoftwareIndex.jsp (a lista de arquivos de cada sistema), 815mfp e 4200 | **Nenhuma.** Conferi as variantes us/en, `locale=en_US`, de/de, fr/fr e uk/en | — | Não existe cópia |
| h20000 … DocumentIndex.jsp (manuais e FAQ do produto) | Nenhuma | — | Não existe cópia |
| h20564 … `hpsc/swd/public/readIndex?sp4ts.oid=298994` (4200) | 2 capturas, 23/01/2016 | Título "Drivers & Software for HP Designjet Scanner 4200". A lista de arquivos era carregada por JavaScript e **não está na captura** | Abre, mas vazia |
| ftp.hp.com/pub/softlib/… | Busquei no índice nomes com 815, 815mfp, q1279, q1280, cc800, jetimage, 4200 | Só apareceram homônimos: LaserJet 4200, Deskjet F4200, Photosmart C4200, Samsung SCX-4200. **Nada do Designjet** | Não se aplica |
| www.designjet.hp.com ("HP Designjet Online"), página de downloads (15/03/2004) | Várias capturas de 2004–2005 | A seção "system maintenance" tinha entradas **815mfp** e **4200** no menu. A escolha era enviada por POST e não foi arquivada. Páginas `firmware.html?new_product=815MFP` ou `4200` não existem no arquivo | A página abre; o passo seguinte, não |
| www.designjet.hp.com, página de firmware (22/02/2003) | Arquivada | Formulário de **cadastro** antes do download, com a opção "skip registration" (pular cadastro) | Abre (só o formulário). **Não preenchi** |
| www.designjet.hp.com/Data/Firmware/ | Arquivado | Só `DJ800_A0206.exe` (impressora Designjet 800, 22.930.752 bytes, captura de 04/12/2002, status 200) e `DJ5000PS_A0218.exe` (404). **Nenhum arquivo de scanner** em todo o diretório Data/ | Segundo o índice, o DJ800 está guardado; não baixei |

Fontes da tabela: consultas CDX listadas no fim; páginas citadas acima.

### 3. Software do scanner: o que os documentos da HP dizem (todos ainda no ar)

- **FATO** — Atualização **v2.4.3** (815mfp e 4200). Trouxe japonês e coreano. Corrigiu, entre outros: erro "JI.exe" ao cancelar com "collate", imagem de 42" deslocada e cortada, saída toda branca com autosize + autoalinhamento + P&B. Depois da atualização a área de trabalho mostra "System version 2.1 upgrade 2.4.3". O download era no HP Designjet Online, com um link de sessão que **já não funciona**. https://support.hp.com/us-en/document/c00042766
- **FATO** — **Versão 3.0.1**: falha "scanner not found" se o JetImage estiver aberto no desligamento da lâmpada; a HP sugere usar um CD de recuperação anterior à 3.0.1 (já registrado no repo). https://support.hp.com/ee-en/document/c00264132
- **FATO** — **"Scanning Software 4.0"**: o único documento da HP fala da mensagem "You are using a predefined media profile" na versão 4.0 ou maior. A mensagem é só um aviso: os perfis prontos funcionam. **Nenhum arquivo "4.0" aparece no arquivo.** https://support.hp.com/us-en/document/c00504828
- **FATO** — **Versão 6.0** do software do sistema: o painel usa um usuário padrão "BCC" e um administrador (documento sobre mapear unidade de rede). https://support.hp.com/us-en/document/c01371327
- **FATO** — **CD "HP Designjet Scanner Software – Windows XP based"**: tem os drivers da tela de toque, os componentes para o 815mfp/4200 escanear e as ferramentas de manutenção, tudo para Windows XP. A licença do XP fica por conta do cliente. https://support.hp.com/us-en/document/c00700915
- **FATO** — Nas notas de versão, a HP diz que é uma versão **única**, só em inglês, e que não terá novas versões, correções nem drivers novos. https://support.hp.com/us-en/document/c00700971
- **FATO** — Instalação: **não formatar o disco** do painel PC. Recriar só a primeira partição e **não mexer na segunda partição (`D:\Images`)**. Instalar o XP com o SP2, rodar o CD, alinhar a tela de toque e só depois ligar scanner e impressora. https://support.hp.com/us-en/document/c00700927
- **FATO** — Suporte: o software original do painel é baseado em **Windows 2000**. Se a HP trocar o painel, reinstala a versão Windows 2000; a versão XP é "AS IS" (sem garantia). https://support.hp.com/us-en/document/c00700957
- **FATO** — Em fev/2016, um dono de 815mfp achou o CD "HP Designjet Scanner Software - Q1279-61001" à venda na página h20564 do 4200 (Windows XP), mas não conseguiu comprar. Um funcionário da HP, falando como pessoa física, disse que não há drivers sem o painel original e mandou procurar a Contex. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/td-p/5484238
- **NÃO VERIFICADO** — Num fórum letão (2012), um dono de 815mfp pede o CD de recuperação "de preferência a versão 8.0". Não achei nenhum documento da HP com a versão 8.0. https://boot.ritakafija.lv/forums/index.php?/topic/149254-hp-designjet-4200-815-mfp-recovery-cd/
- **FATO** — Em jul/2007 a HP deixou de oferecer downloads e CDs para Windows 98/98 SE/ME em todos os Designjet. O documento saiu do ar, mas a captura de 2008 abre. https://web.archive.org/web/20081023124003/http://h20000.www2.hp.com/bizsupport/TechSupport/Document.jsp?lang=en&cc=us&objectID=c01093569
- **FATO** — Hoje, a página de drivers do 4200 na HP diz que não há software nem drivers. https://support.hp.com/us-en/drivers/hp-designjet-4200-scanner/298993
- **FATO** — Já a página do 815mfp ainda oferece uma lista de sistemas, do Windows 2000 ao 10. Não abri o conteúdo. https://support.hp.com/us-en/drivers/hp-designjet-815mfp/297079
- **FATO** — Uma lista de peças traz o CD `C7769-90221`, "Software for DesignJet 500, 800, Copier CC800PS, DesignJet 815 MFP". https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A

**Versões do software do sistema que aparecem nas fontes:** 2.1 → 2.4.3 → 3.0.1 → 4.0 → 6.0 → (8.0, não verificada), mais o CD único para XP.

### 4. Firmware do scanner

- **FATO** — Não achei **nenhum arquivo de firmware do scanner** (815mfp/4200) arquivado, nem página da HP com nome, versão ou tamanho de firmware do scanner.
- **FATO** — O HP Designjet Online listava 815mfp e 4200 em "system maintenance", seção que a HP descreve como software que vai para dentro do aparelho, "similar to a PC BIOS" (parecido com a BIOS de um PC). Página de 15/03/2004, link acima.
- **DEDUÇÃO** — Esses itens de "system maintenance" eram provavelmente os pacotes de atualização do sistema (como o v2.4.3), que rodam no painel PC e podem atualizar também o firmware do scanner. Isso combina com o manual de serviço, que manda "atualizar o firmware" a partir do painel (já registrado no repo, `research/equivalentes-erros/09-ingles-rebrands.md`). Não confirmei qual arquivo levava qual firmware.
- **DEDUÇÃO** — As listas de drivers por sistema nas páginas h20000 do 815mfp devem ser, na maior parte, drivers da **impressora** 800ps que vem no conjunto. Indícios: o CD C7769-90221 junta 500/800/815, e o software do scanner era distribuído à parte (Designjet Online e CD). Não dá para confirmar porque as listas não foram arquivadas.

### 5. Documentos de solução de problemas e manuais (no ar em support.hp.com)

Documentos (lista da página "Setup & User Guides" do 815mfp e do 4200):

| Código | Título resumido |
|---|---|
| c00264132 | "Scanner not found" na versão 3.0.1 |
| c00310683 | Erro 01007 "Unable to Create Map File" ao copiar para a impressora |
| c00046654 | Mudanças na BIOS do painel PC: a HP não dá suporte. Se o CD de recuperação não der boot, ver se há senha na BIOS |
| c00196292 | Acesso a arquivos compartilhados |
| bpp03818 | Seleção de impressora e resoluções |
| c00094000 | (4200) Instalar driver de impressora no sistema da tela de toque |
| c02067743 | Checagens antes de escanear |
| c00700915 / c00700927 / c00700957 / c00700971 / c00690973 / c00700961 | Pacote do CD para Windows XP: descrição, instalação, suporte, notas, avisos legais, licença |
| c00042766, c00504828, c01371327 | Versões 2.4.3, 4.0 e 6.0 (acima) |

Manuais em PDF (tamanhos informados pela página da HP):

| Arquivo | Tamanho |
|---|---|
| bpp03946, pôster de montagem e manutenção do 4200 | 1,23 MB |
| bpp03945, guia rápido do 4200 | 1,69 MB |
| bpp03953, guia do usuário do 4200 | 6,67 MB |
| c00218057, reprodução de cores (cc800ps/815mfp/5500mfp/4200) | 7,29 MB |
| bpp03938, guia rápido do 815mfp e do 4200 | tamanho não listado |

Fontes: https://support.hp.com/it-it/product/setup-user-guides/hp-designjet-815mfp/297079 e https://support.hp.com/it-it/product/setup-user-guides/hp-designjet-4200-scanner/298993

## O que isso muda para a CAMP

1. **Parar de procurar no archive.org.** Nenhum instalador, atualização ou firmware do scanner foi guardado lá. Este tema está encerrado com resultado negativo.
2. **Se a CAMP tiver o painel PC original (a tela de toque) ou o HD dele: não formatar.** Antes de tudo, fazer uma imagem do disco inteiro e guardar no QNAP. A segunda partição (`D:\Images`) parece guardar a imagem de recuperação (DEDUÇÃO a partir do c00700927). Com o disco, dá para ler a versão do sistema ("System version … upgrade …") na área de trabalho.
3. **Procurar o CD físico, não arquivos.** Os nomes para busca: "HP Designjet Scanner Software" / "Q1279-61001" / "recovery CD 815mfp" / "C7769-90221". Procurar só em lojas no Brasil (por exemplo, Mercado Livre); não sei se existe oferta.
4. **Para o Código 10:** o CD para XP traz drivers próprios do scanner (c00700915). **DEDUÇÃO:** se esse CD aparecer, ele pode ter o INF para o aparelho SBP-2 da Contex, o que ajudaria a separar problema de driver de problema de controlador VIA. Hoje isso é só hipótese.
5. **Usar os documentos acima na bancada:** c00046654 (BIOS do painel e boot do CD), c00264132 (versão 3.0.1) e o pacote do XP. Eles estão no ar e podem ser citados no repo, com link e sem copiar o texto.
6. Nada aqui contradiz o que o repo já tem. O item novo mais útil: a lista de versões (2.1 → 6.0) e a regra da HP de **não mexer na partição D:\Images**.

## Fontes

Consultas ao índice do Wayback (CDX):
- `https://web.archive.org/cdx/search/cdx?url=h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp*&filter=original:.*297079.*`
- `https://web.archive.org/cdx/search/cdx?url=h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp*&filter=original:.*29899.*`
- `https://web.archive.org/cdx/search/cdx?url=h20000.www2.hp.com/bizsupport/TechSupport/SoftwareIndex.jsp%3Fcc%3Dus%26lang%3Den%26prodNameId%3D29*` (vazio; também com `locale=en_US`, de, fr, uk)
- `https://web.archive.org/cdx/search/cdx?url=h20564.www2.hp.com/hpsc/swd/public/readIndex*&filter=original:.*(298994|298993|298995|297079|297081).*`
- `https://web.archive.org/cdx/search/cdx?url=ftp.hp.com/pub/softlib/software*&filter=original:(?i).*(815|q1279|q1280|jetimage|cc800).*`
- `https://web.archive.org/cdx/search/cdx?url=designjet.hp.com/*` (filtros por 815/4200/scan/cc800; diretório `Data/*`; `firmware*`)

Páginas arquivadas lidas:
- https://web.archive.org/web/20060918112402/http://h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=297081&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=297079
- https://web.archive.org/web/20071006073323/http://h20000.www2.hp.com:80/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=297081&locale=en_US&taskId=135&prodTypeId=18972&prodSeriesId=297079
- https://web.archive.org/web/20120430054333/http://h20000.www2.hp.com:80/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=297081&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=297079
- https://web.archive.org/web/20120424174923/http://h20000.www2.hp.com:80/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=298995&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=298993
- https://web.archive.org/web/20160123090942/http://h20564.www2.hp.com/hpsc/swd/public/readIndex?sp4ts.oid=298994
- https://web.archive.org/web/20040315021116/http://www.designjet.hp.com:80/downloads.html?pageseq=381532
- https://web.archive.org/web/20030222201342/http://www.designjet.hp.com:80/firmware.html?ticket=YrtHIaoM07&pageseq=51494931
- https://web.archive.org/web/20081023124003/http://h20000.www2.hp.com/bizsupport/TechSupport/Document.jsp?lang=en&cc=us&objectID=c01093569

Documentos HP no ar:
- https://support.hp.com/us-en/document/c00042766 (v2.4.3)
- https://support.hp.com/us-en/document/c00504828 (v4.0)
- https://support.hp.com/us-en/document/c01371327 (v6.0)
- https://support.hp.com/us-en/document/c00700915, c00700927, c00700957, c00700971 (CD para XP)
- https://support.hp.com/us-en/document/c00046654 (BIOS do painel)
- https://support.hp.com/ee-en/document/c00264132 (v3.0.1)
- https://support.hp.com/it-it/product/setup-user-guides/hp-designjet-815mfp/297079
- https://support.hp.com/it-it/product/setup-user-guides/hp-designjet-4200-scanner/298993
- https://support.hp.com/us-en/drivers/hp-designjet-4200-scanner/298993
- https://support.hp.com/us-en/drivers/hp-designjet-815mfp/297079

Fóruns e listas:
- https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/td-p/5484238
- https://boot.ritakafija.lv/forums/index.php?/topic/149254-hp-designjet-4200-815-mfp-recovery-cd/
- https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A
