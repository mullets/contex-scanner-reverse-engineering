# Scanners equivalentes e o que se sabe sobre os dois erros (05/12/2026)

English version: [equivalents-and-errors.md](../en/equivalents-and-errors.md)

Resumo do que já estava nos relatórios [research/psu/04](../../research/psu/04-contex-scanner-psu-reports.md) e [research/psu/10](../../research/psu/10-firewire-and-supply-noise.md), mais a rodada de 05/12 com os nomes de outras marcas.

## Parentes do scanner (corrigido em 05/12, relatório [09](../../research/equivalentes-erros/09-ingles-rebrands.md))

- **Correção:** o Contex Cougar 36 / Vidar Atlas 36 (GB67D) **não** é o nosso scanner: ele só tem USB 1.1 e SCSI, sem FireWire. A letra "GB" de GB67M não prova equivalência. O HP 4200 é GC67M, e GC67D é o Chameleon 25.
- FATO: só os modelos "Tx" e "XL" usam placa FireWire (IMDA): Cougar/Chameleon/Premier Tx 36, Chroma/Crystal Tx 40, Magnum XL 54.
- DEDUÇÃO: o parente mais próximo do 815mfp é a família Tx (técnicos citam Chroma Tx 40 ou Crystal Tx 40). As placas SUCF01 e IMDB01 não aparecem nas tabelas da Contex, então devem ser exclusivas da HP. Uma placa IMDA de Vidar/Contex pode não servir direto.
- FATO: a Contex vendeu sob as marcas HP, Vidar, Ideal, Océ e GTCO/CalComp. A KIP usava scanners Graphtec.

| Nome HP | Código | Observação |
|---|---|---|
| HP Designjet 815mfp | GB67M | nosso; chave de ID `00011011` |
| HP cc800ps | — | chave de ID `00011000` |
| HP Scanner 4200 | GC67M | chave de ID `00100101` |

| Parente Contex / Vidar com FireWire | Código |
|---|---|
| Cougar Tx 36 / Vidar Atlas P36 | GK67D |
| Chameleon Tx 36 / Vidar Select P36 | GL67D |
| Premier Tx 36 / Vidar Select MP36 | GM67D |
| Chroma Tx 40 / Vidar Atlas 40 | GE67D |
| Crystal Tx 40 / Vidar Select 40 | GF67D |

- **Atenção à chave de ID** (FATO, manuais HP e Contex): a chave DIP de ID no painel do operador diz ao scanner qual modelo ele é. Se mudar, o scanner apaga stitching e calibrações na próxima partida. Valor indefinido dá "Invalid Scanner ID" (Ready pisca 3 vezes). Fotografe a chave antes de mexer em painel ou placa e não a mude.
- FATO: a área de serviço da Contex (guias de serviço, boletins) é protegida por senha. Dá para pedir acesso pela página "Restricted support" ou por um distribuidor. Os boletins conhecidos desta família (TSB/001 a 004) falam de câmera, lâmpada e ATAC; nenhum é sobre fonte ou FireWire.

## Erro 1: a fonte não parte direito

| O que se sabe | Tipo |
|---|---|
| A fonte é a Mean Well PPQ-1003D (peça HP Q1278-60072), listada no adendo do manual Contex | FATO |
| Um técnico do Copytechnet diz que a fonte desses scanners é ruim e manda trocar primeiro quando a partida é difícil | RELATO |
| Um caso de 2023 (815mfp) só ligava depois de replugar a alimentação da placa principal, igual ao nosso, sem desfecho publicado | RELATO |
| No tópico do Copytechnet sobre esta unidade: 5,3 V estava em 5,5 V (ajustado) e **3,3 V em 2,9 V**, fora da faixa do manual (±0,1 V) | RELATO (medida do dono) |
| Uma oficina espanhola cita partida aleatória ou dependente de temperatura como defeito típico da PPQ-1003-R4 no HP 815mfp | RELATO |
| Causas candidatas: circuito de partida no limite, carga mínima no 5 V, travamento da proteção de sobretensão | DEDUÇÃO (relatórios 11 a 14) |

## Erro 2: FireWire com Código 10 (aparece o nome, com ponto de exclamação amarelo)

| O que se sabe | Tipo |
|---|---|
| O guia do usuário Contex (mesma família WIDEsystem) diz: se o scanner foi conectado antes de instalar o WIDEsystem, ele aparece no Gerenciador de Dispositivos com ícone amarelo de erro. Solução: remover a entrada, desligar tudo, instalar o WIDEsystem e só então conectar | FATO (manual Contex) |
| No PC original estão instalados o software HP 3.0.1 **e** o WIDEsystem da Contex. Dois pacotes de driver para o mesmo aparelho podem disputar o dispositivo | DEDUÇÃO, a testar |
| O chip FireWire da placa IMDB (TSB43AA82A) roda em 3,3 V. Com o 3,3 V em 2,9 V, ele pode responder a pacotes curtos (o nome aparece) e falhar no resto | DEDUÇÃO, coerente com o sintoma |
| No Windows 7 a pilha FireWire foi reescrita e quebrou aparelhos antigos; a Kodak manda trocar para o driver "legado" | FATO (Kodak), vale para testes em Windows 7 ou mais novo |
| Um 815mfp sadio só funcionava no PC original com Windows 2000 | RELATO |
| A HP indica, para "scanner não encontrado", trocar o cabo FireWire ou a placa de interface | FATO (HP) |

## O que fazer, em ordem

1. Corrigir o 3,3 V (solução barata ou ajuste) e confirmar 3,25 a 3,35 V no J18 e na placa IMDB.
2. No PC original: remover o scanner do Gerenciador de Dispositivos, desinstalar um dos dois pacotes (HP 3.0.1 ou WIDEsystem), reiniciar, instalar só um e conectar o scanner por último.
3. Se continuar com Código 10: capturar no Linux (`dmesg` com `firewire_ohci debug=3`) para ver onde para.
4. Pedir acesso à área de serviço da Contex.
