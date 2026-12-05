# Varredura em alemão (DE / AT / CH): Contex GB67M / HP Designjet 815mfp

English version: [03-alemao.en.md](03-alemao.en.md)

## Resumo (pt-BR)

- **Pouco material em alemão.** Não existe tópico em alemão sobre PPQ-1003D, Q1278-60072, Q1278-60015, a fonte do 815mfp/4200/cc800ps ou Código 10 em scanner Contex. mikrocontroller.net, Plotterforum, HP Druckerforum, Reparatur-Café, Computerbase e Hardwareluxx não deram nada específico.
- **Achado principal, do mesmo grupo de scanners (RELATO, administrator.de, 2020):** um Contex Chameleon Tx 36 FireWire, ligado num PC com XP SP3 e placa IEEE 1394 Digitus. A placa aparece sem erro no Gerenciador, o WIDEsystem está instalado, mas o WIDEsystem só oferece "SCSI/USB-Bus(se) durchsuchen" (procurar barramentos SCSI/USB), sem FireWire. O "Adicionar scanner" do Windows só lista LPT/COM. O dono testou o driver alternativo ubCore32, trocou o cabo e testou as 2 portas do scanner e as 2 da placa: nada funcionou. Ficou sem solução. Em 2021 outro usuário relata que o scanner "é reconhecido por um instante e depois some, alternando sem parar". Isso combina com conector ou placa FireWire intermitente (dedução).
- **Peça de reposição barata (FATO, eBay.de):** placa Mean Well PPQ-1003-R4, marcada "Q1277-60090", retirada de um HP DesignJet 820mfp que funcionava antes de ser desmontado, por C$63 (cerca de €41) mais C$14,95 de frete, vinda do Canadá. O anúncio tem 8 fotos e serve para comparar capacitores e conferir a variante de saída (12 V/24 V) antes de comprar.
- **CI controlador (FATO, eBay.de):** lote de 5 FAN4803CP2 DIP-8 por cerca de €13,90, com frete grátis de Shenzhen. Há risco de peça falsificada (dedução).
- **Código 10, correção genérica (FATO, Deskmodder Wiki):** apagar os valores UpperFilters/LowerFilters da classe do dispositivo. A página dá os GUIDs "IEEE 1394-Host-Controller" {6BDD1FC1-810F-11D0-BEC7-08002BE2092F} e "Kamera und Scanner" {6BDD1FC6-810F-11D0-BEC7-08002BE2092F}. Com o pacote HP 3.0.1 e o WIDEsystem instalados juntos, um filtro deixado por um deles pode impedir o dispositivo de iniciar (dedução). Primeiro exporte a chave e veja o que tem nela; não apague às cegas.
- **Não há driver alternativo (FATO):** o VueScan não lista a Contex entre seus 42 fabricantes, e a lista de scanners HP dele não tem nenhum DesignJet. Não há saída por software de terceiros.
- **Sequência de reconexão da Contex (FATO, guia do operador G600, que é do mesmo grupo de scanners mas outra geração):** se aparecer "Unknown device", tirar o cabo FireWire, tirar o scanner da tomada, desligar o PC, esperar alguns minutos, reconectar, religar o PC e só então ligar o scanner. O guia diz também que a placa FireWire vinha junto com o scanner.
- **Fotos não vistas de novo:** as fotos do tópico alemão "Mean Well SNT" (com 2SK2850, já citado no repo) continuam sem ser vistas, porque o proxy bloqueou. O tópico "Mik-Forum" citado pelo autor não foi achado.

---

Escopo: fóruns, lojas e serviços de conserto em alemão. Rótulos: **FATO** = lido na página; **RELATO** = caso de fórum lido na página; **NÃO VERIFICADO** = só trecho de busca / cartão de busca do eBay, ou dedução minha (marcada "dedução").

Resultado geral: a cobertura em alemão desta família de scanners e da PPQ-1003 é muito pequena. O único tópico em alemão sobre a mesma família trata da detecção FireWire (Defeito 2). Nada em alemão trata diretamente do defeito de partida da fonte.

## Defeito 1: partida da fonte

1. **FATO**: Anúncio no eBay.de "Mean Well PPQ-1003-R4 100W AC-DC Switching Power Supply PCB for DesignJet 820mfp". As especificações do item dão o MPN "PPQ-1003-R4 (also designated Q1277-60090)". A placa foi "Removed from an HP DesignJet 820mfp that was working before disassembly". Estado: usada, "light oxidation on some solder joints". Preço C$63 (cerca de €40,89), frete C$14,95 de Saint-Georges, Canadá. O anúncio tem 8 fotos, última atualização em 27 nov. 2026. https://www.ebay.de/itm/117440058035
   - Relevância (dedução): o repo já conhece a equivalência com Q1277-60090 (research/psu/11). O que é novo é uma unidade usada barata, à venda agora, com fotos da placa. Antes de comprar, confirme pelas fotos ou pela etiqueta qual é a variante de saída (12 V/24 V).
2. **NÃO VERIFICADO** (só cartão de busca do eBay.de, anúncio não aberto): "MEAN WELL PPQ-1003N-R1", nova (outra), vendedor particular na Polônia, €45,00. O "N" marca o redesenho pós-2012 (research/psu/01). A variante de saída é desconhecida. Consulta "PPQ-1003" no eBay.de pela busca estruturada ebay-de; não há URL estável além do item 307273258817.
3. **FATO**: Anúncio no eBay.de "5 PCS NEW Power management chip FAN4803CP2 FAN4803-CP2 [DIP-8]", cerca de €13,90 (£11,59), frete grátis de Shenzhen, mais de 10 disponíveis. https://www.ebay.de/itm/197349927281
   - Dedução: uma fonte para o CI controlador, se um dia for preciso trocar o controlador. O risco de falsificação é alto para peças Fairchild obsoletas vendidas por esse tipo de vendedor.
4. **RELATO** (já no repo, relido para completar): electronicwerkstatt.de "Mean Well SNT – keine Ausgangsspannung" (fonte chaveada Mean Well – sem tensão de saída). O moderador acrescenta que unidades novas desse tipo (não nomeado) custam "gerade mal 25€" (apenas 25 €). O autor diz que também recebeu dicas "im Mik-Forum" (no Mik-Forum, mikrocontroller.net). Não achei esse tópico do mikrocontroller.net. As três miniaturas (mw1/mw2/mw3) não puderam ser baixadas (proxy 403), então o modelo continua não identificado. https://forum.electronicwerkstatt.de/phpBB/topic134860_f23_bxtopic_timexDESC_by1_bz0_bs0.html
5. **RELATO** (genérico, fraco): num tópico do mikrocontroller.net sobre carga mínima de fontes industriais, um usuário diz "Die Meanwell gehen bei Überlast in den Hiccup" (as Mean Well entram em hiccup na sobrecarga) e que muitas não precisam de carga mínima. É genérico e não cobre o mínimo especificado de 2 A no 5 V da PPQ-1003. https://www.mikrocontroller.net/topic/418018
6. **RELATO** (genérico, não Mean Well): uma fonte chaveada num minifrigobar "schwingt nur manchmal an" (só às vezes parte) depois de muitos ciclos de liga/desliga. As sugestões foram corrente de partida fraca ou eletrolíticos envelhecidos pelo calor, e trocar os eletrolíticos não resolveu. Lido por meio de um resumo da página. https://www.mikrocontroller.net/topic/300894

Nada encontrado em alemão sobre: o sintoma de reconectar o J18, o 3,3 V do mag-amp baixo, o comportamento da trava de OVP com BT169/TL431, ou qualquer conserto da fonte do 815mfp/4200/cc800ps.

## Defeito 2: FireWire Código 10

1. **RELATO** (mesma família de scanners, o principal achado em alemão): administrator.de, 2020-01-29, "Win XP, SP3, Firewire wird nicht bereitgestellt" (Win XP, SP3, FireWire não é disponibilizado). https://administrator.de/forum/win-xp-sp3-firewire-wird-nicht-bereitgestellt-540725.html
   - Configuração: Contex Chameleon TX36 com FireWire, comprado usado (funcionava no vendedor, no PC do vendedor, que não foi vendido junto). O comprador usou WinXP 32 bits SP3 com uma placa PCI IEEE 1394 Digitus. O autor diz que o software Contex mais novo não funciona mais com o firmware do scanner antigo.
   - Sintoma: a placa 1394 aparece no Gerenciador de Dispositivos sem erro. Driver do scanner e WIDEsystem foram instalados. O WIDEsystem só oferece "SCSI/USB-Bus(se) durchsuchen" (procurar barramentos SCSI/USB), embora o manual mostre "SCSI/USB/Firewire-Bus(se) durchsuchen" (procurar barramentos SCSI/USB/FireWire). "Scanner und Kameras hinzufügen" (adicionar scanners e câmeras) só oferece portas LPT/COM.
   - Tentativas: o patch FireWire do XP SP2 (não instalou no SP3); drivers 1394 alternativos como o "ubCore32"; troca do cabo FW; as duas portas FW do scanner e as duas da placa. Sem resultado.
   - Respostas: um usuário sugere que o software pode exigir uma placa 1394 específica. Outro passa o link de uma "Firewire (IEEE 1394) Controller Board" na thelargeformatstore. O autor diz que a documentação não cita nenhuma placa específica. Nenhuma solução foi postada.
   - Complemento de 2021-11-26 por outro usuário: o scanner "wird kurzzeitig erkannt und dann wieder nicht und das wechselt ständig" (é reconhecido por um instante, depois não, alternando sem parar).
   - Relevância (dedução): é um segundo caso, independente, em que o lado do PC parece saudável mas o dispositivo 1394 da Contex nunca sobe direito. O detalhe "falta a opção FireWire no WIDEsystem" sugere conferir se a versão instalada do WIDEsystem inclui suporte 1394 para esta geração de firmware. O caso intermitente combina com um nó 1394 marginal no lado do scanner (placa IMDB01, conector ou trilho de alimentação), o que é coerente com os relatos de conector frágil e de fonte ruim que já estão no repo.
2. **NÃO VERIFICADO** (não se diz em que scanner serve): a placa do link naquele tópico é "IEEE 1394 Controller Board (Fire Wire)", Paradigm Imaging Group / The Large Format Store, US$874,95, "should be installed by a trained technician". Esse texto aponta para uma placa interna do scanner, não para uma placa de PC (dedução). https://www.thelargeformatstore.com/ieee-1394-controller-board-fire-wire/
3. **FATO** (correção genérica de Windows, em alemão): Deskmodder Wiki "Code 10 Fehlermeldung Dieses Gerät kann nicht gestartet werden" (mensagem de erro Código 10: este dispositivo não pode ser iniciado). Em HKLM\SYSTEM\CurrentControlSet\Control\Class\{GUID}, apagar UpperFilters e LowerFilters e reiniciar. A página lista "IEEE 1394-Host-Controller: 6BDD1FC1-810F-11D0-BEC7-08002BE2092F" e "Kamera und Scanner: 6BDD1FC6-810F-11D0-BEC7-08002BE2092F". https://www.deskmodder.de/wiki/index.php/Code_10_Fehlermeldung_Dieses_Ger%C3%A4t_kann_nicht_gestartet_werden
   - Dedução: a máquina tem o HP Scanner Software 3.0.1 e o Contex WIDEsystem instalados juntos. Um driver de filtro registrado por um deles na classe Imagem ("Kamera und Scanner") poderia fazer o dispositivo do outro falhar com Código 10. Exporte a chave e examine-a primeiro. Apague um filtro só se ele citar um driver do pacote que você não está usando.
4. **FATO**: Guia do operador Contex para os scanners de 6ª geração (tipo G600), GU67D/GV67D 36". O nome do arquivo termina em "-Ge", mas o texto está em inglês. Ele diz "A FireWire card is supplied with the scanner." Em "Unknown device is found": verificar se a porta FireWire está habilitada e se o WIDEsystem foi instalado **antes** de conectar. Se o dispositivo ainda não for detectado: "disconnect the FireWire cable, unplug the power to your scanner and turn off the computer. Wait a few minutes, reconnect the scanner, restart the PC and turn on the scanner." https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
   - Coincide em grande parte com as orientações da Contex que já estão no repo. A ordem específica de desligar e reconectar é o detalhe a mais.
5. **FATO**: A página alemã de scanners suportados do VueScan lista 42 fabricantes, e a Contex não está entre eles. https://www.hamrick.com/de/vuescan/supported-scanners.html. A lista de drivers HP do VueScan não tem nenhum scanner DesignJet. https://www.hamrick.com/de/vuescan/hp.html
   - Dedução: não há caminho por driver de terceiros que contorne a pilha de drivers 1394 da Contex/HP.

## Outros (câmera/perfil, equivalentes, fornecedores de peças)

- Erro 30/40 de câmera/perfil de luz: nada encontrado em alemão ("Lichtprofil", "Kamerafehler", "Fehler 40" mais Contex só retornaram manuais em inglês).
- Equivalentes: nenhuma página em alemão sobre Vidar Atlas/Select ou Cougar/Chameleon além do tópico do administrator.de acima.
- **NÃO VERIFICADO** (cartões de busca do eBay.de, anúncios não abertos; preços como apareciam em 2026-12-05):
  - "HP Main Logic PC Board für DesignJet 815MFP, Q1278-60002", nova (outra), vendedor comercial, €325,00 (item 358086366448).
  - Vendedor comercial do Reino Unido com peças de 815mfp/cc800ps/4200: Camera Assembly Q1261-60034 €71,38 (293762577733); Driver Board "SV Camera Drive" Q1261-60011 €570,99 (231871630460); Stepper Motor Q1261-60018 €71,38 (293762973585); Fan Q1261-60020 €49,96 (303711513237); Glass Plate Q1261-60010 €64,24 (303711511154); Guide Plate Q1278-60010 €214,13 (303711287282); White Background Plate Q1278-60018 €128,48 (293763006418).
  - "Contex Scanning Tech 6845A003R01 IMKC Interface Module (usb 2.0 Only)", novo, €174,26 (127684393786). É uma interface Contex de geração posterior. Não se sabe se serve num GB67M, e provavelmente não serve (dedução).
- As buscas no eBay.de por "Q1278-60072" e "Q1278-60015" deram **0 resultados exatos** (só ruído de números de peça sem relação). A busca por "PPQ-1003D" foi bloqueada (403) pela proteção anti-robô do eBay.
- Serviços de conserto de scanners de grande formato em alemão: não achei nenhum que cite Contex Cougar/Chameleon ou HP 4200/815mfp. Os resultados foram páginas de suporte DesignJet da própria HP e lojas genéricas.

## Buscas feitas

Ferramentas: busca Firecrawl (web), WebSearch, Firecrawl scrape e Alexandria `ebay-de/listings/search`.

| # | Consulta | Idioma |
|---|---|---|
| 1 | "PPQ-1003D" Netzteil | DE |
| 2 | Contex Scanner Netzteil defekt (+ Forum) | DE |
| 3 | "Designjet 815mfp" Scanner Fehler | DE |
| 4 | site:mikrocontroller.net Contex Scanner | DE |
| 5 | Mean Well PPQ-1003 Netzteil startet nicht | DE |
| 6 | Großformatscanner Netzteil startet nicht Contex HP | DE |
| 7 | site:plotterforum.de Contex | DE |
| 8 | Contex Scanner FireWire Treiber Code 10 "Gerät kann nicht gestartet werden" | DE |
| 9 | "Vidar Atlas" Scanner | DE/EN |
| 10 | "Q1278-60072" | qualquer |
| 11 | "Contex" "Cougar" Scanner Reparatur Netzteil | DE |
| 12 | "Designjet 4200" OR "815mfp" OR "cc800ps" Scanner Forum Netzteil OR FireWire | DE |
| 13 | site:hp-drucker-forum.de Designjet Scanner | DE |
| 14 | HP Designjet 815mfp Scanner Netzteil | DE |
| 15 | PPQ-1003D Mean Well defekt | DE |
| 16 | Großformatscanner FireWire Code 10 Gerätemanager Contex WIDEsystem | DE |
| 17 | mikrocontroller.net Mean Well Netzteil startet nicht Elko Anlaufschaltung | DE |
| 18 | "Contex" Großformatscanner Reparatur Service Deutschland | DE |
| 19 | ebay.de PPQ-1003D Netzteil | DE |
| 20 | "Contex" Scanner Firewire Windows 7 Treiber Forum Chameleon Cougar | DE |
| 21 | Busca estruturada no eBay.de: PPQ-1003D, Q1278-60072, PPQ-1003, Contex Scanner Netzteil, Designjet 815mfp, Q1278-60015, Contex Cougar, Designjet 4200 Scanner | DE |
| 22 | Schaltnetzteil startet nur nach Abziehen Stecker Last Mindestlast Überspannungsschutz verriegelt | DE |
| 23 | "FAN4803" Netzteil | DE |
| 24 | Großformatscanner Reparatur Werkstatt Contex HP Designjet Scanner Netzteil Reparatur | DE |
| 25 | druckerchannel forum Designjet 815 Scanner | DE |
| 26 | "cc800ps" OR "815mfp" Scanner Fehler Forum deutsch | DE |
| 27 | FireWire Gerät "Code 10" Windows 2000 IEEE 1394 Texas Instruments Scanner gelbes Ausrufezeichen | DE |
| 28 | computerbase OR hardwareluxx "Contex" Großformatscanner Firewire | DE |
| 29 | "Chameleon" OR "Cougar" Contex Scanner Problem Forum Netzteil Firewire Karte | DE |
| 30 | Reparatur-Café Großformatscanner Plotter Netzteil Mean Well Reparatur Erfahrung | DE |
| 31 | mikrocontroller.net Mean Well 2SK2850 AZ431 keine Ausgangsspannung | DE |
| 32 | Contex Scanner "Lichtprofil" OR "Kamerafehler" OR "Fehler 40" Großformatscanner | DE |
| 33 | Plotter Service Reparatur HP Designjet Scanner 4200 815mfp Ersatzteile Schweiz OR Österreich OR Deutschland | DE |
| 34 | "Q1278-60015" OR "Q1278-60072" OR "Q1261-60001" Ersatzteil | DE |
| 35 | kleinanzeigen Contex Großformatscanner Chameleon OR Cougar defekt Ersatzteile | DE |
| 36 | HP Community Deutsch Designjet 815mfp Scanner Firewire Treiber Windows | DE |
| 37 | "Vidar" Großformatscanner Firewire Treiber OR Netzteil | DE |
| 38 | hamrick.com vuescan Contex Treiber Cougar OR Chameleon OR "Designjet 4200" / VueScan Contex wide format scanner supported Cougar 36 | DE/EN |
| 39 | "PPQ-1003" Reparatur OR defekt OR Schaltplan | DE |
| 40 | "Contex" Scanner "startet nicht" OR "schaltet nicht ein" OR "keine LED" Großformat | DE |
| 41 | Schaltnetzteil startet nur ohne Last, mit Last nicht, Hiccup, Thyristor Überspannungsschutz Mean Well Forum | DE |
| 42 | busca interna do electronicwerkstatt.de "NETZTEIL MEANWELL" (títulos examinados) | DE |

## Não encontrado

- Nenhum tópico de fórum alemão, austríaco ou suíço sobre falha ou conserto da Mean Well PPQ-1003 / PPQ-1003D / PPQ-1003-R4.
- Nenhum tópico em alemão sobre a fonte do HP Designjet 815mfp / Scanner 4200 / cc800ps, nem sobre Q1278-60072 / Q1278-60015.
- Nenhum tópico em alemão sobre Código 10 com scanner de grande formato Contex/HP. O mais próximo é o caso do Chameleon Tx36 no administrator.de, que não tem Código 10 nem solução.
- Plotterforum, HP Druckerforum, Reparatur-Café, Computerbase e Hardwareluxx: nenhum resultado relevante. O Elektronik-Kompendium não foi pesquisado diretamente; nenhum resultado dele apareceu nas buscas mais amplas.
- Vidar Atlas / Cougar 36 em alemão: nada.
- Um serviço de conserto de língua alemã que cite estes scanners.
- O tópico do mikrocontroller.net ("Mik-Forum") citado pelo autor do "Mean Well SNT" no electronicwerkstatt.
- Ver as miniaturas do electronicwerkstatt: bloqueado (HTTP 403 pelo proxy), então essa placa continua não identificada.
- Busca "PPQ-1003D" no eBay.de: bloqueada pela proteção anti-robô do eBay. Vários itens antigos do eBay.de que apareceram na busca web (125629484992, 157154788695, 177079158975, 256863159084) estavam encerrados ou sem relação (404).
