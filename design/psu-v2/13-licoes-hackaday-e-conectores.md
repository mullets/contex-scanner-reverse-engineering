# 13 · Lições dos projetos de fonte do Hackaday e conectores provisórios (5/dez/2026)

## Projetos revistos

| Projeto | O que fizeram | O que aproveitamos |
|---|---|---|
| [A modern PSU for my Apple IIe](https://hackaday.io/project/205643) | Fonte externa de 12 V certificada + placa conversora estilo Pico ATX + placa adaptadora própria (baseada no trabalho do DekuNukem, licença MIT). O autor refez a placa em KiCad porque achou trilhas finas para a corrente (calcula 4 mm em 1 oz para 8 A com 15 °C de elevação), uma chave de alta corrente usada para sinal fraco e um regulador linear 7905 sem dissipador (3,5 W com 0,5 A). Acrescentou um LED por trilho. | Mesma arquitetura do nosso psu-v2: a parte de rede fica numa fonte certificada pronta e a nossa placa só trabalha em baixa tensão. Dimensionar trilhas e cobre pela corrente (já previsto: 2 oz nas camadas externas). Chave de liga/enable de sinal, não de potência. Nada de regulador linear em trilho com carga. Um LED por saída, visível. |
| [Commodore 1541 PSU replacement](https://hackaday.io/project/25768) | Trocou a fonte linear por uma Mean Well de duas saídas (uma cópia barata da D-50A). Testou com carga falsa e multímetro antes de ligar no drive. Reaproveitou o conector original P1. | Testar sempre com carga falsa antes de ligar no scanner (portão 1 e plano 09). Reaproveitar o chicote quando possível. Atenção: cópia de Mean Well não é Mean Well; comprar só na Mean Well Brasil ou em distribuidor oficial. |
| [ATX Power Supply Conversion for Bench Usage](https://hackaday.io/project/1168) | Escolheu a fonte pela existência de manual com a carga mínima de cada saída; usou resistor de potência como carga mínima; fez um adaptador externo em vez de modificar a fonte. | Confirma o portão 1 (carga mínima). Adaptador em vez de mexer na fonte: a fonte certificada continua trocável. |
| [ATX Power Supply Tester](https://hackaday.io/project/174062) | Mede as cinco saídas ao mesmo tempo, com entradas do ADC protegidas contra sobretensão e pontos de teste na placa. | Conector de monitoração com divisor protegido (R-MON) e ponto de teste com GND ao lado em cada trilho (R-TP-01). |
| [Dynamic Electronic Load](https://hackaday.io/project/195380) | Carga eletrônica de até 10 A em baixa tensão, baseada no projeto do Dominik. | Para os testes de bancada da placa nova; para o scanner, resistores de potência bastam. |
| [Fixing a Philips PE1509](https://hackaday.io/project/159250) | Conserto de fonte de bancada sem esquema. | Método de documentação; nada específico para o projeto. |

## Conectores provisórios ("plugues comuns por enquanto")

Escolha: família **Molex Mini-Fit Jr. (4,2 mm)**, a mesma das fontes ATX de PC. É vendida em qualquer loja de eletrônica no Brasil, usa um terminal só para todos os conectores, aguenta até 9 A por contato (conforme o terminal) e já é o conector do lado do scanner no J18. O Rafael faz o chicote.

| Ref. | Destino | Conector na placa | Vias | Observação |
|---|---|---|---|---|
| J1 | Entrada de 24 V (da Mean Well) | Mini-Fit Jr. 2×2 (estilo ATX12V 4 pinos) | 2× +24 V, 2× GND | 2 contatos por polo para dividir a corrente do barramento |
| J2 | J18 da placa principal (SUC) | Mini-Fit Jr. 2×4 | a definir pela pinagem medida do J18 (OD-2) | Chicote reto, mesmo conector dos dois lados |
| J3 | Placa da lâmpada/motor (LMx J10) | Mini-Fit Jr. 2×3 (estilo PCIe 6 pinos) | +5,3 V, +12 V, +24 V e GND | Pinagem do J10 da LME pelo manual: 4 = +5,3 V, 5 = +12 V, 6 = +24 V |
| J4 | Placa de interface FireWire (cabo de 4 fios) | Mini-Fit Jr. 2×2 | +3,3 V, +5,3 V, 2× GND | Pinagem do cabo original ainda a medir |
| J5 | Reserva | Mini-Fit Jr. 2×2 | +12 V, +5,3 V, 2× GND | Para ventilador ou para o Hawk-Eye |
| J6 | Monitoração (ESP32 ou multímetro) | Barra de pinos 2,54 mm, 1×6 | 3,3 V/2, 5,3 V/3,2, 12 V/8, 24 V/16, 2× GND | Divisores protegidos (R-MON-02) |
| J7 | Sensor remoto do 5,3 V | Barra 2,54 mm, 1×2 | sense+ / sense− | Ligado no J18 pelo chicote |

Pinagem de cada conector só vira definitiva depois da medição do chicote original (OD-2). Até lá, nenhum chicote novo deve ser ligado ao scanner.
