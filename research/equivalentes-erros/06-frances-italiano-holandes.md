# 06 — Busca em francês, italiano e holandês

English version: [06-frances-italiano-holandes.en.md](06-frances-italiano-holandes.en.md)

## Resumo (pt-BR)

- **Resultado principal nos três idiomas: nada específico.** Não achei nenhum relato em francês, italiano ou holandês sobre HP 815mfp / 4200 / cc800ps, Contex Cougar/Chameleon, Vidar Atlas/Select ou Mean Well PPQ-1003D. Os fóruns citados (Futura-Sciences, forum.hardware.fr, abcelectronique, ElectroYou, grix, PLC Forum, Tweakers, Circuits Online) não têm tópicos sobre esses scanners que os buscadores encontrem. A busca interna do Circuits Online exige CAPTCHA e não pôde ser usada.
- **NOVO (peças, fonte doadora):** um vendedor anuncia uma "Mean Well PPQ-1003-R4 Power Supply PCB" com o código HP **Q1277-60090**, etiqueta "PSU SV for Q1277A/Q6685A Rev A". A LPS informa que a Q1277-60090 serve no HP 4500 scanner, 4500mfp, 820mfp, T1100mfp, T1120/T1200 HD-MFP e HD scanner. Ou seja, a mesma placa R4 parece ter ido para uma família maior de scanners HP, o que dá mais fontes doadoras. Ainda **não está confirmado** que conector e tensões batem com a Q1278-60072 (dedução).
- **FATO (datasheet PPQ-1003):** a proteção de sobretensão (OVP) trava: "Shut down o/p voltage, re-power on to recover". A OVP do canal de 5 V atua entre 5,75 e 6,75 V. O trimpot do 5 V vai de 4,75 a 5,5 V, então os 5,5 V medidos estão no **limite de cima** do ajuste. O 12 V também tem carga mínima (0,2 A), além dos 2 A do 5 V. O "setup time" é de 800 ms. Os 2,9 V medidos no 3,3 V estão fora da tolerância de ±3%.
- **RELATO (Futura-Sciences, em francês):** um tiristor de proteção com fuga entre portão (gate) e catodo pode "carregar o circuito e impedir a partida". O fórum descreve um teste fora da placa com fonte DC, carga de 10 Ω e disparo pelo portão. Dá para aplicar o mesmo teste ao BT169D.
- **Dedução, ligando os dois erros:** o chip FireWire TSB43AA82A é de "single 3.3-V supply". Com o 3,3 V a 2,9 V, a placa IMDB01 pode estar fora da faixa de operação, e o Código 10 pode ser **consequência da fonte**. Vale repetir o teste de FireWire com o 3,3 V em 3,3 V (fonte de bancada ou ATX).
- **RELATO (Clubic, em francês):** um Código 10 no **controlador** 1394 VIA foi resolvido trocando a placa de slot PCI. No caso de vocês o Código 10 aparece no **dispositivo** (o nome do scanner aparece), então o barramento funciona. A suspeita recai sobre o driver/pilha do dispositivo ou sobre o lado do scanner (dedução).
- **Outros (HP TWI):** o erro 32-144 (stitching) aponta para vidro sujo ou câmera desalinhada. Peças citadas: placa principal, motor da câmera e fio de stitching.
- **NÃO VERIFICADO:** um post no Reddit (r/SleepingOptiplex, "Dell Optiplex 7010 Tower Project") fala em "FireWire solution for the Contex scanner" e "Code 10 boundary". A página não abriu.

---

## Defeito 1: partida da fonte

Não achei nenhuma fonte em francês, italiano ou holandês que trate especificamente da PPQ-1003D / PPQ-1003-R4 ou da fonte do 815mfp. O que segue é genérico, vem do datasheet ou é caso análogo.

1. **FATO**: O datasheet da PPQ-1003 dá a OVP como "CH1: 3.6 ~ 4.3V CH2: 5.75 ~ 6.75V", com "Protection type : Shut down o/p voltage, re-power on to recover" (uma OVP com trava). A sobrecarga é "Constant current limiting, recovers automatically". Fonte: https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf
   - *Dedução*: uma OVP com trava é coerente com o tiristor BT169D da lista de peças. Se o trilho de 5 V passar do ponto na partida (ele já está em 5,5 V, o topo da faixa do trimpot), a trava pode disparar. Mas uma trava no primário normalmente precisaria cortar a rede AC para rearmar, e não só replugar o J18. Por isso o comportamento de replugar o J18 aponta mais para uma interação de carga/sequência do que para um disparo limpo da OVP. Não confirmado.
2. **FATO**: Mesmo datasheet, coluna PPQ-1003D: faixa de corrente do CH2 (5 V) "2 ~ 15A", do CH3 (12 V) "0.2 ~ 3A"; faixa de ajuste do 3,3 V "3.14 ~ 3.63V" e do 5 V "4.75 ~ 5.5V"; tolerância de ±3,0% no 3,3 V e no 5 V; "SETUP, RISE TIME 800ms, 50ms at full load". Fonte: https://intertrafo.fi/wp-content/uploads/2019/06/PPQ-1003.pdf
   - *Dedução*: 2,9 V no trilho de 3,3 V é cerca de 12% abaixo, bem fora dos ±3% e abaixo da faixa do trimpot. Num trilho com pós-regulação mag-amp, isso sugere defeito no mag-amp/controle (TL431/LM358), e não só ajuste. A carga mínima do 12 V (0,2 A) é uma segunda condição de carga mínima, além dos 2 A já conhecidos no 5 V. Um teste de bancada sem o scanner precisa carregar os dois trilhos.
   - Ressalva: a placa R4 específica da HP (saída de 5,3 V) pode ser diferente da PPQ-1003D de catálogo.
3. **RELATO** (francês, Futura-Sciences, 19/02/2009, moderador "gienas", fonte de TV de plasma, não é uma PPQ): um SCR de proteção em curto ou que não segura a tensão bloqueada: "il y a des chances pour que la 10 Ω charge le circuit et l'empêche de démarrer" (é provável que os 10 Ω carreguem o circuito e o impeçam de partir). Teste fora do circuito sugerido: fonte DC em série com cerca de 10 Ω. O SCR deve bloquear, travar quando disparado a partir de +4,5 V por 470 Ω no portão, e destravar quando curto-circuitado. Uma leitura de 62 mV entre portão e catodo (G-K) no modo diodo foi considerada sinal de SCR morto. Fonte: https://forums.futura-sciences.com/electronique/289577-explication-role-thyristor-alimentation.html
   - *Dedução*: vale aplicar ao BT169D da PPQ-1003-R4 (um portão com fuga ou uma tensão de bloqueio no limite pode causar partida aleatória).
4. **RELATO** (italiano, PLC Forum, 2017, fonte AT com TL494, topologia diferente): uma fonte que "non ne vuole sapere di partire" (não quer saber de partir), com a discussão centrada na fase de partida e na atuação da proteção. Analogia fraca. Fonte: https://www.plcforum.it/f/topic/214800-riparare-alimentatore-switching-con-tl494-vecchi-at/

## Defeito 2: Código 10 do FireWire

Não achei nenhuma fonte em francês, italiano ou holandês sobre Código 10 em scanner Contex/HP.

1. **FATO**: A TI descreve o TSB43AA82A (chip FireWire da IMDB01) como "Single 3.3-V Supply", com regulador interno de 1,8 V. Fonte: https://www.ti.com/lit/gpn/TSB43AA82A
   - *Dedução*: com o trilho de 3,3 V da fonte medido em 2,9 V, o chip FireWire pode estar com subtensão, se a IMDB01 for alimentada direto por esse trilho. Só isso já poderia produzir uma enumeração que funciona com um dispositivo que não consegue iniciar (Código 10). Não consegui abrir a tabela completa de condições recomendadas de operação, então o VDD mínimo exato está **NÃO VERIFICADO**.
2. **RELATO** (francês, Clubic, 20/04/2006): Código 10 num *controlador host VIA OHCI 1394* (não no dispositivo). Resolvido só ao mudar a placa FireWire para outro slot PCI; reinstalar drivers não ajudou. Fonte: https://forum.clubic.com/t/pb-ieee-1394-code-10-ne-detecte-pas-le-camescope/369831
   - *Dedução*: no caso do usuário, o próprio nome do scanner aparece com o Código 10. Isso quer dizer que o controlador host funciona e leu a ROM de configuração do dispositivo. Então a falha está no nível do driver do dispositivo (ou na camada de enlace do scanner depois da enumeração). É diferente desse caso do Clubic, mas trocar de slot ou de placa é um teste barato.
3. **NÃO VERIFICADO** (só trecho de busca, em inglês): o guia do operador da 6ª geração da Contex, passo 4 da solução de problemas, manda ligar a interface, ligar o PC e "when Windows is loaded, turn on the scanner" (quando o Windows terminar de carregar, ligue o scanner). Fonte: https://contex.com/wp-content/uploads/2018/06/Opguide_WFS_600-Ge-28feb_2007.pdf
4. **NÃO VERIFICADO** (só trecho de busca, página bloqueada): um post no Reddit, r/SleepingOptiplex "Dell Optiplex 7010 Tower Project - Reverse Engineering…", menciona "a clean FireWire solution for the Contex scanner" e um "Code 10 boundary". Fonte: https://www.reddit.com/r/SleepingOptiplex/comments/1wki8wc/dell_optiplex_7010_tower_project_reverse/
5. **FATO**: A página "WIDEsystem Software (older)" da Contex lista as versões 3.1.1 a 5.3.4 (5.0.1 = "Final XP Edition"). Scanners e sistemas suportados aparecem só nas notas de versão de cada uma, e nada nessa página fala de FireWire ou de unidades com marca HP. Fonte: https://contex.com/support/software-widesystem-older/

## Outros (câmera/perfil, equivalentes, fontes de peças)

1. **FATO**: Um anúncio de peças de reposição tem o título "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090" e a descrição "PSU SV for Q1277A/Q6685A Rev A". Fonte: https://www.snshipspare.svship.com/productDesc.php?pid=14042
2. **FATO**: A LPS diz que a Q1277-60090 (também Q1261-60001) serve no HP Designjet 820MFP (Q6685A), 4500 scanner (Q1277A), 4500MFP (Q1276A), HD scanner (CQ654A/B), T1100 MFP, T1120 HD-MFP e T1200 HD-MFP. Fonte: https://www.lpscomputer.com/products/q1277-60090-designjet-820mfp-t1100mfp-4500mfp-power-supply
   - *Dedução*: junto com o item 1, a plataforma PPQ-1003-R4 parece ser compartilhada além do 815mfp/4200 (Q1278-60072), o que dá mais fontes doadoras. Se a pinagem do conector e as tensões de saída (5,3 V) batem com a Q1278-60072 **não está verificado**. Confira antes de trocar.
3. **FATO**: O documento HP TWI para cc800ps/815mfp/4200 trata só do System Error 32-144 (stitching: o processador não encontra "one and only one image of the stitching wire", isto é, uma e só uma imagem do fio de stitching). Causas: vidro sujo ou câmera fora de ajuste. Passos do técnico (CE): SCAN Test 6 e 9, centralização do CCD, depois placa principal, parafuso de trava do braço de alinhamento vertical, fio de stitching, motor/correia da câmera. Fonte: http://www.computercareonline.com/TWI_Docs/bpp90182/default.html
4. **FATO**: A própria página de suporte da Contex mapeia os rebrands, por exemplo "Contex COUGAR 36 / Vidar Atlas 36 (GB67D)" e "Contex COUGAR Tx 36 / Vidar Atlas P36 (GK67D)". Isso confirma a lista de equivalentes já conhecida e não acrescenta nada novo. Fonte: https://contex.com/support/xl-tx-series/
5. **NÃO VERIFICADO** (trecho de busca): a Lektronix (site italiano) lista "Mean Well - PPQ-1003D Power Supply" entre as unidades que conserta/fornece. Fonte: https://www.lektronix.com/equipment/meanwell-sd-1000h-24/309603
6. **NÃO VERIFICADO** (trecho de busca): a IER Industrial Electronic Repair lista "PPQ-1003D, Circuit Board" como item consertado. Fonte: https://www.iernc.com/manufactures/B/Board%20Repair/
7. **NÃO VERIFICADO** (trecho de busca, a página retornou 406): uma pergunta no FixYa diz "I have a Contex Chameleon TX 36" scanner that will not power up...no response of any kind" (tenho um scanner Contex Chameleon TX 36 que não liga, sem nenhuma reação). Não foi possível ler nenhuma resposta. Fonte: https://www.fixya.com/support/t20328019-contex_sd4490_scanner
8. **Sites de anúncios (FR/IT/NL)**: as buscas no leboncoin, subito.it e marktplaats não acharam anúncios de PPQ-1003D/R4, Q1278-60072, Q1278-60015, Contex Cougar/Chameleon nem do scanner 815mfp. O marktplaats mostrou só modelos Contex mais novos, por exemplo "Contex XD2490 Grootformaat scanner". Fonte: https://www.marktplaats.nl/q/a0+scanner/p/3/

## Buscas feitas

Francês:
- "PPQ-1003D alimentation"
- "Contex" scanner alimentation ne démarre pas
- "815mfp" traceur scanner panne
- scanner Contex grand format firewire forum (localização França)
- site:forum.hardware.fr scanner Contex
- FAN4803 OR ML4803 alimentation panne démarrage
- firewire 1394 "code 10" "ce périphérique ne peut pas démarrer" scanner
- alimentation à découpage multi sorties ne démarre pas en charge démarre à vide futura-sciences
- alimentation "démarre" seulement après débrancher rebrancher connecteur … thyristor protection surtension
- futura-sciences OR abcelectronique OR commentcamarche "traceur" HP scanner grand format alimentation panne
- "scanner Contex" panne OR problème OR "ne s'allume" forum
- scanner grand format "point d'exclamation jaune" firewire pilote WIDEsystem OR Contex
- leboncoin scanner Contex grand format OR "Designjet 815"
- réparation scanner Contex grand format pièces détachées France

Italiano:
- PPQ-1003 alimentatore
- "815mfp" scanner non si accende
- scanner Contex grande formato firewire problema (localização Itália)
- site:plcforum.it scanner Contex OR "Designjet 815" OR "scanner 4200"
- site:electroyou.it alimentatore switching non parte carico minimo multi uscita
- site:grix.it alimentatore Mean Well non parte
- FAN4803 OR ML4803 alimentatore riparazione non parte
- firewire 1394 "codice 10" "impossibile avviare il dispositivo"
- alimentatore switching parte solo senza carico … tiristore protezione sovratensione
- electroyou OR grix OR "forum-elettronica" OR plcforum plotter HP Designjet scanner alimentatore guasto
- hwupgrade.it scanner A0 grande formato firewire Contex …
- Contex scanner manuale italiano firewire "punto esclamativo" OR "WIDEsystem"
- subito.it scanner Contex OR "Designjet 815" OR "scanner 4200"
- riparazione scanner Contex grande formato assistenza ricambi
- mag-amp 3.3V uscita bassa alimentatore riparazione (combinada IT/NL)

Holandês/flamengo:
- PPQ-1003 voeding
- site:circuitsonline.net Mean Well PPQ
- circuitsonline Contex scanner voeding (abri 3 resultados; todos irrelevantes: tópicos de fonte de laboratório e uma lâmpada CCFL de scanner)
- site:circuitsonline.net Contex / "Designjet" scanner / FAN4803 / "Mean Well" voeding start niet
- busca interna do Circuits Online (bloqueada por CAPTCHA; não contornei)
- Contex scanner firewire probleem (localização Holanda)
- FAN4803 OR ML4803 voeding defect start niet
- firewire "code 10" "kan niet worden gestart" tweakers
- site:gathering.tweakers.net Contex scanner / firewire scanner "code 10"
- voeding start niet onder belasting wel zonder belasting circuitsonline schakelende voeding
- voeding "start pas" na loskoppelen connector belasting overspanningsbeveiliging thyristor
- repaircafe.org OR "repair café" Contex OR "Designjet" scanner voeding
- Contex scanner handleiding firewire "uitroepteken" OR WIDEsystem stuurprogramma
- marktplaats Contex scanner A0
- reparatie Contex scanner grootformaat onderdelen service Nederland België

Neutras quanto ao idioma / part numbers:
- "Q1278-60072" OR "Q1278-60015" OR "Q1277-60090"
- "Designjet 815" scanner forum alimentation OR alimentatore OR voeding
- "cc800ps" scanner
- "Vidar Atlas" scanner
- "PPQ-1003D" / "PPQ-1003D" OR "PPQ-1003-R4" ebay OR subito OR leboncoin OR marktplaats
- lektronix "PPQ-1003D"; board-repair.com "PPQ-1003D"
- Mean Well "PPQ-1003" scanner Contex OR Vidar OR "HP 4200"
- "Contex" scanner "Code 10" firewire
- "WIDEsystem" Contex pilote OR driver OR stuurprogramma firewire …
- TSB43AA82A datasheet supply voltage

## Não encontrado

- Nenhum tópico de fórum em francês, italiano ou holandês sobre: conserto da PPQ-1003D/PPQ-1003-R4, o scanner HP 815mfp/4200/cc800ps, Contex Cougar/Chameleon 36, Vidar Atlas/Select, Q1278-60072, Q1278-60015, IMDB01, SUCF01 ou falhas de partida em fontes com FAN4803.
- Nenhuma fonte em francês, italiano ou holandês sobre Código 10 FireWire do lado do scanner (nível do dispositivo) em Contex/HP. Só páginas genéricas de Código 10 do Windows e um caso no nível do controlador (Clubic).
- Nenhum anúncio em sites de FR/IT/NL da fonte, da placa FireWire ou dos scanners antigos Contex/HP.
- Não foi possível fazer busca interna no Circuits Online (CAPTCHA). Por isso, a força desse fórum em conserto de fontes ficou sem teste para este caso. Ainda vale uma busca manual lá, feita por uma pessoa (termos: "PPQ-1003", "Mean Well PPQ", "Contex", "Designjet scanner", "FAN4803").
- Não verificados a fundo: forum-elettronica.it, Comment Ça Marche, base de consertos do Repair Café NL (nenhum resultado de busca apontou para lá).
- Não foi possível ler as condições recomendadas de operação completas do TSB43AA82A (VDD mínimo).
