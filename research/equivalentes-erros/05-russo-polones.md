# 05 — Fontes em russo, ucraniano e polonês

English version: [05-russo-polones.en.md](05-russo-polones.en.md)

## Resumo (pt-BR)

- **A proteção de sobretensão (OVP) da PPQ-1003D trava e só solta desligando a rede.** O datasheet oficial diz "Shut down o/p voltage, re-power on to recover" e põe o limiar do 5 V (CH2) em 5,75–6,75 V. O 5,3 V medido em 5,5 V está no topo da faixa de ajuste (4,75–5,5 V), a menos de 0,25 V do limiar mínimo da OVP. O 3,3 V medido em 2,9 V está abaixo até da faixa de ajuste (3,14–3,63 V). (FATO; a ligação com o defeito é dedução.)
- **Caso análogo no elektroda.pl (resolvido).** Uma Mean Well SP-320-24 (FAN4801, da família do FAN4803) acendia 0,5–1 s e apagava. A saída estava regulada alta (≈28 V); a proteção por zener desarmava na partida. Depois de baixar o trimpot para 24 V, a fonte partia sempre, mesmo fria. Teste barato: baixar o 5,3 V para o nominal e ver se a partida estabiliza. (RELATO)
- **Software HP 3.0.1 tem bug conhecido de "scanner not found".** Se o JetImage estiver aberto quando a lâmpada desliga pelo agendamento, o scanner some e é preciso reiniciar o PC. A HP recomenda sair do software ou usar um CD de recuperação anterior ao 3.0.1. O usuário roda exatamente o 3.0.1. (FATO)
- **Controladoras FireWire VIA são citadas como causa típica de Código 10.** No elektroda.pl, recomendam controladora TI ou NEC; quem trocou por NEC D72873 resolveu (caso de câmera DV, não de scanner). (RELATO)
- **Mesmo sintoma num scanner da mesma fábrica, sem solução.** Num Océ TCS 400 (feito pela Contex), o dispositivo aparece e some em loop no Gerenciador de Dispositivos. O dono trocou cabos, PCs, hub ExpressCard e drivers, sem resultado; suspeita da placa do scanner. (RELATO)
- **Mesmo modelo no monitor.net.ru (Q1278A), sem resposta.** Padrão de LEDs: power fixo, LED vermelho de serviço piscando a cada 2 s, LED de folha a cada 4 s, "No scanner was found"; na placa principal, D1 verde fixo e D3 vermelho piscando, tensões "normais". Útil para comparar. (RELATO)
- **FAN4803 falsificado não funciona.** Anúncio de abril de 2026 no elektroda: cópias chinesas de aparência idêntica não funcionam. Se for trocar o FAN4803CP-2, comprar de distribuidor autorizado. (RELATO)
- **Peças.** A rektom.ru (Moscou) lista a fonte HP com número alternativo **Q1261-60001** (= Q1278-60072). Na loja polonesa zasilacze-meanwell.pl, a PPQ-1003D está "Niedostępny" (indisponível). Padrões de calibração: Q1278-60012 (foco) e Q1278-60013 (óptico). (FATO / RELATO)
- **Nenhum esquema da PPQ-1003 nem de fontes irmãs PPT/PPQ foi encontrado** em russo, ucraniano ou polonês. Num fórum russo, um técnico diz que as Mean Well grandes com FAN4803 têm placa dupla face densa e não há esquema público.

---

## Defeito 1: partida da fonte

### FATO — especificação oficial da PPQ-1003D (datasheet Mean Well, acessado pela página do distribuidor russo)
- Fonte: https://www.meanwell.com/Upload/PDF/PPQ-1003/PPQ-1003-SPEC.PDF
- Saídas da PPQ-1003D: CH1 3,3 V (0–15 A), CH2 5 V (2–15 A), CH3 12 V (0,2–3 A), CH4 24 V (0–1 A). **O CH3 também tem carga mínima (0,2 A)**, não só o CH2 (2 A).
- Faixa de ajuste de tensão: CH1 3,14–3,63 V; CH2 4,75–5,5 V.
- **OVP: CH1 3,6–4,3 V, CH2 5,75–6,75 V. Tipo de proteção: "Shut down o/p voltage, re-power on to recover"** (com trava).
- Sobrecarga: 105–135 %, limitação por corrente constante, recuperação automática.
- Tempo de setup/subida: 800 ms / 50 ms em carga total. Sustentação (hold-up): 18 ms.
- Redução de carga (derating): só com convecção natural, 70 % da carga (50 % a 60 °C); 100 % exige 17 CFM de ar forçado.
- Nota 5: "Heat Sink HS1, HS2 can not be shorted" (os dissipadores estão em potenciais diferentes).

### FATO — descrição dos blocos internos da PPQ-1003 (distribuidor russo)
- Fonte: https://www.mean-well.ru/store/PPQ-1003A/
- Diagrama de blocos, como descrito lá: filtro EMI → retificador → PFC ativo → conversor principal, com "PWM & PFC control", retificadores/filtros de saída e detecção de O.V.P. **PFC fosc 67 kHz, PWM fosc 134 kHz.**
- **NÃO VERIFICADO (dedução):** uma frequência de PWM igual ao dobro da do PFC é coerente com o sufixo "-2" do FAN4803CP-2. Conferir no datasheet do FAN4803.

### DEDUÇÃO — o que isso significa para o sintoma do J18
- O 5,3 V medido em 5,5 V está no topo da faixa de ajuste, 0,25 V abaixo do ponto mínimo de disparo da OVP. Um sobressinal (overshoot) na partida, ou uma deriva do limiar da OVP num TL431/zener envelhecido, poderia travar a fonte desligada. Pelo datasheet, só tirar a rede solta a trava.
- O 3,3 V em 2,9 V está abaixo até do ajuste mínimo de 3,14 V. Isso aponta para o pós-regulador mag-amp do 3,3 V (ou seu circuito de reset/controle), não para a malha principal.
- O tiristor BT169D da placa é uma peça típica de crowbar/trava de OVP nos projetos Mean Well. **NÃO VERIFICADO:** a função dele nesta placa não foi confirmada em nenhuma fonte encontrada.
- Nenhuma fonte encontrada explica por que reconectar o J18 faz a fonte partir. Uma hipótese para testar: a trava é mantida pelo lado do secundário, e interromper o caminho da carga a solta. Medir portão/anodo do BT169D e o acionamento do opto durante uma partida que falha.

### RELATO — análogo polonês: Mean Well SP-320-24 (FAN4801) que não partia porque a saída estava ajustada alta demais
- Fonte: https://www.elektroda.pl/rtvforum/topic3932342.html (resolvido, nov. 2022)
- Sintoma: o LED de saída acendia por 0,5–1 s e depois apagava. Trocar C32/C33 não resolveu. Aquecer o C29 com ar quente fazia partir.
- O pino de alimentação do FAN4801 media 2,7–3,1 V. Alguém que respondeu citou o datasheet: os limiares de partida/desligamento são 11 V e 9,3 V.
- Conclusão final do dono: a saída estava perto de 28 V. A proteção em ZD7/ZD8 disparava. **Depois de ajustar a saída de volta para 24 V, ela partiu todas as vezes, mesmo com o C29 frio.** Ele também estava trocando o C29 (100 µF/25 V, filtro da alimentação da ventoinha).
- Relevância: mesmo estilo de projeto Mean Well e mesma família de controlador (FAN480x). Apoia reajustar o 5,3 V para o nominal antes de trocar peças.

### RELATO — FAN4803 falsificados
- Fonte: https://www.elektroda.pl/rtvforum/topic4171884.html (22 abr. 2026)
- Um comprador quer um FAN4803 PTH original porque "falsificações chinesas não funcionam, apesar da aparência idêntica".

### RELATO — verificações básicas do FAN4803 (fonte genérica)
- Fonte: https://www.elektroda.pl/rtvforum/topic3573431.html
- Conselho genérico para uma fonte de 12 V/12,5 A com FAN4803 que não liga: fusível, MOSFETs, resistores de potência, tensão do capacitor de entrada (bulk), tensão no pino 7 do FAN4803. Pouco valor para este caso.

### RELATO — russo: Mean Well grande (PSP-500) com FAN4803, sem esquema disponível
- Fonte: https://pro-radio.online/repair/4825 (2007)
- PSP500-R10 com FAN4803 (lado secundário: HA17358, UC3902, M51957). Depois do conserto, o PFC partia e desligava logo em seguida por alguma proteção.
- A placa é dupla face, muito densa, com máscara de solda escura, então levantar o circuito era "irrealista". Nenhum esquema foi postado. Alguém respondeu que trocar saía mais barato que consertar.

## Defeito 2: FireWire Código 10

### FATO — HP: bug de "scanner not found" no software versão 3.0.1
- Fonte: https://support.hp.com/us-en/document/c00264132 (em inglês; achado durante as buscas em russo)
- Vale para "HP Designjet cc800ps, 815mfp and 4200 Scanner". Vale "only … on systems running version 3.0.1 Software".
- Causa: "If the jet image software is open when the lamp shuts off, the scanner not found message will be displayed and the touchscreen must be rebooted."
- Contorno da HP: sair do JetImage antes de deixar a máquina parada. Senão, "use a previous recovery CD version (prior to 3.0.1)" ou reiniciar sempre que precisar.
- Relevância: o dono roda o HP 3.0.1. Isso explica um estado de "não encontrado", mas não necessariamente um Código 10 no Gerenciador de Dispositivos.

### RELATO — polonês: controladoras 1394 VIA e Código 10; TI/NEC preferidas
- Fonte: https://www.elektroda.pl/rtvforum/topic3547220.html (resolvido, 2019)
- Respostas: a maioria das placas FireWire avulsas usa VIA, que "dava problema"; no Windows 7, "podia aparecer o código 10 e acabou". Controladoras TI "raramente davam problema". Recomendação: NEC ou TI.
- O autor comprou uma placa PCI NEC D72873GC de 3 portas e ela funcionou de primeira (câmera DV, não scanner).

### RELATO — polonês: controladora VIA, Código 10 no XP (sem solução)
- Fonte: https://www.elektroda.pl/rtvforum/topic406827.html (2005)
- A única sugestão foi compartilhamento de IRQ, ou seja, mudar a placa de slot. Fraco.

### RELATO — polonês: Océ TCS 400 (fabricado pela Contex) aparece e some no Gerenciador de Dispositivos
- Fonte: https://www.elektroda.pl/rtvforum/topic2623297.html (2013, sem resposta)
- Depois de funcionar normalmente, o scanner é detectado pelo FireWire, começa a instalar, some, e repete em loop. O ícone do WIDEsystem sumiu; o Scanner Agent/Maintenance não o enxerga.
- Já tentado: outros cabos, outros PCs (inclusive fora da rede), um hub FireWire ExpressCard, reinstalar os drivers 1394 e do scanner.
- O dono suspeitou da placa de interface do scanner. A Océ o mandou falar com a Contex; os revendedores não tinham peças.

### RELATO — russo: scanner HP 815mfp/4200 Q1278A, "No scanner was found"
- Fonte: https://forum-monitor.net.ru/threads/345116/ (17 jun. 2010; só foi possível ler o post inicial)
- Depois de ligar, todos os LEDs do painel acendem e então: LED de power fixo, LED vermelho de "serviço" (ícone de pessoa) pisca a cada 2 s, LED de folha pisca a cada 4 s.
- Na placa principal: LED verde D1 à direita fixo, LED vermelho D3 à esquerda piscando. Limpo; "todas as tensões normais". Pergunta se é a placa principal ou uma câmera.
- Nenhuma resposta visível. Útil como padrão de LEDs para comparar com a tabela de códigos de LED da Contex FSG/MTM/001.

### FATO — iXBT russo: hotfix 1394 do XP SP2
- Fonte: https://forum.ixbt.com/topic.cgi?id=29:22075
- O resumo do tópico sobre problemas de IEEE 1394, entre eles o Código 10, diz: no Windows XP SP2, instalar o KB904412. Não se aplica ao Windows 2000; listado por causa dos outros PCs de teste.

## Outros (câmera/perfil, equivalentes, fornecedores de peças)

- **RELATO — HP 4200 = Contex GC67M (Q1280A); números de peça dos padrões de serviço.** Fonte: https://www.elektroda.pl/rtvforum/topic3587194.html (2019).
  - Focus Adjustment Pattern Q1261-60037, substituído por Q1278-60012. Optical Adjustment Pattern Q1261-60038, substituído por Q1278-60013. Cerca de €300 na HP.
  - Uma resposta diz que só os padrões originais funcionam. Relevante para calibrar depois do erro de câmera/perfil de luz.
- **RELATO — programa de serviço/teste necessário para Contex de 6ª geração (FireWire/USB; OEMs Océ, HP, Calcomp).** Fonte: https://www.elektroda.pl/rtvforum/topic651099.html (2006–2010).
  - "Sem esse programa não consigo ajustar as câmeras nem diagnosticar o defeito." Outro usuário pede o software da HP 815/CC800. Ninguém forneceu nenhum dos dois.
- **RELATO — System Recovery CD da 815mfp oferecido em particular por 1500 zł (maio de 2025).** Fonte: https://www.elektroda.pl/rtvforum/topic4122165.html. O suporte HP não ajuda mais com este modelo.
- **FATO — anúncio de peça russo.** Fonte OEM "HP Q1278-60072 (Q1261-60001)" para DesignJet 815MFP/5500/4200/CC800PS, vendedor de Moscou. Fonte: https://rektom.ru/orgtehnika-i-rashodniki/zip/elektronnye-komponenty/bloki-i-platy-pitaniya/hp-q1278-60072-q1261-60001-blok-pitaniya-designjet-815mpf-5500-4200-cc800ps-oem-en/
- **FATO — distribuidor Mean Well polonês.** PPQ-1003D listada como "Niedostępny" (indisponível). A irmã PPQ-1003B listada por 196,80 zł, também indisponível. Fonte: https://www.zasilacze-meanwell.pl/1774-ppq-1003d-zasilacz-do-zabud-100w-33v5v12v24v.html
- **NÃO VERIFICADO (só trechos de busca):**
  - Um anúncio "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090" na svship.com. Q1277 pode ser o número de outra família de scanners HP.
  - Um anúncio mexicano de uma fonte "generic PPQ-1003-R4 100W HP".
  - Um preço de 196,80 zł no ceneo.pl para a PPQ-1003D.
- **Equivalentes:** nada novo além do brief (GC67M = 4200 42", confirmado pelo título do tópico do elektroda).

## Buscas feitas

| # | Consulta | Idioma / ferramenta |
|---|---|---|
| 1 | PPQ-1003D блок питания | RU / Firecrawl |
| 2 | PPQ-1003 zasilacz | PL / Firecrawl |
| 3 | Mean Well PPQ-1003 схема | RU / Firecrawl |
| 4 | site:monitor.net.ru PPQ-1003 | RU / Firecrawl (0 resultados) |
| 5 | site:elektroda.pl PPQ-1003 | PL / Firecrawl (nenhum resultado relevante) |
| 6 | elektroda.pl Mean Well PPQ-1003 zasilacz nie startuje | PL / WebSearch |
| 7 | "PPQ-1003" ремонт блок питания не запускается | RU / WebSearch |
| 8 | elektroda Designjet 815mfp skaner | PL / Firecrawl |
| 9 | skaner Contex FireWire nie wykrywa | PL / Firecrawl |
| 10 | сканер Contex FireWire не определяется | RU / Firecrawl |
| 11 | "Designjet 815MFP" elektroda.pl System Recovery CD-ROM Scanner 4200 | PL / Firecrawl |
| 12 | poszukaj.elektroda.pl: ppq-1003, contex, fan4803, designjet-815, mean-well-ppq, ppq-100, skaner-contex, mean-well-schemat, firewire-kod-10, hp-815 | PL / busca própria do elektroda |
| 13 | FAN4803 Mean Well ремонт не запускается | RU / Firecrawl |
| 14 | Mean Well PPT-125 схема OR PPQ-100 схема блока питания | RU / Firecrawl |
| 15 | HP Designjet 815mfp сканер ремонт | RU / Firecrawl |
| 16 | Contex Chameleon 36 OR "Cougar 36" сканер ошибка | RU / Firecrawl |
| 17 | широкоформатный сканер Contex FireWire "код 10" | RU / Firecrawl (0 resultados) |
| 18 | "Запуск этого устройства невозможен" "код 10" IEEE 1394 сканер | RU / Firecrawl |
| 19 | "PPQ-1003" плоттер OR сканер OR HP | RU / TinyFish |
| 20 | Q1278-60072 | qualquer / TinyFish |
| 21 | allegro Mean Well PPQ-1003D | PL / TinyFish |
| 22 | printeros.ru Contex сканер | RU / TinyFish |
| 23 | сканер HP Designjet 4200 OR 815mfp "No scanner was found" OR firewire | RU / TinyFish |
| 24 | zasilacz Mean Well startuje dopiero po kilku próbach elektroda | PL / TinyFish |
| 25 | схема Mean Well PPT OR PPQ OR PD-110 OR PT-65 блок питания радиокот OR cxem OR monitor | RU / TinyFish |
| 26 | Mean Well PPQ-100 OR PPT-125 OR PPQ-1003 schemat zasilacza | PL / TinyFish |
| 27 | сканер Contex HP Designjet ремонт блок живлення OR FireWire форум | UK / TinyFish |
| 28 | TSB43AA82 OR "IEEE 1394" широкоформатный сканер Vidar OR Contex OR Oce не видит компьютер | RU / TinyFish |

## Não encontrado

- **Nenhum esquema** da PPQ-1003, PPQ-100, PPT-125 ou outras irmãs PPT/PPQ em sites russos, ucranianos ou poloneses. A busca própria do elektroda.pl dá zero resultados para "PPQ-1003" e "mean well ppq".
- **Nenhum tópico em russo, ucraniano ou polonês sobre uma PPQ-1003D** (ou Q1278-60072) que parte de forma intermitente.
- **Nenhum tópico nestes idiomas que descreva a solução do Código 10 na 815mfp/4200.** Os únicos tópicos sobre FireWire da mesma família (Océ TCS 400 no elektroda, Q1278A no monitor.net.ru) estão sem resposta.
- **Nenhum resultado em ucraniano** sobre scanners Contex, PPQ-1003 ou o problema do Código 10.
- **Não acessados ou sem nada encontrado:** radiokot.ru, cxem.net (só artigos genéricos de fontes), 4pda, printeros.ru, forum.trzepak. O allegro.pl só tinha anúncios Mean Well sem relação.
- **Nenhuma fonte** sobre TSB43AA82, IMDB01, SUCF01 ou Q1278-60015 nestes idiomas.
- Os tópicos do monitor.net.ru carregam só em parte (bloqueios de robots/túnel); só o post inicial do tópico 345116 foi legível.
