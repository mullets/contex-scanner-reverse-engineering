# FireWire do scanner: estudo do chip TI TSB43AA82 e plano de medição

Data: 7/dez/2026, noite. Complementa a [revisão de alimentação e FireWire](hp815mfp-firewire-alimentacao-2026-12-07.md), que tem as fontes T1–T7. Aqui o foco é o chip: que partes dele já se provaram vivas, que partes faltam provar, e onde medir.

## 1. O chip em blocos

O TSB43AA82 ("iSphynx II") junta num só CI:
- **PHY de 2 portas** (camada física 1394: arbitragem, self-ID, transmissão diferencial nos pares TPA/TPB);
- **link** (monta e recebe pacotes, responde sozinho às leituras da Config ROM);
- **agente SBP-2 em hardware** (Management Agent, busca de ORB, filas) que avisa a CPU do scanner por interrupção (XINT);
- interface de microcontrolador para a CPU 386EX da placa principal.

## 2. Alimentação e sinais analógicos (fatos de documentação)

| Item | Valor | Fonte |
|---|---|---|
| Alimentação | 3,3 V única; faixa de operação 3,0–3,6 V | T1 §14.2 |
| Núcleo 1,8 V (pinos PWTST) | Gerado por regulador interno quando /EN fica em nível baixo; com /EN alto, precisa de 1,8 V externo | T2 |
| Sequência | O 1,8 V nunca pode passar o 3,3 V | T2 |
| Analógico do PHY | Pinos AVD/AGN separados; PLL com VDPLL/VSPLL próprios | T1, T2 |
| TPBIAS | 1,86 V nominal (1,665–2,015 V na condição especificada) | T1 §14.3.1 |
| Resistor R0–R1 | 6,34 kΩ ±1 % (define a corrente dos transmissores) | T1 |
| Cristal | 24,576 MHz, fundamental, paralelo; 1394 exige ±100 ppm | T1, T2 |
| CPS | Entrada de "cable power status" por diodo de sinal | T2 |
| Terminação de cada par (projeto de referência) | 56 Ω + 56 Ω; 5,1 kΩ com 220 pF no TPB; 1 µF no TPBIAS | T2 (valores do exemplo da TI, não da Contex) |
| Porta não usada | TPA, TPB e TPBIAS deixados abertos | T2 |

Pinos no encapsulamento PGE de 144 terminais (T1). **Conferir na IMDB se o IC6 tem 144 terminais antes de usar esta tabela.**

| Sinal | Pino PGE |
|---|---|
| TPA1P/N, TPB1P/N, TPBIAS1 | 96/95, 92/91, 97 |
| TPA2P/N, TPB2P/N, TPBIAS2 | 107/106, 103/102, 108 |
| R0 / R1 | 99 / 100 |
| XI / XO | 115 / 116 |
| FILTER0 / FILTER1 | 111 / 112 |
| VDPLL / VSPLL | 113 / 114 |
| AVD1–5 / AGN1–5 | 89, 94, 101, 105, 110 / 90, 93, 98, 104, 109 |
| VDD3V (3,3 V) | 10, 24, 33, 38, 52, 66, 70, 79, 128, 144 |
| PWTST (1,8 V) | 15, 31, 47, 63, 80, 87, 118, 126, 141 |
| /EN | 32 |
| CPS | 142 |
| XRESETP / XRESETL | 86 / 85 |
| XINT (interrupção para a CPU) | 54 |

## 3. O que os nossos testes já provaram no chip (IMDB do Rafael, 7/dez)

| Bloco | Evidência | Conclusão |
|---|---|---|
| Barramento da CPU com o chip | Firmware lê "hfi chip ID", grava e relê a Config ROM igual | Funciona |
| Interrupção XINT até a CPU | Cada troca de cabo gera "pfi1 bus reset" no console | Funciona |
| PHY: arbitragem e self-ID | "node ID 0h of 2 nodes, error code 0h"; "1 nodes" com o cabo fora | Funciona |
| Link: respostas de leitura | O Windows leu a Config ROM inteira (nome, IDs, tipo de dispositivo) | Funciona para leituras curtas |
| Agente SBP-2 | MAgtVld = 1, MAgtBsy = 0, Bsy0 = 0; nenhum login aceito; 0 erros nos contadores | Pronto, mas **nunca recebeu** um login |
| Escrita do host no chip | Não observada em nenhum momento | **Não provada** |

Leitura honesta: o chip não parece morto. O que falta provar é a parte "o computador escreve no scanner". Como já registrado na revisão, um snapshot de registrador não prova que nenhuma escrita chegou, porque o firmware limpa interrupções. Por isso o teste decisivo é **olhar do lado do computador** (seção 5).

## 4. Medições no chip (multímetro, scanner ligado, IMDB parafusada)

Ponta preta sempre no GND_T1. Medir nos capacitores de desacoplamento ou em vias, **nunca escorregar a ponta entre pernas do CI** (um curto entre pinos vizinhos pode matar o chip).

| # | Onde | Esperado | O que indica se falhar |
|---|---|---|---|
| M1 | +3,3V_A1 e mais 2 capacitores de 3,3 V em lados diferentes do IC6 | 3,20–3,40 V, iguais entre si (diferença < 30 mV) | Diferença entre pontos = trilha ou via ruim |
| M2 | Capacitor do 1,8 V (PWTST) perto do IC6 | ~1,8 V | Sem 1,8 V o núcleo não roda; 1,8 V baixo = regulador interno fraco |
| M3 | /EN (pino 32 se PGE) | Nível baixo (regulador interno) ou alto | Diz se o 1,8 V vem de dentro ou de fora do chip |
| M4 | TPBIAS da porta usada, **com o cabo ligado ao computador** | 1,67–2,02 V | Fora disso = PHY daquela porta danificado ou terminação ruim |
| M5 | TPBIAS da outra porta, com o cabo nela | Igual ao M4 | Se uma porta der certo e a outra não: dano numa porta só |
| M6 | CPS | Anotar o valor (depende do resistor externo) | Comparar com a outra IMDB |

Com tudo **desligado** (sem cabo FireWire, sem energia), comparar as duas IMDBs:

| # | Onde | Como | O que indica |
|---|---|---|---|
| D1 | R0–R1 (resistor perto do IC6) | Resistência | ~6,34 kΩ; valor muito diferente muda a força do transmissor |
| D2 | TPA+, TPA−, TPB+, TPB− de cada porta até o GND | Resistência, nas duas placas | Valores iguais entre placas e entre portas são bom sinal; um pino muito diferente aponta dano por descarga (ESD/late-Vg, T4) |
| D3 | Malha do conector FireWire até o chassi | Continuidade | Confere o aterramento que corrigimos |

Não usar o DSO152 no cristal nem nos pares TPA/TPB (a ponta altera o circuito e o instrumento não tem banda; ver revisão §5).

## 5. Teste decisivo: ver a tentativa de login pelo computador

O Windows só diz "C0000185". Um Linux com FireWire mostra o que acontece em cada transação do login (`firewire_sbp2` imprime "login failed", "timed out", "ack" e o código de resposta). O roteiro de captura está na revisão, §5 etapa D.

Opção mais simples com o que temos: **o iMac (FireWire Agere)** com um Linux "live" em DVD, iniciado em modo BIOS pelo Boot Camp (o iMac de 2006 pode não iniciar Linux de pendrive). Precisa: gravar uma ISO de Debian/Ubuntu live em DVD, iniciar segurando Option, e rodar a captura enquanto o console J12 grava (sci=3 continua ligado).

| Resultado no Linux | Próximo passo |
|---|---|
| Login falha com erro de transação (ack/rcode) | Problema na escrita host → chip: PHY/link, cabo, alimentação, porta |
| Login chega e o scanner responde erro SBP-2 | O chip recebe; o problema está no firmware/estado do scanner |
| Login funciona no Linux | O problema é do lado do Windows (por exemplo, a ROM com CRC errado) |

## 6. Ordem proposta

1. M1–M6 e D1–D3 (multímetro, 30 min, sem risco se a ponta não escorregar).
2. Linux no iMac + console J12 gravando: uma tentativa de login.
3. Só depois decidir entre fonte (comparação A–B–A da revisão), placa ou firmware.
