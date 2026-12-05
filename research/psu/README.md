# Pesquisa da fonte / Power supply research: Mean Well PPQ-1003D (5 dez 2026)

Dez relatórios de pesquisa sobre a fonte do scanner. Cada um está em português (o original em inglês fica no arquivo `.en.md` ao lado) e traz o link de cada afirmação. Nada aqui foi medido na nossa unidade; as causas abaixo são candidatas, não conclusões.

Ten web-research reports on the scanner's power supply. Each is in Portuguese, with the English original in a `.en.md` file, and gives a source URL per claim, labelled VERIFIED (read on the page), REPORTED (forum anecdote) or UNVERIFIED. Nothing here was measured on our unit; the causes below are candidates, not conclusions.

| # | Relatório | Assunto |
|---|---|---|
| 01 | [ppq-1003d-datasheet-family](01-ppq-1003d-datasheet-family.md) | Revisões do datasheet, pinagens, proteções, fim de linha |
| 02 | [fan4803-controller](02-fan4803-controller.md) | CI controlador: UVLO, partida, -1 x -2 |
| 03 | [repair-reports-meanwell](03-repair-reports-meanwell.md) | Casos de reparo em fóruns |
| 04 | [contex-scanner-psu-reports](04-contex-scanner-psu-reports.md) | Relatos em scanners Contex/HP, seção 3.3 do manual de serviço |
| 05 | [capacitors-and-brazil-sources](05-capacitors-and-brazil-sources.md) | O que as fotos mostram, séries de capacitores, onde comprar no Brasil |
| 06 | [optocoupler-tl431-feedback](06-optocoupler-tl431-feedback.md) | Envelhecimento e troca da malha de realimentação |
| 07 | [startup-minload-protections](07-startup-minload-protections.md) | Mecanismos de partida e plano de testes com osciloscópio |
| 08 | [load-requirements-and-ripple-measurement](08-load-requirements-and-ripple-measurement.md) | O que a placa precisa; como medir ripple; tabela de aprovação |
| 09 | [replacement-options-brazil](09-replacement-options-brazil.md) | Fontes substitutas disponíveis no Brasil |
| 10 | [firewire-and-supply-noise](10-firewire-and-supply-noise.md) | Evidências a favor e contra "ruído da fonte derruba o FireWire" |

## Síntese (pt-BR)

**Fatos documentados da fonte**
- Carga mínima: 2 A no +5 V e 0,2 A no +12 V. Abaixo disso, a Mean Well diz que as saídas podem ficar instáveis ou fora da tolerância.
- A proteção de sobretensão (3,6-4,3 V no trilho de 3,3 V; 5,75-6,75 V no de 5 V) trava até religar a rede. A sobrecarga volta sozinha.
- Liga em 800 ms, rampa de 50 ms. Ripple especificado: 100 mVpp (3,3/5 V) e 150 mVpp (12/24 V), medido com limite de 20 MHz, par trançado de 30 cm e 0,1 µF + 47 µF no ponto.
- Os conectores da fonte são JST VH de 3,96 mm; o Mini-Fit é o J18 da placa. São dois conjuntos de contatos em série. A numeração dos pinos difere entre a folha de dados e o manual: confirmar no multímetro.
- Diagrama de blocos: partida ativa, regulador magnético no 3,3 V, dois optoacopladores (realimentação e sobretensão). Nas fotos, U1/U2 e a referência SHR1 estão ilegíveis. Uma unidade irmã num fórum tinha PC123 e HA17358A (relato).
- Manual, seção 3.3: 3,3 V ±0,1; 5,3 V +0/-0,1; trimpots SVR1 (5,3 V) e SVR2 (3,3 V); fusível F4A.
- FAN4803: liga com 12 V no VCC, desliga em 9,1 V. Sem partida suave no PWM. Versões -1 e -2 não são intercambiáveis. CI obsoleto.
- Produto fora de linha, sem substituta direta.

**Relatos do mesmo defeito**
- Outro HP 815mfp só partia religando a alimentação da placa; o técnico chama essas fontes de notoriamente ruins. Nenhuma peça apontada.
- Uma PPQ-1003D de um HP cc800ps: saídas oscilam, sem defeito visível, sem solução.
- Culpados mais citados: eletrolítico do VCC do controlador, eletrolíticos do secundário, proteção travando. Em dois relatos o recap não resolveu.

**Mecanismos candidatos na nossa unidade (nenhum provado)**
1. Capacitor do VCC ou caminho de partida do FAN4803 fracos, com partida em soluços.
2. +5 V abaixo da carga mínima de 2 A enquanto a placa está em reset.
3. Rampa com degrau ou recuo (capacitores de saída envelhecidos). A rampa nominal de 50 ms cabe no limite de 100 ms das FPGAs.
4. Pico na partida travando a sobretensão. Enfraquecido pelos 4,95 V medidos numa partida falha e porque religar o lado DC não destrava; não descartado.
5. Resistência de contato (JST VH + Mini-Fit). Enfraquecido.
6. Sensibilidade do reset da placa (gerador não identificado; firmware sem watchdog).

**FireWire e a fonte**: nem provado nem refutado. A leitura do nome em três PCs sugere que o básico funciona. O Código 10 só diz que um driver recusou iniciar; o código real só aparece do Windows 8 em diante. Teste decisivo: Linux com registro detalhado e depois A-B-A com fonte limpa.

**O que muda no plano**
- Antes de tudo: medir de novo 3,3 V e 5,3 V na placa (um post do dono de nov/2024 registra 3,3 V em 2,9 V e 5 V em 5,5 V antes do ajuste).
- Nas capturas de partida ruim, procurar também pico acima de 5,75 V no 5 V e de 3,6 V no 3,3 V, e degrau ou recuo na rampa.
- Medir a corrente real do scanner por trilho.
- Trocar os dois optoacopladores pelo mesmo código e faixa de ganho; ler a marcação da referência antes de comprar. Não esperar que isso sozinho resolva.
- Inspecionar e refazer também os terminais JST VH.
- Medir o pino 7 do FAN4803 é medida no **primário**: só com transformador de isolamento, ou não medir.
- A lista de compra só fecha depois de ler os capacitores de saída, U1/U2 e SHR1 na bancada.

## Synthesis (EN)

**Documented facts about the PSU**
- Minimum load: 2 A on +5 V, 0.2 A on +12 V. Below it, Mean Well says outputs may be unstable or out of tolerance.
- Over-voltage protection (3.6-4.3 V on the 3.3 V rail, 5.75-6.75 V on the 5 V rail) latches until AC is cycled. Overload recovers by itself (hiccup on the older datasheet, constant current on newer ones).
- Set-up 800 ms, rise 50 ms. Ripple spec 100 mVpp (3.3/5 V), 150 mVpp (12/24 V), measured by Mean Well with 20 MHz limit, 12" twisted pair, 0.1 µF + 47 µF at the point.
- PSU connectors are JST VH 3.96 mm (CN2 5-pin, CN3 8-pin). The Mini-Fit is on the scanner board (J18), so there are two sets of contacts in series. Pin numbering differs between the datasheet and the service manual: confirm with a meter.
- Block diagram: active start circuit, mag-amp on 3.3 V, two optocouplers (feedback and OVP). Photos show U1/U2 (DIP-4) and reference SHR1 (TO-92), markings unreadable. A sibling unit in a forum thread carried PC123 and HA17358A (REPORTED).
- Service manual section 3.3: 3.3 V ±0.1, 5.3 V +0/-0.1, trimmers SVR1 (5.3 V) and SVR2 (3.3 V), fuse F4A.
- FAN4803: starts at 12 V VCC, stops at 9.1 V, start-up current 0.2 mA typ. No PFC-OK gating and no PWM soft-start. -1 and -2 differ in PWM frequency and are not interchangeable. The IC is obsolete.
- The product is discontinued and has no drop-in replacement.

**Reports on the same fault**
- Another HP 815mfp (copytechnet) only started after re-plugging the main-board supply; the technician there calls these PSUs notoriously bad. No part identified. (REPORTED)
- A PPQ-1003D from an HP cc800ps (Swedish forum): outputs cycle, no visible fault, unresolved. (REPORTED)
- Most-cited culprits for start faults across brands: controller VCC electrolytic, secondary electrolytics, a protection circuit latching. Start-up resistors measured good in the two Mean Well cases that checked. Recapping did not cure the fault in two reports. (REPORTED)

**Candidate mechanisms for our unit (none proven)**
1. Weak VCC capacitor / start-up path of the FAN4803 giving hiccup starts.
2. +5 V below its 2 A minimum load while the board is still in reset, so regulation is poor during the critical moment.
3. Non-monotonic ramp or dip during start (aged output capacitors). The nominal 50 ms ramp is within the FPGAs' 100 ms limit, so only a step or setback would matter.
4. Start-up overshoot tripping the OVP latch. Weakened by the 4.95 V reading on a failed start (the PSU was running) and by the fact that re-plugging the DC side cannot clear a primary latch; not excluded.
5. Contact resistance (JST VH + Mini-Fit). Weakened: the reading goes the wrong way for a resistive drop.
6. Board-side reset sensitivity (reset generator not identified; firmware has no watchdog).

**FireWire and the PSU**: neither proven nor refuted. The config ROM reads on three PCs, which suggests PHY, cable and ports work at the basic level. Code 10 only says a driver refused to start; the real status code is exposed only on Windows 8 or later. Decisive test: Linux with verbose FireWire logging, then A-B-A with a clean supply.

**What this changes in the plan**
- Before anything: re-measure 3.3 V and 5.3 V at the board (a Nov 2024 forum post by the owner records 3.3 V at 2.9 V and 5 V at 5.5 V before trimming).
- Scope captures on bad starts must also check for a peak above 5.75 V on 5 V and above 3.6 V on 3.3 V (OVP), and for steps or setbacks on the ramp.
- Measure the scanner's real current per rail (decides the minimum-load question and any replacement supply).
- Replace both optocouplers with the same part and CTR rank, and read the reference marking before ordering (TL431 and TLV431 are not interchangeable). Do not expect the opto swap alone to cure the fault.
- Inspect and re-terminate the JST VH side as well as the Mini-Fit.
- Probing FAN4803 pin 7 (VCC) is a **primary-side** measurement: isolation transformer mandatory, or skip it and infer from the secondary.
- The purchase list cannot be final until the output capacitors, U1/U2 and SHR1 are read on the bench.

---

# Segunda rodada / Round 2 (5 dez 2026, tarde)

| # | Relatório | Assunto |
|---|---|---|
| 11 | [threads-read-in-full](11-threads-read-in-full.md) | Todas as páginas dos tópicos conhecidos, mais novos |
| 12 | [schematic-hunt-and-siblings](12-schematic-hunt-and-siblings.md) | Busca de esquemas; descrição do circuito de partida num fórum |
| 13 | [controller-startup-deep-dive](13-controller-startup-deep-dive.md) | Falhas de partida em toda a família de controladores combinados |
| 14 | [magamp-minload-ovp-deep-dive](14-magamp-minload-ovp-deep-dive.md) | Mag-amp no 3,3 V, carga mínima, sobretensão; teste com carga |
| 15 | [photo-inventory-and-part-datasheets](15-photo-inventory-and-part-datasheets.md) | O que nossas fotos mostram; datasheets das peças; 13 fotos ainda faltam |

## O que a segunda rodada muda (pt-BR)

- **O recap sozinho dificilmente é a cura.** Um tópico do dono de jan/2026 registra o sintoma persistindo depois de recap profissional da fonte e troca da placa de interface (relato, a confirmar com o dono). As fotos mostram adesivo de oficina, soldas refeitas à mão (inclusive num CI de 8 pinos, provavelmente o controlador) e um capacitor diferente. Na família de controladores, nenhum relato confirmou o eletrolítico do VCC como culpado; os confirmados foram resistores do divisor do PFC sob cola condutiva, zener de 15 V em curto, eletrolítico do secundário, resistor do regulador de 3,3 V e o próprio CI.
- **Identidade da placa**: PPQ-1003-R4, projeto de 2001-11-02, carimbo 0309 (sugere 2003).
- **Circuito de partida, de um tópico romeno sobre a mesma placa (relato, não é a nossa unidade)**: 15 kΩ da rede retificada, regulador série com 2SC4242 e zener de 13,6 V, depois um enrolamento do indutor do PFC assume; VCC de cerca de 14,6 V. Eletrolíticos pequenos: 2 x 1 µF/50 V, 4,7 µF/50 V, 470 µF/25 V. O optoacoplador da sobretensão dispara um tiristor BT169D. Optoacopladores PC123S x2; TL431 + 2SA1020 no regulador de 3,3 V. Inferência do agente: a tensão de partida fica só uns 0,5 V acima do limiar de pior caso do controlador, então desvio no zener, no resistor de 15 kΩ ou no transistor deixaria a partida marginal.
- **Uma oficina espanhola** descreve partida aleatória ou dependente da temperatura como defeito típico da PPQ-1003-R4 em HP 815mfp, sem citar peça. Na unidade de outro técnico, ventoinha e lâmpada ligavam ao desligar o conector da placa principal.
- **Carga mínima ganha peso.** O 3,3 V é regulado por amplificador magnético, que só reduz tensão. Com o +5 V abaixo de 2 A, o 3,3 V perde folga; há dois casos documentados de carga digital que não parte por isso. 3,3 V em 2,9 V não é só trimpot (a faixa começa em 3,14 V).
- **Teste barato e decisivo antes de abrir a fonte**: carga de teste em paralelo com o scanner: 2,5 Ω / 25 W no trilho de 5,3 V (2,12 A; 11,2 W) e 56 Ω / 5 W no 12 V, poucos minutos por vez. Se a fonte original passar a partir sempre, a causa é carga mínima.
- **Lista de peças**: ainda aberta. O relatório 15 lista 13 fotos a refazer.

## What round 2 changes (EN)

- **A recap alone is unlikely to be the cure.** A Jan 2026 forum thread by the owner records the re-plug symptom persisting after a professional PSU recap and an interface-board swap (REPORTED, to be confirmed by the owner). Our photos show a repair-shop sticker, hand-reworked joints with burnt flux (including a DIP-8, probably the controller) and one non-matching capacitor. Across the controller family, no report confirmed the VCC electrolytic as the culprit; confirmed culprits were PFC divider resistors under conductive glue, a shorted 15 V zener, a secondary electrolytic, a 3.3 V regulator resistor and the IC itself.
- **Board identity**: PCB marked PPQ-1003-R4, design date 2001-11-02, stamp 0309 (suggests 2003). (VERIFIED in photo; year is a DEDUCTION.)
- **Start circuit, from a Romanian forum thread on the same board (REPORTED, not our unit)**: 15 kΩ from the rectified line into a 2SC4242 series regulator with a 13.6 V base zener, then a winding on the PFC choke takes over; VCC about 14.6 V running. Small electrolytics there: 2 x 1 µF/50 V, 4.7 µF/50 V, 470 µF/25 V. OVP optocoupler fires a BT169D thyristor (our SCR1 reads "?T169D"). Optocouplers PC123S x2, TL431 + 2SA1020 on the 3.3 V regulator. INFERENCE by the agent: the start voltage sits only about 0.5 V above the controller's worst-case turn-on threshold, so drift in the zener, the 15 kΩ resistor or the transistor could make starting marginal.
- **A Spanish repair shop** lists random or temperature-dependent start as a typical PPQ-1003-R4 fault in HP 815mfp units; no part named. Another technician's unit ran its fan and lamp once the main-board connector was unplugged.
- **Minimum load gains weight.** The 3.3 V output is a mag-amp post-regulator, which can only subtract voltage. With +5 V under its 2 A minimum the transformer pulse narrows and 3.3 V loses headroom; two documented cases of digital loads failing to start for this reason. A 3.3 V rail at 2.9 V cannot be the trimmer alone (its range starts at 3.14 V).
- **Cheap decisive test before opening the PSU**: add a dummy load in parallel with the scanner: 2.5 Ω / 25 W on the 5.3 V rail (2.12 A, 11.2 W) and 56 Ω / 5 W on 12 V, a few minutes at a time. If the original PSU then starts every time, the cause is minimum load.
- **Parts list**: still open. 13 specific re-photos are listed in report 15.
