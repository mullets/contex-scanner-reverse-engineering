English version: [01-portugues.en.md](01-portugues.en.md)

## Resumo (pt-BR)

- **Não achei nenhum relato em português** (Brasil ou Portugal) sobre nenhum dos dois defeitos (fonte que não parte; FireWire Código 10 / "scanner não encontrado") em nenhum dos nomes (815mfp, Scanner 4200, cc800ps, Contex Cougar/Chameleon, Vidar Atlas). Clube do Hardware, Adrenaline, Zwame, Reclame Aqui e as buscas no YouTube não trouxeram nada específico.
- **Achado novo e forte (documento HP, em inglês, mas publicado no site HP Brasil):** a mensagem "scanner not found" acontece **só com o software 3.0.1**, que é a versão instalada aqui. Ela aparece quando a lâmpada desliga pelo agendamento com o JetImage aberto. A HP manda fechar o JetImage antes de deixar a máquina sozinha ou voltar a um CD de recuperação anterior ao 3.0.1. FATO.
- **Achado novo (PDF HP de reprodução de cor, família cc800ps/815mfp/4200):** quando aparece "No scanner was found", não precisa reiniciar a tela de toque: basta desconectar e reconectar o cabo FireWire na tela de toque e apertar Rescan (Setup → Scan Options → Scanner → Rescan Bus). FATO.
- O manual da cc800ps **em português** (2003) manda verificar o "**cabo USB** entre o scanner e a tela de toque". O texto é FATO. O que ele quer dizer é dedução: erro de tradução ou interface diferente na cc800ps original. Não usar como guia para a 815mfp.
- **A Mean Well PPQ-1003D saiu de linha:** um distribuidor autorizado europeu diz "este produto não é mais vendido" (FATO). No Brasil, a distribuidora oficial Mean Well é a LRI (FATO), mas a busca por PPQ-1003 na loja deles não achou nada, e a busca pareceu falhar também para outro modelo, então o resultado é inconclusivo.
- **Contex no Brasil:** a AKAD foi a representante da Contex (artigo de 2011 arquivado, FATO). O site atual da AKAD não mostra mais Contex (dedução). A Scansystem vende a linha Contex atual (FATO). Em Portugal, a InterMédia (Coimbra) vende Contex atual (FATO). Nenhuma delas anuncia conserto de modelos antigos.
- **Peças no Brasil:** o Mercado Livre bloqueou a leitura automática. Pelos trechos de busca, só aparecem peças do lado da **impressora** 815/800 (painel, fonte da DesignJet 500/800, correias), nenhuma Q1278-60072, Q1278-60015 ou PPQ-1003D (NÃO VERIFICADO). Não achei nada no OLX nem no Reclame Aqui.
- **Assistências em SP:** a Intercompnet (Campo Belo) aparece na busca com "recuperação de fonte interna" em scanner HP, mas a página dá 404 hoje (NÃO VERIFICADO). Nenhuma assistência brasileira cita 815mfp, 4200 ou Contex pelo nome.
- A Loja do Plotter (BR) registra para a 815mfp: lançamento em maio/2003, descontinuação em maio/2006, fim do suporte HP em maio/2011 (FATO).

---

## Defeito 1: partida da fonte

Nada em português acrescenta ao conhecimento sobre o circuito que já está no brief.

- **NÃO ENCONTRADO:** nenhum fórum, vídeo ou anúncio em português (BR/PT) que trate da PPQ-1003D / PPQ-1003-R4, do FAN4803 desta fonte, ou de um scanner 815mfp/4200/cc800ps que não liga. As buscas estão listadas abaixo.
- **FATO.** A Mean Well PPQ-1003D não é mais vendida. Um distribuidor autorizado Mean Well (JDC, Eslováquia) diz: "Tento produkt sa už nepredáva" ("este produto não é mais vendido"); especificações 3,3 V 0–15 A, 5 V 2–15 A, 12 V 0,2–3 A, 24 V 0–1 A, 178×108×38 mm. https://www.meanwell.sk/napajacie-zdroje/open-frame/open-frame-standard/ppq-100/show/ppq-1003d-open-frame
- **NÃO VERIFICADO (só trecho de busca).** A Mean Well Austrália lista a série PPQ-1003 como "Discontinued". https://www.meanwellaustralia.com.au/products/PPQ-1003
- **NÃO VERIFICADO (só trecho de busca).** Um vendedor dos EUA anuncia "Mean Well PPQ-1003-R4 / PPQ-1003A" como estoque novo. O trecho junta a marcação de placa R4 com a variante **A** (saída de −5 V), não com a variante D (24 V). Confira o conjunto de saídas antes de comprar qualquer coisa vendida como "PPQ-1003-R4". https://www.thebestpartinc.com/ppq-1003-r4.html
- **FATO.** O FAQ Mean Well da LRI no Brasil (tradução do FAQ oficial da Mean Well) diz que, no Brasil, o canal de venda original para RMA costuma ser a LRI, distribuidora oficial, ou a loja Mean Well Brasil. Não cita a PPQ. https://meanwell.lri.com.br/faq
- **FATO / inconclusivo.** A busca do site meanwellbrasil.com.br por "PPQ-1003" retornou "não encontramos o produto". Uma busca de controle por "RQ-125" retornou a mesma página, então a URL de busca pode não funcionar e isso não prova nada. https://meanwellbrasil.com.br/search?q=PPQ-1003

## Defeito 2: FireWire Código 10

Nenhum relato em português de Código 10 neste scanner. Os itens mais úteis são documentos HP em inglês, um deles servido pelo site da HP Brasil. Eles são novos em relação ao brief.

- **FATO.** Documento HP c00264132, "HP Designjet cc800ps, 815mfp and 4200 Scanner – Scanner not Found Message":
  - A mensagem aparece depois de longos períodos parado (principalmente de um dia para o outro) e "only occurs on systems running version 3.0.1 Software".
  - Causa: o software JetImage está aberto quando acontece o desligamento agendado da lâmpada.
  - Contorno: sair do JetImage antes de deixar a máquina sozinha. Se isso falhar, as únicas opções são um CD de recuperação anterior ao 3.0.1 ou reiniciar a tela de toque.
  - O mesmo texto está no site br-pt, com o aviso "não está disponível no idioma local".
  - É relevante porque o dono roda o software HP 3.0.1. O documento trata do PC de tela de toque da HP, não de um PC Windows 2000 de terceiros com WIDEsystem, então até onde ele vale aqui é dedução.
  - https://support.hp.com/br-pt/document/c00264132
- **FATO.** HP "Color Reproduction for the HP Large Format Color Copiers family: cc800ps, 815mfp, 5500mfp and 4200 scanner" (software DesignJet Scan 2.6.4 ou posterior):
  - "When you power back on the scanner after the maintenance process, or when the message 'No scanner was found' appears, it is not necessary to restart the Touch Screen. Just disconnect the FireWire cable of your Touch Screen, connect it again and then press the Rescan button."
  - A detecção pode ser conferida em Setup → Scan Options → Scanner → Rescan Bus.
  - http://h10032.www1.hp.com/ctg/Manual/c00218057.pdf
- **FATO.** Manual on-line da HP cc800ps em português (2003, "djcc-30.htm", espelhado pelo ManualsLib):
  - Seção "O problema é que nenhum scanner foi encontrado".
  - Passos: 1. verificar se o scanner está ligado; 2. "Verifique se está inserido corretamente o cabo USB entre o scanner e a tela de toque"; 3. apertar "Redigitalizar" (Rescan).
  - Ele diz **USB**, enquanto o documento de mensagens de erro da 815mfp em inglês diz FireWire. Se isso é erro de tradução ou se a cc800ps original usava outra ligação é **dedução**, não conferido.
  - https://www.manualslib.de/manual/1181874/Hp-Designjet-Copier-Cc800Ps.html?page=1058
- **NÃO VERIFICADO (só trecho de busca).** O documento HP c00014039 (mensagens de erro da 815mfp/4200) diz: "No scanner was found. Check that the scanner is powered on, and that the FireWire cable between the scanner and the touch screen is correctly connected at both ends. Then, press the Rescan button." O corpo da página veio vazio ao ser baixado. https://support.hp.com/lt-en/document/c00014039
- **NÃO VERIFICADO (só trecho de busca).** A página de códigos de erro da 815mfp da Wide Image Solutions lista "03008 JetImage Software RIP – Device not available. Scanner not found." https://wideimageprinters.com/pages/error-codes-designjet-815-mfp-42-a0-printer-q1279a
- **FATO (modelos Contex mais novos, contexto).** No pacote de drivers WIDEsystem, o driver de baixo nível é `ctx_scan_2000.dll` / `ScanWing.dll`. Os scanners conhecidos ficam gravados em `C:\ProgramData\Contex\WIDEsystem\Settings.ini`, que pode ser editado à mão, e a DLL não inicializa sem esse arquivo. Foi escrito sobre o IQ FLEX, então para a linha FireWire antiga isso é dedução. Pode ser útil quando o HP 3.0.1 e o WIDEsystem estão instalados juntos. https://github.com/MerlijnWajer/contex-scanning
- **NÃO VERIFICADO.** Tópicos do Clube do Hardware em que uma **controladora** IEEE 1394 on-board mostra Código 10 (Asus A8N-SLI, nForce 630M). É problema genérico de FireWire em PC, não do nó do scanner, e o corpo dos tópicos não carregou. https://www.clubedohardware.com.br/forums/topic/336396-problemadefeito-asus-a8n-sli/

## Outros (câmera/perfil, equivalentes, fornecedores de peças)

**Erro de câmera/perfil 30/40:** nada encontrado em português.

**Equivalentes:** nenhuma fonte em português acrescenta nomes de modelo além dos do brief.

**Canal Contex no Brasil e em Portugal**
- **FATO.** A AKAD (Brasil) ganhou o prêmio da Contex de 2010–2011 pelo maior crescimento de vendas entre os distribuidores dos BRIC. O presidente da Contex Americas chamou a AKAD de "representantes dos produtos e soluções Contex no Brasil". (Cópia arquivada, 10/10/2011.) https://web.archive.org/web/20251008105829/https://akad.com.br/blog/akad-recebe-premio-da-contex
- **Dedução.** A página inicial atual da AKAD lista impressoras, plotters de recorte e lasers, mas nenhum scanner Contex, e as URLs antigas do blog sobre Contex dão 404. https://akad.com.br/
- **FATO.** A Scansystem (Brasil) lista modelos Contex atuais (SD One+, IQ Quattro X, HD Ultra X, IQ Flex, Nextimage), sem citar serviço para modelos antigos. https://www.scansystem.com.br/app.smart_equipamentos%26s=Scanner%26t=Grande%2BFormato%26m=CONTEX
- **FATO.** A InterMédia Informática (Portugal) vende os Contex HD Ultra X 4250/4290 atuais (tabela de preços datada de 30/03/2026). https://intermedia.pt/scannerscontex.htm
- **FATO.** A Fast Scan (SP) lista manutenção só para scanners Kodak, Fujitsu, Avision, Panasonic, Microtek, Epson e de microfilme, não para Contex nem para grande formato HP. https://fastscan.com.br/manutencao-em-scanners-profissionais/

**Lado HP no Brasil**
- **FATO.** A Loja do Plotter (BR) dá estas datas para a 815mfp (Q1279A): lançada em maio de 2003, descontinuada em maio de 2006, suporte HP encerrado em maio de 2011. https://www.lojadoplotter.com.br/blog/2018/01/plotter-linha-hp-designjet-815mfp-descontinuado.html
- **NÃO VERIFICADO (só trecho de busca, página hoje dá 404).** A Intercompnet (Campo Belo, São Paulo, "desde 1996") tinha uma página "Assistência Técnica de Scanner HP" que listava "Recuperação de fonte interna", e uma página de plotter para HP fora de garantia. Nenhuma das duas cita a 815mfp ou a 4200. https://intercompnet.com.br/assistencia-tecnica-de-scanner-hp
- **NÃO VERIFICADO (trechos de busca; o Mercado Livre bloqueou a leitura automática com reCAPTCHA / bot_blocked).** Só aparecem peças do lado da impressora 815/800:
  - "Painel Para Dsj 500 / 800 /815 / 4200 * Usado*" https://www.mercadolivre.com.br/painel-para-dsj-500--800-815--4200---usado/up/MLBU1976651353
  - "Fonte Hp Dsj 500 / 800" https://www.mercadolivre.com.br/fonte-hp-dsj-500--800/up/MLBU1470331283
  - "Scanner Lâmpada Cis Hp T2300 T2500 T3500 815mfp T1200 (Usado)". O scanner da 815mfp é CCD com lâmpada fluorescente, então a 815mfp neste título provavelmente está errada (dedução). https://www.mercadolivre.com.br/scanner-lampada-cis-hp-t2300-t2500-t3500-815mfp-t1200/up/MLBU3188366809
  - Nenhum resultado para Q1278-60072, Q1278-60015, PPQ-1003D ou "fonte de scanner" Designjet.

**Fornecedores internacionais de peças (só para contexto, não em português)**
- **NÃO VERIFICADO (trechos de busca).** A LPS Computer vende uma fonte Q1278-60072 recondicionada sem exigir devolução da peça antiga, e uma placa FireWire Q1278-60015 recondicionada. https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply · https://www.lpscomputer.com/products/q1278-60015-designjet-815mfp-scanner-interface-board

## Buscas feitas

Idioma: pt = português (BR, salvo indicação), en = inglês. Ferramentas: busca Firecrawl, busca TinyFish, WebSearch, Reclame Aqui via Alexandria.

1. pt: `"PPQ-1003D" fonte`
2. en/qualquer: `"Q1278-60072"` (0 resultados)
3. pt: `"815mfp" scanner fórum`
4. pt: `scanner HP 815mfp não liga fonte` (WebSearch)
5. pt: `HP Designjet 815mfp scanner "código 10" firewire` (WebSearch)
6. pt: `scanner HP 4200 Designjet mercado livre` (WebSearch)
7. pt: `Contex Chameleon 36 scanner assistência técnica Brasil` (WebSearch)
8. pt: páginas de anúncios do Mercado Livre acessadas direto: `hp-815mfp`, `scanner-hp-designjet-4200`, `scanner-contex`, `fonte-scanner-hp-designjet` (bloqueadas por reCAPTCHA / bot_blocked)
9. pt: `site:mercadolivre.com.br scanner hp 815mfp OR "designjet 4200" OR "cc800ps"`
10. pt: `site:mercadolivre.com.br scanner contex`
11. en: `"Q1278A" OR "Q1278-60015" OR "Q1278-60072" scanner`
12. pt: `site:olx.com.br scanner contex OR "hp 4200" OR "815mfp" OR "scanner a0"`
13. pt: `firewire "código 10" "o dispositivo não pode ser iniciado" scanner`
14. pt: `site:clubedohardware.com.br firewire "código 10"`
15. pt: `plotter scanner "HP 815" OR "HP 4200" OR "cc800ps" assistência técnica São Paulo`
16. pt: `scanner HP 815mfp defeito fonte não liga` (TinyFish, BR)
17. pt: `scanner contex firewire não reconhece windows plotter`
18. pt: `"scanner 4200" OR "815mfp" OR "cc800ps" scanner conserto`
19. pt: `scanner grande formato Contex manutenção conserto São Paulo`
20. pt: `Contex scanner distribuidor Brasil Vidar`
21. pt-PT: `digitalizador Contex fonte avaria Portugal plotter scanner HP 815`
22. pt: `FAN4803 fonte não parte`
23. pt: `fonte Mean Well não liga sozinha só liga desconectando conector carga mínima fórum eletrônica`
24. pt: `HP Designjet 815mfp scanner youtube`
25. pt: `site:clubedohardware.com.br scanner plotter HP 815 OR "designjet 4200" OR contex`
26. pt: `site:asterisco.com.br OR site:labdegaragem.com OR site:forum.eletronicatotal.com.br fonte "PPQ" OR "Mean Well" não liga` (0 resultados)
27. qualquer: `"PPQ-1003"` (idioma pt; nenhum resultado em português)
28. pt: `PPQ-1003D Mean Well Brasil comprar`
29. en: `Mean Well PPQ-1003 discontinued EOL replacement quad output`
30. pt: Reclame Aqui `815mfp`, `scanner contex`, `scanner firewire` (0 reclamações em cada)
31. pt: `manutenção scanner de plotter HP Designjet scanner grande formato conserto placa fonte São Paulo`
32. pt: `assistência técnica plotter HP Designjet Rio de Janeiro scanner`
33. pt: `"Contex" scanner A0 usado vendo "Chameleon" OR "Cougar" OR "Magnum" OR "Crystal"`
34. pt: `"WIDEsystem" contex scanner instalação driver`
35. pt/en: `"cc800ps" OR "designjet 815" scanner erro "scanner não encontrado" OR "scanner not found"`
36. pt-PT: `site:zwame.pt OR site:forumpc.pt OR site:forum.zwame.pt scanner firewire contex OR plotter HP 815`
37. pt: `site:mercadolivre.com.br "4200" scanner designjet OR "815mfp" placa OR fonte`
38. pt: `scanner contex youtube conserto OR reparo OR manutenção "contex"` (só youtube.com)
39. pt: `site:mercadolivre.com.br "fonte de scanner" hp designjet` (0 resultados)
40. pt: `site:mercadolivre.com.br OR site:olx.com.br "q1278" OR "q1279a" OR "q1280a" OR "q1261a"`
41. pt: `"nenhum scanner foi encontrado" designjet OR firewire OR "tela sensível ao toque"`
42. pt: `HP Designjet 815mfp guia de referência do usuário scanner português pdf`
43. qualquer: `"TSB43AA82" OR "IMDB01" OR "SUCF01" OR "GB67M" scanner` (nenhum resultado em português)

## Não encontrado

- Nenhum tópico de fórum, vídeo, reclamação no Reclame Aqui ou classificado em português (BR ou PT) sobre a **fonte que não parte** na 815mfp / 4200 / cc800ps / Contex Cougar ou Chameleon / Vidar Atlas, nem sobre a PPQ-1003D / PPQ-1003-R4 / FAN4803 desta fonte.
- Nenhum relato em português de **FireWire Código 10** ou "scanner não encontrado" nestes scanners. O único texto em português é a página do manual da HP cc800ps citada acima.
- Nenhuma fonte em português sobre o **erro 30/40 de câmera/perfil de luz**.
- Nenhum vendedor brasileiro ou português de **Q1278-60072**, **Q1278-60015** ou **PPQ-1003D**. O Mercado Livre não pôde ser lido diretamente (bloqueio anti-robô), então anúncios visíveis só para um humano logado num navegador podem ter ficado de fora.
- Nenhuma assistência técnica brasileira ou portuguesa que cite a 815mfp, o Scanner 4200, a cc800ps ou os scanners FireWire Contex antigos como modelo atendido.
- Nada encontrado no Hardware.com.br, Adrenaline, Tecmundo, Asterisco, Laboratório de Garagem ou Eletrônica Total para estes termos.
