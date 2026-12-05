# PSU v2: plano de primeira energização e validação (testar antes de o scanner ver a placa)

English version: [09-test-and-bring-up-plan.en.md](09-test-and-bring-up-plan.en.md)

Versão 0.1, 5 dez. 2026. Situação: só plano. Nada aqui foi montado, energizado ou medido. Ele foi escrito contra os IDs de requisito de [`01-requirements.md`](01-requirements.md) (R-V, R-RAMP, R-SEQ, R-PG, R-RIP, R-PROT, R-ACL, R-MON, R-TP). Se o esquemático mudar um valor, valem o esquemático e o `01-requirements.md`, e este plano precisa ser atualizado.

## Resumo (pt-BR)

- Regra principal: **o scanner só recebe a placa nova depois de ela passar por todas as etapas 1 a 4 com cargas resistivas**. Placa principal insubstituível = nenhum teste "para ver o que acontece" com ela ligada.
- Etapa 1 (sem energia): inspeção visual, polaridade de capacitores, diodos, LEDs e CIs, e resistência de cada trilho ao GND comparada com o valor calculado do esquema e com uma segunda placa do mesmo lote.
- Etapa 2 (primeira energização, sem carga): fonte de bancada com limite de corrente (100-200 mA) ou a fonte CA-CC com fusível e lâmpada automotiva em série **no barramento CC**; medir cada trilho, ordem e tempo de subida, PG, LEDs de falha e o disparo da OVP **sem jamais subir um trilho com o scanner ligado** (injeção no nó de detecção por resistor, ou deslocamento do divisor de realimentação com só carga resistiva).
- Etapa 3 (carga): resistores de alumínio 50 W em dissipador e/ou carga eletrônica de 150 W; degraus de 10/50/100 %, 1-2 h de aquecimento com termopar, eficiência, ripple pelo método Mean Well (20 MHz, 0,1 µF + 47 µF, mola de terra curta), degrau de carga com MOSFET, partida com carga total e sem carga, 100 ciclos automáticos com o ESP32 registrando as rampas, subtensão no barramento e curto em cada trilho.
- Etapa 4: tabela passa/falha com dois níveis: limite do scanner (manual Contex) = reprovação absoluta; alvo de projeto (`01-requirements.md`) = reprovação de especificação.
- Etapa 5: ligação ao scanner em degraus (chicote conferido pino a pino com o scanner desconectado, depois só a placa de interface fora do scanner, depois scanner sem a placa de interface, depois tudo), com critérios de aborto escritos antes.
- Segurança: rede elétrica só dentro da fonte certificada; nunca medir o lado CA; variac não isola; nunca "flutuar" o osciloscópio. No fim: checklist para imprimir e tabela de resultados.

## 0. Como ler este documento

- **VERIFICADO (URL)**: lido na página citada nesta sessão (5 dez. 2026), ou lido por um relatório de pesquisa anterior deste repositório, e então marcado "VERIFICADO no relatório NN" com a URL que esse relatório dá.
- **DEDUÇÃO**: meu raciocínio de engenharia ou prática comum de bancada; não tirado de uma fonte consultada. Todo limiar marcado DEDUÇÃO é uma proposta a ser combinada antes do teste, não um fato.
- **REQ**: um valor copiado de `design/psu-v2/01-requirements.md` (que por sua vez é um rascunho, em sua maior parte DEDUÇÃO).
- Preços: só os vistos na página listada em 5 dez. 2026, em BRL. Preços de marketplace mudam todo dia; tratar como ordem de grandeza.
- Os trilhos são escritos 3V3, 5V3, 12V, 24V; "barramento" é o trilho intermediário de 12 V ou 24 V vindo da unidade CA-CC. "Teto" = teto provisório de corrente da seção 5 do REQ (10 / 10 / 2 / 0,3 A) até as correntes reais do scanner (OD-1) serem medidas.
- Regra de ouro (DEDUÇÃO): **nenhum passo pode ser pulado, e um passo reprovado é repetido depois da correção, nunca dispensado.** Toda medição vai para a tabela de resultados da seção 8, com o nome do arquivo de captura.

## 1. Lista de equipamentos e montagens

### 1.1 O que o dono já tem

Osciloscópio com pontas 10x e molas de terra, multímetro, monitor de trilhos ESP32 (`tools/esp32-monitor/scanner_monitor.ino`). O número de canais e a banda do osciloscópio não estão registrados aqui; o plano supõe 4 canais e repete as capturas em pares se ele tiver só 2 (DEDUÇÃO).

### 1.2 Itens a comprar (preços vistos em 5 dez. 2026)

| Item | Uso | Anúncio e preço visto | Situação |
|---|---|---|---|
| Fonte de bancada 0-30 V, 0-10 A | Fonte do barramento para a primeira energização (com limite de corrente) e para a primeira ligação ao scanner; 300 W cobrem a estimativa de 133 W do barramento do REQ R-BUS-02 em 24 V | Amazon BR, R$ 360,05 - https://www.amazon.com.br/dp/B0DDPVDWPZ | VERIFICADO (anúncio na busca) |
| Carga eletrônica 150 W / 20 A, 4 modos (CC/CV/CP/CR) | Varreduras de um trilho por vez; eficiência; não serve para testes de transiente | Eacam, Amazon BR, R$ 208,33 - https://www.amazon.com.br/dp/B0HJRLD1G6 (entrega mostrada 30 dez. - 8 jan.) | VERIFICADO (anúncio na busca; especificações só pelo título) |
| Alternativa: Atorch DL24 150 W / 20 A, 0-150 V, medição a quatro fios, precisa de adaptador 12 V 1 A | Mesmo uso | Mercado Livre, R$ 623,69 - https://www.mercadolivre.com.br/dl24-150w-20a-testador-de-bateria-carga-eletronica-descarga/up/MLBU3072074745 | VERIFICADO (página do anúncio; 150 W reduzidos para 60 W acima de 120 V, segundo o anúncio) |
| 5 x 1 Ω 50 W em carcaça de alumínio | Bancos de 3V3 e 5V3 | Amazon BR, R$ 64,10 (5 pçs) - https://www.amazon.com.br/dp/B09S8HSKC3 | VERIFICADO (anúncio na busca) |
| 5 x 3 Ω 50 W em carcaça de alumínio | 3V3 10 %/55 %, 12V 50/100 % | Amazon BR, R$ 45,13 (5 pçs) - https://www.amazon.com.br/dp/B0GHN3D61W | VERIFICADO (anúncio na busca) |
| 2 x 5 Ω 50 W em carcaça de alumínio | 5V3 10 % | Amazon BR, R$ 27,33 (2 pçs) - https://www.amazon.com.br/dp/B0H83XBVTJ | VERIFICADO (anúncio na busca) |
| 3 x 47 Ω 50 W em carcaça de alumínio | 12V 10 %, 24V 100 % | Amazon BR, R$ 90,65 (3 pçs) - https://www.amazon.com.br/dp/B0F843D6KT | VERIFICADO (anúncio na busca) |
| 100 Ω 50 W em carcaça de alumínio | 24V 50 % | Amazon BR, R$ 92,54 - https://www.amazon.com.br/dp/B0DRD9GYQG | VERIFICADO (anúncio na busca) |
| 3 x 0,1 Ω 10 W em carcaça de alumínio | Resistor de ajuste em série para chegar a exatamente 100 % no 5V3; não é shunt de precisão | Amazon BR, R$ 78,80 (3 pçs) - https://www.amazon.com.br/dp/B0C745N3RT | VERIFICADO (anúncio na busca) |
| Alternativa local: 1 Ω 50 W, Fenghua, 7 em estoque | Mesmo uso do pacote de 1 Ω; tipo de carcaça não está claro na página (código estilo "AC05") | Soldafria, R$ 39,99 - https://www.soldafria.com.br/resistor-de-1r-50w-5 | VERIFICADO (página do produto) |
| Termômetro de termopar tipo K TM-902C (-50 a 1300 °C) | Aquecimento prolongado, leituras por contato | Amazon BR, R$ 46,54 - https://www.amazon.com.br/dp/B0BXFMG7T5 | VERIFICADO (anúncio na busca) |
| Módulo MAX6675 tipo K (opcional) | Permite ao ESP32 registrar uma temperatura junto com os trilhos | Amazon BR, R$ 45,59 - https://www.amazon.com.br/dp/B0CZVBLHWD | VERIFICADO (anúncio na busca) |
| Termômetro infravermelho -50 a 550 °C, 12:1 | Varreduras rápidas; só em pontos com fita ou foscos (seção 3.4) | Amazon BR, R$ 122,29 (anúncio patrocinado) - https://www.amazon.com.br/dp/B0H42QPZ2H | VERIFICADO (anúncio na busca) |
| Tomada inteligente Wi-Fi 10 A com medidor de consumo (EKAZA T206M) | Ciclos automáticos de liga/desliga pelo lado CA da unidade CA-CC certificada; sem fiação de rede feita pelo dono | Amazon BR, R$ 44,69 - https://www.amazon.com.br/dp/B0BN4KR5GJ | VERIFICADO (anúncio na busca) |
| Sem preço (comprar localmente): dissipador ou chapa grande de alumínio mais um ventilador de 12 V; fio de silicone de 1,5 mm² e 2,5 mm²; terminais olhal; carcaças JST VHR-5N/VHR-8N com terminais SVH-21T-P1.1 (um pedaço de chicote de saída de reserva); cerâmico de 0,1 µF (50 V) e eletrolítico de 47 µF (35 V para 3V3/5V3/12V, 63 V para 24V); N-MOSFET de nível lógico (classe IRLZ44N ou IRLB8721) e um driver de portão TC4420/TC4427; módulo de relé com contatos para ≥ 10 A em 30 VCC; porta-fusível de lâmina com fusíveis de 1 A, 3 A e 10 A; lâmpada automotiva 12 V 21 W ou 24 V 21 W com soquete; alicate amperímetro CC (opcional); capacitores de 4,7 mF/10 V e 1 mF/25 V (carga capacitiva conforme R-RAMP-05) | | Preço não conferido |

Notas (DEDUÇÃO):

- Resistores em carcaça de alumínio só dão a potência nominal no dissipador especificado; o datasheet TE HS especifica o tamanho de 50 W em 20 W sem dissipador (VERIFICADO no relatório 14, https://www.mouser.lt/datasheet/3/80/46/ENG_DS_1773035_F.pdf). Parafuse todos os resistores numa só chapa com pasta térmica e ligue o ventilador; mantenha cada peça abaixo de 20 W se o ventilador parar.
- O calor total em carga máxima é de cerca de 53 + 33 + 24 + 12 = 122 W. Isso exige ar forçado.
- Cargas baratas de 150 W são testadores de bateria: o comportamento em transiente é lento e a capacidade em baixa tensão a 10 A não é publicada. Ao receber, confira que a carga realmente drena 10 A a 3,2 V pelos próprios fios (use uma fonte conhecida como boa, por exemplo a fonte de bancada em modo CV com um resistor de 1 Ω em série como proteção). Use o modo CR, não o modo CC, nos testes de partida: uma carga CC exige corrente total desde 0 V e pode impedir um conversor de partir, o que é um artefato da carga, não um defeito da placa.

### 1.3 Bancos de resistores (valores na tensão nominal)

| Trilho | 10 % | 50 % | 100 % (teto) |
|---|---|---|---|
| 5V3 (10 A) | 5 Ω: 1,06 A, 5,6 W | 1 Ω: 5,3 A (53 %), 28 W | 1 Ω ∥ (1 Ω + 0,1 Ω) = 0,524 Ω: 10,1 A, 54 W (28 + 26 W) |
| 3V3 (10 A) | 3 Ω: 1,1 A (11 %), 3,6 W | 5 x 3 Ω em paralelo = 0,6 Ω: 5,5 A (55 %), 18 W | 3 x 1 Ω em paralelo = 0,333 Ω: 9,9 A, 33 W |
| 12V (2 A) | 47 Ω: 0,255 A (13 %), 3,1 W | 4 x 3 Ω em série = 12 Ω: 1,0 A, 12 W | 2 x 3 Ω em série = 6 Ω: 2,0 A, 24 W |
| 24V (teto de 0,3 A; 0,5 A se o projeto o especificar assim) | 470 Ω 5 W (fora da lista): 0,05 A | 100 Ω: 0,24 A (80 % de 0,3 A) | 47 Ω + 47 Ω = 94 Ω: 0,255 A (85 % de 0,3 A); 47 Ω: 0,51 A (100 % de 0,5 A), 12 W |

Todos os valores são DERIVADOS (lei de Ohm); a tolerância de ±5 % dos resistores e a resistência dos fios deslocam a corrente real em alguns por cento. **Leia sempre a corrente real** (visor da carga eletrônica, alicate amperímetro CC, ou tensão no resistor dividida pela resistência medida a quente) e anote. Não use a escala de 10 A do multímetro para correntes contínuas; a maioria dos multímetros a limita a dezenas de segundos (DEDUÇÃO; confira o manual do seu multímetro).

Regras de fiação (DEDUÇÃO): fios de carga de 2,5 mm² para 5V3/3V3, 1,5 mm² para 12V/24V, o mais curtos possível; fios Kelvin finos e separados dos pinos do conector de saída até o multímetro; trocar combinações de resistores só com o barramento desligado (nenhuma chave conduzindo 10 A CC, a menos que seja especificada para isso).

## 2. Etapa 1 - Inspeção de recebimento (sem energia)

Faça isto em **toda** placa montada recebida, e guarde uma placa intocada como referência se a PCBWay enviar mais de uma (DEDUÇÃO: duas placas do mesmo lote são a melhor referência uma para a outra).

### 2.1 Visual e documentos

1. Compare com o relatório/fotos de montagem da PCBWay e com a BOM: toda posição montada, nenhuma peça a mais, posições DNP vazias (jumpers de opção para sequenciamento, R-SEQ-02; footprint do jumper GND-chassi, R-SAFE-05, deve estar vazio por padrão).
2. Com lupa ou macro do celular: pontes de solda em CIs de passo fino e nas bordas dos QFN, passivos em pé (tombstone), terminais levantados, soldas frias nos headers do barramento e de saída, resíduo de fluxo, trincas em capacitores cerâmicos perto das bordas da placa e dos furos de fixação.
3. Planicidade da placa; furos de fixação livres; headers retos; nenhum resíduo metálico.
4. Fotografe os dois lados em alta resolução; arquivo `IN-<board serial>-top/bottom.jpg`.

### 2.2 Conferência de polaridade e valores

| Tipo de peça | O que conferir | Erro típico |
|---|---|---|
| Eletrolíticos de alumínio/polímero | A faixa (negativo) casa com a serigrafia; tensão nominal conforme a BOM (trilho de 24V e barramento: classe ≥ 35 V) | Capacitor invertido na entrada do barramento (estoura na primeira energização) |
| Tântalo (se houver) | A **faixa marcada é o positivo** nos tântalos, o contrário dos eletrolíticos de alumínio | Invertido por analogia com os capacitores de alumínio |
| TVS, Schottky, MOSFET de proteção contra inversão | Faixa do catodo / orientação contra a serigrafia; marcação de tensão do TVS por trilho | TVS de 24 V montado num trilho de 3V3 (grampeia alto demais) ou TVS de 3V3 no 24V (conduz e queima) |
| LEDs | Polaridade (o teste de diodo os acende fraco) | LED de estado invertido parece "falha não mostrada" |
| CIs | Marca do pino 1; marcação exata contra a BOM (reguladores costumam ter variantes compatíveis pino a pino com saídas fixas diferentes) | Variante de tensão errada |
| Resistores dos divisores de realimentação e de OVP | Leia as marcações do divisor de FB de cada conversor e de cada divisor de detecção da OVP; calcule a partir delas o ponto de ajuste e o ponto de disparo (VOUT = VREF x (1 + Rtop/Rbot)) | Um resistor 0402/0603 trocado dá um trilho errado antes mesmo de qualquer energização |
| Fusível, indutores | Valor do fusível conforme a BOM; marcação/tamanho do indutor conforme a BOM | |
| Headers de saída | Orientação dos JST B5P-VH e B8P-VH; os nomes de trilho na serigrafia em cada pino (R-CON-02) casam com a pinagem medida do chicote (OD-2) | Footprint do header espelhado: o chicote original então poria 24 V nos pinos de 3V3 |

### 2.3 Resistência ao terra por trilho (multímetro, placa desenergizada, todas as cargas desconectadas)

Método (DEDUÇÃO): ponta preta no GND de saída, vermelha no pino do trilho no header; espere a leitura estabilizar (os capacitores carregam com a corrente de teste do multímetro, a leitura sobe); depois inverta as pontas e use o modo diodo como segunda leitura. Preencha a coluna "esperado" **a partir do esquemático, antes de medir**: esperado ≈ (Rtop + Rbot do divisor de realimentação) ∥ (divisor de detecção da OVP) ∥ (divisor de monitoração do R-MON-02) ∥ (descarga ativa/resistor de sangria, se não for chaveado) ∥ (LED + resistor, que aparece como aberto abaixo da tensão direta).

| Nó | Esperado (pelo esquemático) | Placa A | Placa B | Regra |
|---|---|---|---|---|
| Entrada + do barramento ao GND | sobe até ≥ valor do divisor de UVLO/monitoração | | | < 100 Ω: parar |
| 3V3 ao GND | | | | |
| 5V3 ao GND | | | | |
| 12V ao GND | | | | |
| 24V ao GND | | | | |
| 3V3 a 5V3, 5V3 a 12V, 12V a 24V, 24V ao barramento | alta (soma dos divisores ou aberto) | | | Qualquer < 1 kΩ entre trilhos: parar |
| GND aos furos de fixação / chassi | aberto (R-SAFE-05) | | | Continuidade: conferir o jumper de opção GND-chassi |
| PG, FAULT, RESET_HOLD ao GND | conforme os pull-ups | | | |

Regra de aprovação (DEDUÇÃO): dentro de ±20 % do esperado, e as placas A e B dentro de ±10 % uma da outra. **Qualquer valor abaixo de 10 Ω em qualquer trilho é curto: não energize a placa.** Leituras baixas mas não nulas que coincidem entre as placas costumam ser reais (divisores, resistores de descarga).

### 2.4 Configuração dos jumpers de opção

Anote os jumpers de opção de sequenciamento (R-SEQ-02), a opção de atraso do PG (R-PG-01), a forma do RESET_HOLD (R-PG-03, por padrão não ligado ao scanner), os jumpers de sensoriamento remoto (R-V-06, por padrão sensoriamento local) e quaisquer valores de resistor de limite de corrente. Fotografe.

## 3. Etapa 2 - Primeira energização, sem carga

### 3.1 Opções de fonte (em ordem de preferência)

**A. Fonte de bancada (preferida).** Ajuste a tensão do barramento (12 ou 24 V, conforme o projeto) com a saída **desligada**, ajuste o limite de corrente em 100 mA, ligue por um fusível de 1 A. Gire o botão de tensão para 0, ligue, suba devagar até o barramento nominal observando a corrente (DEDUÇÃO):

- Abaixo do UVLO da placa, a corrente deve ser de alguns mA (divisores, supervisor).
- No UVLO + o atraso de barramento válido do R-ACL-03 (≥ 200 ms), os conversores partem; a corrente salta por um instante (capacitores de saída carregando, limitados pela partida suave) e depois se acomoda no valor quiescente sem carga. Calcule pelo esquemático a potência de entrada esperada sem carga (correntes quiescentes dos conversores + LEDs + divisores + divisores de monitoração); tipicamente bem abaixo de 2 W (DEDUÇÃO).
- Se a fonte ficar em limite de corrente e a tensão cair: desligue na hora; volte à seção 2.
- Depois suba o limite para 500 mA, ligue e desligue o barramento algumas vezes e anote a corrente de entrada sem carga no barramento nominal.

**B. A unidade CA-CC certificada através de um fusível e de uma lâmpada em série, só do lado CC.** Coloque um fusível de 1 A e uma lâmpada automotiva compatível com o barramento (12 V 21 W para barramento de 12 V, 24 V 21 W para barramento de 24 V) em série com o **positivo** do barramento, entre a saída da unidade CA-CC e a placa. Uma placa sem carga consome pouca corrente e a lâmpada fica apagada; um curto faz a lâmpada acender e limita a corrente (DEDUÇÃO). A lâmpada abaixa o barramento durante o pico de partida e pode fazer o UVLO da placa oscilar: se a placa ficar ligando e desligando com a lâmpada, anote como achado (a histerese do R-ACL-03 deveria impedir isso) e continue com a fonte A. **Nunca** ponha uma lâmpada, um "testador de lâmpada em série" ou qualquer outra coisa na fiação da rede: o lado da rede fica exatamente como exigem as instruções de instalação da unidade certificada (seção 7).

### 3.2 Conferência estática de cada trilho e de cada LED

Multímetro nos pinos do header de saída (Kelvin, não na ponta da carga):

| Conferência | Esperado | Base |
|---|---|---|
| 3V3 / 5V3 / 12V / 24V sem carga | Dentro das janelas estáticas do REQ: 3,26-3,34 / 5,22-5,30 / 12,20-12,60 / 23,5-24,5 V | REQ R-V-01..04 (sem carga mínima, R-I-05) |
| LED de barramento presente, LEDs de trilho dentro da janela, LED de PG | Todos acesos após o atraso do PG; FAULT apagado | REQ R-SERV-01 |
| PG no seu ponto de teste | Alto (após o atraso) | REQ R-PG-01 |
| RESET_HOLD | Estado inativo conforme a forma da BOM | REQ R-PG-03 |
| Derivações do header de monitoração (R-MON-02) | Trilho dividido pelo fator impresso (2,0, 3,2, 8,0, 16,0), ±1 % | REQ R-MON-02 |

### 3.3 Sequenciamento, rampa e tempo do PG (osciloscópio)

Configuração (DEDUÇÃO): acoplamento CC, pontas 10x, molas de terra nos pontos de teste GND ao lado de cada ponto de teste de trilho (R-TP-01), disparo único, 10-20 % de pré-disparo, primeiro 5 ms/div, depois 50 ms/div para o PG. Canais: CH1 3V3, CH2 5V3, CH3 12V, CH4 24V; segundo conjunto CH1 3V3, CH2 5V3, CH3 PG, CH4 barramento. Disparo no CH1 subindo por 0,3 V (ou no barramento, para a medição do PG).

Leia em cada captura:

1. Tempo de subida de 10-90 % de cada trilho: o REQ R-RAMP-01 pede 2-20 ms.
2. Monotônica: sem inclinação negativa, platô com recuo ou reinício. Use cursores; um recuo maior que 50 mV entre 10 % e 90 % reprova (DEDUÇÃO; o checklist de bancada usava cerca de 100 mV como heurística, os datasheets dos FPGAs não dão número, VERIFICADO no relatório 08 que o requisito do próprio FPGA é "monotonic").
3. Ordem: 3V3, 5V3 e 12V juntos; 5V3 e 12V nunca abaixo de 3V3 - 0,2 V; os três dentro da janela com no máximo 20 ms de diferença entre si; 24V só depois de 3V3 e 5V3 estarem na janela (REQ R-SEQ-01).
4. Sobressinal na partida: ≤ 3 % em 3V3/5V3, ≤ 5 % em 12V/24V (REQ R-RAMP-02).
5. PG: sobe uma única vez, 200 ms (BOM 100-500 ms) depois que o último trilho entra na janela (REQ R-PG-01); sem glitch.
6. Desligamento (disparo no 3V3 descendo): todos os trilhos desligados juntos e descarregados; 3V3 nunca mais que 0,3 V acima do 5V3 durante a queda (REQ R-SEQ-03); o PG cai antes de qualquer trilho sair da janela.
7. Bloqueio de reinício: desligue o barramento e ligue de novo após 0,3 s: a placa não pode reiniciar até todos os trilhos estarem abaixo de 10 % e 1 s ter passado (REQ R-RAMP-06).

Capture também com o ESP32 (seção 3.7) ao mesmo tempo; os valores "maior recuo" e "10%->90%" dele são uma conferência independente dos pontos 1 e 2, com banda baixa.

### 3.4 Limiares da OVP, testados sem pôr nada em risco

O scanner **nunca** fica ligado durante os testes de OVP. Faça-os com a fonte de bancada como barramento (limite de corrente de cerca de 1-2 A, para que um disparo do crowbar não puxe corrente alta) e com a carga resistiva de 10 % em cada trilho (DEDUÇÃO).

**Método 1 - injetar no nó de detecção da OVP (preferido primeiro; o trilho nunca é elevado).** O REQ R-PROT-01 exige um comparador de OVP independente da malha de regulação, isto é, com seu próprio divisor do trilho até uma entrada do comparador, e o R-TP-02 prevê pontos de teste nas saídas dos comparadores. Procedimento (DEDUÇÃO):

1. Anote pelo esquemático a referência VREF do comparador e a razão k do divisor de detecção (trilho = k x tensão do nó).
2. Ligue uma segunda fonte ajustável (ou um potenciômetro de 10 kΩ sobre uma fonte de 5 V) ao nó de detecção **por um resistor série de 10 kΩ**; multímetro no próprio nó.
3. Suba o nó devagar até a saída do comparador virar. Disparo equivalente no trilho = k x (tensão do nó na virada). Compare com o REQ: 3V3 3,70-3,90 V, 5V3 5,85-6,10 V, 12V 13,8-14,4 V, 24V 27,0-28,0 V.
4. Confirme a cadeia: todos os trilhos desligam juntos, o PG cai, o LED FAULT trava aceso, o ponto de teste do portão do crowbar pulsa (REQ R-PROT-02, R-PROT-03); a trava só é liberada retirando o barramento ou pelo botão de reset (REQ R-SERV-05).
5. O resistor de 10 kΩ limita a corrente injetada a bem menos de 1 mA, então um nó errado não pode ser danificado. Retire o fio de injeção antes da próxima energização.

**Método 2 - elevar o trilho real com um deslocamento no ajuste de realimentação (prova a cadeia inteira, incluindo o filtro de 20 µs).** Só depois de o Método 1 passar, um trilho por vez (DEDUÇÃO):

1. Barramento desligado. Solde um trimpot de 1 MΩ em série com 100 kΩ do nó FB desse conversor até o GND (em paralelo com o resistor inferior da realimentação). Com o trimpot no máximo, o trilho se move só alguns por cento; diminuindo-o, o trilho sobe.
2. CH1 do osciloscópio no trilho, disparo único, disparo na subida no valor mínimo de disparo do REQ (ex.: 3,70 V), 1 ms/div; CH2 no portão do crowbar ou no ponto de teste FAULT.
3. Barramento ligado; gire o trimpot devagar. Anote o valor do trilho em que a placa dispara (a última leitura estável antes do evento, mais o pico no osciloscópio). O crowbar dispara e o elemento de entrada abre (REQ R-PROT-03); o limite de corrente da fonte de bancada mantém o evento pequeno.
4. Retire o trimpot e o resistor de 100 kΩ, confira que o ponto de ajuste voltou ao normal e anote o evento.
5. Não use o Método 2 se o datasheet do conversor permitir puxar o FB fortemente para baixo (alguns controladores vão para o ciclo de trabalho máximo com FB em 0 V): nesse caso, o trimpot nunca pode chegar a 0 Ω; acrescente um resistor série fixo que limite o deslocamento a cerca de +25 % (DEDUÇÃO).

**Método 3 - forçar a saída a partir de uma fonte externa: evitar.** O REQ R-I-06 pede conversores em PWM forçado; um buck síncrono em PWM forçado drena corrente quando sua saída é empurrada acima do ponto de ajuste e a devolve para o barramento (DEDUÇÃO). Só é aceitável com esse conversor desabilitado, a fonte limitada abaixo de 0,5 A, através de 2,2 Ω, e sabendo que o crowbar vai curto-circuitar a fonte.

### 3.5 LEDs de falha e indicações

Provoque cada falha uma vez e anote qual LED ou código de piscadas aparece (REQ R-SERV-01): OVP (3.4), sobrecorrente/curto (4.10), subtensão no barramento (4.9), sobretemperatura se houver (aqueça o sensor com cuidado com um secador de cabelo, nunca com estação de ar quente de retrabalho; DEDUÇÃO), e PG baixo. Confira o reset documentado de cada falha travada.

### 3.6 Critérios de saída da Etapa 2

Todos os trilhos nas janelas estáticas sem carga; rampas, ordem, sobressinal, PG e desligamento conforme 3.3; a OVP dispara dentro das janelas do REQ nos quatro trilhos, com a cadeia completa de desligamento; nenhuma anomalia de LED ou trava. Caso contrário, pare e corrija.

### 3.7 Configuração do monitor ESP32 (usado daqui em diante)

O sketch existente amostra dois canais (GPIO34 = 3V3 com fator 2,0, GPIO35 = 5V com fator 3,2), dispara quando um trilho passa de 300 mV, captura 4000 pares de amostras e imprime tempo de subida, pico, maior recuo durante a subida e quedas depois da subida; `c` despeja a captura como CSV (VERIFICADO em `tools/esp32-monitor/scanner_monitor.ino`). O header de monitoração da placa nova já tem divisores de 0,1 % com fatores 2,0 / 3,2 / 8,0 / 16,0 (REQ R-MON-02), então o ESP32 **não precisa de divisor externo** nesse header.

Mudanças necessárias para este plano (DEDUÇÃO; uma revisão do sketch, não feita aqui):

1. Acrescentar o 12V no GPIO32 (fator 8,0) e o 24V no GPIO33 (fator 16,0); os dois são pinos do ADC1, que continuam utilizáveis com o Wi-Fi ligado. Quatro canais cortam pela metade a taxa de amostragem por trilho; as rampas de 2-20 ms continuam bem resolvidas, eventos abaixo de um milissegundo não (o próprio cabeçalho do sketch diz que ele vê eventos a partir de uma fração de milissegundo).
2. Ler PG e FAULT como entradas digitais (dreno aberto, pull-up para o próprio 3,3 V do ESP32, REQ R-MON-04); registrar o atraso do PG depois que o último trilho chega a 90 %.
3. Saída opcional de relé (um GPIO por um transistor ou um módulo de relé) para ciclos de liga/desliga do lado CC (4.8), e um contador de ciclos que imprime uma linha CSV por partida: ciclo, t10-90 por trilho, pico por trilho, maior recuo por trilho, ordem, atraso do PG, estado do FAULT, passa/falha contra os limites da seção 5.
4. Termopar MAX6675 opcional no SPI para o aquecimento prolongado.

Aterramento (DEDUÇÃO): GND do ESP32 só nos pinos GND do header; nunca ligue os pinos 3V3 ou 5V/VIN do ESP32 à placa (o sketch diz o mesmo). Se o notebook estiver no carregador, o cabo USB é um segundo caminho de terra até a terra, além do osciloscópio; faça as medições de ripple com o notebook na bateria ou com o ESP32 desconectado (seção 7).

## 4. Etapa 3 - Testes com carga

Configuração comum (DEDUÇÃO): bancos de resistores na chapa com o ventilador ligado; carga eletrônica no trilho em teste detalhado; fonte de bancada como barramento na primeira rodada com carga de cada trilho, a unidade CA-CC certificada para tudo a partir de 4.4. Anote a temperatura ambiente.

### 4.1 Degraus de carga de 10 / 50 / 100 % por trilho, depois todos os trilhos juntos

1. Um trilho por vez a 10 %, 50 %, 100 % com os outros a 10 %; depois todos os trilhos a 50 %, depois todos a 100 % (teto combinado de cerca de 117 W, REQ R-BUS-02).
2. Em cada ponto: leitura do multímetro de cada trilho no header (Kelvin), corrente de cada trilho, tensão e corrente do barramento, LEDs.
3. Regulação cruzada: qualquer trilho precisa ficar na sua janela estática, não importa o que os outros façam, incluindo 0 A num trilho com 100 % nos outros (sem carga mínima, REQ R-I-05).
4. Repita o ponto de carga total na menor e na maior tensão de barramento que o projeto aceita.

### 4.2 Eficiência

Pin = Vbus x Ibus medidos nos terminais de entrada do barramento da placa (Kelvin), Pout = Σ (Vrail x Irail) no header de saída; eficiência = Pout / Pin; perda = Pin - Pout. Pontos: 10 %, 50 %, 100 % combinados, nos dois limites do barramento. Use o mesmo instrumento para a mesma grandeza em todos os pontos; o visor de corrente da própria fonte de bancada serve para tendências, mas tipicamente só tem ±1-2 % (DEDUÇÃO; confira o manual dela). A perda a 100 % prevê a elevação de temperatura do 4.3. Não há número de eficiência no REQ; a estimativa de barramento do REQ supôs 88 % (R-BUS-02). Aceitação proposta: ≥ 85 % com 50-100 % de carga (DEDUÇÃO), e perda coerente com o aquecimento prolongado.

### 4.3 Aquecimento prolongado, 1-2 h

1. Todos os trilhos a 100 % (ou a 1,25 x o máximo medido do scanner, quando o OD-1 for conhecido), unidade CA-CC certificada como fonte, placa na orientação final, **nenhum ventilador soprando na placa** (ventilador só na chapa de resistores, com anteparo para a placa), porque o REQ R-TH-01 pede convecção natural.
2. Termopar (fita Kapton, ponta em contato) em: indutor de cada conversor, encapsulamento de cada MOSFET de chaveamento ou CI regulador, o capacitor de saída mais quente de cada trilho, o elemento/fusível de entrada do barramento, os pinos dos headers de saída (no lado da solda), e o ambiente a 10 cm da placa. Termômetro infravermelho só em pontos cobertos com fita crepe ou tinta preta fosca: metal brilhante reflete e lê errado, e a correção usual é uma cobertura fosca de emissividade conhecida, de cerca de 0,95 (VERIFICADO, Calex, https://www.calex.co.uk/find-correct-emissivity-setting-infrared-temperature-sensor/).
3. Registre a cada 10 minutos (ou continuamente com o MAX6675): temperaturas, todas as tensões de trilho, corrente do barramento. Regime permanente = variação abaixo de 1 °C em 10 minutos (DEDUÇÃO).
4. Extrapole para o ambiente de 50 °C do REQ: T(ambiente de 50 °C) ≈ T medida + (50 - ambiente) (DEDUÇÃO; primeira ordem, ignora o aumento da perda com a temperatura).
5. Aceitação (DEDUÇÃO, salvo indicação): toda peça dentro da especificação do datasheet na temperatura extrapolada, com pelo menos 15 °C de margem; capacitores eletrolíticos/de polímero dentro do ponto quente que dá ≥ 10 anos (REQ R-TH-01); elevação do cobre da PCB ≤ 20 °C no teto (REQ seção 16); pinos dos headers: o critério de especificação do Mini-Fit é uma elevação de 30 °C (VERIFICADO no relatório 07, https://www.farnell.com/datasheets/328793.pdf), use-o também como limite superior para os headers VH; os trilhos ficam dentro das janelas estáticas durante todo o aquecimento.
6. Opcional, depois dos testes no scanner: repetir por 1 h no compartimento da fonte do scanner, com o scanner em repouso (OD-5).

### 4.4 Ripple e ruído, exatamente pelo método da Mean Well

Nota padrão da Mean Well: medido com banda de 20 MHz, com um par trançado de 12" terminado por 0,1 µF e 47 µF em paralelo (VERIFICADO no relatório 08 em folhas da Mean Well, ex.: https://dtsheet.com/model/3045834 e https://docs.rs-online.com/8f01/A700000014454262.pdf).

Montagem (DEDUÇÃO onde a nota não especifica):

1. Carga ligada no header de saída pelos seus próprios fios grossos.
2. Um par trançado separado de 30 cm (12") dos mesmos pinos do header (trilho e seu GND) até um pequeno ponto de medição: cerâmico de 0,1 µF em paralelo com eletrolítico de 47 µF, com tensão nominal acima da do trilho (35 V para 3V3/5V3/12V, 63 V para 24V).
3. Ponta de prova sobre esses dois capacitores, com o gancho e o fio de terra retirados: ponta no pad +, mola de terra no pad -, o mais curto possível. O fio longo de garra de terra é a maior fonte de erro e funciona como antena (VERIFICADO no relatório 08, fontes R1/R3/R8/R9 listadas lá, ex.: https://www.analog.com/en/resources/app-notes/an-1144.html).
4. Osciloscópio: limite de banda de 20 MHz ligado, acoplamento CA, 10 ou 20 mV/div, 2-5 µs/div para o ripple de chaveamento, depois 2 ms/div para o conteúdo de baixa frequência, detecção de pico desligada, ler Vpp em pelo menos 10 ms de registro. Depois uma captura com acoplamento CC e offset, para ver o nível CC (o acoplamento CA esconde deriva; VERIFICADO no relatório 08).
5. Conferência de captação: ponta e mola de terra as duas no pad -; o que sobra é captação da montagem, não ruído do trilho (método do relatório 08, marcado lá como prática padrão NÃO VERIFICADA).
6. Pontos: cada trilho a 10 % e 100 %, nos dois limites do barramento, com a unidade CA-CC como fonte (e uma vez com a fonte de bancada, para ver se o ripple vem do barramento).
7. Segunda medição, não a da Mean Well: a mesma ponta diretamente sobre os pontos de teste do capacitor de saída da placa (R-TP-01), sem o 0,1 + 47 µF; isso mostra o que a própria placa faz (o relatório 08 faz a mesma distinção).
8. Componente na frequência da rede: 5 ms/div, fonte de disparo "Line" no osciloscópio (a própria rede do osciloscópio), limite de 20 MHz, média ligada: o REQ R-RIP-02 limita o conteúdo de 100/120 Hz a 10 mVp-p em 3V3/5V3 com carga total. Rode com a unidade CA-CC na menor tensão de rede que ela vai ver (90 VCA só com a montagem com variac do 4.9; caso contrário, na rede local, e diga isso).

### 4.5 Teste de transiente de degrau de carga com chave MOSFET

Base: a ADI recomenda um MOSFET de canal n colocado diretamente sobre o capacitor de saída como elemento de carga, com um resistor de medição de baixa indutância e acionamento de portão curto (VERIFICADO, https://www.analog.com/en/resources/technical-articles/line-and-load-transient-testing-for-power-supplies.html). A TI AN-1733 acrescenta: usar o terminal negativo do capacitor de saída como ponto único de terra, ligar o osciloscópio diretamente sobre o capacitor de saída, disparar na borda do transiente e medir o degrau de corrente num resistor de medição de baixo valor em vez de uma ponta de corrente, cuja banda arredonda a borda; resistores de carga não indutivos (filme metálico) são os melhores (VERIFICADO, https://www.ti.com/lit/an/snoa507/snoa507.pdf).

Circuito (DEDUÇÃO):

- A carga estática (banco de resistores) define a corrente de base I1; um segundo resistor Rstep em série com o dreno do MOSFET acrescenta o degrau (ex.: 5V3: base de 25 % = 2,5 A com 2,1 Ω, degrau para 75 % com Rstep = 1,06 Ω para +5 A; 3V3: base de 2,5 A com 1,33 Ω, Rstep 0,66 Ω para +5 A).
- O REQ R-V-05 especifica degraus de 50 % do máximo medido a 1 A/µs em 3V3 e 5V3. Resistores de fio em carcaça de alumínio são indutivos; mantenha o laço do Rstep minúsculo, ou monte o Rstep com várias peças 2512 de filme metálico/fita metálica em paralelo (preço não conferido).
- MOSFET (classe IRLZ44N / IRLB8721) com a fonte no pad GND de saída e o dreno, via Rstep, no pad do trilho, os dois nos capacitores de saída ou no header de teste de carga R-TP-04, terminais com menos de 3 cm.
- Acionamento do portão: saída LEDC do ESP32 → TC4420/TC4427 alimentado em 12 V → 10 Ω → portão. Pulso de 5 ms ligado a cada 100 ms (ciclo de 5 %) mantém baixa a dissipação do Rstep. Um RC no portão torna a borda mais lenta, se for preciso casar com 1 A/µs (a TI AN-1733 faz o mesmo com um RC no portão).
- Medição de corrente: filme metálico de 25-50 mΩ entre a fonte e o GND, tensão no CH2 (disparo na borda de subida dele).

Leitura (a TI AN-1733 descreve as feições da forma de onda; os valores de aceitação são DEDUÇÃO/REQ):

1. No aumento de carga: um pico estreito (ESL x di/dt), um degrau (ESR x ΔI), o afundamento de descarga até a malha reagir, depois a recuperação; na retirada de carga, a imagem espelhada (sobressinal).
2. Meça: afundamento de pico, sobressinal de pico (na retirada), tempo de acomodação de volta à janela estática, número de oscilações. As figuras da TI mostram uma resposta quase criticamente amortecida (uma oscilação limpa) com cerca de 49° de margem de fase, e oscilação senoidal crescente à medida que a margem cai para 5° (VERIFICADO, AN-1733 seção 5).
3. Aceitação: toda a excursão fica na janela dinâmica do REQ (3V3 3,20-3,40 V; 5V3 5,10-5,40 V; 12V 12,0-13,0 V; 24V 23-25 V, R-V-05); volta à janela estática em até 1 ms; no máximo 2 oscilações visíveis; nenhuma excursão perto do mínimo da OVP; o PG nunca cai (o R-PG-02 alarga a janela do PG em 5 %) (DEDUÇÃO para o 1 ms e o número de oscilações).
4. Repita nos dois limites do barramento e com a carga capacitiva do R-RAMP-05 acrescentada.

### 4.6 Partida com carga total, sem carga e com capacitância

1. Sem carga (0 A em todos os trilhos): 10 partidas, osciloscópio como em 3.3: sobressinal e monotonicidade com carga leve são a falha clássica (sobressinal com carga leve é um problema documentado do mag-amp da fonte antiga, VERIFICADO no relatório 14, ST AN1007).
2. Carga resistiva total em todos os trilhos (bancos de resistores, não carga eletrônica em modo CC): 10 partidas; rampa ainda de 2-20 ms e monotônica; nenhum disparo de OCP durante a carga dos capacitores de saída.
3. Carga total mais os capacitores do R-RAMP-05 (4,7 mF em 3V3 e 5V3, 1 mF em 12V, 470 µF em 24V): 10 partidas; mesmos critérios (REQ R-RAMP-05).
4. Pré-polarização: carregue o 3V3 até cerca de 1,5 V por 100 Ω a partir da fonte de bancada, retire e dê partida na placa em até 1 s: o trilho não pode ser puxado para baixo (REQ R-RAMP-03). Na prática, o R-RAMP-06 deveria bloquear essa partida até a descarga; anote o que acontece.

### 4.7 Partida pelo lado CA

Dê partida na unidade CA-CC com a tomada inteligente (CA ligada) com carga total e sem carga, 5 vezes cada: a rampa do barramento da unidade CA-CC mais o atraso de barramento válido da placa ainda precisam dar rampas de saída limpas; todos os trilhos na janela em até 2 s depois de a CA ligar (REQ R-RAMP-04).

### 4.8 50-100 ciclos repetidos de liga/desliga com registro

Duas séries automáticas (DEDUÇÃO):

| Série | Chave | Carga | Tempos ligado / desligado | Quantidade |
|---|---|---|---|---|
| Lado CC | Relé do ESP32 no positivo do barramento (contatos ≥ 10 A em 30 VCC) | Parecida com o scanner: correntes medidas do scanner (OD-1) ou 50 % do teto, mais a capacitância do R-RAMP-05 | 15 s ligado / 15 s desligado | 100 |
| Lado CA | Tomada inteligente no cabo de rede da unidade CA-CC (sem fiação de rede feita pelo dono) | Mesma | 30 s ligado / 60 s desligado (os capacitores de entrada da CA-CC precisam descarregar; anote primeiro o tempo de queda do barramento e ajuste o tempo desligado em ≥ 3 x esse valor) | 50 |
| Sem carga | Relé do lado CC | 0 A | 15 s / 15 s | 25 |

- Programação da tomada inteligente: muitas tomadas tipo Tuya oferecem temporizadores ou programações de ciclo no aplicativo; não foi conferido se este modelo oferece ciclo repetitivo (DEDUÇÃO). Se não oferecer, o ESP32 só consegue chavear o lado CC; não monte uma caixa de relé para a rede.
- O ESP32 registra uma linha CSV por partida (3.7); depois, confira cada linha contra a seção 5: tempo de rampa, recuo, pico, ordem, atraso do PG, FAULT.
- O ESP32 não vê sobressinal rápido. Deixe o osciloscópio armado em modo de disparo **Normal** durante toda a série, com o disparo no 3V3 subindo acima de 3,40 V (e, numa segunda rodada, no 5V3 acima de 5,46 V, isto é, +3 %): qualquer captura é um evento de sobressinal (DEDUÇÃO). Uma segunda rodada armada dispara no 3V3 caindo abaixo de 3,20 V depois da partida (afundamentos).
- Estatística: 0 falhas em 100 partidas limita a taxa de falhas abaixo de cerca de 3 % com 95 % de confiança (regra de três, o mesmo raciocínio que o relatório 14 aplicou a 30 partidas).

### 4.9 Subtensão e interrupções do barramento

**Lado CC, preferido (sem envolver a rede), com a fonte de bancada como barramento, carga total (dentro dos 10 A da fonte) e depois carga de 10 % (DEDUÇÃO):**

1. Rampa lenta de descida: baixe o barramento do nominal até 0 a cerca de 1 V/s. Esperado (REQ R-ACL-02): o PG é desativado primeiro, depois, pelo menos 1 ms mais tarde e antes de qualquer trilho sair da janela, todos os trilhos desligam juntos e descarregam; nunca mais de 1 ms entre "dentro da janela" e "abaixo de 10 %"; sem oscilação, sem estado parcial em nenhuma tensão de barramento.
2. Rampa lenta de subida de 0 até o nominal a cerca de 1 V/s: nenhuma saída até o barramento estar válido por ≥ 200 ms, depois uma partida limpa (REQ R-ACL-03). Tente também uma rampa muito lenta (0,1 V/s) em volta do limiar de UVLO.
3. Pare em cada tensão entre o UVLO de descida e o UVLO de subida por 10 s: as saídas ficam ou totalmente na janela ou totalmente desligadas.
4. Interrupções curtas com o relé do ESP32: barramento desligado por 1, 5, 10, 20, 50 ms e 0,5 s com carga total. Anote se os trilhos ficam na janela (sustentação da placa pela capacitância do barramento) ou passam limpos por um ciclo completo de desligar-descarregar-reiniciar. Relé tem repique; capture também o barramento.

**Lado CA, opcional, variac.** Um variac (autotransformador) não isola a saída da rede; ele só muda a tensão (DEDUÇÃO; conhecimento elétrico padrão). Se usado: variac alimentando **só** a unidade CA-CC certificada pelo seu cabo de rede normal; nada do osciloscópio toca o lado CA; medir só o barramento e as saídas; ajustar 127 V, depois baixar devagar até 90 V (o REQ R-MAINS-02 pede desempenho total a partir de 100 VCA, com derating declarado em 90 VCA), depois até o ponto em que a unidade CA-CC para, depois subir de novo. Esperado: a unidade CA-CC ou regula o barramento ou para; o UVLO da placa transforma um barramento caindo num desligamento limpo (mesmos critérios de acima). Se não houver variac à mão, confie no teste do lado CC mais o datasheet da própria unidade CA-CC.

**Sustentação na falta de CA (REQ R-ACL-01, 16 ms com carga total):** uma tomada inteligente não consegue fazer uma interrupção de 16 ms, e o lado CA não é medido. Aceite a sustentação do datasheet da unidade CA-CC mais os resultados das interrupções do lado CC. Uma conferência grosseira sem tocar na rede: ligue um carregador USB pequeno na mesma tomada chaveada e use o colapso da saída dele como marcador de "CA perdida" num canal do osciloscópio (DEDUÇÃO; a sustentação do próprio carregador acrescenta alguns ms desconhecidos, então isso só dá um limite inferior).

### 4.10 Teste de curto-circuito por trilho

Ordem: primeiro a fonte de bancada como barramento com limite de 3 A, depois a unidade CA-CC. Um trilho por vez, os outros com carga de 10 % (DEDUÇÃO):

1. Curto no header de saída por fio de 2,5 mm² e uma chave especificada para a corrente CC (ou um MOSFET robusto), nunca encostando fios com a mão.
2. Curto aplicado com a placa funcionando: 1 s, 10 s, 60 s. Esperado (REQ R-PROT-04): corrente limitada a 120-140 % do teto; sobrecorrente sustentada (> 200 ms) desliga todos os trilhos; até 3 novas tentativas automáticas com intervalo ≥ 1 s e descarga completa, depois trava; LED FAULT; PG baixo.
3. Partida em curto: curto aplicado, depois barramento ligado: mesmo comportamento, nenhum fusível queimado (o fusível de entrada não pode ser a primeira linha de defesa para um curto na saída).
4. Depois de retirar o curto e liberar a trava: reinício limpo e monotônico, sem sobressinal acima da janela estática.
5. Meça a corrente de pico de curto num resistor de medição ou com alicate CC; confira a temperatura (termopar) da chave e do indutor do conversor logo após o curto de 60 s.
6. O caminho do crowbar (REQ R-PROT-03) é provado pelo Método 2 do 3.4; não tente provocar uma chave do lado alto realmente em curto.

## 5. Etapa 4 - Critérios de aprovação/reprovação

Dois níveis: **LIMITE DO SCANNER** = derivado dos requisitos documentados do scanner (manual Contex seção 3.3 e datasheets das cargas); violá-lo significa que a placa nunca pode ser ligada. **ALVO DE PROJETO** = valor do REQ em `01-requirements.md`; violá-lo significa que a placa está fora da sua própria especificação (decidir por escrito entre correção ou dispensa antes dos testes no scanner). Tudo medido no header de saída da PCB, salvo indicação.

| # | Grandeza | LIMITE DO SCANNER (reprovação absoluta) | Base | ALVO DE PROJETO | Base |
|---|---|---|---|---|---|
| 1 | 3V3 estático, todas as cargas de 0-100 %, faixa do barramento, frio e quente | 3,20-3,40 V (3,3 V ±0,1) | Manual 3.3.2, VERIFICADO no relatório 04 | 3,26-3,34 V | REQ R-V-01 |
| 2 | 5V3 estático | 5,20-5,30 V (5,3 V +0/-0,1); na placa da câmera ≥ 5,1 V | Manual 3.3.2/3.3.3, VERIFICADO no relatório 04 | 5,22-5,30 V | REQ R-V-02 |
| 3 | 12V estático | 12,0-13,0 V (+1/-0; a figura do manual também imprime ±0,5) | Manual 3.3.2, VERIFICADO no relatório 04 | 12,20-12,60 V | REQ R-V-03 |
| 4 | 24V estático | 23,0-25,0 V (±1) | Manual 3.3.2, VERIFICADO no relatório 04 | 23,5-24,5 V | REQ R-V-04 |
| 5 | Ripple + ruído, método Mean Well, 3V3 e 5V3 | ≤ 100 mVp-p (especificação da PPQ antiga); ≤ 50 mVp-p é o nível ATX com que se sabe que a placa funciona | VERIFICADO no relatório 08 | ≤ 30 mVp-p | REQ R-RIP-01 |
| 6 | Ripple + ruído, 12V | ≤ 150 mVp-p (PPQ); ≤ 120 mVp-p ATX | VERIFICADO no relatório 08 | ≤ 50 mVp-p | REQ R-RIP-01 |
| 7 | Ripple + ruído, 24V | ≤ 150 mVp-p (PPQ) | VERIFICADO no relatório 08 | ≤ 100 mVp-p | REQ R-RIP-01 |
| 8 | Componente de 100/120 Hz em 3V3, 5V3 | nada visível acima do limite de ripple de chaveamento | DEDUÇÃO | ≤ 10 mVp-p | REQ R-RIP-02 |
| 9 | Forma da rampa, 3V3 e 5V3 (e o núcleo de 1,8 V do APEX que eles alimentam) | Monotônica; nenhum recuo > 50 mV entre 10 % e 90 % | Datasheets dos FPGAs "monotonic", VERIFICADO no relatório 08; 50 mV é DEDUÇÃO | Igual, nos quatro trilhos | REQ R-RAMP-01 |
| 10 | Tempo de rampa | Todo trilho lógico no seu nível mínimo de operação ≤ 100 ms depois de começar a subir | Datasheets dos FPGAs, VERIFICADO no relatório 08 | 10-90 % em 2-20 ms; todos os trilhos na janela ≤ 1 s após barramento válido, ≤ 2 s após CA ligada | REQ R-RAMP-01, R-RAMP-04 |
| 11 | Sobressinal na partida | Abaixo do disparo mínimo da OVP daquele trilho, e 3V3 ≤ 3,60 V (máximo recomendado do VCCIO do FPGA), 5V3 ≤ 5,5 V (máximo do 386EX) | VERIFICADO no relatório 08; combinação DEDUÇÃO | ≤ 3 % em 3V3/5V3, ≤ 5 % em 12V/24V, de 0 A ao teto, com a capacitância do R-RAMP-05 | REQ R-RAMP-02 |
| 12 | Ordem durante a rampa | Nenhuma ordem de trilhos que a referência ATX não tenha mostrado; 5V3 e 12V não abaixo de 3V3 por mais de 0,2 V | Comportamento ATX aceito pela placa, VERIFICADO no relatório 08 (guia ATX) e medido n=1 (achados) | Tempos do REQ R-SEQ-01 (os três em até 20 ms; 24V depois de 3V3/5V3 na janela) | REQ R-SEQ-01 |
| 13 | Desligamento | Nenhum estado parcial; 3V3 nunca > 5V3 + 0,3 V | DEDUÇÃO (alimentação reversa, relatório 07) | Igual, mais descarga ativa | REQ R-SEQ-03 |
| 14 | PG | Nunca alto enquanto algum trilho estiver fora da janela | DEDUÇÃO | Atraso de 200 ms (opção de 100-500 ms) depois do último trilho na janela; desativação ≤ 50 µs numa violação de janela 5 % mais larga | REQ R-PG-01, R-PG-02 |
| 15 | Ponto de disparo da OVP | 3V3 ≤ 4,0 V (máximo absoluto do VCCIO do FLEX/APEX 4,6 V, com margem); 5V3 ≤ 6,3 V (máximo absoluto do 386EX 6,5 V, com margem); 12V/24V abaixo dos limites das cargas, quando conhecidos | Limites VERIFICADOS no relatório 08; margens DEDUÇÃO | 3,70-3,90 / 5,85-6,10 / 13,8-14,4 / 27,0-28,0 V; desligamento comum, trava, LED | REQ R-PROT-01, R-PROT-02 |
| 16 | OVP frente à operação normal | Nenhum disparo em nenhum teste da seção 4 (partidas, degraus, ciclos, subtensão) | DEDUÇÃO | Igual | REQ R-PROT-02 |
| 17 | Excursão no degrau de carga | 3V3 fica entre 3,00-3,60 V; 5V3 fica ≥ 4,9 V (acima do limiar do supervisor classe L no pior caso, 4,75 V, mais ripple) | VERIFICADO no relatório 08 (janela do VCCIO; supervisor 4,50-4,75 V); margem DEDUÇÃO | 3V3 3,20-3,40, 5V3 5,10-5,40, 12V 12,0-13,0, 24V 23-25 V; de volta à janela estática ≤ 1 ms, ≤ 2 oscilações | REQ R-V-05; acomodação/oscilações DEDUÇÃO |
| 18 | Partidas repetidas | 100/100 partidas limpas do lado CC, 50/50 do lado CA, 25/25 sem carga; zero disparos de sobressinal; zero disparos de OVP/OCP | DEDUÇÃO (regra de três, relatório 14) | Igual | REQ §17 |
| 19 | Subtensão | Trilhos nunca entre "dentro da janela" e "abaixo de 10 %" por mais de 1 ms; sem oscilação; reinício só após barramento válido ≥ 200 ms | DEDUÇÃO (sem watchdog: um trilho de CPU meio morto trava a placa, relatório 08 / achados) | Igual | REQ R-ACL-02, R-ACL-03 |
| 20 | Curto-circuito | Nenhum dano; os outros trilhos não saem das janelas; nenhum fusível queimado | DEDUÇÃO | Limite de 120-140 % do teto; > 200 ms → tudo desligado; 3 novas tentativas ≥ 1 s, depois trava | REQ R-PROT-04 |
| 21 | Térmica (extrapolada para 50 °C ambiente) | Toda peça dentro da especificação | DEDUÇÃO | ≥ 15 °C de margem; elevação do cobre ≤ 20 °C; elevação do header ≤ 30 °C | REQ R-TH-01, §16; critério Molex VERIFICADO no relatório 07 |
| 22 | Eficiência | Perda coerente com o resultado térmico | DEDUÇÃO | ≥ 85 % com 50-100 % (proposta) | DEDUÇÃO |
| 23 | Header de monitoração | Derivações dentro de ±1 % de trilho / fator; nenhum pino de alimentação presente | REQ R-MON-01 | Igual | REQ R-MON-02 |

Uma placa que atende a todas as linhas de LIMITE DO SCANNER, mas falha numa linha de ALVO DE PROJETO, só pode ir para a seção 6 com uma dispensa por escrito que cite a linha e o motivo (DEDUÇÃO).

## 6. Etapa 5 - Primeira ligação ao scanner (em degraus)

Pré-condições: Etapas 1-4 completas e aprovadas nesta placa; a pinagem do chicote (REQ OD-2) medida e anotada; existem capturas de referência do scanner com a ATX (REQ OD-8), para haver com o que comparar; correntes do scanner (OD-1) medidas, se possível.

Nunca conecte ou desconecte o J18, nem nenhum conector do scanner, com energia: contatos de estanho não podem fazer ou interromper corrente, a ordem de encaixe é aleatória, e a borda oscila (VERIFICADO no relatório 07, Tin Commandments e TI SLUAAL8). Toda conexão/desconexão com o barramento desligado e os trilhos descarregados (LEDs dos trilhos apagados, multímetro < 0,3 V).

### 6.1 Degrau S0 - chicote, tudo desenergizado

1. Chicote original (carcaças VHR da ponta da fonte até o plugue do J18, o plugue do J10 da LMx e o cabo da interface) na bancada ou no lugar, mas **desconectado nas duas pontas**.
2. Continuidade pino a pino de cada posição VHR até cada posição da outra ponta; preencha a tabela do chicote (seção 8.3). Confirme as funções físicas dos pinos; o datasheet e o manual numeram os headers VH a partir de pontas opostas (VERIFICADO no relatório 01/04; REQ C-8).
3. Isolação: cada fio de trilho contra todos os outros fios e contra o chassi: aberto.
4. Compare com os nomes de trilho na serigrafia da placa nova (R-CON-02). Qualquer divergência: parar.

### 6.2 Degrau S1 - chicote energizado na placa nova, pontas do scanner livres

1. Conecte o chicote só na placa nova. As pontas distantes ficam soltas, isoladas (nenhuma carcaça encostando em outra).
2. Acrescente uma pequena carga em cada ponta distante, onde for prático (ex.: um 10 Ω 5 W de uma posição 5V3 a uma posição GND do plugue do J18), para que uma crimpagem de alta resistência apareça como queda (DEDUÇÃO).
3. Barramento ligado (fonte de bancada, limite de 2 A). Meça por trás cada posição da ponta distante com o multímetro, ponta preta numa posição GND **da mesma carcaça**: a tensão certa no pino certo, posições GND em 0 V, posições vazias em 0 V. Anote.
4. Barramento desligado; trilhos descarregados.

### 6.3 Degrau S2 - resistências de entrada do lado do scanner (desenergizado)

Como no bloco 2 do checklist de bancada: resistência de cada trilho ao GND no J18 (lado +5, +3, 5V_CAM, 12V_CAM), no J10 da LMx e no conector do cabo da interface, com o scanner desconectado de qualquer fonte. Anote e compare com leituras anteriores. Um trilho que lê perto de 0 Ω do lado do scanner: parar e investigar o scanner, não a fonte.

### 6.4 Degrau S3 - placa de interface sozinha, fora do scanner

Justificativa (DEDUÇÃO): a placa de interface é a única carga do scanner com peça de reposição disponível (uma Q1278-60015 recondicionada estava anunciada a US$ 158,50, VERIFICADO no relatório 04, https://wideimagesolutions.com/products/interface-board-for-the-hp-designjet-815mfp-5500mfp-4200-series-q1278-60015-refurbished), e ela tem seu próprio cabo de alimentação (achados: 3,3 V da fonte via J2). Ela precisa ser **retirada do J21** neste degrau: energizá-la enquanto está encaixada numa placa principal desenergizada levaria sinais para uma placa sem energia, o que pode ligar estruturas de proteção e empurrar corrente por outros pinos (VERIFICADO no relatório 07, ADI "powering ICs on and off").

1. Barramento desligado. Precauções contra ESD. Retire a placa de interface do J21, coloque-a numa superfície isolante, ligue só o cabo de alimentação dela vindo do chicote da placa nova.
2. Barramento ligado a partir da fonte de bancada, com limite de corrente de cerca de 1 A (DEDUÇÃO; a corrente real da placa é desconhecida).
3. Observe: +3.3V_D1 (3,3 V ±0,1) e R34 em cima (+5,3 V +0/-0,2) conforme o manual 3.8/3.9 (VERIFICADO no relatório 04); corrente do barramento; LED D4; nenhum aquecimento (teste com o dedo, seguro, após 1 min, depois termopar).
4. Abortar se: algum valor fora dessas janelas, limite de corrente atingido, cheiro, ou uma peça acima de 60 °C (DEDUÇÃO).
5. Barramento desligado; recoloque a placa de interface no J21 só para o Degrau S5 (o Degrau S4 roda sem ela).

Se retirar a placa de interface for considerado arriscado demais para o conector dela, pule o S3 e vá para o S4 (o REQ registra que a pinagem do cabo de 4 fios ainda é DESCONHECIDA).

### 6.5 Degrau S4 - scanner sem a placa de interface

Justificativa: com a placa de interface fora, sabe-se que o painel mostra Ready 4x (MEDIDO, achados), então há um estado esperado conhecido. A placa principal, as câmeras e a placa de lâmpada/motor são energizadas juntas: elas estão ligadas entre si por cabos de sinal, então separá-las alimentaria pelo caminho reverso a que ficasse sem energia (DEDUÇÃO a partir da mesma fonte da ADI). Não mexa nos cabos nem nas chaves das câmeras (regras do checklist de bancada).

Configuração:
- Barramento a partir da fonte de bancada (classe 300 W), limite de corrente na corrente de barramento esperada do scanner + 50 % (pelo OD-1, se conhecido; caso contrário, 5 A em 24 V ou 10 A em 12 V, DEDUÇÃO).
- Osciloscópio do lado do scanner: CH1 5V_CAM, CH2 +3, CH3 +5, CH4 CPU RESET (pino 110, ativo em alto, medido numa via ou peça passiva, nunca no próprio pino; checklist de bancada). Disparo único no 5V_CAM subindo.
- ESP32 no header de monitoração da placa nova; se o ponto de console (candidato J12, 115200 8N1) for conhecido, a entrada de escuta dele no GPIO16 para registrar as mensagens de boot (recurso do sketch; localização do console conforme achados/atualizações).
- Multímetro pronto para os pontos de teste da SUC: 5V_CAM (5,3 V +0/-0,2), +3 (3,3 V ±0,1), +5 (5,1 V +0,1/-0,2), 12V_CAM, APEX_SUP (1,8 V ±0,1) (VERIFICADO no relatório 04 / achados).

Execução:
1. Barramento ligado. Observe a corrente da fonte de bancada durante o primeiro segundo, a captura do osciloscópio, o painel, o console.
2. Em até 10 s: leia todos os pontos de teste da SUC e o ponto da placa da câmera (C46/C918 ≥ 5,1 V) (VERIFICADO no relatório 04).
3. Deixe ligado 5 minutos; confira as temperaturas da placa nova e das carcaças do J18/J10 (termopar).
4. Barramento desligado; 2 minutos; repita 5 vezes. Compare cada captura com as capturas de referência da ATX (OD-8).

### 6.6 Degrau S5 - scanner completo

1. Barramento desligado; recoloque a placa de interface; reconecte.
2. Fonte de bancada como barramento por 5 partidas, depois a unidade CA-CC certificada para o restante.
3. Estado esperado: a linha de base atual do scanner (Ready ou Wait 2x, código da classe câmera, ver achados); não se espera que a fonte corrija sozinha os defeitos de câmera ou de FireWire (REQ §17 item 4).
4. Série de partidas a frio: pelo menos 30 partidas, com a unidade desligada ≥ 10 minutos entre partidas (REQ §17 item 2), osciloscópio em 5V_CAM, +3, +5, RESET em cada uma; aprovação = 30 de 30.
5. Depois, 1 h em repouso e um scan (se o scanner permitir), lendo os trilhos na SUC e na placa da câmera durante o scan.

### 6.7 Critérios de aborto (qualquer degrau, agir na hora: barramento desligado pela chave dele, nunca puxando o J18)

| Observação | Ação |
|---|---|
| Fonte de bancada em limite de corrente, ou corrente do barramento > esperado + 50 % | Desligar; voltar ao S2 e à seção 4.10 |
| Algum trilho na SUC fora da janela do manual por mais tempo que a rampa | Desligar; comparar com as leituras do S1 (queda no chicote?) |
| Alguma rampa de trilho não monotônica ou com ordem diferente da referência ATX | Desligar; analisar a captura antes de outra partida |
| RESET liberado antes de +5 e +3 estarem na janela, ou mais de uma borda de RESET | Desligar; esta é a classe do defeito original; analisar |
| LED FAULT da placa nova, evento de OVP ou de OCP | Desligar; não liberar e tentar de novo antes de conhecer a causa |
| Código de painel nunca visto antes (ex.: Ready 1x = erro da SUC) ou console parando num passo anterior ao da linha de base ATX | Desligar; comparar os registros do console |
| Cheiro, fumaça, estalo, alguma peça > 60 °C do lado do scanner, carcaça de conector > 30 °C acima do ambiente | Desligar; inspecionar |
| PG da placa nova baixo enquanto o scanner funciona | Desligar; os trilhos estavam fora da janela |

## 7. Segurança

1. **Rede elétrica só dentro da unidade certificada.** A unidade CA-CC é ligada exatamente conforme o manual de instalação dela, com o terminal PE/FG no chassi do scanner (REQ R-SAFE-02, R-SAFE-04), cabo de rede com alívio de tensão mecânica, tampas instaladas. A placa sob medida é só SELV (REQ R-SAFE-01). Nos modelos com LME, o caminho da rede até a fonte passa pelo J1 da placa de lâmpada (REQ R-CON-06): trate essa área como energizada.
2. **Nunca meça o lado CA.** Nenhuma ponta de prova, ponta de multímetro ou garra na entrada da unidade CA-CC, nos dissipadores do primário dela, ou na área de rede/±200 V da placa de lâmpada. Nenhum passo do plano precisa disso (REQ R-SAFE-03).
3. **Gabinete e descarga.** Unidades CA-CC abertas mantêm o capacitor de entrada carregado depois de desconectadas; espere pelo menos 5 minutos antes de manuseá-la (regra do checklist de bancada), e manuseie só pelo lado CC.
4. **Variac não é isolamento.** Um autotransformador compartilha um enrolamento entre entrada e saída, então a saída continua referenciada à rede (DEDUÇÃO, conhecimento padrão). Use-o só para alimentar a unidade certificada, nunca para "isolar" algo para medir.
5. **Nunca flutue o osciloscópio.** Flutuar um osciloscópio referenciado ao terra cortando o terra dele ou por um transformador isolador põe o chassi dele na tensão medida; a Tektronix diz que isso é inseguro e nunca deve ser feito (VERIFICADO, https://download.tek.com/document/3AW_19134_2_MR_Letter.pdf). Todas as medições deste plano são em nós SELV referenciados ao GND da placa, então o osciloscópio fica aterrado.
6. **Laços de terra.** Dois caminhos de terra separados unidos em dois pontos formam um laço que capta campos magnéticos variáveis (VERIFICADO, mesma nota da Tektronix). Na prática (DEDUÇÃO): todos os terras das pontas no mesmo nó GND (o negativo do capacitor de saída ou os pontos GND do R-TP-01); nunca prenda o terra de uma ponta num nó que não seja GND (com um osciloscópio aterrado, isso curto-circuita o nó à terra através do osciloscópio); as saídas de fontes de bancada costumam ser flutuantes, mas confira se o negativo CC da unidade CA-CC está ligado à terra (o REQ R-SAFE-05 diz que a placa não pode ligar o GND ao chassi; o scanner pode); notebook na bateria durante o trabalho com ripple; o USB do ESP32 é outro caminho para a terra.
7. **Osciloscópios a bateria ou com canais isolados** podem medir nós flutuantes dentro da categoria especificada, mas mesmo assim nunca no lado da rede deste plano (DEDUÇÃO).
8. **Calor e corrente.** As chapas de resistores chegam a temperaturas que queimam; mantenha-as numa bandeja metálica longe de cabos e papel; nunca deixe um aquecimento prolongado ou uma série de ciclos sem supervisão (o relatório 14 dá a mesma regra para as cargas de teste dele). 10 A em baixa tensão não dão choque, mas um fio em curto ou um anel pode queimar: retire anéis e relógios.
9. **Fusíveis** na linha do barramento em todas as etapas (1 A na primeira energização, 3 A com carga parcial, depois o valor de fusível do projeto).

## 8. Checklist para imprimir e modelos de resultados

### 8.1 Checklist

```
SÉRIE DA PLACA: ________  DATA: ________  AMBIENTE: ____ °C  BARRAMENTO: 12 / 24 V  OPERADOR: ________

ETAPA 1 - RECEBIMENTO (sem energia)
[ ] 1.1 Relatório de montagem e BOM comparados, posições DNP vazias, fotos feitas
[ ] 1.2 Inspeção com lupa: pontes, peças em pé, trincas, soldas frias, resíduos
[ ] 1.3 Polaridade: eletrolíticos, tântalos (faixa = +), TVS, Schottky, LEDs, pino 1 dos CIs
[ ] 1.4 Marcações dos divisores de FB e OVP lidas; pontos de ajuste e disparos calculados casam com o projeto
[ ] 1.5 Orientação dos headers de saída e serigrafia casam com a pinagem medida do chicote
[ ] 1.6 Tabela de resistências preenchida (barramento, 4 trilhos, trilho a trilho, GND-chassi aberto)
[ ] 1.7 Jumpers de opção anotados (sequenciamento, atraso do PG, forma do RESET_HOLD, sensoriamento)

ETAPA 2 - PRIMEIRA ENERGIZAÇÃO, SEM CARGA
[ ] 2.1 Fonte de bancada com limite de 100 mA, fusível de 1 A; rampa lenta; corrente sem carga = ____ mA
    (ou unidade CA-CC + fusível de 1 A + lâmpada no + do barramento; lâmpada apagada)
[ ] 2.2 Trilhos no header dentro das janelas estáticas; LEDs e PG corretos; derivações de monitoração OK
[ ] 2.3 Osciloscópio: subida 2-20 ms, monotônica, ordem, sobressinal, atraso do PG, desligamento
[ ] 2.4 Bloqueio de reinício (desligado 0,3 s: sem reinício até <10 % e 1 s)
[ ] 2.5 OVP Método 1 em 3V3 / 5V3 / 12V / 24V: disparos ____ / ____ / ____ / ____ V
[ ] 2.6 OVP Método 2 (deslocamento do ajuste) por trilho; cadeia: tudo desligado, PG baixo, FAULT, crowbar
[ ] 2.7 Cada LED de falha provocado e liberado conforme documentado
[ ] 2.8 Sketch do ESP32 ampliado (4 trilhos, PG, FAULT, relé, CSV por ciclo) e testado

ETAPA 3 - CARGA
[ ] 3.1 10/50/100 % por trilho, depois todos a 50 %, todos a 100 %, nos dois limites do barramento
[ ] 3.2 Regulação cruzada, incl. 0 A num trilho com os outros a 100 %
[ ] 3.3 Eficiência a 10/50/100 %, nos dois limites do barramento
[ ] 3.4 Aquecimento prolongado ____ h; regime permanente atingido; extrapolado para 50 °C
[ ] 3.5 Ripple, método Mean Well, cada trilho a 10 % e 100 %, nos dois limites do barramento
[ ] 3.6 Ripple nos capacitores da placa; conferência de captação; componente da frequência da rede
[ ] 3.7 Degrau de carga por trilho, as duas bordas, os dois limites do barramento, com carga capacitiva
[ ] 3.8 Partida sem carga (10), carga total (10), carga total + capacitância (10), pré-polarização
[ ] 3.9 Partidas pelo lado CA: 5 com carga total, 5 sem carga (tomada inteligente)
[ ] 3.10 Ciclos: CC 100 ___ falhas, CA 50 ___ falhas, sem carga 25 ___ falhas; osciloscópio armado: ___ eventos
[ ] 3.11 Subtensão CC: rampas de descida/subida, paradas, interrupções de 1-500 ms; (variac opcional)
[ ] 3.12 Curto por trilho: 1 s / 10 s / 60 s, partida em curto, novas tentativas e depois trava

ETAPA 4 - VEREDITO
[ ] 4.1 Todas as linhas de LIMITE DO SCANNER aprovadas
[ ] 4.2 Linhas de ALVO DE PROJETO aprovadas, ou dispensa por escrito: ______________________

ETAPA 5 - SCANNER (nunca conectar com energia)
[ ] S0 Tabela de continuidade e isolação do chicote completa; casa com a serigrafia
[ ] S1 Chicote energizado na placa, pontas distantes livres: tensão certa no pino certo
[ ] S2 Resistências do lado do scanner anotadas, sem curto
[ ] S3 Placa de interface sozinha (retirada do J21): +3.3V_D1 ____ V, R34 ____ V
[ ] S4 Scanner sem a placa de interface: Ready 4x esperado; pontos da SUC na janela; 5 partidas
[ ] S5 Scanner completo: 30/30 partidas a frio; 1 h em repouso; scan; trilhos na SUC e na câmera
```

### 8.2 Modelo da tabela de resultados

| ID do teste | Condição (V do barramento, cargas por trilho, ambiente) | Grandeza | Medido | Limite (scanner / projeto) | Passa/Falha | Arquivo de captura ou registro | Notas |
|---|---|---|---|---|---|---|---|
| 1.6-3V3 | desenergizada | R ao GND | | esperado ____ | | | |
| 2.2-5V3 | 24 V, 0 A | CC no header | | 5,20-5,30 / 5,22-5,30 V | | | |
| 2.3-ramp | 24 V, 0 A | 3V3 10-90 %, recuo, sobressinal | | ≤100 ms, ≤50 mV / 2-20 ms, ≤3 % | | S2-01.png | |
| 2.5-OVP-3V3 | Método 1 | disparo (equiv. no trilho) | | ≤4,0 / 3,70-3,90 V | | | |
| 3.5-rip-5V3-100 | 24 V, 10 A | Vpp, Mean Well | | ≤100 / ≤30 mVpp | | | |
| 3.7-step-3V3 | 2,5→7,5 A | afundamento / sobressinal / acomodação | | 3,00-3,60 V / 3,20-3,40 V, ≤1 ms | | | |
| 3.10-DC | 100 ciclos | falhas / eventos de sobressinal | | 0 / 0 | | cycles_dc.csv | |
| ... | | | | | | | |

### 8.3 Modelo da tabela do chicote (Degrau S0/S1)

| Pino do header da placa (nome na serigrafia) | Cor do fio | Carcaça e posição na outra ponta | Continuidade (Ω) | Isolação para outros fios / chassi | Tensão na outra ponta energizada (S1) | OK |
|---|---|---|---|---|---|---|
| CN2-? (5V3) | | J18-? | | | | |
| CN2-? (12V) | | J18-? / J10-5 | | | | |
| CN2-? (24V) | | J10-6 | | | | |
| CN3-? (3V3) | | J18-? / cabo da interface-? | | | | |
| CN3-? (GND) | | | | | | |

### 8.4 Modelo do registro térmico

| Tempo (min) | Ambiente | Indutor 3V3 | Indutor 5V3 | Chave/CI 3V3 | Chave/CI 5V3 | Conv. 12V | Capacitor mais quente | Elemento de entrada do barramento | Pinos do header | 3V3 | 5V3 | 12V | 24V | I do barramento |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | | | | | | | | | | | | | | |
| 10 | | | | | | | | | | | | | | |

## 9. Fontes lidas para este plano

Locais: `research/psu/07`, `08`, `14`; `docs/en/hp815mfp-bench-checklist.md`; `docs/en/hp815mfp-findings.md`; `research/psu/README.md`, `01`, `04`, `09` (trechos); `tools/esp32-monitor/scanner_monitor.ino`; `design/psu-v2/01-requirements.md`.

Web, lidas em 5 dez. 2026: ADI "Line and Load Transient Testing for Power Supplies"; TI AN-1733 (SNOA507) "Load Transient Testing Simplified"; Tektronix "Fundamentals of Floating Measurements and Isolated Input Oscilloscopes"; artigo da Calex sobre emissividade; páginas de produto da Soldafria (1 Ω 50 W) e do Mercado Livre (DL24); TMG Eletrônica, 1 Ω 50 W em alumínio (R$ 195,00, https://www.tmgeletronica.com.br/resistor/resistor-de-aluminio-50w/resistor-de-aluminio-1r-50watts-5-gold-dourado-resistors-aluminium-2-terminais; não escolhido, só preço); anúncios em resultados de busca da Amazon BR para os outros itens (só título, preço e texto de entrega, páginas de produto não abertas).

Não verificado / lacunas: especificações das cargas eletrônicas baratas além dos títulos (tensão mínima na corrente total, comportamento em transiente); se a tomada inteligente escolhida aceita programações de ciclo repetitivo; o modelo da unidade CA-CC e sua sustentação, limite de carga capacitiva e aterramento do negativo CC (ainda não escolhida); o esquemático da placa (todos os valores "esperados" das seções 2 e 3 precisam ser preenchidos a partir dele); uma fonte primária afirmando que um variac não dá isolamento foi vista só em trechos de busca e, por isso, aparece como DEDUÇÃO.
