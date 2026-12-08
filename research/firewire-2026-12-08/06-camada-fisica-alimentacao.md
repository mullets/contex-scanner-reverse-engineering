# 06 — Camada física e alimentação: ruído ou queda da fonte explicariam *este* padrão de falha?

Escrito na noite de 7→8/dez/2026. **Pesquisa documental e plano de medição; nenhuma medição nova foi feita.** Complementa o [estudo do chip](../../docs/pt-BR/firewire-ti-estudo-chip.md) (M1–M6, D1–D3) e a [revisão de alimentação](../../docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). Nada aqui pede mudança em hardware, firmware ou flash.

Rótulos: **[fato, fonte]** = lido em documento, log ou código; **[medido]** = instrumento, registro do projeto; **[dedução]** = raciocínio meu, a conferir; **[não verificado]** = plausível, sem fonte lida.

---

## Resumo (10 linhas)

1. Ruído ou queda de alimentação **aleatórios** não produzem "ROM sempre lida, login sempre falha, em todo PC". A leitura da ROM troca **mais bits** que o login (≈1,4 kB contra ≈0,2 kB). Uma taxa de erro que deixa a ROM passar quase sempre derrubaria o login em menos de ~2 % das tentativas (§3).
2. Queda de tensão (brownout) produziria bus resets, nó sumindo (2→1→2), a ROM precisando ser regravada pelo firmware e "pfi1 bus reset" fora das trocas de cabo. Nada disso aparece nos logs (§4).
3. O **tamanho** dos pacotes não separa nada aqui. Todos têm 16 a 56 bytes. A tolerância de ±100 ppm do cristal e o FIFO do PHY são dimensionados para pacotes de 512 a 2048 bytes de carga útil. Um cristal só quebraria o pacote de 56 bytes sem quebrar o de 20 se estivesse ~0,5–1 % fora (5.000–10.000 ppm), não "um pouco fora da tolerância" (§5).
4. O eixo físico que **poderia** separar ROM de login é a **velocidade**. O Windows 2000/XP lê a ROM com leituras de quadlet em **S100**. O login sai na velocidade que o driver escolher, talvez S400. Em S400 o bit dura 2,54 ns, contra 10,17 ns em S100. O mesmo jitter absoluto, vindo de PLL ruidoso, de desacoplamento ruim ou de terminação errada, pesa 4 vezes mais. A sinalização de velocidade depende do TPBIAS (limiar de 314–396 mV para S400) (§6).
5. Por isso a pergunta útil não é "a fonte tem ripple?", e sim **"o scanner recebe e responde em S400?"**. O Linux responde de graça: ele lê a ROM em S100 e depois **testa** S400 e S200 com uma leitura. A linha `created device fwN: GUID …, S400` (ou S200/S100) mede a margem física (§7).
6. **Teste mais decisivo:** Linux live no iMac, `dmesg -wT` gravando. Anotar a velocidade da linha "created device" e a mensagem do login. **S400 + "ORB reply timed out, rcode 0x00"** praticamente absolve a camada física e a alimentação. **S100/S200** com uma porta S400, ou **"management write failed, rcode 0x14/0x10/0x05"**, aponta para PHY, terminação, alimentação ou PLL. Aí a comparação A–B–A de fonte vira prioridade (§7, §10).
7. O DSO152 (1 canal, 200 kHz, 2,5 MS/s, mínimo 10 mV/div **só em 1x**) mede DC, a ondulação lenta de ~130 mV vista no multímetro, o ripple de 120 Hz e o fundamental de 134 kHz da PPQ, um pouco atenuado. Ele **não** vê picos de comutação, jitter, cristal nem pares TPA/TPB. Tela limpa não prova trilho limpo (§8).
8. Pontos na IMDB, em ordem de valor: TPBIAS da porta usada (duas situações: cabo fora ≈ VDD−0,2 V; cabo ligado 1,665–2,015 V), +3,3V_A1, desacoplamento do VDPLL (pino 113), R34 e +5,0V_D1, terminações (desligado: ≈110 Ω entre TPA+ e TPA−; ≈56 Ω de cada TPA até o TPBIAS) e R0–R1 (6,34 kΩ). Detalhes no §9.
9. Brasil: sem fio terra na tomada, o chassi de cada fonte chaveada pode flutuar em dezenas de volts CA. Medir a tensão CA chassi-scanner × chassi-PC **com o cabo FireWire fora**. Isso protege as portas e entra no cenário "dano anterior" (§9, P11).
10. Tabela final (§10): cada medição, o que confirma e o que descarta.

---

## 1. O padrão que qualquer explicação precisa reproduzir

| Observação | Rótulo e fonte |
|---|---|
| Self-ID com 2 nós, "error code 0h"; "1 nodes" com cabo fora | [fato, log do console, estudo do chip §3] |
| A Config ROM é lida inteira pelo Windows (nome, IDs, tipo) em três hosts: VIA VT6306/Win2000, Agere FW323/XP e, antes, outros | [fato/relato, estado-atual §2; inventário] |
| O login nunca é aceito. "Login node ID: 3Fh", AgntWr = 0, contadores do scanner zerados. Windows: Código 10, sbp2port, C0000185 | [fato, log 16h36–17h18; relato do evento] |
| Sem bus resets espontâneos registrados. "pfi1 bus reset" só aparece na troca de cabo (e no temporizador de ~20 s do firmware, segundo a análise anterior) | [fato, logs; links/03] |
| Mesmo sintoma com as **duas** IMDBs na mesma placa principal e na mesma fonte | [fato, j21-conector-firewire] |
| Fonte PPQ-1003D recapeada com partida difícil. Na IMDB, 3,17–3,35 V e 5,17–5,32 V (multímetro); GND_T1 a 20–70 mV do chassi antes de parafusar | [medido, registro de testes 17h05; inventário] |
| No scanner do Vagner, partida ruim e FireWire funcionando conviviam | [relato, Rafael 21h40] |
| Bus info block lido: `0420EBE1 "1394" 00FF2000`. Ou seja, max_rec = 2 (carga útil máxima de 2^(2+1) = 8 bytes por escrita), max_ROM = 0 (só leituras de quadlet) e **link_spd = 0 (S100)** | [fato, registro de testes l.259; decodificação: dedução pelos campos da IEEE 1394a] |

O último item importa adiante. O scanner anuncia o link como S100, mas o PHY do TSB43AA82 é S400 [fato, T1]. Cada host decide se respeita esse campo (§6–7).

---

## 2. O que cada fase pede do PHY: tamanhos reais dos pacotes

Os tamanhos abaixo são deduzidos dos formatos de pacote assíncrono da IEEE 1394: cabeçalho, CRC de cabeçalho e, nos pacotes de bloco, carga útil mais CRC de dados. As estruturas de login vêm do driver Linux [fato, `drivers/firewire/sbp2.c`: ORB de gerenciamento = senha 8 + resposta 8 + misc 4 + length 4 + status_fifo 8 = **32 bytes**; resposta de login pedida = 16 bytes; escrita do ponteiro de ORB = **bloco de 8 bytes**].

| Fase | Quem transmite | Pacote | Bytes no fio (sem prefixo/ack) | Recurso exercitado |
|---|---|---|---|---|
| Leitura da ROM (Win2000/XP) | host → scanner | pedido de leitura de quadlet | 16 | só cabeçalho + CRC de cabeçalho |
| | scanner → host | resposta de quadlet | 20 | resposta automática do link TI |
| | (repetido ~30–40×, várias vezes por sessão) | | ≈1.100–1.500 por leitura completa | |
| Login, passo 1 | host → scanner | **escrita de bloco** de 8 bytes no MANAGEMENT_AGENT | 32 | caminho de **dados** do pacote + **CRC de dados** |
| Login, passo 2 | scanner → host | pedido de leitura de bloco (busca do ORB de 32 bytes) | 20 | scanner como **requisitante** |
| | host → scanner | resposta de bloco com 32 bytes | 56 | maior pacote recebido no login |
| Login, passo 3 | scanner → host | escrita da resposta de login (12–16 bytes) | 36–40 | requisitante, bloco |
| Login, passo 4 | scanner → host | escrita do status (≥ 8 bytes) no status_FIFO | ≥ 32 | idem |

[dedução] O que o login exige e a leitura da ROM **não** exigiu:
- receber um pacote **com bloco de dados** e CRC de dados (a ROM só usa pacotes de cabeçalho);
- o scanner agir como **requisitante** (a ROM só pede respostas);
- possivelmente outra **velocidade** (§6);
- interrupção para a CPU e o firmware tratando o login.

Só o terceiro item é "camada física". Os outros são lógica do link ou do firmware: a alimentação não escolhe entre pacote de cabeçalho e pacote de bloco.

---

## 3. Ruído aleatório: o modelo de taxa de erro de bit descarta o padrão

[dedução, cálculo] Com taxa de erro de bit *p* independente (ruído branco somado ao sinal, jitter aleatório), a chance de um pacote de *N* bits falhar é ≈ *N·p*.

- Uma leitura completa da ROM: ≈ 1.300 bytes ≈ 10.400 bits, nas duas direções.
- Um login completo: 32 + 20 + 56 + 36 + 32 ≈ 176 bytes ≈ 1.400 bits.

Se a ROM passa em ≥ 90 % das leituras, então e^(−10.400·p) ≥ 0,9, ou seja, *p* ≤ 1,0 × 10⁻⁵. Com esse *p*, um login falha com probabilidade ≤ 1 − e^(−1.400·p) ≈ **1,4 %**. O Windows repete a tentativa e o Linux tenta 5 vezes [fato, sbp2.c: "failed to login to LUN" depois das tentativas]. Então **falha em 100 % das vezes, em todos os PCs, é incompatível com ruído aleatório**. Para o login falhar sempre, seria preciso *p* ≳ 3 × 10⁻³, e aí a ROM nunca seria lida.

Assinatura esperada de ruído aleatório, e que não vemos:
- leituras de ROM falhando de vez em quando (Linux: "giving up on config rom"; Windows: aparelho aparece e some);
- logins que às vezes passam;
- erros variando com aquecimento, com a lâmpada ou o motor ligados, ou com o cabo;
- erros de ack no host (Linux: `evt_missing_ack`, `ack_data_error`).

Ressalva: [fato, links/03; dedução] os "contadores de erro zerados" do scanner são do SBP-2 e do firmware. Um link 1394 descarta em silêncio um pacote com CRC de cabeçalho errado, sem ack e sem contar. **O zero do scanner não prova que nada chegou corrompido.** Isso só se vê do lado do host.

---

## 4. Queda de tensão e partida ruim: assinatura esperada

[fato, T1 §14.2] VCC do TSB43AA82 = 3,0–3,6 V; XRESETP ≥ 2 ms; o 1,8 V interno (PWTST) não pode passar o 3,3 V.

[dedução] Uma queda que leve o chip abaixo do funcionamento produz:
1. o PHY parando ou reiniciando, a porta do host vendo desconexão e **bus reset**, contagem 2 → 1 → 2;
2. o TPBIAS caindo. O host detecta a presença do scanner pelo TPBIAS remoto, com limiar de detecção de bias de 0,6–1,0 V no TPB [fato, TSB41AB1, PHY irmão]. TPBIAS é ≈ 1,86 V e segue o VDD (≈ VDD−0,2 V sem cabo). Para o host "perder" o scanner, o 3,3 V teria de afundar abaixo de ~2 V. A queda medida (3,17 V) está longe disso;
3. se o link reiniciar, a Config ROM some até o firmware regravá-la, e o console mostra a reinicialização.

[fato, logs] Nada disso aparece: resets só na troca de cabo, ROM estável e nenhuma reinicialização do chip no console. [dedução] **Queda de tensão não é o mecanismo deste Código 10.** Continua possível um reset mal feito **na partida**, que deixe o chip num estado parcial (hipótese F3 da tabela de hipóteses). Mas isso é "estado lógico errado", e o self-ID e a ROM funcionando mostram que boa parte do chip saiu do reset.

A partida difícil da PPQ e o FireWire do Vagner funcionando no mesmo tipo de fonte [relato] reforçam: **partida ruim ≠ camada física ruim.**

---

## 5. Pacotes curtos contra pacotes de bloco: cristal, FIFO, TPBIAS, terminação, desacoplamento

### 5.1 Cristal de 24,576 MHz e ±100 ppm

[fato, TSB41AB1 SLLS423I, "crystal selection"] A IEEE 1394-1995 exige ±100 ppm. Nós vizinhos podem diferir em até 200 ppm, e o PHY precisa compensar essa diferença "ao longo do comprimento máximo do pacote". Variações maiores causam estouro (ou falta) no FIFO de ressincronização e corrompem os dados do pacote. Cristal de ±30 ppm recomendado. SYSCLK = 49,152 MHz ±100 ppm.

[fato, mesmo datasheet] O PHY recupera o relógio do par Data/Strobe e ressincroniza os bits ao relógio local de 49,152 MHz. O erro de frequência entre os nós se acumula ao longo do pacote.

[dedução, cálculo] Deslizamento acumulado = Δf × bits:
- carga útil máxima assíncrona em S100 = 512 bytes (≈ 4.400 bits com cabeçalho). A 200 ppm, isso dá ≈ 0,9 bit. O FIFO tem pelo menos essa folga;
- pacote de 56 bytes = 448 bits. A 200 ppm, 0,09 bit; nem a 1.000 ppm chega a meio bit.

Para o pacote de 56 bytes falhar e o de 20 bytes (160 bits) passar, seria preciso Δf entre ~(folga ≈ 1–2 bits)/448 e (folga)/160, isto é, **~2.000 a ~12.000 ppm (0,2–1,2 %)**. Isso não é "cristal fora de tolerância". É oscilador em modo errado, cristal trocado ou capacitor de carga muito errado. [dedução] Com esse erro, o temporizador de ciclo e vários tempos do PHY ficariam estranhos, mas o self-ID provavelmente ainda passaria. É improvável e fácil de descartar sem sondar o cristal (§7, §9-P9).

[fato, foto 2026-12-05_imdb01-J5-IC3-vazios] O cristal X2 da IMDB está marcado **"24.576M"**. Os capacitores próximos (C153/C154/C91) ficam a confirmar por continuidade.

### 5.2 TPBIAS baixo

[fato, T1 §14.3.1] TPBIAS = 1,665–2,015 V (1,86 V nominal) na corrente especificada, com 1 µF.
[fato, TSB41AB1, PHY irmão]:

| Parâmetro | Valor |
|---|---|
| Limiar de detecção de bias do cabo (TPB) | 0,6–1,0 V |
| Limiar de velocidade S200 (TPBIAS − modo comum do TPA) | 49–131 mV |
| Limiar de velocidade S400 | 314–396 mV |
| Corrente de sinalização de velocidade no TPB do transmissor: S200 / S400 | −2,53 a −4,84 mA / −8,1 a −12,4 mA |
| Faixa de modo comum na entrada TPB | 0,4706–2,515 V (nó que fornece energia ao cabo); até 2,015 V (nó que não fornece) |

[dedução] O TPBIAS do scanner polariza o par TPA do scanner, que chega ao TPB do host. Quem transmite em S400 puxa corrente de modo comum, e quem recebe compara "TPBIAS − modo comum do TPA" com os limiares acima. Um TPBIAS baixo ou com resistência de saída alta (estágio de saída danificado, capacitor de 1 µF com fuga) não muda o tamanho do pacote que passa. Ele muda:
- a **detecção de conexão** (se baixo demais: sem conexão e sem self-ID, o que **não** é o nosso caso);
- a **detecção de velocidade** (S200/S400 mal interpretados, com pacotes descartados só nessas velocidades).

Portanto um TPBIAS problemático combina com "S100 passa, S400 não", e não com "quadlet passa, bloco não".

### 5.3 Terminação errada

[fato, TSB41AB1] Cada par tem 2 × 56 Ω em série (112 Ω para cabo de 110 Ω). O ponto médio do TPA vai ao TPBIAS; o ponto médio do TPB vai ao GND por 5 kΩ ‖ 220 pF (a nota de referência da TI usa 5,1 kΩ [fato, T2]). R0–R1 = 6,34 kΩ ±1 % define a corrente do driver. A amplitude diferencial de saída é de **172–265 mV** em 56 Ω. A entrada pede **118–260 mV** durante dados (168–265 mV na arbitragem), e o limiar do receptor é ±30 mV. Os comparadores de arbitragem atuam em ±89–168 mV.

[dedução]
- Resistor de 56 Ω aberto: o par fica sem casamento, e reflexões e amplitude dobrada perturbam a arbitragem. Isso costuma aparecer já no self-ID ou em resets. Não é o nosso caso.
- Valor deslocado (envelhecimento, solda fria): o sinal reflete, e o "olho" fecha primeiro em **S400**, onde as bordas e o bit são 4× mais curtos.
- R0–R1 fora do valor: a amplitude muda em todas as velocidades. Com margem de 172 contra 118 mV (~3 dB), só um erro grande quebraria S100. Em S400, com cabo longo, a margem é menor.

Mais uma vez, o eixo é **velocidade**, não tamanho.

### 5.4 Falta de capacitor de desacoplamento ou PLL ruidoso

[fato, TSB41AB1; SLLA117, via research/psu/10] AVDD, DVDD e PLLVDD ficam separados dentro do chip "para isolação de ruído". A TI pede 0,1 µF ‖ 0,001 µF em cada pino e 10 µF de reserva, e ferrite com 10/1/0,01/0,001 µF no PLLVDD. O PLL gera os relógios de transmissão e ressincronização de S100 a S400.
[fato, TSB41AB1] Jitter de transmissão ±0,15 ns e skew ±0,1 ns. Tolerância de jitter na recepção: **±1,08 ns (S100), ±0,5 ns (S200), ±0,315 ns (S400)**. Skew: ±0,8 / ±0,55 / ±0,5 ns.

[dedução, cálculo] Em fração do bit, a tolerância é parecida nas três velocidades: ±10,6 % do bit em S100 (1,08/10,17 ns) e ±12,4 % em S400 (0,315/2,54 ns). Mas um jitter **absoluto** extra, vindo de ruído no PLLVDD ou de "ground bounce" por falta de desacoplamento, ocupa uma fração 4× maior do bit em S400. Exemplo: 0,3 ns de jitter extra consomem ~3 % do bit em S100 e ~12 % em S400. Isso basta para fechar o olho em S400 e deixar S100 intacto.

Sobre o tamanho: o jitter por bit é igual no pacote de 16 e no de 56 bytes. Pelo §3, o de 56 bytes só teria chance ~3,5× maior de falhar, não 100 % contra 0 %.

### 5.5 Alimentação do cabo (cable power) e CPS

[fato, TSB41AB1] Limiar do CPS 4,7–7,5 V através de 400 kΩ. CPS baixo só liga um bit de status e uma interrupção. [fato, FWDG via research/psu/10] Disparos repetidos de um limitador da alimentação do cabo produzem bus resets e um bit de status alternando.
[dedução] O scanner tem fonte própria. A alimentação do cabo não interfere no login, a menos que cause resets, e não há resets.

### 5.6 Conclusão do §5

| Defeito físico | Afeta mais pacotes **maiores**? | Afeta mais **velocidades altas**? | Assinatura provável |
|---|---|---|---|
| Cristal dentro de ±100 ppm | Não (projetado para pacotes máximos) | Não | Nenhuma |
| Cristal 0,2–1 % fora | Sim, mas só nesse erro grosseiro | Pouco | Pacotes longos corrompidos; tempos estranhos |
| TPBIAS baixo ou fraco | Não | **Sim** (detecção de velocidade) | S100 ok, S200/S400 falham; se muito baixo, sem conexão |
| Terminação deslocada | Não | **Sim** | Olho fechado em S400 |
| Terminação aberta | Não | Sim | Problemas de arbitragem, resets, self-ID ruim |
| Desacoplamento ou PLL ruidoso | Pouco (proporcional aos bits) | **Sim** | Erros em S400, intermitentes ou constantes conforme a margem |
| Ripple da fonte dentro de ~100 mVpp | Não | Talvez, via PLL | Normalmente nenhuma |
| Queda de tensão / brownout | Não | Não | Resets, nó sumindo, ROM regravada |

---

## 6. A hipótese física que sobrevive: falha dependente da velocidade

[fato, TechNet 2118, citado em research/psu/10] O driver de barramento legado do Windows (1394bus/ohci1394 do 2000/XP) lê a Config ROM com **leituras de quadlet em S100**. O driver novo do Windows 7 usa leituras de bloco em velocidade maior.
[fato, `drivers/firewire/core-device.c`] O Linux lê o bus info block em S100. Depois, se o `link_spd` da ROM for menor que a velocidade do PHY, **testa** a leitura do quadlet 0 em S400, depois em S200, e fica com a primeira que der certo. O resultado vai para a linha `created device %s: GUID …, S%d00`. A escrita de gerenciamento do SBP-2 usa essa velocidade [fato, sbp2.c: `fw_send_request(… TCODE_WRITE_BLOCK_REQUEST, … device->max_speed, …, &orb_pointer, 8, …)`].
[não verificado] Se o sbp2port do Windows 2000/XP respeita o `link_spd = 0` da ROM ou usa a velocidade do PHY (S400) não está documentado na página da Microsoft lida (IRB_REQ_GET_MAX_SPEED_BETWEEN_DEVICES não diz).

[dedução] Cenário físico que reproduz **exatamente** o padrão:
- Se a recepção do scanner em S400 (ou S200) estiver sem margem por TPBIAS, terminação, PLL ou ruído de alimentação no analógico do PHY;
- e se o Windows mandar a escrita do login em S400;
- então: self-ID ok (sempre na velocidade base), ROM ok (S100), login sempre falha (sem ack → retry → C0000185), em todos os PCs (todos S400) e com as duas IMDBs, se a causa for comum: a mesma fonte ou o mesmo chicote J2.

Pontos contra esse cenário:
- o mesmo projeto funcionou no Vagner, então seria uma degradação;
- duas IMDBs degradadas igualmente seriam coincidência, a menos que a causa seja a alimentação comum. **É o único caminho pelo qual a hipótese do Rafael encaixa nos fatos.**

Por isso a medição de velocidade do §7 é o teste que mais separa.

---

## 7. O teste mais decisivo: o Linux mede a margem em S400 sozinho

Já está planejado (estudo do chip §5; revisão etapa D). O que acrescento é **o que ler**:

| Linha no `dmesg` | Leitura física | Leitura lógica |
|---|---|---|
| `created device fw1: GUID …, S400` | A recepção e a resposta do scanner **funcionam em S400** (quadlet). A camada física está ok para pacotes desse porte | — |
| `created device …, S200` ou `S100`, com host e scanner S400 no self-ID | **Os testes em S400 (e S200) falharam**: margem física ruim nas velocidades altas. Forte a favor de PHY, terminação, TPBIAS, PLL ou alimentação | — |
| `management write failed, rcode 0x14` (sem ack) / `0x10` (erro de envio) / `0x05` (erro de dados) | A escrita do login não foi aceita **no nível do pacote**: física ou link | — |
| `management write failed, rcode 0x12` (ocupado) | — | Link ocupado ou agente travado |
| `ORB reply timed out, rcode 0x00` | Pacote aceito (ack ok). **Camada física absolvida para o login** | O alvo não buscou o ORB ou não respondeu: chip, firmware, interrupção |
| `error status: r:s` | Física ok | O firmware recusou o login (estado NOT_READY etc.) |
| `logged in to LUN …` | Física ok | Problema do lado do Windows |

[fato, `include/uapi/linux/firewire-constants.h`] RCODE_DATA_ERROR = 0x05, RCODE_SEND_ERROR = 0x10, RCODE_BUSY = 0x12, RCODE_NO_ACK = 0x14.

Se aparecer **S100/S200**, faça logo depois, com as mesmas placas e o mesmo cabo, a comparação A–B–A de fonte (revisão, etapa C) repetindo só o Linux. Se a velocidade subir para S400 com a fonte de referência e voltar a cair com a PPQ, a alimentação fica implicada com força. Se ficar em S100 nas três, a suspeita passa para a placa: TPBIAS, terminação, PLL (§9).

Detalhe útil [fato, core-device.c]: o teste de velocidade é **uma** leitura de quadlet. Repetir o ensaio 5 vezes (desligando e religando o cabo, com tudo desligado entre trocas de porta) dá uma ideia de estabilidade: S400 às vezes e S100 às vezes = margem no limite.

---

## 8. Ripple com o DSO152: como medir e o que ele não vê

### 8.1 Limites do aparelho [fato, página FNIRSI do DSO-152]

| Item | Valor | Consequência [dedução] |
|---|---|---|
| Canais | 1 | Sem correlação simultânea (trilho × reset × evento) |
| Banda | 200 kHz | Tempo de subida ≈ 0,35/200 kHz ≈ 1,75 µs. O fundamental de 134 kHz da PPQ aparece ~17 % menor (≈ −1,6 dB, aproximando por filtro de 1ª ordem). O 2º harmônico (268 kHz) aparece ~40 % menor. Picos de comutação de 20–100 ns ficam reduzidos a poucos % e **somem** |
| Amostragem | 2,5 MS/s (1 ponto a cada 400 ns) | Componentes acima de 1,25 MHz viram **falsas** ondas lentas (aliasing) |
| Sensibilidade | 10 mV/div a 20 V/div (em 1x) | Em 10x, o mínimo efetivo é 100 mV/div: inútil para ripple. **Usar 1x** |
| Base de tempo | 10 µs/div a 50 s/div | 10 µs/div ≈ 1,3 período de 134 kHz por divisão (~19 amostras por período) |
| Acoplamento | AC/DC | Frequência de corte do AC não informada [não verificado]. Supor alguns Hz |
| Entrada | ±40 V em 1x | Sem risco no secundário |

Ripple da PPQ-1003D pela própria Mean Well: ≤ 100 mVpp no 3,3 V, medido com banda de 20 MHz, par trançado de 12" e 0,1 µF + 47 µF no ponto [fato, research/psu/01]. Comutação PWM a 134 kHz, PFC a 67 kHz [fato, research/psu/02]. Faixa Contex na IMDB: +3,3 V ±0,1; +5,0V_D1 = 5,2 V +0/−0,2; R34 = 5,3 V +0/−0,2 [fato, registro de testes l.277].

### 8.2 Montagem

1. **Scanner desligado e fora da tomada** ao prender ou trocar a ponta. Osciloscópio na bateria, **cabo USB de carga fora**. Um instrumento por vez: sem notebook do console ligado na tomada ao mesmo tempo, se der.
2. Chave da ponta em **1x** (e o menu em 1x).
3. Tirar o capuz de gancho e a garra jacaré comprida (o laço de terra de ~15 cm capta campo magnético da fonte e dos motores e mostra "ripple" que não existe). Usar a **mola de terra** no anel da ponta. Se o kit não tiver mola, enrolar 3 voltas de fio de cobre nu no anel e deixar ~1 cm de rabicho.
4. Medir **sobre um capacitor**: ponta no terminal positivo, mola no terminal de GND **do mesmo capacitor**. Nunca usar GND_T1 longe do ponto.
5. **Linha de base:** ponta e mola juntas no mesmo pad de GND, scanner ligado e em funcionamento. O que aparecer é captação. Precisa ficar < ~5 mVpp para as medições valerem. Se der mais, encurtar o terra ou afastar a ponta dos fios da fonte.
6. Opcional (método Mean Well): soldar provisoriamente 0,1 µF cerâmico + 47 µF no ponto **não** é necessário. A IMDB já tem desacoplamento; aqui queremos o que o chip vê.

### 8.3 Capturas (uma linha da matriz por captura)

| # | Acoplamento | V/div | Base | Disparo | O que procura |
|---|---|---|---|---|---|
| R1 | DC | 1 V/div | 10 ms/div, Single, subida 1,5 V | partida | Rampa do 3,3 V **na IMDB**, monotônica? (já previsto no doc 20) |
| R2 | AC | 20 mV/div | 10 µs/div, Auto → Normal | nível ~+10 mV | Ripple de comutação (134/67 kHz). Medir Vpp e período |
| R3 | AC | 20 mV/div | 2 ms/div | Auto | Ripple de 120 Hz (filtro primário/PFC) |
| R4 | AC | 50 mV/div | 0,2–1 s/div (rolagem) | — | A **oscilação lenta de ~130 mV** vista no multímetro: periódica? Ligada à lâmpada, motor ou ventoinha? |
| R5 | AC | 20 mV/div | 0,2 s/div | — | Repetir R4 **durante** um "Ativar" do driver ou um login no Linux: algo muda no trilho quando o host tenta? |
| R6 | AC | 10 mV/div | 10 µs/div e 1 ms/div | Auto | TPBIAS (no capacitor de 1 µF), cabo ligado: ruído no bias |
| R7 | AC | 10 mV/div | 10 µs/div | Auto | Capacitor do VDPLL (pino 113): o PLL recebe o ripple? |

Teste de aliasing: em R2 e R7, trocar a base (10 → 20 → 50 µs/div). Se a frequência aparente não acompanhar, é alias de algo acima de 1,25 MHz. Anotar como "componente de alta frequência presente, amplitude desconhecida".

**Interpretação (heurística, não norma):**
- R2 no +3,3V_A1 abaixo de ~50 mVpp, R3 abaixo de ~30 mVpp e DC mínimo ≥ 3,20 V: ripple e queda **lentos** dentro do esperado para uma PPQ sadia. Um PLL afetado por ripple de baixa frequência fica improvável, mas eventos rápidos não ficam descartados.
- R2 ou R3 acima de ~100 mVpp **na IMDB**: acima da especificação da própria fonte, que é medida na saída. Indica capacitores de saída da PPQ, chicote ou filtro da IMDB ruins. Repetir R2 no J18 e na saída da fonte para localizar.
- R4 com degraus que coincidem com lâmpada, motor ou ventoinha: regulação cruzada da PPQ. Por si só não explica o login (a margem do chip vai até 3,0 V), mas é motivo para corrigir.
- Ruído no TPBIAS (R6) maior que o do 3,3 V: suspeitar do capacitor de 1 µF do TPBIAS.
- **Tela limpa = "inconclusivo para eventos rápidos"**, nunca "trilho limpo".

### 8.4 ESP32 e multímetro como complementos

- [fato, tools/README] O `tools/esp32-monitor` registra 3,3 V e 5 V por divisores. [dedução] O ADC do ESP32 é lento e impreciso (dezenas de mV). Serve para **tendência** de minutos, como a oscilação lenta de R4 correlacionada com o horário de um login, não para ripple.
- Multímetro em **VCA** no +3,3V_A1: a maioria dos multímetros só responde bem até ~1 kHz [não verificado para o modelo do Rafael]. Uma leitura alta (> 50 mV CA) já denuncia ripple de 120 Hz. Leitura baixa não descarta 134 kHz.

---

## 9. Roteiro de medição na IMDB (pontos exatos)

Pinagem do PGE-144 [fato, T1, via estudo do chip §2]. **Conferir antes que o IC6 tem 144 terminais.** Sempre medir em **capacitores ou vias**, nunca escorregando entre pernas (passo fino).

### 9.1 Desligado, sem cabo FireWire, fonte fora da tomada (comparar as duas IMDBs)

| # | Ponto | Como | Esperado | Observação |
|---|---|---|---|---|
| P1 | TPA+ ↔ TPA− da porta usada (pinos 96/95 ou 107/106; melhor nos pinos 6/5 do conector) | Ω | ≈ 110 Ω (2 × 56 Ω em paralelo com a impedância interna de 4–7 kΩ) | Valores muito diferentes indicam resistor aberto ou deslocado |
| P2 | TPB+ ↔ TPB− (92/91 ou 103/102; pinos 4/3 do conector) | Ω | ≈ 110 Ω | idem |
| P3 | TPA+ ↔ TPBIAS (pino 97 ou 108, no capacitor de 1 µF) | Ω | ≈ 56 Ω | Confirma que o ponto médio do TPA vai ao TPBIAS |
| P4 | TPB+ ↔ GND_T1 | Ω | ≈ 5,1–5,2 kΩ (56 Ω + 5,1 kΩ; o 220 pF não conduz) | Ponto médio do TPB |
| P5 | R0–R1 (pinos 99/100) | Ω | ≈ 6,34 kΩ (em circuito pode diferir; comparar as placas) | = D1 do estudo do chip |
| P6 | Capacitores do TPBIAS, do FILTER0/1 (111/112) e do VDPLL (113) | Achar por continuidade; foto; capacitímetro só fora do circuito (não dessoldar sem decisão) | Presentes e sem curto | Mapeia onde medir ligado |

Pinagem padrão do conector 1394 de 6 pinos [não verificado aqui; conferir]: 1 = alimentação do cabo, 2 = terra do cabo, 3 = TPB−, 4 = TPB+, 5 = TPA−, 6 = TPA+.

### 9.2 Ligado, IMDB parafusada, ponta preta no GND do capacitor medido

| # | Ponto | Instrumento | Esperado |
|---|---|---|---|
| P7 | **+3,3V_A1**, J2 e mais 2 capacitores de 3,3 V em lados opostos do IC6 | Multímetro DC + DSO152 R2/R3/R4 | 3,20–3,40 V iguais entre si (< 30 mV de diferença); ripple conforme §8.3 |
| P8 | **TPBIAS** da porta usada: (a) cabo fora; (b) cabo ligado ao host ligado | Multímetro DC; DSO152 R6 | (a) ≈ VDD − 0,2 V ≈ 3,0–3,1 V [fato, TSB41AB1: "TPBIAS is typically VDD−0.2 V when the port is not connected"; conferir no TSB43AA82]; (b) **1,665–2,015 V** [fato, T1]. Repetir na outra porta (M4/M5) |
| P9 | VDPLL (113) no capacitor; PWTST (1,8 V) | Multímetro; DSO152 R7 | VDPLL ≈ 3,3 V com ripple ≤ o do +3,3V_A1 (deveria ser menor, se houver ferrite); PWTST ≈ 1,8 V |
| P10 | **R34 em cima** e **+5,0V_D1** | Multímetro; DSO152 R2 | 5,1–5,3 V e 5,0–5,2 V [fato, manual]. 5,32 V no +5,0V_D1 fica 0,12 V acima. [dedução] O TSB43AA82 é só 3,3 V; não há caminho conhecido desse desvio até o PHY. Anotar e seguir |
| P11 | **Chassi do scanner ↔ chassi do PC, cabo FireWire FORA**, os dois ligados | Multímetro **VCA** e VDC | Perto de 0 V. Dezenas de volts CA = chassis flutuando (tomada sem terra, capacitores Y). Ligar o cabo assim injeta corrente pelo terra e pelos pares (risco "late-Vg", T4). Ligar os dois na **mesma régua aterrada** antes de qualquer teste |
| P12 | Pino 1 ↔ pino 2 do conector FireWire do scanner, cabo ligado | Multímetro DC | Alimentação do cabo, se o host fornecer (a norma admite ~8–30 V [fato, SLEA072A via research/psu/10]). Só anotar; CPS (M6) idem |

GND_T1 × chassi (20–70 mV antes de parafusar) [medido]: comparado à faixa de modo comum de entrada (0,47–2,5 V) e aos limiares de velocidade (≥ 49 mV no S200, mas medidos **entre TPBIAS e TPA da mesma ponta**), [dedução] um deslocamento DC de dezenas de mV entre as terras não afeta a sinalização. Ele se soma ao modo comum, que os receptores diferenciais rejeitam.

### 9.3 Cristal (só se o Linux der S100 ou corrupção)

**Não sondar XI/XO (115/116) com o DSO152.** A banda é 100× menor que 24,576 MHz, e a ponta em 1x (dezenas a ~100 pF) carrega o oscilador: pode deslocar centenas de ppm ou parar o cristal durante a medição.
Alternativa sem contato [dedução]: um receptor SDR (tipo RTL-SDR) com uma espira perto do X2. ±100 ppm = ±2,46 kHz em 24,576 MHz; um SDR com TCXO de ~1 ppm resolve isso. Sem SDR, **não vale gastar tempo**: o §5.1 mostra que só um erro grosseiro importaria, e o teste de velocidade do Linux já o denunciaria.

---

## 10. Tabela final: medição → o que confirma ou descarta

| Medição | Resultado | Confirma | Descarta / enfraquece |
|---|---|---|---|
| Linux: velocidade em `created device` | **S400** | Camada física ok em S400 para pacotes curtos | Ripple, TPBIAS, terminação ou PLL como causa do login. **Hipótese da fonte via camada física fica muito fraca** |
| | **S100/S200** (self-ID S400) | Margem física ruim nas velocidades altas | Problema puramente de firmware ou Windows como explicação **única** |
| Linux: mensagem do login | `management write failed` 0x14/0x10/0x05 | Pacote do login não aceito: física ou link | Firmware recusando login |
| | `ORB reply timed out, rcode 0x00` | Pacote aceito; falha no alvo (chip, firmware, IRQ) | Fonte/ruído na camada física |
| | `error status` / `logged in` | Física ok | Toda a hipótese de alimentação para o Código 10 |
| Repetir o Linux A–B–A de fonte | Velocidade ou login mudam com a fonte | Alimentação implicada (forte) | — |
| | Nada muda | — | Falha reversível por alimentação |
| P7: DC e ripple no +3,3V_A1 | DC ≥ 3,20 V; R2 < 50 mVpp; R3 < 30 mVpp | Fonte e chicote ok **em baixa frequência** | Queda/ripple lento como causa (não descarta picos rápidos) |
| | Ripple > 100 mVpp ou DC < 3,1 V | Alimentação fora; corrigir antes de concluir algo sobre FireWire | — |
| P7: diferença entre pontos ao redor do IC6 | > 30 mV | Trilha, via ou filtro local ruim | — |
| R4/R5: oscilação lenta correlacionada com o login | Sim | Carga ou regulação reagindo; investigar | — |
| | Não | — | Ligação entre a oscilação de 130 mV e o login |
| P8: TPBIAS | (a) ≈ 3,0–3,1 V e (b) 1,665–2,015 V, iguais nas portas e nas placas | Bias e detecção de velocidade provavelmente ok | TPBIAS como causa |
| | (b) fora da faixa ou ruidoso | PHY dessa porta ou capacitor de 1 µF com problema | — |
| P1–P4: terminações | ≈ 110 / 110 / 56 / 5,1 kΩ, iguais nas placas | Terminação ok | Terminação como causa |
| | Valor diferente numa placa ou porta | Resistor ou solda; dano por ESD (T4) | — |
| P5: R0–R1 | ≈ 6,34 kΩ nas duas | Corrente do driver ok | Amplitude baixa |
| P9: VDPLL e PWTST | VDPLL limpo, PWTST ≈ 1,8 V | PLL alimentado corretamente (baixa frequência) | Núcleo ou PLL sem alimentação |
| P11: chassi × chassi | ≈ 0 V | Terras ok | Corrente de laço de terra como fator |
| | Dezenas de V CA | Risco de dano nas portas; possível causa de **dano anterior** | — |
| Cristal (SDR, se houver) | Dentro de ±100 ppm | — | Cristal como causa |

---

## 11. Avaliação final

[dedução] Ruído ou queda de alimentação, no sentido comum (aleatório, intermitente, brownout), produziriam **outro padrão**: resets, falhas esporádicas da ROM, contadores de erro no host e sucesso de vez em quando. O padrão observado é determinístico e específico de uma fase. A única forma de a fonte produzi-lo é **indireta e dependente da velocidade**: degradar a margem do PHY em S400, com ROM em S100 e login em S400. Isso é testável sem osciloscópio, pelo Linux (§7), e depois confirmável com A–B–A de fonte.

Diferenças entre ROM e login que **não** são camada física e continuam abertas (outros arquivos desta série):
- pacote com bloco de dados e CRC de dados;
- scanner como requisitante;
- agente SBP-2 e interrupção para a CPU;
- firmware em NOT_READY;
- CRC do cabeçalho do bus info block calculado como errado.

Nenhuma delas é afetada pela fonte de modo seletivo.

---

## Fontes

Documentos do projeto: `docs/pt-BR/firewire-ti-estudo-chip.md` (T1 = manual TI TSB43AA82/82I, abr/2004; pinagem PGE), `docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md`, `docs/pt-BR/j21-conector-firewire.md`, `docs/pt-BR/estado-atual.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md` (l.259 bus info block; l.277–289 medições na IMDB), `hardware/inventario-placas.md`, `research/psu/01`, `02`, `08`, `10`, `research/noite-2026-12-06/20-osciloscopio-partida.md`, `research/firewire/2026-12-07-fontes-ti.md`, foto `hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg`.

Web (lidas em 7/dez/2026):
- TI, TSB41AB1 datasheet SLLS423I (PHY 1394a irmão; amplitudes, limiares, jitter, TPBIAS, cristal): https://www.ti.com/lit/gpn/tsb41ab1. **Números de PHY irmão, não da peça exata**, exceto onde marcado T1.
- Linux `drivers/firewire/core-device.c` (leitura em S100, teste de velocidade, linha "created device"): https://github.com/torvalds/linux/blob/master/drivers/firewire/core-device.c
- Linux `drivers/firewire/sbp2.c` (ORB de 32 bytes, escrita de 8 bytes em `max_speed`, mensagens de erro): https://github.com/torvalds/linux/blob/master/drivers/firewire/sbp2.c
- Linux `include/uapi/linux/firewire-constants.h` (rcodes): https://github.com/torvalds/linux/blob/master/include/uapi/linux/firewire-constants.h
- FNIRSI DSO-152, especificações: https://www.fnirsi.com/products/dso-152
- Microsoft, IRB_REQ_GET_MAX_SPEED_BETWEEN_DEVICES (não esclarece o uso do link_spd): https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/1394/ns-1394-_irb_req_get_max_speed_between_devices
- Já citadas em research/psu/10 e reaproveitadas: TI SLLA051 (cristais), SLLA117 (layout/desacoplamento), SLEA072A (late-Vg), FWDG 1.0TA, Microsoft TechNet 2118 (leitura da ROM em S100 no driver legado).
