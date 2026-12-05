# Power supply research: Mean Well PPQ-1003D (5 Dec 2026)

Ten web-research reports on the scanner's power supply. Each starts with a pt-BR summary and gives a source URL per claim, labelled VERIFIED (read on the page), REPORTED (forum anecdote) or UNVERIFIED. Nothing here was measured on our unit; the causes below are candidates, not conclusions.

Dez relatórios de pesquisa sobre a fonte do scanner. Cada um começa com resumo em pt-BR e traz o link de cada afirmação. Nada aqui foi medido na nossa unidade; as causas abaixo são candidatas, não conclusões.

| # | Report | Subject |
|---|---|---|
| 01 | [ppq-1003d-datasheet-family](01-ppq-1003d-datasheet-family.md) | Datasheet revisions, pinouts, protections, EOL |
| 02 | [fan4803-controller](02-fan4803-controller.md) | Controller IC: UVLO, start-up, -1 vs -2 |
| 03 | [repair-reports-meanwell](03-repair-reports-meanwell.md) | Forum repair cases |
| 04 | [contex-scanner-psu-reports](04-contex-scanner-psu-reports.md) | Reports on Contex/HP scanners, service manual section 3.3 |
| 05 | [capacitors-and-brazil-sources](05-capacitors-and-brazil-sources.md) | What the photos show, capacitor series, where to buy in Brazil |
| 06 | [optocoupler-tl431-feedback](06-optocoupler-tl431-feedback.md) | Feedback loop ageing and replacement |
| 07 | [startup-minload-protections](07-startup-minload-protections.md) | Start-up mechanisms and oscilloscope test plan |
| 08 | [load-requirements-and-ripple-measurement](08-load-requirements-and-ripple-measurement.md) | What the board needs; how to measure ripple; pass/fail table |
| 09 | [replacement-options-brazil](09-replacement-options-brazil.md) | Fallback supplies available in Brazil |
| 10 | [firewire-and-supply-noise](10-firewire-and-supply-noise.md) | Evidence for and against "PSU noise breaks FireWire" |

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
