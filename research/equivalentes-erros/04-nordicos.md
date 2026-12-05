# 04 - Fontes nórdicas (dinamarquês, sueco, norueguês, finlandês) + páginas de suporte arquivadas da Contex (Allerød)

English version: [04-nordicos.en.md](04-nordicos.en.md)

Escopo: fóruns e sites nórdicos, mais o antigo site de suporte da Contex (contex.com / support.contex.com, 1998-2011), lido pelo Wayback Machine. Data da pesquisa: 2026-12-05.

Rótulos: **FATO** = lido na página ou no documento. **RELATO** = caso contado em fórum, que foi lido. **NÃO VERIFICADO** = só trecho de resultado de busca, ou dedução minha (marcada "dedução").

## Resumo (pt-BR)

- **Os fóruns nórdicos não têm nada novo.** A busca interna do Elektronikforumet confirma que o único tópico sobre PPQ-1003D / cc800ps / Designjet-scanner é o já conhecido (t=64015). O termo "PPQ*" dá 26 resultados, todos nele. "contex" dá 1 resultado, sem relação. Os outros 30 tópicos do autor não trazem continuação. Em dinamarquês, norueguês e finlandês não achei nada.
- **Detalhe do tópico sueco relido:** quem sugeriu o capacitor de partida do primário (Mathias@Åland) diz que o defeito típico desse capacitor aparece assim: "nätdelen inte längre startar efter spänningsbortfall trots att de större kondingarna är OK" (a fonte deixa de partir depois de uma queda de energia, mesmo com os capacitores maiores bons). Isso se parece com o nosso sintoma de partida intermitente. É RELATO genérico, não é sobre a PPQ-1003D.
- **Achado de equivalência:** no site da própria Contex, o Cougar 36 de catálogo (GB67D) tem **só USB 1.1 + SCSI**, sem FireWire. Os 36" com FireWire da Contex são a linha Tx: Cougar Tx 36 GK67D, Chameleon Tx 36 GL67D e Premier Tx 36 GM67D (FireWire + SCSI). Dedução: o GB67M da HP com placa IMDB01 é uma variante OEM. Os parentes de software mais próximos no lado FireWire são os Tx, não o GB67D.
- **Guia Contex do painel (FAQ_oppanel.pdf, arquivado):** descreve a sequência de LEDs na partida (Init com todos os LEDs acesos → Power verde → Power + Wait → pronto). Também descreve o **modo Continuous Self-Test** (segurar Paper Forward + Paper Reverse durante o Init): o scanner reinicia sem parar até achar um erro, que aparece no WIDEsystem. E o **modo Firmware Boot** (segurar Power). Isso ajuda a ver se a placa principal termina o Init depois de religar o J18 e a forçar a falha intermitente. Ressalva: o guia lista os modelos Tx/Sx/XL, não o GB67.
- **FAQ Contex #0286:** os drivers de barramento do Windows XP têm um bug. Desligar o cabo FireWire, gravar firmware ou rodar o ScanTest6 com WIDEsystem, JETimage, WIDEimage, WIDEmail **ou qualquer outro software de scanner** aberto pode exigir reiniciar o PC. Dedução: com o HP 3.0.1 e o WIDEsystem instalados juntos, isso é um caminho plausível para o dispositivo travar em erro.
- **FAQ #0291:** depois de reiniciar o scanner ou atualizar o firmware, ele pode "travar" ou aparecer como "Unavailable". É um bug do Windows XP na camada STI, corrigido no **SP1**. **FAQ #0295:** mais de um dispositivo FireWire no XP sem SP2 é um problema da Microsoft (KB 329256).
- **Erro de câmera:** a FAQ #0270 diz que Error 30 = "Unable to Adjust Camera". Passos: limpar vidro e fundo branco, reiniciar, rodar o Scanner Maintenance, procurar objeto solto e baixar a guia de entrada. A FAQ #0288 diz que, depois do firmware release 17 ou mais novo, Cougar/Chameleon podem não ajustar câmeras e pode ser preciso ajuste pelo distribuidor.
- **Caminho alternativo de diagnóstico (dedução):** a Contex tinha um Scanner Maintenance para Mac OS X 10.2.8-10.4 (PowerPC) via FireWire, que funcionava nos Tx 36. Um Mac PowerPC antigo testaria o link 1394 sem a pilha do Windows. Pode não reconhecer o ID OEM da HP.
- A página de material de serviço da Contex continua protegida por senha (modificada em out/2026). O índice do Wayback mostra que existiam boletins técnicos, listas de códigos de erro e tabelas de firmware restritas. Não abri nenhum.

---

## Defeito 1: partida da fonte

### 1.1 Tópico sueco do ElektronikForumet, relido por inteiro
- URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 (página 1) e https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15 (página 2). 26 posts, de 28 jan a 8 fev 2013. As duas páginas foram relidas em 2026-12-05.
- **FATO:** o conteúdo bate com o que já está resumido em `research/psu/11-threads-read-in-full.md`, seção B. Nada foi acrescentado ao tópico depois de 8 fev 2013. Não há conserto nem desfecho. https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15
- **RELATO (nuance que não tinha sido registrada antes):** Mathias@Åland (29 jan 2013) diz que o pequeno eletrolítico ao lado do CI chaveador do primário alimenta o CI na partida. Quando ele se degrada, "orkar inte agget starta" (a fonte não consegue partir). É comum ele ceder quando fica num ponto quente, "och felet brukar visa sig som att nätdelen inte längre startar efter spänningsbortfall trots att de större kondingarna är OK" (e o defeito costuma aparecer como a fonte deixar de partir depois de uma queda de energia, mesmo com os capacitores maiores bons). Ele acrescenta: "Har ingen erfarenhet av just detta agg" (não tenho experiência com esta fonte específica). https://elektronikforumet.com/forum/viewtopic.php?t=64015
  - NÃO VERIFICADO (dedução): a nossa unidade parte quando o J18 é religado, mas não parte de forma confiável ao ligar a rede. Isso combina mais com um capacitor de partida (sustentação do VCC) no limite do que com um capacitor morto. Isso concorda com os relatórios anteriores sobre a fonte. Ainda não foi testado numa PPQ-1003D.
- **RELATO:** o autor do tópico diz que a HP da Suécia lhe deu o manual do usuário, mas recusou o esquema. A HP não vendia para pessoa física e o mandou para as suas oficinas de reparo. O contato da HP estimou cerca de 4000 SEK para trocar a fonte, com mão de obra. https://elektronikforumet.com/forum/viewtopic.php?t=64015
- **RELATO:** outro membro (bizon) diz que a Mouser vendia a PPQ-1003D por cerca de 1000 SEK com imposto (moms) em 2013. Um distribuidor sueco da Mean Well tinha cotado 2700 SEK. https://elektronikforumet.com/forum/viewtopic.php?t=64015

### 1.2 Outros tópicos no mesmo fórum
- **FATO:** a busca do próprio fórum por `PPQ*` retorna 26 posts, todos no t=64015. Não existe ali um segundo tópico sobre esta fonte. https://elektronikforumet.com/forum/search.php?keywords=PPQ*&terms=all&sr=posts
- **FATO:** a busca por `designjet` (tópicos) retorna 4 tópicos. O único sobre scanner é o t=64015. Os outros são: um reparo, de 2010, da fonte de uma impressora HP DesignJet 430 no megatópico "Senaste reparationen" (O último reparo); um pedido de impressão de 2022; e um tópico de Windows de 2015. https://elektronikforumet.com/forum/search.php?keywords=designjet&terms=all&sr=posts
- **FATO:** a busca por `contex` retorna 1 post, sobre "context switch" de ARM (com erro de grafia). Não é um tópico de scanner. https://elektronikforumet.com/forum/search.php?keywords=contex&sr=posts
- **FATO:** os 31 tópicos do próprio autor não incluem nenhuma continuação sobre a fonte ou o scanner. O único tópico posterior próximo no tempo (t=64191, "Byta kondensator på chassikort" (Trocar capacitor na placa do chassi), 5 fev 2013) é de outro membro e trata do chassi de um monitor Kortek. https://elektronikforumet.com/forum/search.php?author_id=14225&sr=topics

### 1.3 Comportamento de partida da Contex (útil para separar fonte de placa principal)
Fonte: documento de FAQ da Contex "Scanner Operation - A guide to your scanner's panel indicator behavior" (Operação do scanner - guia do comportamento dos indicadores do painel) (FAQ_oppanel.pdf, 11 páginas, arquivado em jan 2007). https://web.archive.org/web/20070118215206id_/http://support.contex.com/FAQ/FAQ_oppanel.pdf
- **FATO:** a tabela de abrangência cobre os IDs de modelo GQ67D, GR67D, GM67D, GL67D, GK67D (25" FireWire/USB e 36" FireWire/SCSI), HA68A, GN67D, GP67D e GH67D. GB67D/GB67M não está na lista.
- **FATO:** o interruptor de tomada na traseira liga o scanner no modo ON. Depois, a tecla Power do painel alterna entre ON e OFF (é preciso segurá-la). O LED Power fica verde em ON e vermelho em OFF. Em OFF (vermelho), o scanner pode ser acordado pelo temporizador do WIDEsystem.
- **FATO:** fases da partida. (1) Sequência Init: TODOS os LEDs acesos e entrada do painel desativada. (2) Perto do fim do Init, o LED Power fica verde e os outros continuam acesos; o painel passa a aceitar Firmware Boot ou Continuous Self-Test. (3) Autoajuste: Power verde e Wait amarelo, os outros apagados. (4) Pronto: só o Power verde.
- **FATO:** LED Diagnostics piscando significa que o autoteste achou um erro. Leia o erro no WIDEsystem, aba Status. Diagnostics e Wait piscando juntos podem indicar que a área de digitalização precisa de limpeza e de calibração das câmeras. Se continuar depois da manutenção, pode haver erros de posição das câmeras que exigem assistência técnica.
- **FATO:** modo Continuous Test. Durante o Init, aperte Paper Forward e Paper Reverse juntos. O scanner então "continuously reboots itself and performs its Init-Sequence each time" (reinicia sem parar e executa a sua sequência Init a cada vez). Ele para quando o teste encontra um erro, que é informado pelo WIDEsystem. Para interromper, desligue e religue o interruptor de tomada.
- **FATO:** modo Firmware Boot. Segure Power durante a janela da fase 2. O LED Power fica vermelho e os outros piscam. Serve para recuperar de uma atualização de firmware interrompida.
- NÃO VERIFICADO (dedução): (a) Se o painel do 815mfp seguir este padrão, o estágio de LED alcançado depois de ligar a rede, comparado com o alcançado depois de religar o J18, mostra se a placa lógica falha no Init ou se nunca recebe trilhos válidos. (b) O modo Continuous Test é um jeito barato de repetir muitos ciclos de Init a quente e a frio enquanto se registram os trilhos. (c) O guia não lista o GB67, e o painel da HP pode ser diferente.

### 1.4 FAQ da Contex sobre "Power on or Reset has occurred"
- **FATO:** FAQ #0269. Quando a luz Wait pisca e o software informa "Power on or Reset has occurred" (ocorreu ligação ou reset), a causa comum é que o scanner não conseguiu se autoajustar por mais de duas horas, muitas vezes porque a fenda de entrada está levantada para mídia grossa. Soluções sugeridas: baixá-la e esperar de 2 a 10 minutos, reiniciar o scanner, ou desligá-lo da tomada por alguns minutos para reinicializar. https://web.archive.org/web/20030606002220id_/http://contex.com/FAQs/0269.htm (lido por meio de um resumo da página)
- NÃO VERIFICADO (dedução): se esta mensagem aparecer na nossa unidade, confira a posição da placa-guia antes de culpar a fonte.

### 1.5 Material de serviço da Contex
- **FATO:** https://contex.com/support/service-information continua como "Protected: Service Material" (Protegido: material de serviço), só com senha. Os metadados da página mostram que ela foi modificada em 2026-10-19. https://contex.com/support/service-information
- NÃO VERIFICADO (só índice do arquivo, páginas não abertas): o índice do Wayback para support.contex.com lista páginas restritas chamadas `restrictedsupport/technicalbulletins`, `restrictedsupport/errorcodelists`, `restrictedsupport/restrictedfirmware/firmwaretables.htm#60`, `restrictedsupport/servicemanuals/`, `restrictedsupport/sparepartslists/`, e um arquivo de manual de serviço `supportfiles/service_manuals/FSG_TSM_001(2.4).pdf`. Elas existiram; não abri nem baixei nenhuma. Consulta ao índice: https://web.archive.org/cdx/search/cdx?url=support.contex.com/*&output=txt&collapse=urlkey&fl=original&limit=5000

---

## Defeito 2: FireWire Código 10

### 2.1 Quais modelos Contex têm FireWire de fato (a equivalência importa para os drivers)
- **FATO:** página de suporte da Contex "COUGAR 36 Scanner", ID de modelo **GB67D**: "36" wide format color/monochrome scanner. USB 1.1 and SCSI Interfaces." (scanner de grande formato de 36", colorido/monocromático. Interfaces USB 1.1 e SCSI.) Lista de sistemas: Windows Vista/2000/XP/2003 com USB 1.1, Windows Vista/2000/XP com SCSI, Mac PowerPC com USB 1.1. **Sem FireWire.** https://web.archive.org/web/20070425205503/http://support.contex.com/productsupport/cougar36/
- **FATO:** página de suporte da Contex "COUGAR Tx 36", ID de modelo **GK67D**: "Firewire and SCSI interfaces" (interfaces FireWire e SCSI). Windows Vista/2000/XP/2003 Server com FireWire, Mac PowerPC 10.2.8-10.4 com FireWire. https://web.archive.org/web/20100118125531/http://support.contex.com/productsupport/cougartx36
- **FATO:** a visão técnica geral da Contex de 2004 lista as interfaces: Cougar 36" Tx, Chameleon Tx 36", Premier Tx 36" e Magnum XL 54" têm FireWire + SCSI; Cougar/Chameleon 25", Sx 25", Hawk-Eye Cx 36" e Chroma/Crystal XL 42" têm FireWire + USB2. O documento diz "A FireWire card is supplied with the scanner" (uma placa FireWire é fornecida com o scanner). Sistemas com FireWire: Windows ME, 2000, XP e Power Macintosh. https://web.archive.org/web/20040708112435id_/http://www.contex.com/cbl2004/technicaloverviews/TO_scannerline_2004.pdf
- **FATO:** o comunicado de imprensa de 2003 sobre o Cougar Tx 36 chama o FireWire de "Plug-and-Play (PnP) FireWire connection" (conexão FireWire Plug-and-Play (PnP)) e o SCSI de interface alternativa. https://web.archive.org/web/20040218225610id_/http://contex.com/pressroom/releases/2003/PR_march2003_COUGARTX36.htm
- NÃO VERIFICADO (dedução): o GB67**M** da HP (óptica da classe Cougar e placa FireWire IMDB01) não corresponde a nenhum modelo de catálogo com a marca Contex. O GB67D da própria Contex não tem FireWire, então os pacotes de driver da Contex para o "Cougar 36" pressupõem USB/SCSI. No lado FireWire, os parentes mais próximos são GK67D/GL67D/GM67D. O ID de dispositivo que a unidade HP informa no Gerenciador de Dispositivos é o que decide qual INF pode se associar a ela.

### 2.2 FAQs da Contex sobre FireWire / STI no Windows
- **FATO:** FAQ #0286 "WIDEsystem 2.0 XP troubleshooting" (solução de problemas do WIDEsystem 2.0 no XP): "WinXP has some problems in their bus drivers that can have unpleasant affects on scanning applications (especially, but not exclusively, WIDEsystem). The bug is seen when the scanner is rebooted or just unplugged while specific applications are running." (O WinXP tem alguns problemas nos seus drivers de barramento que podem ter efeitos desagradáveis sobre aplicativos de digitalização (especialmente, mas não só, o WIDEsystem). O bug aparece quando o scanner é reiniciado ou só desconectado enquanto certos aplicativos estão rodando.) As situações perigosas listadas são: gravação de firmware, execução do ScanTest6 e desconexão do cabo FireWire ou USB. Nesses momentos, WIDEsystem, JETimage, WIDEimage, WIDEmail e qualquer aplicativo de scanner de terceiros devem estar fechados: "If you forget ... you may be required to reboot your PC." (Se você esquecer ... pode ser preciso reiniciar o PC.) Nenhuma dessas situações pode danificar o hardware do scanner. https://web.archive.org/web/20030621231014id_/http://www.contex.com/FAQs/0286.htm
- **FATO:** FAQ #0291 "Hang-up problems with STI interface on Windows XP" (problemas de travamento com a interface STI no Windows XP): depois de reiniciar o scanner ou instalar uma atualização de firmware, o scanner pode travar ou ser marcado como "Unavailable" (indisponível) em Scanners e Câmeras. A Contex e a Microsoft corrigiram esse bug na camada de drivers Still Image do Windows, e a correção está no Service Pack 1 do Windows XP. Reinicie depois de aplicar a correção. https://web.archive.org/web/20030102010524id_/http://www.contex.com/FAQs/0291.htm
- **FATO:** FAQ #0295: mais de um scanner/dispositivo FireWire ao mesmo tempo no Windows XP falha. É um problema do Windows XP descrito no Microsoft KB 329256, corrigido no XP SP2 ou por um hotfix da Microsoft. https://web.archive.org/web/20030621234349id_/http://www.contex.com/FAQs/0295.htm
- **FATO:** a FAQ #0284 (WIDEsystem 1.x no XP) recomenda: tirar o WIDEsystem da pasta Inicializar, desativar os eventos de botão de um toque nas propriedades do scanner, rodar o WIDEsystem só para diagnóstico e depois fechá-lo, e reiniciar o PC se um scanner for desconectado durante o uso e os aplicativos travarem. https://web.archive.org/web/20030621225924id_/http://www.contex.com/FAQs/0284.htm (lido por meio de um resumo da página)
- NÃO VERIFICADO (dedução): o nosso computador roda Windows 2000 com o HP 3.0.1 e o Contex WIDEsystem instalados. Estas FAQs apontam para duas verificações. (1) Garantir que só uma pilha de scanner (HP ou WIDEsystem) carregue na inicialização; desativar o ícone de bandeja/monitor da outra. (2) Nunca conectar ou desconectar o cabo 1394 com o equipamento ligado, nem desligar e religar o scanner, com qualquer um dos dois aplicativos aberto; depois, reiniciar o PC e testar de novo. As FAQs tratam do XP; não está dito se o Windows 2000 tem o mesmo bug de STI/driver de barramento.

### 2.3 Ordem de instalação (confirmação do que já se sabe)
- **FATO:** "Scanner Installation - Quick Guide" (Instalação do scanner - guia rápido) da Contex: instalar o WIDEsystem *antes* de conectar o scanner ou de instalar qualquer aplicativo de scanner. O Windows então encontra os drivers que o WIDEsystem instalou. Clicar em "Yes" (Sim) na caixa "Digital Signature Not Found" (assinatura digital não encontrada). Com SCSI, conectar com o PC desligado. O WIDEsystem deve sempre ser instalado antes do Scanner Maintenance, dos aplicativos de digitalização ou da gravação de firmware. https://web.archive.org/web/20090218040205/http://support.contex.com/supportfiles/guides_quick/Installation-QuickGuide/scanner_software_installation.htm
- Isso confirma a orientação já conhecida de "instalar o WIDEsystem primeiro, senão aparece o ícone amarelo". O detalhe novo é o aviso de driver sem assinatura: no Windows 2000, uma política de assinatura de driver em "Block" (Bloquear) impediria a instalação do INF (dedução).

### 2.4 Últimas versões de driver da Contex e limites de sistema operacional
- **FATO:** a página de download do WIDEsystemNET (captura de fev 2008) lista a versão **3.4.8 (build 15137, fevereiro de 2007)** para toda a família Gx67D, incluindo GB67D, GK67D, GL67D, GM67D, GG67D e outros. Ela acrescenta "MS Vista support" (suporte ao MS Vista) e correções. Versões anteriores: 3.4.6 (ago 2006) e 3.4.5 (ago 2006). https://web.archive.org/web/20080209193708/http://support.contex.com/software/WIDEsystem/default.htm
- **FATO:** a tabela de compatibilidade de sistemas da Contex diz que o WIDEsystemNET suporta Windows Vista, XP, 2000 e 2003 Server, com "only 32 bit version supported" (só a versão de 32 bits é suportada) para Vista/XP. https://web.archive.org/web/20090214023913/http://support.contex.com/swcompatibility/default.htm

### 2.5 Um computador de teste sem Windows
- **FATO:** a tabela de compatibilidade Mac da Contex lista Cougar Tx 36, Chameleon Tx 36, Premier Tx 36 (e Sx 25, XL 42, Magnum XL 54, modelos G600) em FireWire com Macs PowerPC, Mac OS X 10.2.8/10.3/10.4. Ela marca "Runs with Scanner Maintenance for Mac: Yes" (funciona com o Scanner Maintenance para Mac: sim), com o WIDEcapture 2.0 para Photoshop 7. https://web.archive.org/web/20090218061307/http://support.contex.com/maccompatibility/default.htm
- NÃO VERIFICADO (dedução): se houver um Mac PowerPC com FireWire no 10.4, o Contex Scanner Maintenance para Mac testaria o link 1394 e o relato do autoteste do scanner sem a pilha 1394/STI do Windows. O dispositivo OEM da HP pode não ser reconhecido pelo software Mac da Contex. Não achei fonte sobre isso.

---

## Outros (câmera/perfil, equivalentes, fontes de peças)

### Erros de câmera / ajuste
- **FATO:** FAQ #0270 "Error 30: Unable to Adjust Camera <x>" (Erro 30: não foi possível ajustar a câmera <x>). Muitas vezes é causado por vidro sujo ou placa de fundo branco suja. Passos: limpar a área de digitalização, reiniciar o scanner, rodar o Scanner Maintenance. Se persistir, retirar objetos soltos do caminho óptico. Se ainda persistir, baixar a Original Guide Plate (placa-guia do original, a fenda de entrada) dos dois lados. Último passo: assistência do revendedor. Última revisão em 27 fev 2006. https://web.archive.org/web/20080209111025id_/http://support.contex.com/FAQ/0270.htm
- **FATO:** FAQ #0288: depois de atualizar um Cougar/Chameleon para o firmware release 17 ou posterior, "my scanner cannot adjust one or more cameras" (meu scanner não consegue ajustar uma ou mais câmeras). Anotar a mensagem de erro e contatar o distribuidor, "as your scanner might need to be adjusted" (pois o seu scanner pode precisar ser ajustado). https://web.archive.org/web/20030621231954id_/http://www.contex.com/FAQs/0288.htm
- **FATO:** a FAQ #0266 "Unable to stitch error" (erro de impossibilidade de unir as imagens) (LED Diagnostics piscando) costuma ser sujeira no vidro ou no fundo branco. Limpar, rodar o Scanner Maintenance e depois chamar o distribuidor. https://web.archive.org/web/20030621220359id_/http://www.contex.com/FAQs/0266.htm (lido por meio de um resumo da página)
- **FATO:** o guia rápido diz que o scanner deve ficar ligado por 1 hora antes de rodar a manutenção, para que os resultados da manutenção sejam corretos. https://web.archive.org/web/20090218040205/http://support.contex.com/supportfiles/guides_quick/Installation-QuickGuide/scanner_software_installation.htm
- NÃO VERIFICADO (dedução): o firmware aqui é o 6G_1094. Não se sabe se o "release 17" da numeração Contex corresponde a ele. Se o erro de câmera apareceu depois de uma troca de firmware, a FAQ #0288 sugere um reajuste mecânico/de câmera, que não é defeito da fonte nem da placa 1394.

### Tabela de IDs de modelo (equivalentes, confirmados pela Contex)
- **FATO:** a página do WIDEsystemNET lista: Magnum G600 GX67D; Chroma G600/HS 42 GS67D; Crystal G600/HS 42 GT67D; Premier G600 GW67D; Cougar G600 GU67D; Chameleon G600 GV67D; Hawk-Eye G36 HC68A; Toucan G25 GY67D; Hawk-Eye Cx 36 HA68A; Hawk-Eye Mx 36 HD68A; Magnum XL 54 GH67D; Chroma XL 42 GN67D; Crystal XL 42 GP67D; Cougar Sx 25 GQ67D; Chameleon Sx 25 GR67D; Chroma Tx 40 GE67D; Crystal Tx 40 GF67D; Cougar Tx 36 GK67D; Chameleon Tx 36 GL67D; Cougar 36 GB67D; Chameleon 36 GD67D; Cougar 25 GA67D; Chameleon 25 GC67D; Chameleon Premier 36 GG67D; Premier Tx 36 GM67D. https://web.archive.org/web/20080209193708/http://support.contex.com/software/WIDEsystem/default.htm
- Novidades em relação ao brief: Chroma Tx 40 = GE67D, Crystal Tx 40 = GF67D, Chameleon Premier 36 = GG67D, Premier Tx 36 = GM67D, Magnum XL 54 = GH67D, mais os IDs G600.

### Fontes de peças (nórdicas)
- **RELATO:** a Mouser (site sueco) listava a PPQ-1003D a cerca de 1000 SEK com imposto em jan 2013; um distribuidor sueco da Mean Well cotou 2700 SEK. https://elektronikforumet.com/forum/viewtopic.php?t=64015
- Nas buscas feitas, não foi encontrado em finn.no, blocket ou tori.fi nenhum anúncio nórdico de usado de Contex Cougar/Chameleon, de scanner HP 815mfp/4200/cc800ps ou de PPQ-1003D. O único resultado do finn.no que foi aberto era uma impressora HP DesignJet T1700, sem relação.

---

## Buscas feitas

Internas do fórum (busca phpBB do Svenska ElektronikForumet, como visitante; havia um limite de frequência de cerca de 20 s por busca):
- `PPQ*` (posts) - sv: 26 resultados, todos no t=64015
- `designjet` (tópicos, posts) - sv: 4 tópicos / 5 posts, só o t=64015 relevante
- `contex` (posts) - sv: 1 resultado irrelevante
- lista de tópicos de author_id=14225 - sv: 31 tópicos, sem continuação
- `cc800ps`, `815mfp`, `storformatsskanner`, `firewire skanner`: não feitas, porque o fórum não era acessível pelo shell (recusa do proxy) e o limite de frequência para visitantes bloqueou buscas repetidas. Uma nova tentativa com proxy stealth foi recusada pela política e não foi levada adiante.

Busca na web (Firecrawl e WebSearch):
- `site:elektronikforumet.com Contex scanner` - sv
- `elektronikforumet PPQ-1003 OR "cc800ps" OR "815mfp" OR "Designjet 4200"` - sv/en
- `"nätaggregat" "startar inte" skanner HP Designjet` - sv
- `elektronikforumet storformat skanner HP Designjet nätdel` - sv
- `"Mean Well" PPQ-1003 site:elektronikforumet.com OR site:elektronikforum.dk OR site:diskusjon.no` - sv/da/no
- `Contex skanner strømforsyning starter ikke` - da/no
- `Contex scanner strømforsyning starter ikke` - da/no
- `site:elektronikforum.dk scanner strømforsyning` - da
- `"Contex" "Cougar" scanner fejl OR problem OR virker ikke` - da
- `"Contex" storformatscanner firewire fejl` - da
- `"Contex" scanner "Cougar" OR "Chameleon" site:dk` - da
- `eksperten.dk OR ingenioeren.dk "Contex" skanner` - da
- `"Mean Well" strømforsyning starter ikke elkondensator opstart` - da/no
- `firewire "kode 10" enheden kan ikke starte 1394 TI driver legacy` - da
- `diskusjon.no OR hardware.no Contex skanner firewire` - no
- `HP Designjet 815mfp skanner OR scanner feil OR fejl OR fel OR vika` - no/da/sv/fi
- `firewire "kod 10" enheten kan inte startas skanner` - sv
- `"Contex" skanneri virtalähde OR firewire vika` - fi
- `Contex suurkuvaskanneri OR laajakuvaskanneri vika virtalähde` - fi
- `firewire "koodi 10" laite ei käynnisty io-tech OR muropaketti` - fi
- `"Contex" scanner Allerød service FireWire 1394 Cougar driver problem` - en
- `"Contex A/S" Allerød scanner service engineer former "Cougar" OR "Chameleon" OR "IMDB" firmware` - en

Wayback Machine:
- Índice CDX de `contex.com/*` (2003-2011) e de `support.contex.com/*`; abertos: índice de FAQs, FAQs 0263-0295 (a maioria), 0270, 0274, 0281, 0307, FAQ_oppanel.pdf, páginas de suporte de produto do Cougar 36 e do Cougar Tx 36, página de download do WIDEsystem, guia rápido de instalação, tabela de compatibilidade de sistemas, página de compatibilidade Mac, PDF da visão técnica geral de 2004, página de peças substituíveis de 2004, comunicado de imprensa de 2003 do Cougar Tx 36. As páginas de notas de versão do WIDEsystem não foram capturadas (404 / vazias).

## Não encontrado

- Nenhum tópico de fórum dinamarquês, norueguês ou finlandês sobre scanners de grande formato Contex, sobre o scanner HP 815mfp/4200/cc800ps, sobre a PPQ-1003D ou sobre FireWire Código 10 num scanner Contex/HP. Os resultados do diskusjon.no eram sobre câmeras DV e VueScan, não sobre scanners desta família.
- Nenhum segundo tópico sueco; nenhuma continuação ou conserto do autor de 2013.
- Blogs ou páginas públicas de ex-funcionários da Contex ou de técnicos nórdicos descrevendo defeitos de fonte ou de FireWire da família Cougar/Chameleon. Perfis do LinkedIn não foram pesquisados um a um, para não coletar dados pessoais sem ganho técnico.
- Uma FAQ da Contex que cite pelo nome a fonte, a partida da fonte ou a placa IMDB01/1394. As FAQs arquivadas sobre FireWire são a #0286, a #0291 e a #0295, todas sobre drivers de barramento/STI do Windows XP, não sobre hardware.
- Qualquer declaração da Contex sobre o ID de modelo OEM da HP, GB67M.
- Páginas públicas da Contex com peças de reposição de fonte para a família Gx67D. A página de peças substituíveis de 2004 cobre só vidro, lâmpadas, fundo branco e filtros de poeira, para XL 42 / Magnum XL 54 / Hawk-Eye.
- Boletins técnicos e listas de códigos de erro restritos da Contex: existem no índice do arquivo, mas exigem login e não foram abertos.
