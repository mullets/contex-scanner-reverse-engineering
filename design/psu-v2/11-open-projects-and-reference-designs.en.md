# 11 - Open projects and reference designs that already solve part of the problem

Versão em português (principal): [11-open-projects-and-reference-designs.md](11-open-projects-and-reference-designs.md)

Web search on 5 Dec 2026. Labels: VERIFIED (read on the page or in the search result text), UNVERIFIED (not opened or not confirmed). Nothing here was tested.

## Resumo (pt-BR)

- A comunidade de computadores antigos (Mac 68k, Amiga, Apple II, PC XT/AT) já resolveu o mesmo problema: trocar uma fonte multitrilho velha por uma fonte Mean Well comprada pronta, mais uma placa pequena de adaptação. É o caminho mais parecido com o nosso.
- A TI tem projetos de referência abertos com a mesma arquitetura que escolhemos (entrada de 24 V, fusível eletrônico na entrada, conversores redutores, ordem de subida e aviso de falha de energia), mas com correntes menores (3 A).
- Há um produto pronto, o PN Labs Power Pal (14,5-52 V para 12 / 5 / 3,3 V, até 160 W), que cobre quase tudo; falta confirmar se o 5 V ajusta para 5,3 V e se chega ao Brasil.
- Nenhum projeto aberto achado entrega exatamente 5,3 V / 10 A + 3,3 V / 10 A + 12 V + 24 V. O que dá para aproveitar: a arquitetura dos projetos da TI e a solução "Mean Well + adaptador" dos computadores antigos.

## 1. Vintage-computer PSU replacements (closest in spirit)

| Project | What it does | Files | Label |
|---|---|---|---|
| CayMac "Power Up" IIsi / LC-style Mean Well PSU replacement | PCB kit that fits the original PSU housing and uses separate Mean Well IRM modules (e.g. IRM-60-5 for 5 V 10 A, IRM-10-12 for 12 V) plus a relay | Sold as PCB kits; design-file availability not checked | VERIFIED (tinkerdifferent.com build threads) |
| Macintosh IIcx ATX PSU (PCBWay shared project, J. Lazarewicz, 2021) | Mean Well 12 V AC-DC + picoPSU adapted to the original 10-pin connector, inside the original housing | PCB orderable from PCBWay; schematic/Gerber download not stated; CC BY-NC | VERIFIED (pcbway.com project page) |
| 68kmla thread "designing the ideal ATX power supply replacement for vintage Macs" | Discussion converging on: regulated 12 V supply + DC-DC converters for the other rails; notes on cross-regulation of ATX units under unbalanced 5 V/12 V load | Discussion only | VERIFIED (68kmla.org) |
| ATX4VC (dekuNukem) | ATX 24-pin to fused +12/+5/+3.3 V and low-current -5/-12 V for vintage hardware | Open source per the project; sold on Tindie | VERIFIED (Tindie, Hackster) |
| ATX2AT Smart Converter (Doc TB) | ATX to AT with current monitoring and programmable over-current reaction time | Open source per Hackaday article | VERIFIED (Hackaday) |
| Amiga 500 replacement with Mean Well GP50A (techtravels.org) | Adds minimum-load resistors on +12 V and -12 V because the Mean Well unit needs them to stay in spec | Build article | VERIFIED |

Relevance: the "certified Mean Well unit + small adapter board in the original housing" pattern is proven many times. The Amiga build also shows the minimum-load issue we suspect on our PPQ.

## 2. TI reference designs with our architecture (24 V in, eFuse, bucks, sequencing)

| Design | Content | Relevance | Label |
|---|---|---|---|
| TIDA-010009, 24-V input auxiliary supply for servo drives | Industrial eFuse at the input (programmable UV/OV, reverse polarity, short-circuit), LMR33630 sync buck 5 V / 3 A, TPS26630 eFuse on a 24 V / 2 A output, 3.3 / 2.5 / 1.2 V rails with 10 ms sequencing; 114 x 77.47 mm; design files published by TI | Same architecture as our board, lower current; eFuse + sequencing blocks reusable | VERIFIED (ti.com tool page and TIDUED0) |
| TIDA-010011, power architecture for protection-relay processor module | 5/12/24 V input; TPS2660 eFuse on 24 V, TPS2595 eFuses, sequencer, TPS3705 power-fail supervisor, several buck converters and modules | Power-fail detection and eFuse layout examples | VERIFIED (ti.com, TIDUEL1) |
| TIDA-010255 (TIDUF28) | 24 V ±20 % in, non-isolated 12 V, 5 V, 3.3 V point-of-load rails, reverse-polarity diode | Simple 24 V to 12/5/3.3 V example | VERIFIED |
| TIDT398 | Automotive reference: 3.3 V and 5 V outputs, each to 20 A | High-current 3.3/5 V layout and parts | VERIFIED (title/description only) |

## 3. Open hobby boards (lower current, layout reference only)

| Project | Rails | Label |
|---|---|---|
| red-scorp/DC-DC (GitHub) | LM3150 buck modules: 3.3 V, 5 V, 12 V at 5 A (10 A peak), 40 x 24 mm; CAM, BOM and JLCPCB pick-and-place files | VERIFIED |
| electronics-lab EL154163 | 18-24 V in, 3.3 / 5 / 12 V out, open hardware with Gerbers | VERIFIED (current not read) |
| MUREX Power Board v2.0 (ROV) | 12 V / 5 V / 3.3 V, TPS568230-based, KiCad schematic PDF | VERIFIED |
| Reddit r/arduino "Buck converter with 3 high-current outputs" | 13-24 V in; 12 V 4 A, 5 V 10 A, 3.3 V 8 A | VERIFIED (post text); design files not found |

## 4. Ready-made product worth checking

- **PN Labs Power Pal**: 14.5-52 V input to 12 V, 5 V and 3.3 V outputs, 160 W continuous / 250 W peak, built-in protections and soft-start (RobotShop listing). With a 24 V Mean Well unit it would cover 12, 5 and 3.3 V; 24 V would come straight from the bus. UNVERIFIED: whether the 5 V output can be trimmed to 5.3 V, per-rail currents, sequencing/PG, and availability or import to Brazil.
- DFRobot DFR1015 (selectable 3.3/5/9/12 V, 5 A max with heatsink): too small for the 10 A rails.

## 5. What this means for our plan

1. The staged plan of report 10 is backed by what others did: certified Mean Well unit(s) plus a small adapter, before any custom high-current board.
2. If a custom board is still needed, start from TIDA-010009 / TIDA-010011 blocks (input eFuse, sequencing, power-fail) and scale the 5.3 V and 3.3 V stages to 10 A with the parts from reports 03 and 04.
3. The Power Pal is the one off-the-shelf product that could replace three of our four rails in one unit; check the 5.3 V trim and Brazilian availability before anything else.
