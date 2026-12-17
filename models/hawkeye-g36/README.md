# Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A)

Pasta única do Hawk-Eye G36 da CAMP. Ela junta o que já estava espalhado no repositório (pesquisas de 6/dez, pacote de drivers, notas da fonte) com a pesquisa de 17/dez e os e-mails dos contatos. **A partir de 17/dez/2026 este é o modelo em foco** (o 815mfp já funciona com o PC).

Rótulos: **FATO** (documento, foto ou e-mail citado), **RELATO** (o que o Rafael viu), **MEDIDO**, **DEDUÇÃO**, **NÃO VERIFICADO**.
Não vão para o git: firmware, manuais em PDF e programas da Contex, nem o número de série do aparelho (ver `NOTICE.md`).

## Ficha

| Campo | Valor | Rótulo |
|---|---|---|
| Modelo | Contex Hawk-Eye G36, vendido também como Vidar Nova 36e; código **HC68A** | FATO (página da Contex) |
| Série na etiqueta | não vai para o git | — |
| Fabricação / venda | à venda de ~ago/2006 a 2008; a Global Scanning confirma "vendido até 2008" | FATO (e-mail Mads Bergmann, 16/dez/2026) |
| Família | 6ª geração Contex (mesmo firmware, ferramentas e códigos de erro do 815mfp e da série G600). Substituiu o Hawk-Eye Cx 36 (HA68A): mesmo corpo, outra placa de câmera, outra controladora e outra fonte | FATO (guia FSH/TSG/001; e-mail Graham 13/nov) |
| Câmera | **1 câmera (A)**, CCD quadrilinear (RGB + P&B), 48 bits cor / 16 bits cinza, 30 000 pixels | FATO (folheto Contex) |
| Largura | 36" (914 mm) de leitura; mídia até 44" (1118 mm); espessura até 12 mm | FATO (folheto) |
| Placas | **SUF** (controladora, SUFBdd), **LMF** (lâmpada + motor + gera o 3,3 V, LMFAdd), **CBM** (câmera, CBMAdd), **IMG** (FireWire + USB 2.0, IMGAdd), **SKD** (painel), **CRB** (smart card + chave DIP), "**SMPS tipo 2**" (fonte) | FATO (guia FSH/TSG/001) |
| Fonte | "SMPS tipo 2", fabricante desconhecido. Só 3 saídas no borne TB2: 5,3 V, 12,5 V, 24 V. **Não é PPQ-1003D. Não tem 3,3 V** (vem da LMF) | FATO (guia) |
| Interfaces | FireWire 400 (2 portas, a 2ª só para encadear) **e USB 2.0** | FATO (manual do operador ago/2006) |
| Consumo | 180 W, 110/220/240 V | FATO (folheto) |
| Firmware oferecido pela Contex | v79 build 1345 (jun/2008). A versão gravada no nosso aparelho ainda não foi lida | FATO / NÃO VERIFICADO |
| Suporte | Descontinuado e sem suporte ("não vendemos peças fora de linha") | FATO (contex.com/support/hawkeye; e-mail Mads 16/dez) |
| Defeitos observados | (1) **só liga depois de reconectar um conector de energia**; (2) **100-40076 CBx, FPGA CB done error** + **100-40035 CBx, Camera A not found** (WIDEsystem por USB, 17/dez) | RELATO / FATO (foto) |
| Folha de calibração | **6799D171** "SM Calibration Sheet 42". A CAMP tem uma "folha do Hawk" (usada por engano no 815mfp em 16/dez) | FATO (registro do 815mfp) |

## Arquivos desta pasta

| Arquivo | Conteúdo |
|---|---|
| [01-hardware.md](01-hardware.md) | Placas, árvore de energia, borne TB2, pontos de teste, **cabo 6833A106**, LEDs, chave DIP, peças |
| [02-software.md](02-software.md) | Firmware, WIDEsystem, Scanner Maintenance, SCANtest, IDs USB, Windows XP/7, programas de digitalização |
| [03-calibracao.md](03-calibracao.md) | Folha 6799D171 e arquivo .it8, procedimento, alvos mecânicos |
| [04-contatos-e-relatos.md](04-contatos-e-relatos.md) | O que Graham, Henrik e a Global Scanning disseram sobre o G36 |
| [05-plano-de-diagnostico.md](05-plano-de-diagnostico.md) | Ordem dos testes, do mais barato ao mais caro |
| [registro-de-testes.md](registro-de-testes.md) | Diário de bancada do G36 (vazio até o primeiro teste) |
| [fontes.md](fontes.md) | Todas as fontes, com link |

## Material relacionado em outras pastas

- `research/noite-2026-12-06/16-hawk-g36.md`: pesquisa original (placas, erros, peças, calibração).
- `research/noite-2026-12-06/49-causa-comum-hawk.md`: SUF (Hawk) × SUC (815mfp), árvore de energia comum.
- `research/noite-2026-12-06/54-hawk-usb.md`: roteiro USB, IDs `0CEF:0050/0051/0000`.
- `tools/pacote-hawkeye-g36/`: script que baixa os drivers e manuais oficiais da Contex na sua máquina.
- `design/suporte-reguladores/`: fonte ATX + reguladores do 815mfp. **Atenção:** o Hawk **não** usa 3,3 V da fonte.

## Resumo do que fazer primeiro

1. Descobrir **qual conector** "conserta" a partida ao ser reencaixado.
2. Inspecionar o **chicote LMF ↔ SUF ↔ IMG** (cabo 6833A106, a dica do Graham): pinos escurecidos, trava frouxa, fio partido. Observar se o **ventilador gira** numa partida ruim.
3. Anotar os LEDs do painel na partida ruim (Power vermelho = desligado por software).
4. ~~Ligar por USB~~: **feito**, o WIDEsystem vê o "HAWK-EYE G36 (USB)" e mostra 40-76 + 40-35 (FPGA da câmera não configura). Próximo: lâmpada acende? SCANtest Test 7, reencaixar o cabo SUF↔CBM nas duas pontas, medir D3/D4/C301/D308 na CBM.
5. Perguntar se o firmware 79 foi gravado (o arquivo está na área de trabalho do PC). Detalhes em [05-plano-de-diagnostico.md](05-plano-de-diagnostico.md).

---

*English.* Single folder for CAMP's Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A), the model in focus from 17 Dec 2026. One camera, SUF controller, LMF lamp/motor board (also makes the 3.3 V rail), CBM camera board, IMG FireWire + USB 2.0 interface, "SMPS type 2" supply with 5.3/12.5/24 V only. Faults: starts only after reseating a power connector; camera error. First lead: the 6833A106 harness between LMF, SUF and IMG (Reprotec). Files: hardware, software, calibration, contacts, diagnostic plan, bench log, sources.
