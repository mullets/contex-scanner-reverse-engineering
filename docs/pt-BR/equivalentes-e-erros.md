# Scanners equivalentes e o que se sabe sobre os dois erros (05/12/2026)

English version: [equivalents-and-errors.md](../en/equivalents-and-errors.md)

Resumo do que já estava nos relatórios [research/psu/04](../../research/psu/04-contex-scanner-psu-reports.md) e [research/psu/10](../../research/psu/10-firewire-and-supply-noise.md), mais a rodada de 05/12 com os nomes de outras marcas.

> **Correção (05/12, à tarde):** os 2,9 V no 3,3 V são uma medida antiga (tópico do Copytechnet de 2024, antes do ajuste). Em 4/dez, com a fonte original numa partida boa, a placa principal mediu **+3 = 3,23 V, 5V_CAM = 5,27 V, +5 = 5,03 V, 12V_CAM = 12,19 V**, todos dentro da faixa do manual ([registro de testes](../../docs/pt-BR/hp815mfp-registro-de-testes.md)). Então a tensão média **não** explica o Código 10 nem o erro de câmera. Continuam em aberto: ripple e quedas rápidas (só o osciloscópio mostra), a queda até as placas de câmera (não medida) e a fonte ATX, que deu +3 = 3,16 V e 5V_CAM = 4,98 V (abaixo da faixa).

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

O plano completo, com as fontes, está na síntese da busca em dez idiomas: [research/equivalentes-erros](../../research/equivalentes-erros/README.md).

1. Fotografar a chave de ID do painel do operador e não mexer nela.
2. Na fonte original, baixar o 5,3 V (SVR1) para 5,25–5,30 V e medir o 3,3 V. Se o 3,3 V ficar abaixo de 3,14 V, o trimpot não corrige: o defeito é no regulador mag-amp ou é sobrecarga.
3. Numa partida que falhar, medir se o tiristor BT169D disparou (proteção de sobretensão travada).
4. Fazer o teste de carga mínima: 2,5 Ω/25 W no 5,3 V e 56 Ω/5 W no 12 V.
5. Corrigir o 3,3 V (solução barata) e confirmar 3,25–3,35 V no J18 e na placa IMDB. O chip FireWire precisa de pelo menos 3,0 V.
6. No PC: conferir se é Windows 2000 SP4; ver o chip da placa FireWire (TI ou NEC é bom, VIA é ruim); conectar tudo e ligar o PC por último; remover o scanner do Gerenciador e deixar só um pacote de driver (HP 3.0.1 ou WIDEsystem); se preciso, apagar UpperFilters/LowerFilters, com backup do registro.
7. Se continuar com Código 10, capturar no Linux com `firewire_ohci debug=3`.
