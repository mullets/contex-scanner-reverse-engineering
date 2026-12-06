# 02 — Qual WIDEsystem traz o driver do HP 815mfp/4200 e roda no XP (pesquisa de 5→6/dez/2026)

## Resumo

- **Instalador para o XP do iMac:** Contex **WIDEsystem 3.9.1, build 38072**, em **.zip**: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem391-38072.zip
- **Correção importante:** o link **.exe** que está em `docs/pt-BR/kit-xp-imac.md` (e na página G600 da Contex) **não funciona mais**: o servidor responde "Access Denied". O mesmo vale para o .exe da 3.6.3. Os **.zip** estão no ar.
- A 3.9.1 é a única versão com relato público de que o modelo **"HP Scanner (1394)"** (fabricante Contex A/S) aparece e funciona com o 815mfp. As notas dela listam **Windows XP Pro 32 bits**.
- Bancos de dados de drivers mostram o mesmo modelo "HP Scanner (1394)" num `ctxwia.inf` de **jan/2013** (versão 4.4.0.49877). Isso indica que a linha 4.x ainda trazia o driver HP. Plano B: WIDEsystem 4.3.1 (também lista XP 32 bits).
- O CD da HP (Q1279-61001) e o "Windows XP Based Scanner Software" **não estão disponíveis para baixar** em lugar nenhum que eu tenha achado, nem no archive.org.

## Achados

### 1. Quais versões trazem o driver "HP Scanner (1394)"

- **FATO (relato público, Windows 7 64 bits):** o técnico pgodfrey instalou o WIDEsystem 3.9.1 build 38072. Depois escolheu à mão, no Gerenciador de Dispositivos, "Contex hp815mfp IEEE 1394 SBP2 Device" → Dispositivos de imagem → Contex A/S → **HP Scanner (1394)**. O WIDEsystem passou a ver o scanner. https://www.copytechnet.com/forum/tech-support/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7 (o PDF anexo exige login; não abri).
- **FATO:** o DriverMax cataloga o driver "HP Scanner 1394" da Contex A/S com ID de hardware `SBP2\HP______&Scanner_________&CmdSetId104d8`, versão **4.4.0.49877, de 2 de janeiro de 2013**. É a única versão catalogada para esse ID. https://www.drivermax.com/download/HP-Scanner-1394-Contex-A-S-SBP2-HP-Scanner-CmdSetId104d8-4814491-1-driver-versions.htm
- **FATO:** o Treexy mostra os modelos "HP Scanner (1394)" e "Hp Scanner (USB)" (`USB\VID_0CEF&PID_0053`), os dois no arquivo **`ctxwia.inf`**, versão 4.4.0.49877. https://treexy.com/products/driver-fusion/database/imaging-and-cameras/contex/hp-scanner/
- **DEDUÇÃO:** o número 49877 fica entre o build da 4.3.0 (48728, out/2012) e o da 4.3.1 (50307, jan/2013). O mais provável é que esse INF tenha vindo no **WIDEsystem 4.3.1**. Não abri o instalador para confirmar.
- **NÃO VERIFICADO:** se a **3.6.3** (a versão oficial da família Tx) e as versões **5.x** ainda têm a linha "HP Scanner (1394)" no INF. As notas de versão **não citam HP em nenhuma versão** (li 3.6.3, 3.9.1, 4.0.1, 4.3.1 e 5.0.1). O ambiente daqui bloqueia o download direto do S3 e o Firecrawl não baixa .zip, então não consegui abrir nenhum instalador.
- **FATO:** desde a 4.0.0, a Contex avisa que scanners sem suporte não são reconhecidos pelo software (mudança 23294). Ou seja: mesmo que o driver de 2013 tenha a linha HP, o programa 4.x/5.x pode não aceitar o 815mfp. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%204.0.1%20Build%2042392.pdf
- **FATO (relato):** antes de achar esse método, o mesmo técnico teve tela azul com o driver SBP-2 genérico no XP/Vista/7. A Contex chegou a sugerir o driver do Crystal Tx 40, que não funcionou. https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
- **DEDUÇÃO (por que a escolha manual é necessária):** o Windows chama o aparelho de "Contex hp815mfp ...", nome tirado dos textos da ROM do scanner. O INF da Contex espera o ID com "HP" e "Scanner". Os dois não casam sozinhos. Por isso aparece o aviso "driver não recomendado" e é preciso escolher o modelo na lista. Vale conferir em Propriedades → Detalhes → IDs de hardware.

### 2. Quais versões rodam no Windows XP 32 bits (pelas notas oficiais)

| Versão | Build / data | Sistemas listados nas notas | Fonte |
|---|---|---|---|
| 2.x | — | Não há instalador 2.x no site. As notas da 3.x têm o histórico desde a 2.0. | página "older" abaixo |
| 3.2.4 | 3129 / out/2005 | 2000, XP, Server 2003 | já no repositório (10-firewire-codigo10.md) |
| 3.6.3 | 26795 / jan/2009 | 2000, XP, Server 2003, Vista 32 bits | [notas 3.6.3](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.6.3%20Build%2026795.pdf) |
| 3.9.1 | 38072 / abr/2011 | **XP Pro 32 e 64**, Server 2003, Vista, Windows 7 | [notas 3.9.1](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.9.1%20Build%2038072.pdf) |
| 4.0.1 | 42392 / nov/2011 | XP Pro 32 e 64, 2003, Vista, 7 | [notas 4.0.1](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%204.0.1%20Build%2042392.pdf) |
| 4.3.1 | 50307 / jan/2013 | XP Pro 32 e 64, 2003, Vista, 7, 8 | [notas 4.3.1](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%204.3.1%20Build%2050307.pdf) |
| 5.0.1 | 61487 / jan/2015, "Final XP Edition" | XP Pro 32 e 64 até Windows 8 | [notas 5.0.1](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%205.0.1%20Build%2061487.pdf) |

- **FATO:** a lista completa de instaladores antigos (3.1.1 até 5.3.4), com links .zip, está em https://contex.com/support/software-widesystem-older/
- **FATO:** a página da família Tx (XL & TX Series) oferece só a 3.6.3 e diz que esses modelos estão descontinuados e sem suporte. https://contex.com/support/xl-tx-series/
- **FATO:** a 3.9.1 diz que o "Assistente de scanner e câmera" do Windows funciona com scanners CCD (o 815mfp é CCD).

### 3. Estado dos links (testado em 6/dez/2026 pelo Firecrawl)

- **FATO:** `.../widesystem/WIDEsystem391-38072.exe` (link da página G600 e do nosso kit) → **HTTP 403, AccessDenied**.
- **FATO:** `.../widesystem/WIDEsystem363-26795.exe` (link da página XL & TX) → **HTTP 403, AccessDenied**.
- **FATO:** `WIDEsystem391-38072.zip` e `WIDEsystem363-26795.zip` respondem como arquivo zip (estão no ar). `WIDEsystem431-50307.zip` e `WIDEsystem-Installer-5.0.1-61487.zip` estão no ar, com mais de 50 MiB.
- **DEDUÇÃO:** os .exe foram removidos ou renomeados no S3 da Contex. As páginas antigas ainda apontam para eles.
- **FATO:** nenhuma cópia desses instaladores no Wayback Machine (consulta de histórico sem resultado para os .exe e os .zip).

### 4. Software da HP (CD Q1279-61001 e "Windows XP Based Scanner Software")

- **FATO:** a HP teve um CD "HP Designjet Scanner Software – Windows XP based" para o PC de painel do 815mfp/4200. Ele traz os drivers da tela de toque, os componentes de digitalização e as ferramentas de manutenção para XP. https://support.hp.com/us-en/document/c00700915
- **FATO:** foi versão única, só em inglês, sem atualizações futuras. https://support.hp.com/us-en/document/c00700971
- **FATO:** a instalação pedia XP com SP2, sem formatar o disco do PC de painel e sem mexer na segunda partição (`D:\Images`). https://support.hp.com/us-en/document/c00700927
- **FATO:** a HP fornece o software sem garantia e não dá suporte à instalação do XP. https://support.hp.com/us-en/document/c00700957
- **FATO:** o CD Q1279-61001 era vendido como mídia (não download). Em 2016 um dono não conseguiu comprar. A resposta aceita diz que a HP não oferece mais o driver. https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/td-p/5484238
- **FATO:** na HPE, o software Q1279_61001 aparece como "não disponível". https://support.hpe.com/connect/s/softwaredetails?softwareId=Q1279_61001&language=es_MX
- **FATO:** a página antiga de downloads da HP (h20000) para o Scanner 4200, arquivada em abril/2012, listava Windows 2000, 98, ME, Vista, Vista 64 e XP. A versão de 2016 (h20564) só listava 98, ME e XP 32 bits, com aviso de que as atualizações não estão mais ali. As páginas internas com os arquivos **não foram arquivadas**. http://web.archive.org/web/20120424174923/http://h20000.www2.hp.com/bizsupport/TechSupport/DriverDownload.jsp?prodNameId=298995&lang=en&cc=us&taskId=135&prodClassId=-1&prodTypeId=18972&prodSeriesId=298993 e https://web.archive.org/web/20160123090942/https://h20564.www2.hp.com/hpsc/swd/public/readIndex?sp4ts.oid=298994
- **DEDUÇÃO:** o CD da HP foi feito para o PC de painel (tela de toque ELO). Mesmo que apareça, pode não instalar limpo num iMac.

## O que isso muda para a CAMP

1. **Corrigir o kit** (`docs/pt-BR/kit-xp-imac.md`, item 4): trocar o link .exe pelo .zip da 3.9.1. Também trocar o link da alternativa 3.6.3 para `.../WIDEsystem363-26795.zip`.
2. **No XP do iMac:** baixar o zip num outro computador, conferir que abre, copiar por pendrive. Descompactar e instalar a 3.9.1. Depois seguir o passo a passo do kit (escolher "HP Scanner (1394)" à mão).
3. **Antes de escolher o driver, anotar** (sem número de série) o texto de Propriedades → Detalhes → IDs de hardware do "Contex hp815mfp IEEE 1394 SBP2 Device". Isso mostra se o ID bate com o `SBP2\HP______&SCANNER_________` do INF.
4. **Se "HP Scanner (1394)" não aparecer na lista** com a 3.9.1: desinstalar e tentar a **4.3.1** (`https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem431-50307.zip`). Atenção: o programa 4.x pode recusar o scanner (mudança 23294), mesmo com o driver instalado.
5. **Não instalar duas versões juntas**, nem o pacote HP junto com o WIDEsystem (risco de dois drivers para o mesmo aparelho, já registrado no repositório).
6. **Hawk-Eye G36:** a página oficial dele indica a 3.6.3 com Windows XP. Mesmo cuidado com o link: usar o .zip.
7. **CD da HP:** não gastar mais tempo procurando download. Se alguém no Brasil tiver o CD físico, pedir uma cópia; se não, seguir com o WIDEsystem.

## Fontes

- Contex, WIDEsystem (antigos): https://contex.com/support/software-widesystem-older/
- Contex, XL & TX Series: https://contex.com/support/xl-tx-series/
- Contex, G600 Series: https://contex.com/support/g600-series/
- Contex, Hawk-Eye: https://contex.com/support/hawkeye/
- Notas de versão 3.6.3, 3.9.1, 4.0.1, 4.3.1, 5.0.1 (links na tabela acima)
- Copytechnet 99971 e 99935 (links acima)
- DriverMax e Treexy, "HP Scanner (1394)" (links acima)
- HP: c00700915, c00700927, c00700957, c00700971; HP Community 5484238 e 8825794; HPE Q1279_61001
- Wayback Machine: capturas de 2012 (h20000) e 2016 (h20564) citadas acima

Não conferido nesta rodada: o conteúdo real do `ctxwia.inf` dentro de cada instalador. É o próximo passo para transformar as deduções da seção 1 em fatos: abrir os zips 3.6.3, 3.9.1 e 4.3.1 num PC e procurar "HP Scanner (1394)" nos arquivos .inf.
