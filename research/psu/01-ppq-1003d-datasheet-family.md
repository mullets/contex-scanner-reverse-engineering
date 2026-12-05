# Mean Well PPQ-1003D e a família PPQ-100 / PPQ-1003: datasheets, especificações, fim de vida, modelos irmãos

English version: [01-ppq-1003d-datasheet-family.en.md](01-ppq-1003d-datasheet-family.en.md)

Data da pesquisa: 05/12/2026. Escopo: a fonte em si (fonte do HP Designjet 815mfp / scanner Contex).
Rótulos das afirmações: **VERIFICADO** = lido na página/PDF obtido; **RELATO** = caso de fórum ou de distribuidor;
**NÃO VERIFICADO** = não foi possível abrir ou confirmar; **DEDUÇÃO** = meu raciocínio, não uma afirmação da fonte.

## Resumo (pt-BR)

- Localizei e li três revisões oficiais do datasheet da série PPQ-1003 (21/02/2012, 28/06/2012 "PPQ-1003N" e 17/07/2015) e uma versão antiga da CUI/V-Infinity (VPPQ-1003D, mesma fonte com outra marca, ainda com norma UL1950), que é a mais próxima de uma unidade de 2005.
- Dado mais importante para o defeito: o canal de +5 V exige carga mínima de 2 A e o de +12 V exige 0,2 A (faixa de corrente 2~15 A e 0,2~3 A); +3,3 V e +24 V não têm carga mínima. A Mean Well afirma que, abaixo da carga mínima, a tensão fica instável ou fora da tolerância.
- A sobretensão (OVP em 3,3 V: 3,6~4,3 V; em 5 V: 5,75~6,75 V) desliga a saída e só volta religando a entrada AC. A sobrecarga volta sozinha (limitação de corrente constante nas revisões de 2012/2015; "hiccup" na versão antiga da CUI).
- Tempo de partida especificado: 800 ms de setup e 50 ms de subida em plena carga; hold-up de 16 ms (versão antiga) ou 18 ms.
- Conectores: CN1 = JST B3P-VH (AC), CN2 = JST B5P-VH (pinos 1-3 = +5 V, 4 = +12 V, 5 = +24 V), CN3 = JST B8P-VH (pinos 1-3 = +3,3 V, 4-8 = COM); par: carcaça JST VHR e terminal SVH-21T-P1.1.
- Os trimpots aparecem no datasheet apenas como "+3.3V ADJ" e "+5V ADJ" (os nomes SVR1/SVR2 não aparecem em nenhuma revisão lida). O diagrama de blocos mostra "active start circuit", amplificador magnético para o 3,3 V e dois optoacopladores (realimentação e OVP).
- A série está descontinuada (distribuidor: últimos pedidos até 30/09/2017). Não existe substituto direto com 3,3/5/+12/+24 V: a QP-150-3D sugerida por semelhança tem 5/3,3/24/−12 V, sem +12 V.
- Não encontrei esquema, engenharia reversa, lista de componentes nem teardown do PPQ-1003 ou dos irmãos; nem o aviso de EOL da própria Mean Well, nem o número de arquivo UL específico do PPQ-1003.

## 1. Datasheets localizados (todas as revisões encontradas)

| # | Documento | Revisão / data | Situação | URL |
|---|----------|-----------------|--------|-----|
| 1 | Série Mean Well PPQ-1003 (A/B/C/D), 3 páginas | Nome do arquivo PPQ-1003-SPEC 2012-02-21 | VERIFICADO (texto extraído do PDF) | https://allchip.ru/content/pdfs/271/8680669.pdf |
| 2 | Série Mean Well PPQ-1003, 3 páginas | Nome do arquivo PPQ-1003N-SPEC 2012-06-28 | VERIFICADO (páginas renderizadas e lidas) | https://www.tme.com/Document/9923497fe6210b96881b334ee8c3edb1/PPQ-1003-SPEC.PDF |
| 3 | Série Mean Well PPQ-1003, 3 páginas | Título do PDF "PPQ-1003-20150717" (17/07/2015) | VERIFICADO (tabelas lidas; desenho da página 3 só como texto) | https://onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf |
| 4 | CUI / V-Infinity VPPQ-1003D (mesma unidade com outra marca, 3,3/5/12/24 V), 2 páginas | Sem data; cita UL1950 / EN60950, portanto é mais antigo que #1-#3 | VERIFICADO | https://datasheetbank.com/pdf-view/VPPQ-1003D-CUI.pdf |
| 5 | Série Mean Well PPQ-100 (B/C/D, sem trilho de 3,3 V), 2 páginas | Datado de 21/03/2003 | VERIFICADO | https://www.dessy.ru/include/images/ware/pdf/p/ppq100.pdf |
| 6 | Série Mean Well PPQ-100, 2 páginas | Revisão tardia (EN55032, garantia de 3 anos); data não lida | VERIFICADO | https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf |
| 7 | Cópia "PPQ-1003_12" no dtsheet | Desconhecida | NÃO VERIFICADO (o site bloqueia a leitura) | https://dtsheet.com/model/3045834 |
| 8 | Anúncio do PPQ-1003 com marca Astrodyne | Desconhecida | NÃO VERIFICADO (o link de download redireciona para um índice de peças) | https://www.electronicsdatasheets.com/manufacturers/astrodyne-tdi/parts/ppq1003d |
| 9 | Outros espelhos (eeworld, datasheets.com, cópia de 2024 do PPQ-100 na Mean Well Australia) | Desconhecida | NÃO VERIFICADO (não abertos) | https://en.eeworld.com.cn/datasheet/view/2564489.html ; https://www.datasheets.com/mean-well/ppq-1003c ; https://www.meanwellaustralia.com.au/sites/default/files/2024-09/MEAN%20WELL%20PPQ-100%20DATA%20SHEET.pdf |

Notas:
- A página de produto da TME para o PPQ-1003D aponta para o documento #2 e marca o produto como retirado de linha (VERIFICADO): https://www.tme.com/us/en-us/details/ppq-1003d/open-frame-power-supplies/mean-well/
- Não foi encontrado nenhum datasheet com a marca Mean Well contemporâneo do scanner (2004-2006). O documento #4 é a melhor aproximação.
- DEDUÇÃO: a troca do nome do arquivo para "PPQ-1003N" em junho de 2012, junto com a eficiência subindo de 72 % para 76,5 % e a corrente de partida (inrush) de 40 A para 50 A, sugere um reprojeto em 2012. Uma unidade de 2005 deve ser comparada com #4 e #1, não com #2/#3.

## 2. Especificações do PPQ-1003D por revisão

Nomes dos canais em todas as revisões: CH1/V1 = +3,3 V, CH2/V2 = +5 V, CH3/V3 = +12 V, CH4/V4 = +24 V. Isso confere com a etiqueta da própria unidade (foto local `/home/claude/agents/fonte/t_7b8ee6e0.jpg`: "MODEL: PPQ-1003D ... V1 +3.3V, V2 +5V, V3 +12V, V4 +24V").

| Parâmetro | CUI VPPQ-1003D (antigo, #4) | 2012-02-21 (#1) | 2012-06-28 "N" (#2) | 2015-07-17 (#3) |
|---|---|---|---|---|
| Corrente nominal 3,3 / 5 / 12 / 24 V | 10 / 10 / 2 / 0,3 A | igual | igual | igual |
| **Faixa de corrente (mín. ~ máx.)** | 0~15 A / **2~15 A** / **0,2~3 A** / 0~1 A | igual | igual | igual |
| Potência nominal | 114,2 W | 114,2 W | 114,2 W | 114,2 W |
| Ripple e ruído (máx., p-p) | 100 / 100 / 180 / 150 mV | 100 / 100 / 150 / 150 mV | 100 / 100 / 150 / 150 mV | 100 / 100 / 150 / 150 mV |
| Faixa de ajuste | "+10 % / -5 %" (CH1, CH2) | 3,14~3,63 V; 4,75~5,5 V; 12 V e 24 V não ajustáveis | igual | igual |
| Tolerância de tensão | ±3 / ±3 / ±6 / ±6 % | ±3 / ±3 / ±6 / ±6 % | ±3 / ±3 / +7, -2 / ±6 % | ±3 / ±3 / +7, -2 / ±6 % |
| Regulação de linha | ±1 / ±1 / ±2 / ±1 % | igual | igual | igual |
| Regulação de carga | ±2 / ±2 / ±6 / ±1 % | igual | igual | igual |
| Setup, tempo de subida | 800 ms, 50 ms em plena carga | 800 ms, 50 ms | 800 ms, 50 ms | 800 ms, 50 ms |
| Tempo de hold-up | 16 ms em plena carga | 18 ms | 18 ms | 18 ms |
| Eficiência (típ.) | 72 % | 72 % | 76,5 % | 76,5 % |
| Inrush (partida a frio) | 40 A | 40 A | 50 A | 50 A |
| Corrente AC | 1,65 A/115 V, 0,85 A/230 V | igual | igual | igual |
| Corrente de fuga | <1 mA / 240 VAC | igual | igual | igual |
| Sobrecarga | 105~135 %, **hiccup**, recuperação automática | 105~135 % da potência nominal, **limitação de corrente constante**, recuperação automática | igual a #1 | igual a #1 |
| Sobretensão | CH1 3,6~4,3 V; CH2 5,75~6,75 V (recuperação não informada) | mesmos limiares; **a saída desliga, é preciso religar o AC para recuperar** | igual | igual |
| Proteção de sobretemperatura | nenhuma listada | nenhuma listada | nenhuma listada | nenhuma listada |
| Frequência de chaveamento | PFC 67 kHz, PWM 134 kHz ("optional") | igual | igual | ilegível na extração de texto |
| Temperatura de trabalho | -10~+60 °C com derating | igual | igual | igual |
| Rigidez dielétrica | E/S 3 kVAC, E-FG 1,5 kVAC, S-FG 0,5 kVAC | igual | igual | E-FG elevado para 2 kVAC |
| Normas de segurança | UL1950, TUV EN60950 | UL60950-1, TUV EN60950-1 | igual | igual |
| Emissão EMC | CISPR22 / EN55022 Classe B | EN55022 Classe B, EN61000-3-2,-3 | igual | EN55032 Classe B |
| MTBF | não informado | 150,6 mil h mín., MIL-HDBK-217F, 25 °C | igual | igual |
| Dimensões | 178 x 108 x 38 mm | 177,8 x 107,95 x 40 mm | igual | igual |
| Peso / embalagem | 0,5 kg | 0,62 kg; 24 pçs / 15,5 kg | igual | igual |
| Garantia | 2 anos | 2 anos | 2 anos | ilegível na extração de texto |

(E = entrada, S = saída, FG = terra de carcaça.) Todas as células VERIFICADAS no documento indicado no cabeçalho da coluna (URLs na seção 1).

Derating (VERIFICADO, #2 e #3, mesma curva em #4):
- Com cerca de 17 CFM de ar forçado a 10 cm: 100 % de carga até 50 °C, caindo para cerca de 80 % a 60 °C.
- Convecção natural: 70 % de carga até 40 °C, 60 % a 50 °C, 50 % a 60 °C.
- Derating por tensão de entrada: 90 % de carga a 90 VAC, 100 % a partir de 100 VAC.
- O desenho mecânico de #2 mostra um símbolo de ventilador com "18CFM min." ao lado da placa.

Notas do datasheet (VERIFICADO, #1-#3): os parâmetros são medidos a 230 VAC, carga nominal, 25 °C; o ripple é medido com banda de 20 MHz em um par trançado de 12 polegadas com 0,1 uF e 47 uF em paralelo; o número de tolerância inclui ajuste inicial, regulação de linha e de carga; os dissipadores HS1 e HS2 não podem ser curto-circuitados entre si. A folha antiga da CUI acrescenta que a regulação de carga é medida de 20 % a 100 % de carga com as outras saídas a 60 %, e que a carga total deve ficar dentro da potência nominal.

### O que isso significa para o defeito (DEDUÇÃO, claramente não é afirmação da fonte)

- O trilho de +5 V só é especificado a partir de 2 A e o de +12 V a partir de 0,2 A. Se o scanner consome menos que isso nos primeiros instantes da energização, a fonte está fora da sua área de operação especificada. O FAQ da Mean Well (seção 5) diz que, sem a carga mínima, a saída fica instável ou fora da tolerância. Isso deve ser medido, não presumido: corrente de +5 V e +12 V na energização.
- A OVP trava até o AC ser religado. Uma OVP travada exigiria tirar o plugue da tomada, enquanto o contorno relatado é reconectar o conector DC; portanto, uma OVP travada não se encaixa no sintoma como descrito, a menos que o AC também esteja sendo religado.
- Nenhuma revisão do datasheet PPQ traz declaração de vida útil dos capacitores.

## 3. Conectores, trimpots, fusível, fixação (PPQ-1003, VERIFICADO em #1 e #2; as tabelas de #3 concordam)

| Ref. | Header na placa | Pinagem | Carcaça do par | Terminal de crimpagem |
|---|---|---|---|---|
| CN1 (entrada AC) | JST B3P-VH ou equivalente | 1 = AC/L, 2 = sem pino, 3 = AC/N | JST VHR ou equivalente | JST SVH-21T-P1.1 ou equivalente |
| CN2 (saída DC) | JST B5P-VH ou equivalente | 1, 2, 3 = V2 (+5 V); 4 = V3 (+12 V); 5 = V4 (+24 V) | JST VHR ou equivalente | JST SVH-21T-P1.1 ou equivalente |
| CN3 (saída DC) | JST B8P-VH ou equivalente | 1~3 = V1 (+3,3 V); 4~8 = COM | JST VHR ou equivalente | JST SVH-21T-P1.1 ou equivalente |

- O datasheet só informa a família da carcaça ("VHR"); os part numbers exatos por número de vias (por exemplo VHR-5N, VHR-8N) não estão impressos ali. NÃO VERIFICADO nesta pesquisa; pegá-los no catálogo JST VH.
- Terra: uma aba FG separada perto de CN1; o furo de fixação M1 é o terra de segurança (a folha #6 do PPQ-100 diz isso explicitamente e recomenda ligar M1-M4 ao chassi; VERIFICADO para o PPQ-100, apenas pelo desenho para o PPQ-1003).
- Trimpots: identificados no desenho apenas como "+3.3V ADJ" (perto de CN3) e "+5V ADJ" (perto de CN2). Os designadores SVR1/SVR2 não aparecem em nenhuma revisão lida. Qual designador de serigrafia corresponde a qual trilho deve ser lido na placa. VERIFICADO (ausência), #1 e #2.
- Fusível: FS1, desenhado como "AC FUSE F4A/250V". VERIFICADO, #2.
- Fixação: 4 furos de 3,96 mm; padrão de furos 165,1 x 95,25 mm; placa 177,8 x 107,95 mm; altura 40 mm mais no máximo 3 mm de terminais abaixo. VERIFICADO, #2.
- O PPQ-100 (irmão sem 3,3 V) é diferente: CN1 é um B5P-VH de 5 pinos (1 = FG, 3 = L, 5 = N); CN2 pinos 1,2 = V2, 3 = NC, 4 = V3, 5 = V4; CN3 pinos 1~4 = V1, 5~8 = COM. VERIFICADO, #6. Não misturar as duas pinagens.

## 4. Diagrama de blocos (PPQ-1003, VERIFICADO na página 3 de #2; o texto de #1 concorda)

Cadeia de sinal como desenhada:
1. Entrada, depois filtro EMI e retificadores, com referência FG.
2. Circuito PFC, depois estágio de chaveamento de potência e transformador principal.
3. Um bloco chamado "ACTIVE START CIRCUIT" alimentado pela entrada retificada e alimentando o bloco "PWM & PFC CONTROL" (o controlador único; na unidade real é o FAN4803CP-2 visto na foto local).
4. Lado secundário:
   - V4 (+24 V): retificadores e filtro seguidos de um bloco "REGULATOR" separado (pós-regulado).
   - V3 (+12 V): apenas retificadores e filtro (regulação cruzada, daí a regulação de carga de ±6 % e a carga mínima de 0,2 A).
   - +3,3 V: um bloco marcado "MA & CONTROL" (pós-regulador de amplificador magnético) seguido de retificadores e filtro.
   - +5 V: retificadores e filtro; é o trilho que a malha principal mede.
5. Um "DETECTION CIRCUIT" em +3,3 V / +5 V aciona um optoacoplador de volta para o controlador (realimentação).
6. Um bloco "O.V.P." aciona um segundo optoacoplador de volta para o controlador (o desligamento por sobretensão com trava).

Consequências para o reparo (DEDUÇÃO): há dois optoacopladores, um na malha de regulação e outro no caminho da OVP; ao trocar "o optoacoplador" é preciso identificar qual deles. O circuito de partida é ativo, então o caminho de partida contém semicondutores além dos resistores e do capacitor de VCC do controlador.

Diagrama de blocos do PPQ-100 (VERIFICADO, #6): mesma estrutura sem o ramo de amplificador magnético, "fosc 70 kHz" único, reguladores em V3 e V4.

## 5. Notas de aplicação / FAQ / manuais da Mean Well que se aplicam

| Tema | O que a fonte diz (paráfrase) | Situação | URL |
|---|---|---|---|
| Carga mínima | Modelos de múltiplas saídas podem exigir carga mínima por saída; ela é lida na linha "current range"; sem ela a saída pode ficar instável ou fora da tolerância. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q3) |
| Tipos de proteção de sobrecarga e recuperação | Define foldback, corrente constante, sobrepotência, hiccup e desligamento; a recuperação é automática ou reaplicando o AC. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q13) |
| Desligamento que some após religar | Atribuído, em geral, à proteção de sobrecarga ou de sobretemperatura. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q4) |
| Inrush | Grande corrente de meio ciclo a cada ligação; ligar e desligar em sequência rápida é desaconselhado. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q6) |
| MTBF x vida útil | MTBF é um número estatístico (MIL-HDBK-217F); a "vida útil" é estimada pela elevação de temperatura dos capacitores eletrolíticos. Nenhum número é dado para o PPQ. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q10) |
| Medição de ripple | Banda de 20 MHz, terra curto, 0,1 uF mais 47 uF no ponto de teste. | VERIFICADO | https://www.meanwell.com/qa.aspx?c=9 (Q14) |
| Manual de instalação de fontes abertas (open frame) | Manter pelo menos 5 mm de isolação abaixo da placa e cerca de 10 mm ao redor; o FG deve ser aterrado; fontes acima de 120 W podem precisar de ar forçado; derating por altitude. Datado de 21/11/2023. O PPQ não está na lista de famílias, mas o PPT está. | VERIFICADO | https://www.meanwell.com/Upload/PDF/PCB_EN.pdf |
| Artigo sobre vida útil e confiabilidade | Indisponível (a página retorna "content not found"). | NÃO VERIFICADO | https://www.meanwell.com/newsInfo.aspx?c=5&i=739 |
| Operação em paralelo, nota de aplicação de regulação cruzada específica do PPQ | Nada encontrado. | não encontrado | - |

## 6. Fim de vida e substitutos

| Afirmação | Situação | URL |
|---|---|---|
| O PPQ-1003 aparece como produto descontinuado na Mean Well Australia; as variantes listadas lá são apenas A/B/C; nenhuma alternativa é indicada. | VERIFICADO | https://www.meanwellaustralia.com.au/node/1851 |
| Um distribuidor autorizado da Mean Well lista o PPQ-1003B como descontinuado, com últimos pedidos até 30/09/2017. | VERIFICADO (página do distribuidor) | https://www.onlinecomponents.com/en/mean-well/ppq1003b-11952740.html |
| O mesmo distribuidor indica a QP-150-3B como substituto recomendado do PPQ-1003B. | VERIFICADO (página do distribuidor) | mesma URL |
| A TME marca o PPQ-1003D como retirado da sua oferta. | VERIFICADO | https://www.tme.com/us/en-us/details/ppq-1003d/open-frame-power-supplies/mean-well/ |
| As listas atuais "End of Life" e "Discontinued" da Mean Well (atualizadas em 30/06/2026) não contêm nenhum PPQ, porque só voltam até 2024. | VERIFICADO | https://www.meanwell.com/EndOfLife.aspx ; https://www.meanwell.com/DiscontinuedProducts.aspx |
| A busca de produtos da Mean Well não retorna nenhuma entrada PPQ-1003. | VERIFICADO (resultado vazio) | https://www.meanwell.com/webapp/product/search.aspx?prod=PPQ-1003 |
| Trilhos da série QP-150: QP-150-3D = 5 V 10 A, 3,3 V 10 A, +24 V 2,5 A, -12 V 0,6 A; QP-150B/-3B = 5 / 3,3 / +12 / -12 V. Nenhum modelo QP-150 oferece +12 V e +24 V junto com 3,3 V e 5 V. | VERIFICADO | https://www.meanwellaustralia.com.au/products/QP-150 |
| Portanto, nenhum modelo atual do catálogo Mean Well foi identificado como substituto direto para o conjunto de trilhos do PPQ-1003D (3,3 / 5 / +12 / +24 V). | DEDUÇÃO a partir da linha acima; não foi feita varredura completa do catálogo | - |
| Aviso de EOL da própria Mean Well para o PPQ-1003 com sugestão oficial de substituto. | não encontrado | - |

Situação dos irmãos: o PPT-125 continua em linha (datasheet de 30/10/2024) e o PPS-125 aparece como descontinuado na Mean Well Australia (apenas título do resultado de busca, NÃO VERIFICADO): https://www.meanwellaustralia.com.au/products/PPS-125

## 7. Informações de certificação de segurança

| Afirmação | Situação | URL |
|---|---|---|
| Os datasheets declaram aprovação UL60950-1 e TUV EN60950-1 (UL1950 / EN60950 na folha antiga da CUI); a folha de 2012 mostra as marcas PFC, cULus recognized, TUV, CB e CE. | VERIFICADO | seção 1, #2 e #4 |
| O arquivo UL de componente reconhecido da Mean Well para fontes ITE/AV é QQJQ2.E183223. A listagem atual inclui modelos PPT-125 e PPS-125; modelos PPQ não aparecem nela. | VERIFICADO (cópia de terceiros de uma impressão do UL Product iQ, sem data) | https://manuals.plus/m/9bf7e57940a80a194619cbfa0027679d76fa298a178eef60877bd0b7d5b8b85f |
| Que o PPQ-1003 estava coberto pelo arquivo E183223 enquanto era fabricado. | NÃO VERIFICADO (plausível, não confirmado) | - |
| Número do certificado TUV, número do relatório CB. | não encontrado | - |

## 8. Teardowns, esquemas, relatos de reparo

| Item | Achado | Situação | URL |
|---|---|---|---|
| Esquema ou esquema por engenharia reversa do PPQ-1003 / PPQ-100 | Nenhum encontrado em buscas em inglês, alemão, russo, chinês, português ou espanhol. | não encontrado | - |
| Lista de componentes / BOM | Nenhuma encontrada. | não encontrado | - |
| Teardown ou fotos da placa do PPQ-1003 | Nada além de fotos de produto de distribuidores. | não encontrado | - |
| Esquemas dos irmãos PPT-125, PPS-125, PPD-100 | Nenhum encontrado. Nenhuma fonte confirma que eles usam FAN4803/ML4803; o PPT-125 atual é uma placa diferente e menor (127 x 76,2 mm, 100 kHz, OVP tipo hiccup com recuperação automática, 1 A mínimo em CH1). | VERIFICADO para os dados do PPT-125; CI controlador não confirmado | https://www.power-supplies-australia.com.au/sites/default/files/specifications/MEAN%20WELL%20PPT-125%20DATA%20SHEET.pdf |
| Tópico de fórum de assistência técnica do HP Designjet 815mfp | Um técnico de assistência afirma que a fonte desses scanners tem má fama e aconselha trocá-la primeiro quando a unidade precisa ser desconectada e reconectada para partir; nesse tópico, porém, as tensões da fonte foram medidas corretas. | RELATO | https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help |
| Tópico do Badcaps sobre fontes fechadas Mean Well usadas | O dono mediu ESR cerca de duas vezes maior nos eletrolíticos pequenos (0,47, 10 e 47 uF) e os trocou; outra família de modelos, só evidência genérica. | RELATO | https://www.badcaps.net/forum/troubleshooting-hardware-devices-and-electronics-theory/general-electronics-technical-discussion/3153889-meanwell-switching-power-supplies-intermittent-every-capacitor-under-100uf |
| Foto local da unidade real | Etiqueta "PPQ-1003D"; controlador marcado FAN4803 (CP2); o capacitor principal do primário é uma peça Rubycon marcada 85 °C, 100 uF; a serigrafia mostra SCR1, RTH1, ZD8, CN1 "AC/N". Nenhum valor foi lido além desses. | VERIFICADO (imagem local) | `/home/claude/agents/fonte/t_7b8ee6e0.jpg` |

## 9. PPQ-100 (irmão sem 3,3 V): referência rápida

VERIFICADO em #5 (2003) e #6 (revisão tardia):
- Trilhos do PPQ-100D: 5 V 8 A, 24 V 2 A, 12 V 0,6 A, -12 V 0,6 A; cargas mínimas de 2 A em CH1 e 0,3 A em CH2.
- Setup de 800 ms a 230 VAC e 1200 ms a 115 VAC; subida de 50 ms; hold-up de 16 ms (2003) ou 24 ms (tardia).
- Sobrecarga 105~135 %, recuperação automática (a revisão tardia diz hiccup); OVP em CH1 5,75~6,75 V, a revisão tardia diz desligar e religar a alimentação para recuperar.
- Só CH1 é ajustável (4,75~5,5 V). MTBF 162,5 mil h. Oscilador único a 70 kHz. Revisão tardia: garantia de 3 anos.

## Não encontrado

- Qualquer datasheet do PPQ-1003 com a marca Mean Well anterior a 2012 (a unidade é de cerca de 2005). A folha CUI VPPQ-1003D é o único documento mais antigo.
- O aviso de EOL / última compra da própria Mean Well para o PPQ-1003 e sua recomendação oficial de sucessor. A data de 30/09/2017 vem de um único distribuidor.
- Um substituto direto com +3,3 V, +5 V, +12 V e +24 V numa só unidade.
- Esquema, esquema por engenharia reversa, BOM, manual de serviço ou teardown do PPQ-1003, PPQ-100, PPT-125, PPS-125 ou PPD-100.
- Confirmação de que as séries irmãs usam FAN4803 / ML4803.
- Os designadores SVR1 / SVR2 em qualquer datasheet (só "+3.3V ADJ" e "+5V ADJ").
- Qualquer declaração de vida útil de capacitores ou de vida de projeto para este modelo.
- Confirmação de arquivo UL específico do PPQ-1003, números de certificado TUV ou relatório CB.
- Notas de aplicação sobre uso em paralelo ou regulação cruzada específicas desta família; a categoria 10 do FAQ da Mean Well não foi aberta.
- Part numbers exatos das carcaças do par por número de vias (o datasheet diz apenas "JST VHR").
- Fontes que não puderam ser abertas: cópia do dtsheet.com (bloqueada), download do electronicsdatasheets.com (redirecionamento), página de produto da sunpower-uk (404), artigo de vida útil da Mean Well (404), notícia do thomasnet (redirecionada para uma página genérica).

## Método

Cerca de 25 buscas distintas na web (inglês, alemão, russo, chinês, português, espanhol) mais a leitura direta dos PDFs e páginas listados acima. Downloads diretos com curl foram bloqueados pela política de rede da sessão, então os documentos foram lidos pela ferramenta de scraping; o PDF #2 foi renderizado em imagens e lido visualmente, o PDF #1 por extração de texto.
