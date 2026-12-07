# 08 — Comparação SUC-RAFA × SUC-VAGNER (SUCF01) e outras fotos de SUC no repositório

**Data:** 7/dez/2026, noite. **Rótulos:** [fato] = lido em foto ou arquivo citado; [dedução] = raciocínio meu; [não verificado] = falta dado.

## Resumo

1. **Não há no repositório nenhuma foto da placa principal do Vagner.** Toda foto de SUC no repositório é da SUC-RAFA, inclusive as de 5–6/dez que deram origem a `analysis/pt-BR-raw/componentes.md` e aos mapas `hardware/maps/`. A comparação física pedida **não pode ser feita** hoje; só a comparação lógica (logs do console).
2. A etiqueta "SUCF01" sobre o APEX da SUC-RAFA não bate com o boot "SUCF00 / REV 00h". A explicação mais provável é que a etiqueta é de lote/montagem e o valor do boot vem de chaves ou resistores lidos pelo firmware, não da etiqueta (dedução, ver §3).
3. Uma correção para o repositório: o FLEX da SUC-RAFA é **EPF6010ATC100-3**, não EPF6016 como diz `componentes.md`.

## 1. Quais fotos de SUC existem e de qual placa são

| Fonte | Placa | Prova |
|---|---|---|
| `hardware/photos/2026-12-07_suc-rafa/suc-rafa-01..18.jpg` | SUC-RAFA | [fato] LEIAME da pasta |
| `hardware/maps/01..06_*.png`, `mapa_cpu_foto*.png` (commit inicial de 5/dez) | **SUC-RAFA** | [fato] o mapa 01 mostra as mesmas etiquetas "SUCF01" e "605218B070" no IC69 e a mesma etiqueta "VIIMONVIIFCT" com o **mesmo número escrito à mão** (mesmo traço) que a suc-rafa-01; a CPU tem a mesma marcação de lote (QU80386EX25, "L6040A73", "TB") que a suc-rafa-12. [fato] As placas do Vagner só chegaram em 7/dez (`hardware/inventario-placas.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md` linha 65) |
| `analysis/pt-BR-raw/componentes.md` (fotos 16a938d3, fd5bb7dd etc.) | **SUC-RAFA** | [dedução forte] mesmas etiquetas; fotos de 5–6/dez, antes do empréstimo. O título "Placa-mãe SUCF01" vem da etiqueta, não do boot |
| `hardware/hackaday/capa.jpg`, `hardware/photos/2026-12-05_*` | não são SUC | [fato] câmera, IMDB, painel, chaves DIP, plaqueta, placa do PC |
| SUC-VAGNER | — | **nenhuma foto**; só `hardware/ids-placas-vagner.md` (console) |

[dedução] Onde o repositório diz "fotos da placa SUCF01" (ex.: `research/noite-2026-12-06/49-causa-comum-hawk.md`, `23-sucf01-partida.md`), a placa fotografada é a SUC-RAFA (boot SUCF00). Vale anotar isso nesses arquivos quando forem revistos.

## 2. Comparação lógica (único dado que existe da SUC-VAGNER)

| Item | SUC-RAFA | SUC-VAGNER | Fonte |
|---|---|---|---|
| "Hardware:" | SUCF00 | SUCF01 | [fato] logs boot 6 e boot 1 |
| REV (chave) | 00h | 01h | [fato] idem |
| KBD | 1Bh | 1Bh | [fato] |
| SCSI | DBh → D2h (PMB) | DBh | [fato] |
| VAR | não anotado aqui | 06h | [fato] ids-placas-vagner.md; [não verificado] na SUC-RAFA (conferir no log do boot 6) |
| Boot / Firmware / Executable | 0041 / 0077 / 1335 | 0041 / 0077 / 1335 | [fato] iguais |
| FPGA code | 0021 (29/ago/2005) | 0026 (05/jul/2004) | [fato] |
| Início da área de FPGA | 150000h | 160000h | [fato] |
| Carga do FPGA das câmeras com CBIA | OK | 40-76 | [fato] |
| Digitalizações / boots | 2513 / 567 | 4946 / 536 | [fato] SafeRam |

## 3. Etiquetas e serigrafia da SUC-RAFA (para comparar quando houver fotos da outra)

| Item | Leitura | Foto |
|---|---|---|
| Serigrafia do verso | "6732D-2" | [fato] suc-rafa-18 |
| Verso, borda | carimbo "4785" e marca de fabricante de PCI (ilegível) | [fato] suc-rafa-16 |
| Verso | "RAFO 30/11" à mão (caneta) | [fato] suc-rafa-15/16 |
| IC69 APEX EP20K200EFC484 | etiquetas "SUCF01" e "605218B070" | [fato] suc-rafa-01/02 |
| Canto do J24 | etiqueta "VIIMONVIIFCT" + número à mão (não transcrito aqui) | [fato] suc-rafa-01 |
| IC4 / IC5 / IC36 | etiquetas "SUC.001-1" / "SUC.008-1" / "SUC.006-1" | [fato] suc-rafa-02/04 |
| IC47 FLEX | **EPF6010ATC100-3** | [fato] suc-rafa-02/12 (corrige "EPF6016" de componentes.md) |
| IC2 CPU | Intel QU80386EX25, lote "L6040A73", "TB" | [fato] suc-rafa-12; mesma marcação no mapa 01 de 5/dez |
| IC6/IC7 | ST M68AW511 AM70NC6 | [fato] suc-rafa-12 |
| IC76 | MIC29302WU | [fato] suc-rafa-09 |
| SW1, SW2 | pegadas **sem chave** (só pads) | [fato] suc-rafa-04/13 |
| IC72, J24 | não montados | [fato] suc-rafa-01/02 |
| J20, J22 | não existem | [fato] componentes.md, confirmado nas fotos novas |
| Eletrolíticos | Y1409 330 µF 6 V, Y1275 100 µF 6 V, Y1261 47 µF 16 V, 22 µF pequenos; marca e série iguais em toda a placa | [fato] suc-rafa-01/02/04 |

### O que as etiquetas podem significar

- [dedução] **"SUCF01" no APEX ≠ "SUCF00" no boot.** O boot imprime o nome a partir de uma leitura de hardware (REV 00h × 01h) e da tabela do firmware, não da etiqueta. Hipóteses, em ordem: (a) a etiqueta é do programa/lote de montagem e a revisão lida vem de resistores/pontes que diferem entre lotes; (b) a placa teve a etiqueta trocada em reparo; (c) o REV vem de algo alterado no retrabalho. Sem foto da SUC-VAGNER não dá para decidir.
- [dedução] **SW1/SW2 vazios** na SUC-RAFA: se a SUC-VAGNER tiver chaves montadas, ou pontes/resistores diferentes perto de Q1–Q8 e das redes 4701/1001, isso explicaria REV 00h × 01h. É o primeiro ponto a fotografar nela.
- [dedução] **6732D-2**: o "D" e o "-2" parecem revisão do desenho da PCI (a câmera é "6733E-05", camera-a-01). Se a SUC-VAGNER for "6732D-2" também, a diferença F00/F01 não é de layout; se for outra letra/número, é revisão de hardware real.
- [dedução] **FPGA 0021 × 0026** é diferença de flash, não de componente: o pacote 0021 começa em 150000h (área maior) e carrega as CBIA; o 0026 traz CB Altera (CBEA). Isso indica para que câmeras cada placa foi programada, não necessariamente uma revisão de hardware. Não se sabe se o firmware exige REV 00h para o 0021 ou REV 01h para o 0026.
- [dedução] **CPU trocada** (relato do Rafael) já estava trocada em 5/dez (mesma marcação nas duas datas). Lote "L6040…" sugere chip de 2006 em diante, posterior ao FPGA 0021 (2005); compatível com troca, mas o código de lote da Intel não foi decodificado [não verificado]. Comparar com a CPU da SUC-VAGNER diria se a original era de outro lote.
- [fato] **Resíduo de fluxo** em volta de IC2, IC3, IC47, IC8 e das memórias (suc-rafa-06/07/08) e resíduo esbranquiçado no verso (suc-rafa-16). [dedução] Marca do retrabalho da CPU e talvez da trilha morta; não muda revisão, mas pode causar fuga. A SUC-VAGNER servirá de referência "limpa".
- [não verificado] **Recap**: os eletrolíticos são todos da mesma série (Y1409/Y1275/Y1261). Se o recap trocou por iguais, a foto não mostra. Comparar com a SUC-VAGNER (série e cor de manga diferentes indicariam qual é original).

## 4. As fotos da placa do Vagner bastam?

**Não existem.** Antes de devolver a SUC-VAGNER, fotografar (mesma luz e enquadramento da série suc-rafa, com régua ou etiqueta de referência):

1. Vista geral do lado dos componentes e do verso, inteira, foto reta.
2. Verso: serigrafia do número da PCI (equivalente ao "6732D-2") e o carimbo/código de fabricante na borda.
3. Etiquetas: IC69 (APEX, as duas etiquetas), IC4, IC5, IC36, e a etiqueta "VIIMON…" do canto do J24.
4. **SW1/SW2 e área Q1–Q8 com redes 4701/1001** (macro, luz rasante): chaves montadas? pontes? resistores a mais/menos?
5. IC47 (FLEX: 6010 ou 6016?), IC2 (lote da CPU), IC6/IC7, IC76.
6. Pegadas IC72 e J24 e a região de J12/GND3.
7. Eletrolíticos: série e valores em pelo menos um de cada tipo (330/100/47/22 µF).
8. Qualquer fio, componente por cima de pads ou resíduo de retrabalho.

Com isso dá para fechar: (a) se F00/F01 é revisão de PCI, de montagem (chaves/resistores) ou só de etiqueta; (b) se a CPU da SUC-RAFA é de lote diferente; (c) se o recap mudou componentes.

## Fontes

- Fotos: `hardware/photos/2026-12-07_suc-rafa/` (01, 02, 04, 06, 07, 09, 12, 13, 15, 16, 18); `hardware/maps/01_visao_geral.png`.
- `hardware/ids-placas-vagner.md`, `hardware/inventario-placas.md`, `analysis/pt-BR-raw/componentes.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `hardware/photos/2026-12-07_camera-a/LEIAME.md`.
