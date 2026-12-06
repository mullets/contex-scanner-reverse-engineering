# 20 — Osciloscópio simples: como capturar a partida que falha (HP 815mfp / Contex GB67M)

Escrito em 5→6/dez/2026 para a bancada de seg. 7/dez. O modelo do osciloscópio ainda não é conhecido: há uma versão para **1 canal**, outra para **2 canais** e outra para **osciloscópio USB**. A parte comum (segurança, pontos, valores normais) vale para todas.

## Resumo

1. O objetivo é comparar **partidas boas e ruins** com o mesmo ajuste. A diferença entre elas importa mais que o valor absoluto.
2. Referência fixa: **5V_CAM** como disparo (subida, ~2 V), terra no pad **GND5**, ponta em **10x**, acoplamento **DC**.
3. Primeiro os trilhos (5V_CAM, +5, +3, 12V_CAM) a 10-20 ms/div; depois o **RESET da CPU** (ativo alto, pino 110 *ou* 109, confirmar) a 100 ms/div e a 1 ms/div.
4. Se os trilhos forem iguais nas partidas boas e ruins, o problema está no reset/CPU, não na rampa da fonte.
5. Nunca medir o primário da fonte. Osciloscópio USB tem a garra de terra ligada ao terra do PC.

---

## Achados

### Da documentação do próprio projeto (FATO, arquivo indicado)

| Item | Valor | Fonte |
|---|---|---|
| Pontos de teste | Laços vermelhos 12V_CAM, 5V_CAM, +5, APEX_SUP e alça prata +3, acima do J19, perto do IC76. Terra: pad GND5 ou aba do IC76 | `hardware/maps/02_testpoints_tensao.png`; `analysis/pt-BR-raw/componentes.md` |
| Tolerâncias do manual (3.7.1) | 5V_CAM 5,3 V +0/-0,2; +5 5,1 V +0,1/-0,2; +3 3,3 V ±0,1; 12V_CAM 12 V +1/-0; APEX_SUP 1,8 V ±0,1 | `analysis/pt-BR-raw/componentes.md` |
| Medido em partida boa (4/dez) | 12V_CAM 12,19; 5V_CAM 5,27; +3 3,23; +5 5,03 V | `docs/pt-BR/hp815mfp-registro-de-testes.md` |
| Medido em partida falha | +5 = 4,95 V (os trilhos existem; a placa não parte) | idem |
| Fonte PPQ-1003D | Liga em 800 ms, rampa de 50 ms. Sobretensão com trava: 5,75-6,75 V no 5 V; 3,6-4,3 V no 3,3 V. Carga mínima 2 A no 5 V | `research/psu/README.md` |
| FPGAs Altera | Alimentação deve subir de forma monotônica e em no máximo 100 ms | `research/psu/08-...md` |
| RESET do 386EX | Ativo em nível **alto**. Mínimo de 16 ciclos de CLK2. Sem filtro de ruído no pino | `analysis/links/05-boot-flash-reset-serial.md` |
| Número do pino | Tabela do datasheet: RESET = 110. Figura do mesmo arquivo: 109 (falta um Vss). **Confirmar por continuidade** | `analysis/links/01-cpu-pins-chip-selects.md` |
| Gerador do reset | Não identificado. Candidatos: IC57 (SOT-23 ao lado da CPU), IC12, IC73, CPLD | `analysis/links/05-...md` |
| Firmware | Sem watchdog: uma CPU que sai mal do reset fica parada até desligar | `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` |
| Passo dos pinos da CPU | 0,635 mm: uma ponta que escorrega curto-circuita o RESET com o pino vizinho | `analysis/links/05-...md` |
| Interruptor | Nos Contex da mesma família, a chave traseira liga o scanner; a tecla do painel só alterna ON/OFF | `research/equivalentes-erros/04-nordicos.md` (manual Contex de modelo parente) |

### Dos osciloscópios (FATO, página do fabricante/loja/manual)

| Modelo | Canais | Banda / amostragem | Memória | Entrada máx. | Disparo único? | Fonte |
|---|---|---|---|---|---|---|
| DSO138 (kit) | 1 | 200 kHz / 1 MSa/s | 1024 pontos | 50 Vpk; só baixa tensão | Sim (Auto/Normal/Single) | manual Joy-IT |
| FNIRSI DSO-TC3 | 1 | 500 kHz / 10 MSa/s | não informada | 10 V/div em 1x (x10 com ponta 10x) | Sim | Elektor |
| FNIRSI 2C23T | 2 | 10 MHz / 50 MSa/s | 32 k | ±400 V (anunciado) | Sim | fnirsi.com |
| FNIRSI 1013D | 2 | 100 MHz / 1 GSa/s | 240 kbit | 40 V em 1x, 400 V em 10x | Sim; salva tela | fnirsi.com |
| Hantek 2D72 | 2 | 70 MHz / 250 MSa/s (125 com 2 canais) | 6 k (3 k com 2 canais) | 150 Vrms | Sim | TheDebugStore |
| Hantek 6022BE (USB) | 2 | 20 MHz / 48 MSa/s | até 1 M | **±5 V em 1x**; proteção 35 Vpk | Sim, no software | manual Hantek; sigrok |
| Owon VDS1022I (USB) | 2 | 25 MHz / 100 MSa/s | 5 k | — | não confirmado na fonte lida | Elektor |

Outros fatos:
- **6022BE**: o disparo é feito no software, não no aparelho (sigrok). O programa livre OpenHantek6022 tem modo Single, modo rolagem de 200 ms/div a 10 s/div e exporta CSV/PNG.
- **6022BE e terra do PC**: num fórum, um usuário desse modelo queimou um LED. As respostas explicam que a garra de terra está ligada ao 0 V do computador. É RELATO, mas confere com o projeto do aparelho (alimentado e aterrado pela USB).
- **VDS1022I**: o "I" quer dizer USB **isolada** do PC (Elektor). A versão sem "I" não tem isso. Leia a etiqueta.

### DEDUÇÕES (não medidas)

- Para rampas de 50 ms, qualquer modelo da lista tem banda suficiente. O que limita é a **memória**: com janela longa, os pontos ficam espaçados. Exemplo: DSO138 com janela de ~240 ms e 1024 pontos dá um ponto a cada ~0,23 ms. Um pico mais curto que isso pode não aparecer.
- No 6022BE, 5V_CAM (5,27 V) e 12V_CAM passam do limite de ±5 V em 1x. **Ponta em 10x é obrigatória.**
- Com 1 canal não dá para ver o atraso entre dois sinais. Mas o RESET ajuda: a subida dele acompanha a alimentação do circuito que o gera. Uma captura só do RESET mostra quando aquele trilho chegou e quanto tempo o reset ficou alto.
- Nos portáteis de 2 canais, considere os terras dos dois canais **ligados entre si**, a menos que o manual diga que são isolados. Nenhuma das páginas lidas diz isso.
- Não se sabe se o GND do secundário do scanner está ligado ao terra da tomada (**NÃO VERIFICADO**). Se estiver, a garra de um osciloscópio aterrado (de bancada ou USB num PC aterrado) num ponto que não seja GND vira curto.

---

## Procedimento

### 0. Segurança (vale para todos os modelos)

1. **Nunca meça o primário da fonte.** Nada no lado da rede: FAN4803, capacitor grande (~400 V), dissipador HS1, SCR1, ponte, fusível. Bateria **não** torna isso seguro: os terras dos canais são comuns e o aparelho não tem isolação certificada. A medição no primário exige ponta diferencial ou transformador de isolamento e quem saiba usar. Neste procedimento, ela fica de fora.
2. Garra de terra **só** no GND5 (ou na aba do IC76), confirmados por continuidade. Nunca em um trilho.
3. Todos os canais com a garra no **mesmo** ponto de terra.
4. Prenda as pontas com o scanner **desligado da tomada**. Nada de mudar garra com o scanner ligado.
5. Não encoste a ponta nos pinos da CPU com a placa ligada. Use um fio soldado ou um suporte de ponta (passo 1.4).
6. Osciloscópio portátil: **tire o cabo de carga** durante a medição.
7. Osciloscópio USB: notebook **na bateria**, carregador desligado. Num PC de mesa aterrado, só use se o GND5 estiver confirmado como terra.
8. Osciloscópio de bancada ligado na tomada (Owon SDS, Hantek DSO de mesa): a garra é o terra da tomada. Valem as mesmas regras do USB.
9. Um instrumento por vez: Mac/FireWire desconectado durante as medições.
10. Reconectar o J18 com a fonte ligada é o que hoje "conserta" a partida, mas não é seguro para a placa (contatos sem ordem). Faça isso só nas poucas capturas do cenário B.

### 1. Preparação (scanner desligado e fora da tomada, 30-40 min)

1. **Compense a ponta 10x.** Ligue a ponta no sinal de calibração do osciloscópio (onda quadrada). Ajuste o parafuso da ponta até os cantos ficarem retos. Coloque a chave da ponta em **10x** e o menu do canal em **10x** (no DSO138 não há menu: multiplique a leitura por 10).
2. **Confirme o terra.** Continuidade do GND5 com os pinos de GND do J18. Anote também se o GND5 tem continuidade com o pino de terra do cabo de força (responde à pergunta "secundário aterrado?").
3. **Confirme os laços.** Continuidade de cada laço (5V_CAM, +5, +3, 12V_CAM) até o seu pino no J18, quando houver ligação direta. A pinagem do J18 continua **NÃO VERIFICADA**.
4. **Ache um ponto do RESET** (opcional, mas é a medida mais útil depois dos trilhos):
   - Confira a orientação da CPU (Vcc e Vss da placa batem com o datasheet; o CLK2 vai ao oscilador de 50 MHz).
   - Com ohmímetro, procure continuidade do pino 110 **e** do 109 até um resistor, capacitor ou via próximos (perto do IC57, por exemplo). Fique com o ponto que leva ao 110, se a orientação confirmar.
   - Solde ali um fio fino curto (30 AWG ou mais fino) e prenda o gancho da ponta nele. É reversível. Alternativa: ponta presa num suporte, encostada na via. **Não** segure a ponta com a mão enquanto liga.
5. **Defina como vai "dar a partida".**
   - Cenário A (principal): chave traseira do scanner, ou filtro de linha com chave. J18 sempre conectado.
   - Cenário B (só para documentar): reconectar o J18 com a fonte ligada. No máximo 3 capturas.
   - Anote quanto tempo o scanner ficou desligado antes de cada partida. A pesquisa da fonte sugere testar partidas a frio (10 min ou mais desligado) e a quente.
6. **Defina "partiu".** Painel aceso e LED de Power verde = partiu. Painel apagado = falhou. Anote também qual LED pisca.
7. **Prepare a planilha** (modelo no fim) e um padrão de nomes: `B01`, `B02`... para boas; `R01`... para ruins; `ATX01`... para a fonte ATX.

### 2. Valores de referência e sinais de defeito

| Sinal | Normal (estável) | Normal (na partida) | Indica defeito |
|---|---|---|---|
| 5V_CAM | 5,1-5,3 V | Sobe uma vez, sem degrau, em dezenas de ms (a fonte declara 50 ms) | Degrau, platô ou recuo maior que ~100 mV; subida acima de ~100 ms; pico acima de 5,75 V; "dente de serra" (sobe, cai, tenta de novo) |
| +5 | 4,9-5,2 V | Acompanha o 5V_CAM, ~0,24 V abaixo | Queda depois de chegar ao nominal maior que ~150 mV; comportamento diferente do 5V_CAM |
| +3 | 3,2-3,4 V | Sobe junto ou logo depois do 5 V | Pico acima de 3,6 V; oscilação lenta (por exemplo, 120 Hz); ficar parado perto de 2,9 V |
| 12V_CAM | 12-13 V | Sobe sem degrau | Fora da faixa enquanto a placa ainda não partiu; deriva |
| RESET (ativo alto) | Baixo com a placa rodando | Sobe com o trilho, fica alto até os trilhos estarem na faixa, desce **uma vez**, limpo. Supervisores comuns seguram de 140 a 560 ms (relatório 05) | Desce com +5 abaixo de ~4,5 V ou +3 abaixo de ~3,0 V; várias bordas; nunca sobe; fica preso alto |

Os limites "~100 mV" e "~150 mV" são **heurísticos** do roteiro de bancada. Ajuste depois de ver as partidas boas.

---

### Versão 1: osciloscópio de 1 canal (DSO138, FNIRSI DSO-TC3 e parecidos)

Limite: não mostra dois sinais ao mesmo tempo. Cada sinal é medido em partidas separadas, sempre com o mesmo ajuste.

**Ajuste base**
- Acoplamento **DC** (no DSO138 é uma chave física: DC, não AC nem GND).
- Ponta 10x (no DSO-TC3, escolha 10x no menu). No DSO138 a ponta 1x também serve, porque nada passa de 13 V e o limite é 50 Vpk.
- Zero do traço na linha de baixo da tela.
- Disparo: borda de **subida**, modo **Single** (ou Normal).
- Posição do disparo a 10-20 % da esquerda, se o aparelho permitir. Se o disparo ficar fixo no meio (o DSO138 indica 1/2), use o dobro da base de tempo.
- Antes de cada partida: armar o Single e conferir que está esperando.

**Sequência**

| # | Ponto | V/div (já em 10x) | Base de tempo | Disparo | Partidas |
|---|---|---|---|---|---|
| 1 | 5V_CAM | 1 V/div | 20 ms/div | subida, 2 V | 5 boas + 5 ruins |
| 2 | +3 | 0,5 V/div | 20 ms/div | subida, 1,5 V | 5 + 5 |
| 3 | +5 | 1 V/div | 20 ms/div | subida, 2 V | 3 + 3 |
| 4 | 12V_CAM | 2 V/div | 20 ms/div | subida, 4 V | 3 + 3 |
| 5 | RESET, visão geral | 1 V/div | 100 ms/div | subida, 1 V | 5 + 5 |
| 6 | RESET, borda | 1 V/div | 1 ms/div | **descida**, metade da altura do pulso | 3 + 3 |
| 7 | 5V_CAM, caça a pico | 1 V/div | 20 ms/div | subida, **5,6 V**, modo Normal | 10 partidas |
| 8 | 5V_CAM, soluço | 1 V/div | 500 ms/div, Auto ou rolagem | — | 2 ruins |

Como ler:
- Linha 5: a subida do RESET marca a hora em que o trilho dele chegou. A largura do pulso alto é o tempo de reset. Compare boas e ruins.
- Linha 6: uma descida única e limpa é normal. Várias bordas = trepidação (defeito).
- Linha 7: se o disparo **nunca** acontecer em 10 partidas, não houve pico acima de 5,6 V (dentro do que esse aparelho consegue amostrar). Repita no +3 com disparo em 3,55 V.
- Linha 8: subir, cair e tentar de novo num ritmo fixo aponta para a alimentação do controlador da fonte.
- O DSO138 não salva imagem: **fotografe a tela com o celular** e dê o nome da planilha.

---

### Versão 2: portátil de 2 canais (FNIRSI 1013D, 2C23T, Hantek 2D72, Owon série HDS)

**Ajuste base**
- CH1 = **5V_CAM**, sempre. É a referência de tempo e a fonte do disparo.
- CH2 = o sinal da vez.
- Os dois canais em DC, pontas e menus em 10x, garras no GND5.
- CH1 a 1 V/div com zero embaixo. CH2 com o V/div da tabela.
- Disparo: CH1, subida, 2 V, **Single**, pré-disparo de 10-20 %.
- Se houver limite de banda de 20 MHz, ligue. Se houver detecção de pico (*peak detect*), ligue nas bases lentas.
- No 2D72, usar 2 canais reduz a memória para 3 k pontos e a amostragem para 125 MSa/s: as bases lentas ficam menos detalhadas.
- Salve a tela a cada captura (1013D e 2C23T salvam na memória interna).

**Sequência (em ordem de prioridade)**

| # | CH2 | CH2 V/div | Base de tempo | Partidas | Pergunta |
|---|---|---|---|---|---|
| 1 | **RESET** | 1 V/div | 100 ms/div | 5 boas + 5 ruins | O RESET desce antes de o 5V_CAM chegar na faixa? Desce uma vez só? |
| 2 | RESET (disparo no CH2, descida) | 1 V/div | 1 ms/div | 3 + 3 | Há trepidação na borda? Onde está o 5V_CAM nesse instante? |
| 3 | +3 | 0,5 V/div | 20 ms/div | 5 + 5 | Ordem e atraso entre 5 V e 3,3 V. Degrau, pico, oscilação |
| 4 | +5 | 1 V/div | 20 ms/div | 3 + 3 | O +5 acompanha o 5V_CAM? Há afundamento depois do nominal? |
| 5 | 12V_CAM | 2 V/div | 20 ms/div | 3 + 3 | 12 V dentro da faixa enquanto a placa ainda está em reset? |
| 6 | +3 | 0,5 V/div | 500 ms/div, rolagem | 2 ruins | Soluço da fonte; oscilação lenta do 3,3 V |
| 7 | — | — | 20 ms/div | 10 | Caça a pico: disparo no CH1 em 5,6 V (Normal); depois +3 no CH1 com 3,55 V |
| 8 | repetir 1 e 3 com a **fonte ATX** | | | 3 | Referência de "placa que parte" |
| 9 | repetir 1 no **cenário B** (reconectar o J18) | | 1 ms/div e 100 ms/div | até 3 | Como é a borda rápida que faz a placa partir |

Medidas a anotar em cada tela (cursores):
- Subida 10-90 % do 5V_CAM.
- Atraso entre 5V_CAM e o sinal do CH2 (a 50 % de cada um).
- Largura do pulso de RESET e valor do 5V_CAM no instante em que ele desce.
- Menor valor depois de chegar ao nominal (afundamento).
- Rampa monotônica ou não.

---

### Versão 3: osciloscópio USB (Hantek 6022BE, Owon VDS1022 / VDS1022I)

Mesma sequência da Versão 2. Diferenças:

1. **Terra.** No 6022BE e no VDS1022 sem "I", a garra é o 0 V do computador. Use notebook na bateria. No VDS1022I a USB é isolada, mas as regras de segurança continuam as mesmas (nada de primário).
2. **Ponta 10x obrigatória no 6022BE**: o limite em 1x é ±5 V, e o 5V_CAM passa disso. Marque 10x também no programa.
3. **Disparo no software.** No 6022BE o disparo é feito pelo PC. Arme o modo **Single** no programa *antes* de ligar o scanner e deixe o notebook parado (sem outros programas pesados).
4. **Programa.** Para o 6022BE, o OpenHantek6022 tem Single, rolagem (200 ms/div a 10 s/div) e exporta CSV e PNG. Exporte **CSV** de cada captura: dá para medir subida e atraso depois, com calma.
5. **Memória.** O 6022BE grava até 1 M pontos: é o melhor da lista para ver picos curtos em base lenta. O VDS1022I grava 5 k: fica parecido com os portáteis.
6. Cabo USB longe dos fios da fonte e do J18, para pegar menos ruído.

---

### 3. Como decidir depois das capturas

| O que aparece | Leitura | Próximo passo |
|---|---|---|
| Partidas ruins com degrau, recuo, rampa lenta ou ordem diferente | Fonte ou contato do conector | Carga mínima de teste (2,5 Ω 25 W no 5 V; 56 Ω no 12 V, com a fonte **fora** do scanner); queda em mV no J18; refazer os terminais |
| Pico acima de 5,75 V ou 3,6 V, e depois tudo a 0 V até religar a rede | Trava de sobretensão | Ver relatório 14 (mag-amp/sobretensão) |
| Dente de serra repetido | Partida do controlador da fonte em soluço | Investigação da fonte com transformador de isolamento, por técnico |
| Trilhos iguais nas boas e nas ruins, RESET desce cedo ou trepida | Gerador de reset sem esperar a alimentação | Identificar o IC57/IC12 e o caminho até o pino 110 |
| Trilhos e RESET iguais nas boas e nas ruins | Problema depois do reset (clock, flash, CPU) ou contato intermitente | Passos 6-7 do relatório 05 (UCS#, CLK2) e console no J12 |
| Só o cenário B (borda rápida) faz partir | A placa não tolera a rampa lenta da fonte | Confirma o caminho "fonte nova com rampa rápida ou supervisor" |

### 4. Planilha de registro (copiar uma linha por partida)

| Nome | Fonte (PPQ/ATX) | Cenário (A/B) | Tempo desligado | CH1 | CH2 | V/div | Base | Disparo | Partiu? | LED piscando | Subida 10-90 % | Atraso CH2 | Largura RESET | 5V_CAM quando RESET desce | Afundamento | Monotônica? | Obs. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

---

## O que isso muda para a CAMP

1. **Assim que o osciloscópio chegar**, identificar o modelo e escolher a versão (1 canal, 2 canais ou USB). Se for USB sem isolação, separar um notebook que funcione na bateria.
2. **Antes de ligar**, fazer a preparação do passo 1: compensar a ponta, confirmar GND5, testar se o secundário é aterrado e achar o ponto do RESET (110 ou 109).
3. **Prioridade da sessão de segunda**: (a) RESET com 5V_CAM; (b) 5V_CAM e +3; (c) mesmas capturas com a ATX. Com 1 canal: 5V_CAM, +3 e RESET em separado.
4. **Meta mínima**: 5 partidas boas e 5 ruins com o mesmo ajuste, salvas e na planilha. Sem isso, nenhuma comparação vale.
5. Lançar os resultados em `docs/pt-BR/hp815mfp-registro-de-testes.md`, Sessão 2 (quem tiver permissão de escrita no repositório).
6. Nada para comprar além do osciloscópio. Se faltar, usar fio fino (30 AWG ou mais fino) para o ponto do RESET.

## Fontes

Arquivos locais (repositório do projeto):
- `docs/pt-BR/hp815mfp-roteiro-de-bancada.md` (bloco 3, critérios heurísticos, regras de segurança)
- `docs/pt-BR/hp815mfp-registro-de-testes.md` (tensões medidas)
- `docs/pt-BR/hp815mfp-achados.md` e `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md`
- `analysis/pt-BR-raw/componentes.md` (tolerâncias do manual, pontos de teste)
- `analysis/links/01-cpu-pins-chip-selects.md` (pino 110 x 109)
- `analysis/links/05-boot-flash-reset-serial.md` (RESET ativo alto, 16 ciclos de CLK2, tabela de medidas 5.2)
- `research/psu/README.md`, `07-startup-minload-protections.md`, `08-load-requirements-and-ripple-measurement.md`, `14-magamp-minload-ovp-deep-dive.md`
- `research/equivalentes-erros/04-nordicos.md` (chave traseira nos Contex)
- `hardware/maps/02_testpoints_tensao.png`

Web (lidas em 5/dez/2026):
- DSO138, manual Joy-IT: https://joy-it.net/files/files/Produkte/DSO-138%20Mini/DSO138-Mini-Manual_2023-11-28.pdf
- FNIRSI DSO-TC3, análise da Elektor: https://www.elektormagazine.com/review/review-dso-tc3-all-singing-all-dancing-multitester
- FNIRSI 2C23T: https://fnirsi.com/collections/all/products/2c23t
- FNIRSI 1013D: https://www.fnirsi.com/products/1013d
- Hantek 2D72: https://thedebugstore.com/products/hantek-2d72-oscilloscope-multimeter-uk
- Hantek 6022BE, manual: https://akizukidenshi.com/goodsaffix/Hantek6022BE_Manual_EN.pdf
- Hantek 6022BE, sigrok: https://sigrok.org/wiki/Hantek_6022BE
- OpenHantek6022: https://github.com/OpenHantek/OpenHantek6022
- Owon VDS1022I, análise da Elektor: https://www.elektormagazine.com/review/precise-robust-and-affordable-the-owon-vds1022i-isolated-25-mhz-usb-oscilloscope-review
- Terra do 6022BE ligado ao PC (relato em fórum): https://forum.allaboutcircuits.com/threads/led-burns-when-oscilloscope-is-connected-to-it.128510/
