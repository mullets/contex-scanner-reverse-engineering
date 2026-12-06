# 12 · Decisões que destravam o esquema (5/dez/2026)

As 14 contradições listadas no README foram fechadas aqui. Fica valendo o que está abaixo; os relatórios 01 a 11 continuam como registro e devem ser lidos à luz desta página. Rótulos: **DECIDIDO** (vale para o esquema), **PENDENTE** (precisa de medição do dono antes do layout, não do esquema).

| # | Assunto | Decisão | Rótulo |
|---|---|---|---|
| 1 | Terra da saída no chassi | A placa não liga o GND ao chassi (R-SAFE-05). Deixar footprint não montado (0 Ω / RC) para a ligação, caso a medição OD-7 mostre que é necessária. | DECIDIDO |
| 2 | Máximo do 5,3 V | Regular no J18 com sensor remoto. Ponto de ajuste 5,25 V no J18; nunca acima de 5,30 V. | DECIDIDO |
| 3 | Sobretensão do 3,3 V | Estágio lento 3,51–3,58 V; crowbar em ~3,60 V (relatório 04). O 01 fica corrigido por esta linha. | DECIDIDO |
| 4 | Sobretensão do 5,3 V | Comparador próprio por trilho, divisor de 0,1 %, disparo em 5,60–5,70 V (abaixo do limite de 5,75 V da PPQ original). | DECIDIDO |
| 5 | Faixa de ajuste do 5,3 V | Limitar o trimpot a 5,10–5,35 V, para nunca alcançar a sobretensão. Mesma lógica do 3,3 V (3,15–3,39 V). | DECIDIDO |
| 6 | Limite de corrente do 3,3 V | Limite feito por fusível eletrônico ou resistor de medição em 12 A; o conversor não precisa limitar sozinho. | DECIDIDO |
| 7 | Família do conversor | Uma família só para 5,3 V e 3,3 V: controlador LTC3833 com MOSFETs externos (mais barato que o LT8648S). Trocar só se a biblioteca do Flux ou o estoque no Brasil não tiverem a peça. | DECIDIDO (sujeito a estoque) |
| 8 | Tempo de partida | Meta relaxada de 2 s para 3 s, para aceitar a Mean Well HRP-150-24. | DECIDIDO |
| 9 | Contorno da placa | 177,8 × 107,95 mm, furos de 3,96 mm em 165,1 × 95,25 mm, igual à PPQ (relatório 07). O 127 × 76 mm do relatório 08 está errado. | DECIDIDO |
| 10 | Conversor de 12 para 24 V | Não existe. O 24 V sai direto do barramento por fusível eletrônico (TPS26600). | DECIDIDO |
| 11 | Proteções (06 contra 01) | Vale o 06: descarga de ~11 ms, trava na primeira sobrecorrente, tempo mínimo desligado de 1,03 s, subtensão do 24 V abaixo do limiar do barramento. | DECIDIDO |
| 12 | Saída de reset | Footprint opcional, não montado por padrão. Nunca ligar ao pino 110 da CPU (RESET ativo em nível alto). | DECIDIDO |
| 13 | Placa de lâmpada LME ou LMF; chicote | O Rafael vai refazer o chicote de energia (e os das câmeras, no 815mfp e no Hawk). A placa nova sai com conectores padrão de mercado, um por destino, e o chicote é feito sob medida. Ainda é preciso ler a marcação LME/LMF (OD-3) para saber se o 3,3 V da SUC passa pela placa da lâmpada. | DECIDIDO (conectores) / PENDENTE (OD-3) |
| 14 | Tolerância do 12 V | Ponto de ajuste 12,40 V, janela 12,20–12,60 V: atende às duas leituras do manual. | DECIDIDO |

## O que ainda falta medir (não trava o esquema)

- OD-1 correntes por trilho, OD-2 pinagens do chicote, OD-3 tipo da placa da lâmpada, OD-4 espaço no compartimento, OD-7 GND no chassi.
- Etiqueta da fonte do Hawk-Eye G36: se for a mesma PPQ-1003D ou parecida, a mesma placa serve aos dois scanners.

## Prazo do Flux

Assinatura feita em 5/dez, a cancelar até 10/dez (lembrete agendado para 9/dez, 10h). Antes de cancelar, exportar do Flux esquema, PCB, lista de materiais e Gerbers para `design/psu-v2/flux/`.
