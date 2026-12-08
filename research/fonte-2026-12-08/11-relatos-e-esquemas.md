# 11 — Relatos, esquemas e onde comprar: o que ainda faltava no repositório (PPQ-1003D / HP Q1278-60072)

Data: 7→8/dez/2026. Só pesquisa web e leitura do repositório. **Nada foi medido nem tocado na fonte.**

Rótulos:
- **[fato, fonte]**: li na página ou no PDF indicado.
- **[relato, fonte]**: alguém contou num fórum ou anúncio. Não foi confirmado de forma independente.
- **[não verificado]**: só vi o título ou o trecho de busca, ou a página/imagem não abriu.
- **[dedução]**: raciocínio meu. Precisa ser conferido na bancada.

Antes de escrever, li `research/psu/03`, `04`, `01` e `12`, todo `research/equivalentes-erros/`, todo `research/foruns/` e os arquivos irmãos desta pasta (01 e 13). **Tudo o que já estava lá ficou de fora.** Exemplos do que já existia: elforum (Cat6, 2SC4242, zener de 13,6 V), Electronica Pascual (quatro PPQ-1003-R4), Elektronikforumet (cc800ps), rom.by/espec.ws (LPP-150), badcaps SP-100-24, AN-42043/FEB107, Futura-Sciences (SCR com fuga), anúncio do 418flashauto, LPS (US$ 80,96), Printertec (R$ 2.055,90), Wide Image nova (US$ 217,53) e PartsHere (US$ 215,27).

> **Segurança:** os documentos abaixo descrevem o lado primário (rede e ~380 V CC). Nenhuma medição energizada no primário sem transformador isolador. Ver o aviso do arquivo 01 desta pasta.

---

## Resumo

1. **Esquema oficial (genérico) da Mean Well, com o mesmo estilo de OVP.** O manual técnico da Mean Well para usuários traz, na Fig. 1.13, um esquema típico de "PFC+PWM Forward". Ele tem combo PFC/PWM, SHR1 (TL431), dois optos (PC1 e PC2), ZD7 e **SCR1**. O texto diz que, na sobretensão, PC2 dispara o SCR1, e o SCR1 **"pull the reference voltage of PWM IC (U1:2) to ground"** (puxa a referência do CI de PWM para o terra). Os designadores são os mesmos da serigrafia da nossa placa (SHR1, SCR1, U1/U2). É o desenho mais próximo da PPQ publicado pela própria Mean Well. **[fato]**
2. **O mesmo manual põe a QP-150/QP-200 na classe "Magnetic Amplifier".** A QP-150 é, portanto, a irmã de catálogo mais próxima em topologia de saída. O relatório de teste da QP-150 (2000–2001) lista BYQ28X-200 (o mesmo retificador do 12 V da PPQ) e tempo de partida medido de 331 ms (máximo especificado: 800 ms). **[fato]**
3. **Relatórios de teste da PPS-125 e da PPT-125 (Mean Well, 2003, mesma época da nossa placa).** Usam **2SK2850 Fuji** (o mesmo MOSFET principal da PPQ), IRFP450 no PFC, diodo de boost HFA08TB60 e **C40 = 22 µF/35 V (Capxon ST 105 °C)**, que fica a 47–55 °C com ambiente de 26–27 °C. Tempo de partida medido: 442–483 ms em 230 V e **687–737 ms em 115 V**. **[fato]**
4. **Esquema da PT-65C desenhado à mão (radioskot.ru, 2015).** A PT-65 é uma fonte Mean Well tripla e aberta da mesma geração, mas **sem PFC** (não é FAN4803). O tópico usa os designadores SHR1, SVR1 e ZD da Mean Well. O sintoma era tensão "pulando". Os eletrolíticos, o TL431, o opto, o Q1, o ZD1 e o SVR1 foram trocados **sem resolver**. **[fato; as imagens não abriram]**
5. **Peça HP alternativa confirmada pela própria HP.** A loja de peças da HP lista a **Q1277-60090 "PSU SV"** como compatível com **HP DesignJet 4200 Scanner, 815mfp, cc800ps e 5500mfp**, além de 4500/4520/820/T1100/T1120. A Q1277-60090 é a fonte de scanners HP mais novos e mais comuns. Isso amplia muito as fontes doadoras possíveis. No repositório isso só aparecia como alegação de vendedor. **[fato]**
6. **Novos preços:** LPS Q1277-60090 recondicionada por **US$ 125,96**; Wide Image Q1278-60072 **recondicionada** por **US$ 188,95**; eBay.it Q1277-60090 usada por **€ 156,13** e recondicionada por € 307,06; eBay.de "PPQ-1003N-R1" nova (sem caixa) por **€ 45**, Przemyśl (Polônia), 2 unidades, **envio só para a Alemanha**. A Printertec (MG) ainda mostra **R$ 2.055,90** em 07/12/2026 e lista também "PPQ-1003N-R1" entre os códigos. **[fato]**
7. **Peça da própria Contex:** a lista de peças descontinuadas da contexparts.com tem **"Switch Mode Power Supply, Adjusted — 0080A058R01"**, ao lado das placas SUCx/LMEx/IMBx da nossa geração. "Adjusted" combina com o 5 V ajustado para 5,3 V que o manual Contex exige. **[fato: a linha existe; a ligação com a PPQ-1003D é dedução]**
8. **Nenhum relato novo de 815mfp/4200/cc800ps/Contex com partida intermitente e peça culpada nomeada.** Também não achei relato novo de PPQ-1003 consertada com a peça identificada. Os casos novos de "partida só às vezes" são de outras fontes e estão na tabela A.

---

## Tabela A — relatos e documentos novos (com link, modelo, sintoma, causa, solução, verificação)

| # | Link | Modelo | Sintoma | Causa | Solução | Verificado? |
|---|---|---|---|---|---|---|
| A1 | [Manual técnico Mean Well (cópia do distribuidor australiano)](https://www.power-supplies.com.au/files/mean-well-user-technical-manual.pdf), §1.9, §1.10 Fig. 1.13 e §2.17 | Esquema típico Mean Well "PFC+PWM Forward" (genérico, não é a PPQ) | — (documento de projeto) | OVP: ZD7 → PC2 → **SCR1 aterra a referência do CI de PWM**. "Shut off" = só volta com religamento manual da rede | — | **Sim** (texto lido) |
| A2 | Mesmo manual, §7.12 | Fontes Mean Well com NTC de inrush | "Failure to start up at low temperature"; pode "take a long time to start up" | NTC frio com resistência alta | Manter a fonte em standby, aquecer, reduzir a carga | **Sim** |
| A3 | Mesmo manual, §2.3 | Geral | — | Ligar e desligar rápido acumula inrush (NTC ainda quente) | "a delay of few seconds before turning-on is suggested" | **Sim** |
| A4 | Mesmo manual, §6.2 | Geral | Falha por envelhecimento | Eletrolíticos entram no "fatigue failure period"; a vida cai à metade a cada +10 °C | "replace all the electrolytic capacitors" | **Sim** |
| A5 | [Relatório de teste QP-150 (manuals.plus)](https://manuals.plus/m/4a2819c167cbedf6be6236ba94260f4a23b2399d595119cf4dee6fc876e631cd) | Mean Well QP-150 (quádrupla, mag-amp, PFC) | — | — | Peças críticas: IRFP450, **BYQ28X-200**, D4SB80, 2200 µF/10 V Rubycon YXG, 150 µF/400 V; PCB QTP-150-R2; partida 331 ms (máx. 800 ms); OVP CH1 5,96–6,24 V | **Sim** (texto extraído do PDF) |
| A6 | [Relatório de teste PPS-125 (Jameco 374089)](https://www.jameco.com/Jameco/Products/ProdDS/374089.pdf) | Mean Well PPS-125 (PFC, 2003) | — | — | Q2 = **2SK2850 900 V** (pico de 812 V em curto na saída); Q1 = IRFP450; D3 = HFA08TB60; L1 = TR-341; **C40 22 µF/35 V ST 105 °C a 55,4 °C** (ambiente 27,2 °C); C20 100 µF/25 V KY; partida **442 ms/230 V e 687 ms/115 V** | **Sim** |
| A7 | [Relatório de teste PPT-125C (Jameco 301495QT)](https://www.jameco.com/Jameco/Products/ProdDS/301495QT.pdf) | Mean Well PPT-125 (tripla, PFC, 2003) | — | — | 2SK2850 Fuji; IRFP450; HFA08TB60; **BYQ28-200** (12 V); **C40 22 µF/35 V Capxon ST 105 °C a 46,7 °C**; C20 100 µF/25 V Nippon KY; partida **483 ms/230 V e 737 ms/115 V**; OVP 6,45 V | **Sim** |
| A8 | [radioskot.ru, "Блок питания Mean Well PT-65 — ремонт" (arquivo 2021)](http://web.archive.org/web/20210802211621/https://radioskot.ru/forum/3-6666-1) e [p. 2](http://web.archive.org/web/20220627145415/https://radioskot.ru/forum/3-6666-2) | Mean Well PT-65C (tripla, **sem PFC**) | 5 V varia de 4,2 a 6,5 V; 15 V de 12,4 a 16,4 V | Não achada. Sugestões: opto/TL431/trimpot, "SCE1 e SHR1", trilha rompida no primário | Trocou eletrolíticos, TL431, opto, Q1, ZD1, SVR1: **sem efeito**; tópico sem desfecho | **Sim** (texto); esquema em imagem **não aberto** |
| A9 | [EEVblog, "Schematic needed for SMPS Mean Well PT-45"](https://www.eevblog.com/forum/repair/schematic-needed-for-smps-mean-well-pt-45/) | PT-45/PT-65 | — | — | Reposta as duas folhas do esquema da PT-65C ("PT-65C - schematic 1/2") | **Sim** (página); **imagens não abertas** (proxy 403) |
| A10 | [Electronics StackExchange 652964](https://electronics.stackexchange.com/questions/652964/which-resistor-can-be-replaced-by-a-potentiometer-to-adjust-the-current-on-this) | Fonte 12 V 20 A com FAN4803 (marca não informada) | — (pergunta de modificação) | — | Esquema completo postado como imagem ([qZZdR.png](https://i.sstatic.net/qZZdR.png)) | Página **sim**; esquema **não aberto** (proxy 403) |
| A11 | [Reddit r/AskElectronics, "SMPS Repair - No output voltage" (2019)](https://www.reddit.com/r/AskElectronics/comments/bhdgxq/switching_mode_power_supply_repair_no_output/) | Fonte com FAN4803 + amp. op. duplo AHA17358 + 2 optos (parece Mean Well, modelo não dito) | Sem saída; lâmpada em série indica curto do "lado frio" | Não achada | Sem desfecho | **Sim** (via provedor Reddit) |
| A12 | [element14, "Fix that Power Supply, or bin it! – Part 2"](https://community.element14.com/challenges-projects/project14/restoration-repair/b/blog/posts/fix-that-power-supply-or-bin-it---part-2-troubleshoot-and-repair) | Fonte chaveada genérica | Sem saída | Transistor de controle Q2 com defeito | Trocou Q2, Q1 e capacitores | **Sim** (só resumo) |
| A13 | [Copytechnet, "HP DesignJet 4500 – Won't Power Up"](https://www.copytechnet.com/forum/tech-support/hp/174417-hp-designjet-4500-won-t-power-up) | HP DesignJet 4500 (impressora; não é o scanner) | Não liga; LED âmbar da fonte aceso | — | — | **Não verificado** (só trecho) |
| A14 | [Manual de serviço HP T1100 MFP/4500/820 MFP (laserexpressinc)](https://www.laserexpressinc.com/manuals/HP/hp-dsj-820-mfp-4500-mfp-t100-mfp-service-manual.pdf) | Scanners HP 4500/820mfp | "Scanner dead (no fan noise, no LEDs)" | — | "Check, and if necessary replace: 1 – Power Supply Unit 2 – Driver Board" | **Não verificado** (só trecho) |

### O que a Tabela A acrescenta ao diagnóstico [dedução]

- **SCR1 aterrando a referência do PWM (A1).** Se a PPQ seguir esse desenho típico, um SCR1 (BT169D) que dispara, ou que tem fuga, não "corta" a fonte de forma visível. Ele só derruba a referência do PWM, a fonte fica muda e **só volta com religamento manual da rede**. Replugar o J18 não religa a rede. Então, se replugar o J18 faz a fonte partir, isso pesa **contra** uma trava de OVP clássica e **a favor** de algo que depende da carga ou do contato no J18 (carga mínima de 2 A no 5 V, sequência de carga, contato ruim). Isso precisa ser medido: tensão no gate do SCR1 e no pino de referência do PWM durante uma partida falha, com a rede desligada e o VCC injetado, como no relatório `psu/13`.
- **Tempos de partida em 115 V (A6, A7).** As irmãs de 2003 levam ~0,7 s para partir em 115 V, contra ~0,45 s em 230 V. A rede da CAMP é 127 V. O scanner (SUCF01) pode estar a ponto de desistir antes de a fonte subir. Vale cronometrar no osciloscópio, no secundário (5 V e 3,3 V), comparando 127 V e 220 V se houver um autotransformador.
- **C40 22 µF/35 V quente (A6, A7).** Nas irmãs de PFC da mesma época, há um eletrolítico pequeno de 22 µF/35 V no primário que trabalha a ~20–30 °C acima do ambiente. **[dedução]** Pelo valor e pela tensão, deve ser reserva ou filtro do VCC/auxiliar. A posição equivalente na PPQ é suspeita número 1 de secagem. Precisa ser identificada na nossa placa (foto/serigrafia) e entrar no recapeamento, caso ainda não tenha entrado.
- **PPT-125 x PPQ:** o relatório `psu/12` diz que a PPT-125 "não é irmã" porque a folha dela mostra 100 kHz. Os relatórios de teste mostram, porém, a mesma família de peças (2SK2850 Fuji, IRFP450, HFA08TB60, BYQ28-200). **[dedução]** Plataforma mecânica e de semicondutores parecida, controlador talvez diferente. Serve de comparação para peças, não para o circuito de partida.

---

## Tabela B — esquemas: o que existe e o que continua faltando

| Item | Situação | Link | Verificado? |
|---|---|---|---|
| Esquema da PPQ-1003D/PPQ-1003-R4 (oficial ou levantado) | **Continua inexistente em público.** O único desenho conhecido segue atrás de login no elforum (já registrado em `psu/12`) | — | — |
| Esquema típico Mean Well PFC+PWM forward com SCR1/SHR1/PC1/PC2 | **Novo**: Fig. 1.13 do manual técnico Mean Well, com texto de funcionamento | [PDF](https://www.power-supplies.com.au/files/mean-well-user-technical-manual.pdf) | Texto **sim**; desenho só como texto extraído |
| Classificação de topologia por modelo (Mean Well) | **Novo**: QP-150/QP-200 = mag-amp; S-100F/SP-150 = forward de chave única; PPS-200 = meia-ponte assimétrica | mesmo PDF, §1.9 | **Sim** |
| Esquema Mean Well PT-65C (mesma geração, sem PFC) | **Novo**: duas folhas desenhadas à mão | [radioskot (arquivo)](http://web.archive.org/web/20210802211621/https://radioskot.ru/forum/3-6666-1); [EEVblog](https://www.eevblog.com/forum/repair/schematic-needed-for-smps-mean-well-pt-45/) | Imagens **não abertas** (bloqueio de imagens nesta sessão) |
| Esquema de fonte 12 V 20 A com FAN4803 | **Novo**: imagem no StackExchange | [SE 652964](https://electronics.stackexchange.com/questions/652964/which-resistor-can-be-replaced-by-a-potentiometer-to-adjust-the-current-on-this) | Imagem **não aberta** |
| Listas de peças críticas de irmãs (QP-150, PPS-125, PPT-125) | **Novo** (ver A5–A7) | links na Tabela A | **Sim** |
| Esquemas de PQ-100, QP-100, PD-110, PT-100, SP-150, LPP-150 | **Não encontrados** | — | — |

---

## Tabela C — onde comprar (Brasil primeiro). Só o que é novo ou foi conferido de novo em 07/12/2026

| Onde | Peça | Estado | Preço | Observação | Verificado? |
|---|---|---|---|---|---|
| [Printertec (MG)](https://www.printertec.com.br/fonte-hp-dsj-815-mfp---820-mfp---4200-scanner) | "Fonte HP DSJ 815 MFP / 820 MFP / 4200 Scanner"; códigos Q1261-60001, Q1277-60090, Q1278-60072, PPQ-1003N-R1 | não informado | **R$ 2.055,90** | Ainda no ar em 07/12/2026. Única oferta no Brasil. Perguntar o estado e se tem saída de 24 V | **Sim** (página lida) |
| Mercado Livre / Amazon BR / outras buscas BR | PPQ-1003D, Q1278-60072, Q1277-60090 | — | — | Nada encontrado (busca de 07/12/2026) | Sim (ausência) |
| [HP Parts Store (UK)](https://www.hp.com/gb-en/parts-store/psu-sv) | **Q1277-60090 "PSU SV"** | — | "Non orderable" | **Compatível, segundo a HP, com 4200 Scanner, 815mfp, cc800ps, 5500mfp**, 4500/4520, 820 MFP, T1100/T1120 | **Sim** |
| [LPS Computer (EUA)](https://www.lpscomputer.com/products/q1277-60090-designjet-820mfp-t1100mfp-4500mfp-power-supply) | Q1277-60090 (também Q1261-60001) | recondicionada, testada ligada, 12 meses | **US$ 125,96** | A LPS lista só scanners 820/4500/HD/T1100/T1120/T1200; a HP acrescenta 4200/815mfp | **Sim** |
| [LPS Computer](https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply) | Q1278-60072 | recondicionada | US$ 80,96 | Mesmo preço do arquivo 13 (conferido de novo, sem cache) | **Sim** |
| [Wide Image Solutions (EUA)](https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-refurbished) | Q1278-60072 | **recondicionada** | **US$ 188,95** | Variante "refurbished" que não constava (só a "new", US$ 217,53) | **Sim** (preço na meta da página) |
| [Wide Image Solutions](https://wideimagesolutions.com/products/power-supply-unit-for-the-hp-designjet-820mfp-815mfp-4500-4520-5500mfp-t1120-t1100-series-q1277-60090-refurbished) | Q1277-60090 | recondicionada / nova | US$ 217 / US$ 310 | O título já cita "815mfp, 5500mfp" | **Não verificado** (só trecho de busca) |
| [eBay.it 227642151231](https://www.ebay.it/itm/227642151231) | Q1277-60090 | usada | **€ 156,13** | Título igual ao da LPS (provável revenda) | Sim (resultado de busca estruturada; anúncio não aberto) |
| [eBay.it 137263845749](https://www.ebay.it/itm/137263845749) | Q1277-60090 | recondicionada | € 307,06 | | Sim (resultado de busca estruturada) |
| [eBay.de 307273258817](https://www.ebay.de/itm/307273258817) | "MEAN WELL PPQ-1003N-R1" | nova, sem caixa original | **€ 45** + oferta | Vendedor mi_led, Przemyśl (PL), 2 unidades, **envia só para a Alemanha**, sem devolução. A letra de saída (A/B/C/**D**) **não** aparece | **Sim** (anúncio lido via provedor eBay) |
| [eBay.pl 201819353555](https://www.ebay.pl/itm/201819353555) / [eBay.pl 117048039166](https://www.ebay.pl/itm/117048039166) | PPQ-1003**A** (3,3/5/12/−5 V) / PPQ-1003**B** | novas | 246,55 zł / 103,63 zł | **Não servem como estão:** sem 24 V. Servem só como doadoras de placa/peças | Sim (resultado de busca) |
| [TRUMPower / Tumbler Technologies](https://www.alldatasheet.com/datasheet-pdf/pdf/290837/TRUMPOWER/PPQ-1003D.html) | "PPQ-1003D" com marca TRUMPower | — | — | Rebrand com o mesmo nome. Mais um termo para buscar em sucata e surplus. Estoque não achado | Página da datasheet **sim**; estoque **não** |
| [contexparts.com, peças descontinuadas](https://www.contexparts.com/discontinued-model/) | **0080A058R01 "Switch Mode Power Supply, Adjusted"** e 0080A074R01 "Power Supply (SMPS) – 1" | descontinuadas | — | O 0080A074R01 aparece como "Power Supply #2" por US$ 585 na [wholesalescanners](https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html). Modelo de scanner não dito | **Sim** (listas lidas); ligação com a PPQ-1003D: **dedução** |
| Yahoo Leilões JP / 1688 / Mercari | PPQ-1003 | — | — | Zero resultados | Sim (ausência) |

### Leitura da Tabela C [dedução]

- **A Q1277-60090 é a melhor pista nova de reposição.** A HP a declara compatível com o 4200/815mfp. Ela vem de scanners mais comuns (4500, 820mfp, T1100/T1120 MFP). Um vendedor naval chama essa placa de "PPQ-1003-R4" (já no repositório). Antes de comprar, confirmar com o vendedor: (1) as quatro saídas 3,3/5/12/**24 V**; (2) o conector de saída igual ao da nossa (8 vias + 4 vias); (3) se vem só a placa ou o conjunto com chave e filtro.
- **"PPQ-1003N-R1"** aparece agora em dois lugares independentes (Printertec e eBay.de/.it/.es). O "N" bate com o reprojeto de 2012 visto no datasheet (arquivo `psu/01`). É uma versão posterior da mesma família, não um erro de digitação. A letra de saída continua desconhecida.
- **Ordem prática:** (a) LPS Q1278-60072 recondicionada (US$ 80,96), a mais barata e com o código exato; (b) LPS Q1277-60090 (US$ 125,96), se a primeira acabar; (c) Printertec, se o prazo de importação não servir. O custo de importação está no arquivo 13.

---

## O que procurei e não achei

- Esquema, BOM ou manual de serviço da PPQ-1003/PPQ-1003D/PPQ-1003N em qualquer língua (inglês, russo, polonês, alemão, chinês, japonês, espanhol, italiano, francês).
- Relato de 815mfp/4200/cc800ps/4500 ou Contex (Chameleon, Cougar, Crystal, Magnum, FSS) com partida intermitente e peça culpada nomeada (fora os que já estão no repositório).
- Esquemas de PQ-100, QP-100/150, PD-110, PT-100, SP-150, LPP-150.
- PPQ-1003D ou Q1278-60072 no Mercado Livre, na Amazon BR, no Yahoo Leilões JP, no 1688 ou no Mercari.
- Significado e modelo de scanner do Contex 0080A074R01.
- Imagens: nenhuma imagem abriu nesta sessão (proxy 403 em eevblog, i.sstatic.net e web.archive.org direto). Os esquemas da PT-65C e da fonte FAN4803 do StackExchange ficam como pistas para abrir num navegador.

## Pistas para o Rafael abrir à mão (navegador comum)

1. Esquema PT-65C: anexos 1442035 e 1442041 do tópico do EEVblog (link na Tabela B). Comparar a área de SHR1/SCR/opto com a nossa placa.
2. Esquema FAN4803 12 V 20 A do StackExchange (imagem qZZdR.png): ver se o circuito de partida usa transistor + zener, como o relatado no elforum para a PPQ.
3. Manual técnico Mean Well, Fig. 1.13 (página 1-14 do PDF): conferir para qual pino do combo o SCR1 puxa a referência e procurar o mesmo caminho na nossa placa.
4. Perguntar à LPS (sales@lpscomputer.com, contato público da página) se a Q1277-60090 tem 24 V e o mesmo conector da Q1278-60072.

## Fontes desta rodada (todas citadas acima)

- Mean Well, *Switching Power Supply Technical Manual* (cópia power-supplies.com.au): https://www.power-supplies.com.au/files/mean-well-user-technical-manual.pdf
- Relatório QP-150: https://manuals.plus/m/4a2819c167cbedf6be6236ba94260f4a23b2399d595119cf4dee6fc876e631cd
- Relatório PPS-125: https://www.jameco.com/Jameco/Products/ProdDS/374089.pdf
- Relatório PPT-125C: https://www.jameco.com/Jameco/Products/ProdDS/301495QT.pdf
- radioskot PT-65 (arquivo): http://web.archive.org/web/20210802211621/https://radioskot.ru/forum/3-6666-1
- EEVblog PT-45/PT-65: https://www.eevblog.com/forum/repair/schematic-needed-for-smps-mean-well-pt-45/
- StackExchange FAN4803: https://electronics.stackexchange.com/questions/652964/
- Reddit FAN4803: https://www.reddit.com/r/AskElectronics/comments/bhdgxq/
- HP Parts Store Q1277-60090: https://www.hp.com/gb-en/parts-store/psu-sv
- LPS Q1277-60090: https://www.lpscomputer.com/products/q1277-60090-designjet-820mfp-t1100mfp-4500mfp-power-supply
- Wide Image Q1278-60072 recondicionada: https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-refurbished
- PartsHere Q1278-60072: http://www.partshere.com/online/detail.asp?partno=Q1278-60072
- Printertec: https://www.printertec.com.br/fonte-hp-dsj-815-mfp---820-mfp---4200-scanner
- eBay.de PPQ-1003N-R1: https://www.ebay.de/itm/307273258817
- contexparts (descontinuadas): https://www.contexparts.com/discontinued-model/
- wholesalescanners (Contex): https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html
- TRUMPower PPQ-1003D: https://www.alldatasheet.com/datasheet-pdf/pdf/290837/TRUMPOWER/PPQ-1003D.html
