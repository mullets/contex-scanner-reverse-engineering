# Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A)

Pasta única do Hawk-Eye G36 da CAMP. Ela junta o que já estava espalhado no repositório (pesquisas de 6/dez, pacote de drivers, notas da fonte) com a pesquisa de 17/dez e os e-mails dos contatos. **A partir de 17/dez/2026 este é o modelo em foco** (o 815mfp já funciona com o PC).

Rótulos: **FATO** (documento, foto ou e-mail citado), **RELATO** (o que o Rafael viu), **MEDIDO**, **DEDUÇÃO**, **NÃO VERIFICADO**.

## Ficha

| Campo | Valor | Rótulo |
|---|---|---|
| Modelo | Contex Hawk-Eye G36, vendido também como Vidar Nova 36e; código **HC68A** | FATO (página da Contex) |
| Série na etiqueta | não informado | — |
| Fabricação / venda | à venda de ~ago/2006 a 2008; a Global Scanning confirma "vendido até 2008" | FATO (e-mail Mads Bergmann, 16/dez/2026) |
| Família | 6ª geração Contex (mesmo firmware, ferramentas e códigos de erro do 815mfp e da série G600). Substituiu o Hawk-Eye Cx 36 (HA68A): mesmo corpo, outra placa de câmera, outra controladora e outra fonte | FATO (guia FSH/TSG/001; e-mail Graham 13/nov) |
| Câmera | **1 câmera (A)**, constatada nas fotos de 23/dez e relatada pelo operador; folheto: CCD quadrilinear (RGB + P&B), 48 bits cor / 16 bits cinza, 30 000 pixels. Configuração de duas câmeras da R08 é hipótese de laboratório, não a unidade física | FATO fotográfico / documental; parâmetros eletrônicos a ler |
| Largura | 36" (914 mm) de leitura; mídia até 44" (1118 mm); espessura até 12 mm | FATO (folheto) |
| Placas | **SUF** (controladora, SUFBdd), **LMF** (lâmpada + motor + gera o 3,3 V, LMFAdd), **CBM** (câmera, CBMAdd), **IMG** (FireWire + USB 2.0, IMGAdd), **SKD** (painel), **CRB** (smart card + chave DIP), "**SMPS tipo 2**" (fonte) | FATO (guia FSH/TSG/001) |
| Fonte | "SMPS tipo 2", fabricante desconhecido. Só 3 saídas no borne TB2: 5,3 V, 12,5 V, 24 V. **Não é PPQ-1003D. Não tem 3,3 V** (vem da LMF) | FATO (guia) |
| Interfaces | FireWire 400 (2 portas, a 2ª só para encadear) **e USB 2.0** | FATO (manual do operador ago/2006) |
| Consumo | 180 W, 110/220/240 V | FATO (folheto) |
| Firmware oferecido pela Contex | v79 build 1345 (jun/2008). A versão gravada no nosso aparelho ainda não foi lida | FATO / NÃO VERIFICADO |
| Suporte | Descontinuado e sem suporte ("não vendemos peças fora de linha") | FATO (contex.com/support/hawkeye; e-mail Mads 16/dez) |
| Defeitos observados | (1) **só liga depois de reconectar um conector de energia**; (2) **100-40076 CBx, FPGA CB done error** + **100-40035 CBx, Camera A not found** (WIDEsystem por USB, 17/dez) | RELATO / FATO (foto) |
| Folha de calibração | **6799D171** "SM Calibration Sheet 42". A CAMP tem uma "folha do Hawk" (usada por engano no 815mfp em 16/dez) | FATO (registro do 815mfp) |

## Atualização de bancada — 23/12/2026

Fotografias do operador: CBM com etiqueta CBMB01(C); SUF com etiqueta SUFD01(B) sobre FPGA Altera APEX e componentes etiquetados SUF 001-2, 002-1, 003-1. A revisão impressa no PCB e a pinagem ainda precisam ser confirmadas. Scanner Maintenance apresentou aviso **55-105**, indicando scanner reconhecido há dois minutos e aquecimento mínimo de uma hora. A imagem comprova reconhecimento pelo SM, não desaparecimento definitivo dos erros de câmera/energia, nem aquisição ou calibração bem-sucedida. Veja [diário de bancada](registro-de-testes.md).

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

## Revisões e pacotes recuperados

| Revisão | Área | Arquivos |
|---|---|---|
| R01 | Histórico / kit completo | [R01](historico/R01/) |
| R02 / R03 | Auditoria de software e coleta XP | [R02](software/auditoria/R02/) · [R03](software/auditoria/R03/) |
| R04 | Estação XP32, diagnóstico e instaladores | [R04](software/XP32/R04/) |
| Hardware | Mapas anotados LMF, CBM, SUF, IMG e chicotes | [Mapas](hardware/mapas/) |
| R05 / R06 / R07 | Evolução dos alvos de calibração | [R05](calibracao/R05/) · [R06](calibracao/R06/) · [R07](calibracao/R07/) |
| **R08** | Teste 9, padrões experimentais, scripts, resultados e relatório | [R08](calibracao/R08/) |
| **R09 LAB** | Full Calibration 6799D171 (protótipo geométrico, não certificado) | [R09](calibracao/Full-Calibration/R09/) |
| **R10 LAB** | Full Calibration experimental: detector e amostragem IT8 nativos em emulação | [R10](calibracao/Full-Calibration/R10/) |
| **R11 LAB** | Full Calibration: correção lateral; cálculo NTSC/sRGB, Delta E, transporte parcial nativo em emulação; Teste 9 separado; testes físicos pendentes | [R11](calibracao/Full-Calibration/R11/) |
| **R12 LAB** | Full Calibration: três falhas de contraste corrigidas; 19/19 positivos e 2/2 negativos em emulação nativa; validação física pendente | [R12](calibracao/Full-Calibration/R12/) |

A R08 contém ensaios digitais de MTF/geometria, não confirmação de calibração física. A carta G02 R07 não está aprovada para produção. As fotos da unidade confirmam uma câmera central; a hipótese de duas câmeras em SCANtest R08 fica apenas como ensaio histórico. A configuração de software efetivamente carregada ainda deve ser lida, sem alterá-la.

### Arquivos grandes

Os ZIPs R01 e R04 e o instalador WIDEsystem 3.6.3 foram preservados byte a byte em partes numeradas. A cópia do instalador presente no kit R01 é idêntica à de R04. Para recuperar os três originais, a partir da raiz de uma cópia completa do repositório, execute com Python 3.10 ou posterior:

```sh
python3 models/hawkeye-g36/reconstruir.py --todos --saida reconstruidos
```

O [script](reconstruir.py) confirma tamanho e SHA-256 de cada parte e do arquivo final, sem executar os binários ou sobrescrever arquivos existentes. O [manifesto](manifesto-partes.json) registra os hashes e a ordem. A reconstrução dos três originais e a integridade interna dos dois ZIPs foram testadas. O [inventário](inventario-recuperacao.json) documenta os caminhos e hashes dos arquivos recuperados; entradas marcadas como partes estão representadas pelos originais reconstruíveis.

**Atenção:** instaladores e firmware são materiais históricos; não execute firmware nem grave parâmetros sem verificar compatibilidade e backup restaurável.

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

*English.* Single folder for CAMP's Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A), the model in focus from 17 Dec 2026. One central camera confirmed by the operator and photos on 23 Dec 2026; historical two-camera SCANtest lab hypothesis does not describe this unit, SUF controller, LMF lamp/motor board (also makes the 3.3 V rail), CBM camera board, IMG FireWire + USB 2.0 interface, "SMPS type 2" supply with 5.3/12.5/24 V only. Faults: starts only after reseating a power connector; camera error. First lead: the 6833A106 harness between LMF, SUF and IMG (Reprotec). Files: hardware, software, calibration, contacts, diagnostic plan, bench log, sources.
