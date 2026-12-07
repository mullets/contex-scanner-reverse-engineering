# Como tirar a FireWire do caminho (estudo, 5/dez/2026)

> **Revisão 7/dez:** estudo histórico. O iMac/XP também apresentou Código 10; trocar VIA por outra marca não é solução demonstrada. O [plano atual](hp815mfp-firewire-alimentacao-2026-12-07.md) prioriza alimentação/reset e captura do login no host.

## J5 seria outro console?

Foto do J5 inspecionada novamente em 7/dez. Sua posição longa com dezenas de furos favorece a hipótese de conector SCSI opcional, não um UART de três pinos. Isso continua sendo **DEDUÇÃO**, sem mapa de continuidade. O manual TI não documenta UART de console própria do TSB43AA82; os sinais TEST são de fabricação. Um conector de teste da placa continua possível. Ver [análise e procedimento passivo](hp815mfp-firewire-alimentacao-2026-12-07.md#4-o-conector-j5-vazio-seria-um-console-próprio). Não ligar adaptador serial/JTAG sem identificar destino das trilhas, nível e pinagem. Se for outro conector J, precisa de identificação separada.

Rótulos: **FATO** (foto, documento, página), **DEDUÇÃO**, **NÃO VERIFICADO**.

## O que a placa de interface mostra

| Afirmação | Rótulo |
|---|---|
| A nossa placa de interface é a **IMDB01** (etiqueta "IMDB01"), com o chip FireWire TI TSB43AA82 e cristal de 24,576 MHz. Foto `ef921fba`. | FATO (foto) |
| Na IMDB01 há duas posições **vazias**: **IC3**, um encapsulamento QFP de ~100 terminais sem chip, e **J5**, uma furação de 4 colunas desencontradas (~50 furos) sem conector. Foto `hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg`. | FATO (foto) |
| A placa irmã da Contex, **IMDA** (famílias Tx 36/Tx 40/XL 54), tem **IEEE 1394 + SCSI**. Fonte: research/equivalentes-erros/09. | FATO |
| IC3 e J5 vazios são, provavelmente, o controlador SCSI e o conector SCSI do projeto IMDA, não montados na versão HP. O padrão do J5 combina com um conector SCSI de alta densidade de 50 pinos em ângulo reto. | DEDUÇÃO |
| O firmware tem o comando `show scsi status`. | FATO (análise do firmware) |
| A Contex vendia placas de interface "IEEE 1394 and USB" (IMGA 6841A001R01, IMHA 6746D001R01), de outra geração. Não há prova de que encaixem na SUCF01. | FATO (lista contexparts) / NÃO VERIFICADO (compatibilidade) |

## Três caminhos, do mais barato ao mais caro

1. **Estação dedicada com FireWire bom (curto prazo).** A placa FireWire que dá Code 10 no PC é VIA VT6306, família com problemas conhecidos em SBP-2. Testar um controlador com chip **Texas Instruments** (placa PCIe com TI XIO2213 ou similar) ou o **iMac branco Core 2 Duo**, que tem FireWire nativo, com Windows pelo Boot Camp. Se funcionar, essa máquina vira a estação de digitalização e manda os arquivos para o QNAP pela rede. Ninguém mais lida com FireWire. Relato do Rafael (5/dez): o PC do Code 10 tem chip VIA; o iMac branco tem chip TI e lá o scanner aparece.
2. **SCSI pela própria placa (médio prazo).** Conseguir uma IMDA de um Contex/Vidar Tx com SCSI montado, ou identificar o chip do IC3 e montar o J5. Do lado do PC, uma placa SCSI PCIe. Continua sendo tecnologia antiga, mas tira o chip FireWire do caminho. Compatibilidade da IMDA com a SUCF01 NÃO VERIFICADA.
3. **Placa de interface própria USB ou rede (longo prazo).** Substituir a IMDB01 por uma placa nova ligada no mesmo conector da SUC. Exige descobrir o barramento entre SUC e IMD (analisador lógico) e imitar o que o firmware espera do TSB43AA82. São meses de trabalho; só faz sentido depois do log do J12.

## Peças prontas na LPS Computer (EUA), conferido em 5/dez (decisão: não comprar da LPS)
Fonte Q1278-60001/60072 US$ 80,96 (em estoque); placa principal Q1278-60002 US$ 89,10 (em estoque); placa de câmera Q1261-60013 US$ 44,96 (em estoque); placa de interface FireWire Q1278-60015 US$ 159,55 (esgotada); PC com tela de toque original do 815mfp Q1278-60008 US$ 491,36 (em estoque). https://www.lpscomputer.com/collections/designjet-815mfp-800-copier-5500mfp-4200-scanner-parts
