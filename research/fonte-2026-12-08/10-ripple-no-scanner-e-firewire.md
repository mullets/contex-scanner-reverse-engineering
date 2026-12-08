# 10 — Ripple e transientes no scanner ligado, com o DSO152, e teste barato de filtragem para a hipótese do FireWire

Escrito na noite de 7→8/dez/2026. **Roteiro de bancada e pesquisa; nenhuma medição nova foi feita.** Continua o [06 — camada física e alimentação](../firewire-2026-12-08/06-camada-fisica-alimentacao.md) (§8–§9, de onde vêm a matriz R1–R7 e os pontos P1–P12) e o [08 da fonte](../psu/08-load-requirements-and-ripple-measurement.md) (método Mean Well, limites ATX, regras de ponta). Aqui está o **passo a passo executável**: configuração do DSO152, ponta, ordem dos pontos, comparação A–B–A, registro e critérios numéricos. No fim (§10), um **teste de filtragem barato e reversível**.

Rótulos: **[fato, fonte]** = lido em documento, log ou código; **[medido]** = registro do projeto; **[dedução]** = raciocínio meu, a conferir; **[não verificado]** = plausível, sem fonte lida.

Nada aqui pede mudança permanente em hardware, firmware ou flash.

---

## Resumo (10 linhas)

1. O DSO152 só serve para **ripple lento e médio**: 120 Hz, 67/134 kHz da PPQ (com ~17 % de perda no 134 kHz), quedas de milissegundos e a rampa de partida. Ele não vê picos de comutação nem jitter. Tela limpa = "inconclusivo para eventos rápidos" (§2).
2. O kit padrão do DSO152 vem com **ponta de jacaré**, não com ponta 1x/10x [fato, manual]. Ripple de milivolts pede laço de terra de ~1 cm: ponta 1x com mola de terra, ou um "rabicho" de par trançado soldado no ponto (§3). **Antes de tudo**, medir a linha de base: ponta e terra no mesmo GND. Precisa dar < 5 mVpp (§3.4).
3. Ajuste base para ripple: **AC, 20 mV/div, 10 µs/div, Auto → Normal, borda de subida, nível +10 mV**. Para 120 Hz: AC, 20 mV/div, 2 ms/div. Para quedas: AC, 20 mV/div, 50 ms/div, **Normal, borda de descida, −40 mV** ("caça-quedas"). Para a partida: DC, 0,5 V/div, 10 ms/div, Single (§6).
4. Ordem dos pontos: saída da PPQ → J18 → +3 da placa principal → **+3,3V_A1** → VDPLL (se mapeado) → +5,0V_D1 → R34. Em cada um, captura de comutação e de 120 Hz. Depois, o caça-quedas no +3,3V_A1 **durante** uma tentativa de login (§5, §7).
5. **A–B–A:** PPQ → ATX → PPQ, com o mesmo conjunto e os mesmos pontos. Em cada condição, o teste funcional de FireWire: velocidade `created device … S400/S200/S100` e a mensagem de login no Linux, ou Desativar/Ativar no XP (§7).
6. Registro: tela congelada (RUN), parâmetros ligados (RUN longo), foto do celular com uma etiqueta de papel no quadro, nome padronizado, uma linha da `matriz-bancada.csv` por foto (§8).
7. Critérios no +3,3V_A1: **chip 3,0–3,6 V instantâneo** (máx. absoluto 4 V); **manual Contex 3,20–3,40 V** em DC; ripple lido ≤ 40 mVpp = bom (classe ATX), 40–80 = dentro da PPQ, > 80 = fora. VDPLL deve ter ripple **≤** o do +3,3V_A1 (§9).
8. Teste de filtragem barato: um **adaptador em série no J2 da IMDB** (o conector de 4 vias que traz a alimentação), sem soldar nada na placa. Três níveis: F1 = capacitores no adaptador; F2 = indutor + capacitores (LC); F3 = LDO de 3,3 V alimentado pelo **5 V do próprio chicote** (§10).
9. F1 e F2 são seguros e reversíveis se montados desligados e com a polaridade conferida. F3 só é seguro **depois** de provar, com tudo desligado, que o 3,3 V da IMDB **não** está ligado ao +3 da placa principal pelo J21, e de testar o conjunto numa carga falsa. **Não** usar segunda fonte em paralelo, bateria com chave própria, nem injetar no PWTST (§10.6).
10. Interpretação: ripple cai muito com o filtro e o FireWire não muda → hipótese do ripple fica muito fraca. FireWire melhora com o filtro e volta a falhar sem ele (sem–com–sem) → evidência forte. O teste decisivo do Linux (06 §7) continua vindo **antes** (§11).

---

## 1. O que este roteiro decide e o que não decide

| Pergunta | Este roteiro responde? |
|---|---|
| O 3,3 V que chega à IMDB tem ripple de 120 Hz ou de 67/134 kHz acima do que a PPQ promete? | **Sim** |
| A ondulação de ~130 mV vista no multímetro é periódica, ligada à lâmpada/motor/ventoinha? | **Sim** (rolagem ou vídeo) |
| Há queda de dezenas de mV ou mais, com duração de ms, no instante de um login? | **Sim**, com o caça-quedas |
| A rampa de 3,3 V da IMDB é monotônica na partida? | **Sim** |
| A PPQ e a ATX diferem nesses quatro itens? | **Sim** (A–B–A) |
| Há picos de 20–100 ns, ground bounce, jitter no PLL ou no cristal? | **Não.** O instrumento não vê (§2) |
| O ripple é a causa do Código 10? | **Não sozinho.** Só a correlação com o resultado do FireWire (§7, §10) |

[fato, 06 §3–§4] Ruído aleatório ou queda de tensão não explicam bem "ROM sempre lida, login sempre falha". O único caminho físico vivo é **margem pior em S400 que em S100** (PLL, TPBIAS, terminação ou ruído no analógico do PHY). Por isso cada condição do A–B–A inclui o teste de velocidade do Linux.

---

## 2. O DSO152: o que ele faz e como configurar

### 2.1 Fatos do fabricante

| Item | Valor | Fonte |
|---|---|---|
| Banda / amostragem | 200 kHz / 2,5 MS/s | [fato, manual FNIRSI via manuals.plus] |
| Sensibilidade | 10 mV/div a 20 V/div, passos 1-2-5 | idem |
| Base de tempo | 10 µs/div a 50 s/div | idem |
| Entrada | ±40 V em 1x; ±400 V em 10x. O menu 1X/10X precisa bater com a chave da ponta | idem |
| Disparo | Auto / Normal / Single. **MODE curto** troca o modo; **MODE longo** troca subida/descida | idem |
| Acoplamento | AC / DC (ícone na tela) | idem |
| **RUN curto** | Roda / pausa (STOP congela a tela) | idem |
| **RUN longo** | Mostra/esconde os parâmetros detalhados | idem |
| Parâmetros | Vmax, Vmin, Vpp, Vrms, Vavg, Freq, Duty, Cycle (8 tipos) | [fato, manuals.plus ASIN B0C8N1ZV8Z] |
| **AUTO curto** | Ajuste automático; **não funciona abaixo de 45 Hz** | [fato, manual] |
| **AUTO longo** | Calibração da linha de base; fazer **com a ponta desligada ou em curto** | [fato, manual: "unplug the BNC probe, or short the positive and negative poles"] |
| Acessório padrão | **Ponta de jacaré** (MCX). A ponta 10x é vendida à parte | [fato, manuals.plus ASIN B0CD1WKP33, "Package contents"] |
| Bateria | 1000 mAh, ~4 h | [fato, manual] |
| Salvar tela | Não há função de salvar imagem nas páginas lidas | [fato por ausência; não verificado em firmware novo] |

**Não informados** [não verificado]: frequência de corte do acoplamento AC, número de divisões verticais, modo de detecção de pico, quanto a linha de base pode ser deslocada e o ruído próprio do aparelho em 10 mV/div. Os autotestes do §2.3 medem os três mais importantes.

### 2.2 Consequências práticas [dedução]

- **Use 1x.** Em 10x, 10 mV/div na tela viram 100 mV/div reais: inútil para ripple.
- **Perda de banda.** Aproximando por filtro de 1ª ordem, o 134 kHz aparece ~17 % menor (×0,83); o 2º harmônico (268 kHz), ~40 % menor. Para comparar com um limite, multiplique o Vpp lido no 10 µs/div por **1,2** (estimativa, não calibração).
- **Aliasing nas bases lentas.** Com ~300 pontos na tela, a 2 ms/div a taxa efetiva fica em ~10–15 kS/s. O 134 kHz vira uma "faixa" grossa ou ondas falsas. Regra de leitura: em 2 ms/div ou mais lento, **a espessura do traço** = conteúdo de alta frequência (amplitude desconhecida); **o vaivém do centro do traço** = o componente lento (120 Hz, quedas). Sem detecção de pico, um pico curto entre duas amostras **some**.
- **Vpp automático** soma tudo o que foi amostrado: ripple, ruído próprio, captação. Leia o Vpp só depois de saber a linha de base (§3.4).
- **DC no DSO152 não substitui o multímetro.** Para tensão DC, use o multímetro. O osciloscópio dá forma, mínimo e máximo relativos.

### 2.3 Autotestes antes de ir ao scanner (15 min, em cima da mesa)

1. **Calibração:** ponta em curto (ponta no próprio terra), AUTO longo. Anotar a data.
2. **Ruído próprio:** ponta em curto, AC, 10 mV/div, 10 µs/div, Auto, RUN longo. Anotar o Vpp. Este é o piso do aparelho.
3. **Corte do AC:** encostar a ponta numa pilha AA (1,5 V), AC, 0,5 V/div, 0,2 s/div, Auto. O traço salta e volta a zero. Medir o tempo até cair a ~37 % do salto (τ). **f_corte ≈ 1/(2π·τ)**. Exemplo: τ = 0,1 s → ~1,6 Hz. Se τ for curto (f_corte de dezenas de Hz), quedas lentas aparecem deformadas em AC: use DC para elas (§6, C5).
4. **Deslocamento da linha de base em DC:** ponta numa fonte de ~3,3 V (por exemplo, o 3,3 V de um ESP32 na bateria), DC, 0,2 V/div. Tentar levar o zero para baixo da tela com as setas. Se o 3,3 V couber na tela a 0,1–0,2 V/div, dá para medir **Vmin absoluto** em DC. Se não couber, use DC só a 0,5–1 V/div (rampa) e AC para ripple.
5. **Divisões verticais:** contar na tela. Com 8 divisões, 20 mV/div cobre ±80 mV; 10 mV/div, ±40 mV.

---

## 3. A ponta: técnica para milivolts

### 3.1 Por que importa

[fato, research/psu/08 §7.2: AN-1144 da ADI, SL Power, Bel, TI SSZTB25, Tektronix] O fio de terra longo da ponta é o maior erro em medição de ripple: ele forma um laço que capta o campo magnético da fonte e dos motores. A regra é **ponta e terra encostados no mesmo capacitor**, laço de ~1 cm.

[dedução] Dentro do 815mfp, a PPQ, o chicote, a lâmpada e os motores ficam a centímetros das placas. Uma garra jacaré de 15 cm pode mostrar dezenas de mV que não existem no trilho.

### 3.2 Três montagens, da melhor para a aceitável

| Montagem | Como | Quando |
|---|---|---|
| **A. Ponta 1x com mola de terra** | Ponta comum (MCX→BNC, se houver adaptador) com a chave em 1x. Tirar o capuz de gancho e a garra. Colocar a mola no anel de terra. Sem mola: 3 voltas de fio de cobre nu de 0,5 mm no anel, rabicho de ~1 cm | Melhor. Se o Rafael tiver uma ponta 1x/10x compatível |
| **B. Rabicho de par trançado soldado** | Dois fios finos (30 AWG, ~10 cm) trançados até 1 cm da ponta. Uma ponta soldada no terminal positivo do capacitor, a outra no terminal de GND **do mesmo capacitor**. Na outra extremidade, um conector de 2 vias (barra de pinos) onde entram as garras jacaré do DSO152, encostadas uma na outra | Bom e reversível (desoldar depois). **Soldar com tudo desligado** |
| **C. Garras jacaré trançadas** | Torcer os dois fios da ponta de jacaré um no outro até perto das garras. Garras no positivo e no GND do mesmo capacitor | Aceitável só se a linha de base (§3.4) der < 5 mVpp |

[dedução] O rabicho B tem uma vantagem de segurança: com o DSO152 **na bateria e sem cabo USB**, ele flutua. Se o conector de 2 vias entrar invertido, a leitura fica negativa, mas não há curto, porque o aparelho só toca o circuito por essa ponta. Com o cabo USB de carga ligado num carregador ou num PC, isso deixa de valer.

### 3.3 Onde encostar

- Sempre num **capacitor** ou em **pad/laço de teste**. Nunca nas pernas do IC6 (passo fino) [fato, estudo do chip §4].
- O GND tem de ser o GND **mais próximo** do ponto (a ponta do capacitor que vai ao plano de terra). Achar por continuidade **com tudo desligado** (§5.2).
- Na placa principal, o laço +3 fica a ~2 cm do GND5 [fato, mapa 02]. Para ripple, prefira o GND de um capacitor SMD vizinho ao laço, achado por continuidade com o GND5.

### 3.4 Linha de base (obrigatória em cada ponto)

Com o scanner **ligado e funcionando**, encostar ponta **e** terra no mesmo pad de GND, ao lado do ponto que vai medir, com o fio na mesma posição. AC, 10 mV/div, 10 µs/div e depois 2 ms/div.

| Vpp da linha de base | O que fazer |
|---|---|
| < 5 mVpp | Medições válidas |
| 5–15 mVpp | Válidas só para leituras ≥ 4× a linha de base. Encurtar o laço, afastar o fio do chicote da PPQ |
| > 15 mVpp | Não medir. Trocar de montagem (C → B → A) |

Fotografar a linha de base de cada ponto. Sem ela, um "ripple" de 30 mV não prova nada.

---

## 4. Segurança

1. **Nada no primário da PPQ** (capacitor grande, FAN4803, dissipador, ponte, fusível) [fato, research/noite-2026-12-06/20 §0].
2. DSO152 **na bateria**, **cabo USB fora**. Notebook do console e host FireWire: se possível, também na bateria [fato, 06 §8.2].
3. Prender, soldar ou trocar a ponta só com o **scanner desligado e fora da tomada**, salvo o rabicho B já soldado (§3.2).
4. Antes de ligar o cabo FireWire, medir P11 do 06: tensão CA e CC entre o chassi do scanner e o chassi do PC, **cabo fora**. Dezenas de volts CA = parar e ligar os dois na mesma régua aterrada.
5. **Não retirar o J18 com o scanner energizado** [fato, revisão §5 etapa C]. Ao trocar de fonte, desligar, tirar da tomada e confirmar com o multímetro que +3 e +5 caíram a ~0 V.
6. Nunca encostar a garra de terra num trilho com o DSO152 ligado ao USB.

---

## 5. Pontos de medição

### 5.1 Tabela de pontos

| Código | Ponto | Referência (GND) | DC esperado (multímetro) | Fonte do valor |
|---|---|---|---|---|
| **S0** | Saída da PPQ, fios do 3,3 V e GND no conector de saída, método Mean Well (par trançado de ~30 cm com 0,1 µF + 47 µF na ponta) | GND do mesmo conector | 3,20–3,40 V (±3 %) | [fato, PPQ-1003 spec, via research/psu/08 §6.1] |
| **J18-3** | Fio do 3,3 V no J18, por trás do conector | Fio de GND do **mesmo** conector | 3,20–3,40 V | Pinagem do J18 **NÃO VERIFICADA**: confirmar com multímetro, desligado |
| **MB+3** | Alça prata "+3" da placa principal | GND de capacitor vizinho (ou GND5 para DC) | 3,20–3,40 V | [fato, manual 3.7.1 via research/noite-2026-12-06/20] |
| MB+5 | Laço "+5" | idem | 4,90–5,20 V | idem |
| MB5C | Laço "5V_CAM" | idem | 5,10–5,30 V | idem |
| **IM33** | **+3,3V_A1** da IMDB (à direita do IC6) | GND_T1, ou GND de capacitor ao lado | **3,20–3,40 V** | [fato, manual Contex §3.9.1, registro de testes] |
| IM33b, IM33c | Dois capacitores de 3,3 V em lados opostos do IC6 | GND do mesmo capacitor | iguais ao IM33 ±30 mV | [fato, 06 P7; estudo do chip M1] |
| **IMPLL** | Capacitor do VDPLL (pino 113), **se já mapeado** (06 P6) | GND do mesmo capacitor | ≈ IM33 | [fato, 06 P9] |
| **IM5** | +5,0V_D1 | GND_T1 | 5,00–5,20 V | [fato, manual Contex] |
| **IMR34** | R34, lado de cima | GND_T1 | 5,10–5,30 V | idem |
| J2 | Pinos do conector de alimentação de 4 vias da IMDB | — | Mapear (§10.2) | [fato, manual Contex: "a alimentação entra pelo J2 (4 pinos)"] |

[medido, registro de testes 17h05–17h10] Com a PPQ: IM33 = 3,17–3,30 V antes de parafusar a IMDB; **3,20–3,35 V depois**. IM5 = 5,17–5,30 V antes; 5,32 V depois. IMR34 = 5,35 V depois. [dedução] IM5 e IMR34 já passam um pouco do topo da faixa do manual. Anotar e comparar com a ATX.

### 5.2 Preparação dos pontos (desligado, 30–45 min)

1. Fotografar a IMDB e a região dos laços da placa principal (já existe o mapa 02).
2. Achar por continuidade, contra GND_T1, a ponta de GND de um capacitor ao lado de cada ponto da IMDB. Marcar na foto.
3. Se for usar a montagem B, soldar os rabichos em IM33 e IM5 (os dois mais importantes) e, se possível, em MB+3. Fios presos com fita kapton, longe do dissipador e de partes móveis.
4. Conferir que nenhum fio passa por cima do chicote da PPQ (antena).

---

## 6. Capturas: configuração exata

Todas em **1x**. "Nível" = tensão de disparo relativa ao zero da tela (em AC, o zero é a média).

| Código | Para quê | Acopl. | V/div | Tempo/div | Disparo (modo, borda, nível) | Leitura |
|---|---|---|---|---|---|---|
| **C0** | Linha de base (§3.4) | AC | 10 mV | 10 µs e 2 ms | Auto | Vpp < 5 mV |
| **C1** | Rampa de partida | DC | 0,5 V (1 V se não couber) | 10 ms; repetir a 50 ms | **Single, subida, 1,5 V** | Monotônica? Tempo de 10 % a 90 %? Sobressinal? Patamar ou recuo? |
| **C2** | Comutação da PPQ (67/134 kHz) | AC | 20 mV (10 mV se < 30 mVpp) | **10 µs** | Auto; se instável, **Normal, subida, +10 mV** | Vpp, Freq. Forma triangular/serrote = filtro de saída. Conferir alias: trocar para 20 e 50 µs/div; a frequência aparente tem de se manter |
| **C3** | 120 Hz (filtro primário/PFC) | AC | 20 mV | **2 ms** | Auto (AUTO não serve abaixo de 45 Hz; ajustar à mão) | Vaivém do centro do traço; período ≈ 8,3 ms (≈ 4 div) |
| **C4** | Ondulação lenta (~130 mV no multímetro) | AC; se o corte do AC for alto (§2.3), DC a 0,1–0,2 V/div | 50 mV | **0,2 s** (rolagem); 1 s para ver ciclos longos | Auto | Periódica? Coincide com lâmpada, motor, ventoinha? Gravar **vídeo** de 30–60 s narrando os eventos |
| **C5** | **Caça-quedas** durante um evento | AC (DC a 0,1–0,2 V/div se o AC deformar) | 20 mV | **50 ms** (repetir a 5 ms se pegar algo) | **Normal, descida, −40 mV** | Se disparar: profundidade e duração da queda. Se nunca disparar: nenhuma queda > ~40 mV com duração ≳ 1 ms (amostras a 50 ms/div são espaçadas) |
| **C6** | Pico para cima | AC | 20 mV | 50 ms | Normal, **subida, +40 mV** | Sobressinal na carga saindo (motor parando) |
| **C7** | TPBIAS (06 P8/R6), cabo ligado | AC | 10 mV | 10 µs e 1 ms | Auto | Ruído no bias maior que no IM33 = suspeitar do capacitor de 1 µF |

Observações:
- **C1** em cada partida do A–B–A, sempre no **mesmo ponto** (IM33 é o mais útil para o FireWire; MB+3 para a CPU). [fato, T1 §14.2] O TSB43AA82 precisa de VCC 3,0–3,6 V e XRESETP ≥ 2 ms; com 1 canal não dá para ver os dois juntos. Uma rampa monotônica que cruza 3,0 V e estabiliza é o que se consegue verificar.
- **C5 é a captura que liga a fonte ao login.** Deixar armada no IM33 enquanto o host tenta o login (§7, passo 6).
- Não sondar o cristal X2 nem os pares TPA/TPB [fato, 06 §9.3; revisão §5 etapa B].

---

## 7. Passo a passo com a comparação A–B–A

### 7.0 Antes da sessão

- **Fazer primeiro o teste do Linux** (06 §7; roteiro research/firewire-2026-12-08/04). Se o Linux já der `S400` e `ORB reply timed out, rcode 0x00`, a camada física está absolvida para o login, e este roteiro cai de prioridade: fica só como verificação da fonte.
- Congelar o conjunto: placa principal, IMDB (a do Rafael, parafusada e aterrada), firmware, cabo FireWire, porta do scanner, host, porta do host, painel e DIPs. Nada disso muda durante o A–B–A [fato, revisão §5 etapa A/C].
- A ATX: conferir antes, **sob carga de teste**, que +3,3 V e +5 V estão na faixa. [fato, revisão §1] A ATX do teste anterior deu trilhos abaixo da faixa do manual. Se a ATX der IM33 mais de 50 mV abaixo do que a PPQ dá, a comparação mistura "ripple" com "nível DC". Anotar o nível de cada uma.

### 7.1 Sequência por condição (≈ 60–90 min cada)

Condições: **A1 = PPQ**, **B = ATX**, **A2 = PPQ de novo**.

1. **Desligado:** fonte da condição ligada aos plugues originais do chicote. Rabicho ou ponta no IM33. DSO152 em C1.
2. **Partida 1:** ligar pela chave traseira. Anotar: partiu/não partiu, tempo desligado antes, foto da C1. Repetir até **5 partidas** (triagem, não estatística [fato, revisão §5 etapa C]). Entre partidas: desligar, esperar os trilhos caírem, aguardar o mesmo intervalo (ex.: 60 s).
3. **Aquecimento:** deixar o scanner chegar ao estado de sempre (NOT_READY ou pronto) e esperar 5 min.
4. **DC (multímetro):** IM33, IM33b, IM33c, IM5, IMR34, MB+3, MB+5. Anotar mínimo e máximo em 30 s.
5. **Ripple, ponto por ponto,** nesta ordem: **IM33 → IMPLL → IM5 → IMR34 → MB+3 → J18-3 → S0**. Em cada ponto: C0 (linha de base), C2, C3. No IM33, também C4 com vídeo. Trocar de ponto com o scanner **desligado** (salvo rabichos já soldados). Se o tempo apertar, fazer só IM33, IM5 e S0.
6. **FireWire + caça-quedas:** ponta no IM33, C5 armada (Normal, descida, −40 mV). Ligar o cabo FireWire (depois do P11). No Linux: `dmesg -wT` gravando; anotar a velocidade em `created device … S___` e a mensagem do login. No XP: Desativar/Ativar. Repetir **5 vezes** (desligar e religar o cabo **com o scanner desligado** entre trocas de porta; na mesma porta, basta o replug do lado do host). Anotar se a C5 disparou em cada tentativa e fotografar.
7. Repetir a C5 com **C6** (pico para cima) numa das tentativas.
8. **Desligar**, tirar da tomada, confirmar trilhos a ~0 V, trocar a fonte.

### 7.2 Como ler o A–B–A

| A1 / B / A2 | Leitura [dedução] |
|---|---|
| Ripple e FireWire iguais nas três | A fonte não muda nada mensurável neste instrumento. Hipótese do ripple fraca (salvo alta frequência, invisível) |
| Ripple claramente menor em B; FireWire igual (sem login, mesma velocidade) | **Enfraquece muito** o ripple de baixa/média frequência como causa |
| FireWire melhor em B (S400 aparece, ou login passa) e volta a falhar em A2 | **Evidência forte** de alimentação. Depois, o teste de filtragem (§10) separa ripple de nível DC, rampa e ordem dos trilhos |
| FireWire melhor em B e continua melhor em A2 | Algo mudou no meio (reencaixe, temperatura, cabo). Repetir antes de concluir |
| Partida ruim só com a PPQ, FireWire igual | Confirma: partida ruim ≠ camada física ruim [fato, 06 §4] |

---

## 8. Como registrar

### 8.1 Foto da tela

1. Ligar os parâmetros (**RUN longo**) para mostrar Vpp, Vmax, Vmin, Freq na tela.
2. Congelar (**RUN curto** → STOP) antes da foto. Nas capturas Single, a tela já congela.
3. Pôr no quadro uma **etiqueta de papel** com: condição (A1/B/A2), ponto (IM33…), captura (C2…), hora.
4. Foto perpendicular, sem reflexo, com a tela inteira (os ícones de 1X, AC/DC, V/div, tempo/div e disparo precisam aparecer).
5. Nome do arquivo: `AAAAMMDD-HHMM_<condição>_<ponto>_<captura>.jpg`, por exemplo `20261208-1012_A1_IM33_C2.jpg`. Linha de base: `…_IM33_C0.jpg`.
6. C4 e C5 lentos: **vídeo** de 30–60 s, narrando em voz alta ("motor agora", "Ativar agora").

### 8.2 Planilha

Uma linha da `research/firewire/matriz-bancada.csv` por captura. Colunas que este roteiro preenche: `condicao_A1_B_A2`, `fonte`, `tempo_desligado_s`, `instrumento` ("DSO152 1x bateria"), `sonda_banda_acoplamento` ("jacaré trançado / rabicho / mola; 200 kHz; AC"), `referencia_gnd` ("GND de C__ ao lado"), `ponto_medida`, `v_dc` (multímetro), `v_min_observado`, `v_max_observado`, `ripple_mvpp_banda_declarada` (ex.: "34 lido / 200 kHz / base 3"), `rampa_ms`, `partiu`, `login_resultado`, `oscilograma` (nome da foto), `observacoes`. **Campo vazio = não medido, nunca zero** [fato, revisão §7].

Anotar sempre o Vpp **lido** e o Vpp da **linha de base** do mesmo ponto. A correção ×1,2 entra só na interpretação.

---

## 9. Critérios numéricos

### 9.1 +3,3V_A1 (IM33) e vizinhos, que alimentam o TSB43AA82

| Grandeza | Bom | Atenção | Fora / suspeito | Base |
|---|---|---|---|---|
| DC (multímetro) | 3,25–3,35 V | 3,20–3,25 ou 3,35–3,40 V | < 3,20 ou > 3,40 V | Manual Contex 3,3 ±0,1 V [fato] |
| Valor instantâneo (DC − Vpp/2 e DC + Vpp/2, ou Vmin/Vmax em DC) | ≥ 3,20 e ≤ 3,40 V | 3,0–3,2 V | **< 3,0 V ou > 3,6 V** em qualquer instante; > 4 V = máx. absoluto | TSB43AA82 VCC 3,0–3,6 V, VDD máx. abs. 4 V [fato, T1 §14.1–14.2] |
| Ripple de comutação (C2), Vpp **lido** | ≤ 40 mVpp (≈ ≤ 50 real: classe ATX) | 40–80 mVpp (≈ 50–100 real: dentro da PPQ) | > 80 mVpp lido (≈ > 100 real) **na placa** | ATX +3,3 V 50 mVpp; PPQ 100 mVpp [fato, research/psu/08 §6] + correção de banda [dedução] |
| 120 Hz (C3), Vpp do centro do traço | ≤ 20 mVpp | 20–40 mVpp | > 40 mVpp, ou crescendo com a carga | Heurística [dedução]; PPQ/ATX incluem 120 Hz no limite total |
| Diferença DC entre IM33, IM33b, IM33c | < 30 mV | 30–50 mV | > 50 mV | 06 P7 [dedução] |
| Quedas no evento (C5) | Nenhum disparo a −40 mV | Quedas de 40–100 mV, sem correlação com o login | Queda que leve o instantâneo abaixo de 3,20 V, ou **qualquer queda que coincida com as tentativas de login** | [dedução] |
| Rampa (C1) | Monotônica, 10–90 % em ≤ 50 ms, sobressinal < 0,1 V | Patamar curto sem recuo | Recuo, degrau para trás, nova tentativa, ou sobressinal > 3,6 V | PPQ declara 50 ms; ATX 0,1–20 ms e < 10 % de sobressinal [fato, psu/08 §6] |
| VDPLL (IMPLL) | Ripple **menor** que no IM33 (há filtro) | Igual ao IM33 e ≤ 30 mVpp | Igual ou **maior** que no IM33 e > 30 mVpp | TI pede ferrite + 10/1/0,01/0,001 µF no PLL [fato, SLLA117 via psu/10]; limite numérico é heurística |

[fato, T1; TSB41AB1 via 06 §5.4] Nenhum documento lido dá um número de ripple máximo para o PLL do TSB43AA82. Os limites de ripple acima vêm das **fontes** (PPQ, ATX), não do chip. Para o chip, o único limite numérico é a faixa 3,0–3,6 V.

### 9.2 5 V da IMDB e placa principal

| Ponto | DC | Ripple C2 lido | Base |
|---|---|---|---|
| IM5 (+5,0V_D1) | 5,00–5,20 V | ≤ 40 bom; ≤ 80 PPQ | Manual Contex; PPQ CH2 100 mVpp, ATX 50 [fato] |
| IMR34 | 5,10–5,30 V | idem | Manual Contex |
| MB+3 | 3,20–3,40 V | idem 9.1 | Manual 3.7.1 |
| MB+5 | 4,90–5,20 V | idem | Manual 3.7.1 |
| MB5C | 5,10–5,30 V | idem | Manual 3.7.1 |
| S0 (saída da PPQ, método Mean Well) | 3,20–3,40 V | ≤ 80 lido (≈ 100 real) | PPQ spec [fato]. Se S0 passa e IM33 não, o problema está no chicote/J2/filtro da IMDB |

### 9.3 Regras de decisão [dedução]

- **Localizar:** compare o Vpp de S0 → J18-3 → MB+3 → IM33. Ripple que **cresce** pelo caminho = chicote, contato ou desacoplamento local ruim. Ripple igual em todos = vem da PPQ.
- **Leitura válida** só se ≥ 4× a linha de base do mesmo ponto.
- **"Nada visto"** = "inconclusivo para eventos rápidos", nunca "trilho limpo" [fato, 06 §8.3; revisão §5 etapa B].

---

## 10. Teste de filtragem barato para a hipótese do FireWire

### 10.1 A ideia

Se o ruído da alimentação estiver tirando margem do PHY em S400, **limpar só o 3,3 V da IMDB** deveria mudar o resultado do FireWire, sem mexer no resto do scanner. Se o 3,3 V ficar visivelmente mais limpo (medido com o DSO152) e o FireWire não mudar, a hipótese perde força.

[fato, revisão §5 etapa C] O plano vigente proíbe "alimentar somente a IMDB com duas fontes simplesmente ligadas em paralelo" e adia a injeção local "até demonstrar isolamento do trilho e ausência de retroalimentação". As opções abaixo foram desenhadas para **respeitar** essa regra: nenhuma liga duas fontes no mesmo trilho, e a mais forte (F3) só entra depois de provar o isolamento (§10.2).

### 10.2 Pré-condições (desligado, sem cabo FireWire, fonte fora da tomada)

| # | Verificação | Como | Resultado e consequência |
|---|---|---|---|
| Q1 | Identificar o **J2** da IMDB: tipo de conector, cor de cada fio, de onde vem o chicote (direto da PPQ ou da placa principal) | Foto + seguir o chicote | Sem isso, nada do §10 |
| Q2 | Qual pino do J2 é 3,3 V, 5 V e GND | Continuidade, **J2 desplugado**: cada pino do J2 da IMDB contra IM33, IM5 e GND_T1 | ≈ 0 Ω identifica cada pino. [dedução] Se nenhum pino do J2 der ≈ 0 Ω para IM33, o 3,3 V é gerado **na própria IMDB** a partir do 5 V. Aí F2 e F3 mudam de alvo (filtrar o 5 V). Anotar e parar para replanejar |
| Q3 | **Isolamento do 3,3 V da IMDB em relação à placa principal** | IMDB encaixada no J21 e parafusada, **J2 desplugado**, J18 plugado mas PPQ fora da tomada. Ohmímetro entre IM33 e MB+3; depois diodo nos dois sentidos | **≈ 0–2 Ω:** os 3,3 V estão ligados pelo J21 → F3 **proibido** (seria LDO em paralelo com a PPQ); F2 fica pouco eficaz; só F1. **kΩ, ou leitura de diodo (0,3–0,7 V num sentido):** trilho separado; a leitura de diodo é o caminho pelas proteções de E/S → F2 e F3 possíveis, com o cuidado de sequência do §10.5 |
| Q4 | O J2 alimenta só a IMDB? | Seguir o fio do 3,3 V do J2 até a fonte: há emenda para outra carga? | Se houver emenda, o adaptador interrompe só o ramo da IMDB, o que é o desejado. Anotar |

### 10.3 O adaptador do J2 (base das três opções)

Um **cabo extensor curto** (~10 cm) com um conector macho igual ao do chicote numa ponta e um conector fêmea igual ao do J2 na outra. Os fios de GND e 5 V passam direto. O fio de 3,3 V passa pelo filtro. Montado fora do scanner, conferido com o multímetro, e encaixado **com tudo desligado**. Para desfazer: tirar o adaptador e plugar o chicote original.

[dedução] Isso evita soldar na IMDB e coloca o filtro na entrada da placa. Se não houver conector de reposição, a alternativa é soldar os componentes de F1 nos pads de IM33/GND_T1 (§10.4, variante), que também se desfaz.

### 10.4 F1 — capacitores (o mais simples)

**Montagem:** no adaptador, do lado da IMDB, entre 3,3 V e GND: **1 × 1000 µF / 10 V eletrolítico de baixa ESR** (ou 470 µF de polímero) **+ 1 × 10 µF cerâmico X7R + 1 × 100 nF cerâmico**, terminais de ≤ 1 cm.
Variante sem adaptador: os mesmos capacitores soldados com terminais curtos em IM33 e no GND do capacitor vizinho (desligado).

**Por que pode funcionar [dedução, estimativa]:** o chicote tem indutância (ordem de 0,5–1 µH por metro de par). No 134 kHz, 0,7 µH dão ~0,6 Ω de reatância. Com um capacitor de ~0,04 Ω de ESR na ponta, forma-se um divisor de ~1/15, isto é, ~−24 dB sobre o ripple que **vem da fonte**. No 120 Hz, o efeito é pequeno. Sobre ruído **gerado na própria IMDB** (ground bounce, PLL), o efeito é quase nulo: esse ruído precisa de desacoplamento junto ao pino, que este teste não alcança.

**Segurança:**
- Polaridade do eletrolítico conferida duas vezes (invertido, ele aquece e pode estourar).
- Tensão nominal ≥ 6,3 V (10 V preferível).
- Colocar e tirar **só desligado**. Ligar um capacitor descarregado num trilho energizado gera um afundamento brusco.
- Corrente de carga na partida: 1000 µF × 3,3 V / 50 ms ≈ 66 mA. Desprezível perto dos 15 A da PPQ [dedução; rampa de 50 ms, fato da spec].
- **Seguro e reversível: sim.**

### 10.5 F2 — filtro LC no fio de 3,3 V (passivo, mais forte)

**Montagem:** no adaptador, **indutor de 10 µH em série no fio de 3,3 V** (corrente de saturação ≥ 2 A, resistência DC ≤ 30 mΩ), seguido dos capacitores de F1 do lado da IMDB.

**Contas [dedução]:**
- Ressonância: f₀ = 1/(2π√(10 µH × 1000 µF)) ≈ **1,6 kHz**. Acima dela a atenuação cresce ~40 dB por década: no papel, ~75 dB no 134 kHz. Na prática, a ESR e a indutância dos capacitores limitam a algo como 20–40 dB.
- No 120 Hz (abaixo de f₀) **não atenua**. O LC não serve para o ripple de rede.
- **Pico na ressonância:** Q ≈ √(L/C)/ESR = 0,1 Ω / 0,04 Ω ≈ 2,5, ou seja, ruído perto de 1,6 kHz pode **dobrar**. Para amortecer, pôr em paralelo um ramo de **1 Ω (½ W) em série com 1000 µF**. Isso derruba o Q para ~0,1.
- Queda DC: I × 30 mΩ. Com 0,5 A, ~15 mV. Conferir IM33 ≥ 3,20 V com o filtro.
- Degrau de carga: ΔV ≈ ΔI × √(L/C) ≈ 0,2 A × 0,1 Ω = 20 mV. Aceitável.

**Pré-requisito:** Q3 com trilho separado. Se os 3,3 V estiverem ligados pelo J21, a corrente contorna o indutor pela placa principal, e F2 vira um F1 caro. Não há risco elétrico; só perde o sentido.

**Seguro e reversível: sim.** A sequência de energização não muda: é a mesma fonte, com um filtro passivo no meio.

### 10.6 F3 — LDO de 3,3 V alimentado pelo 5 V do próprio chicote (o mais limpo)

**Esquema** (tudo dentro do adaptador):

```
J2 lado do chicote                                   J2 lado da IMDB
  5 V ──┬──────────────────────────────────────────────── 5 V (passa direto)
        └─ fusível 0,75–1 A ─ 10 µH ─┬─ IN  LDO 3,3 V  OUT ─┬──────── 3,3 V
                                     470 µF               22 µF tântalo
                                     │        GND          + 100 nF
  GND ───────────────────────────────┴────────┴────────────┴──────── GND
  3,3 V do chicote ── isolado com termorretrátil (NÃO conectado)
```

**Por que alimentar pelo 5 V do chicote, e não por uma fonte à parte [dedução]:**
- O LDO liga e desliga **junto** com a PPQ (ou a ATX). Não aparece uma segunda chave nem uma segunda tomada.
- O terra é o mesmo de sempre: não cria laço de terra nem uma terceira fonte chaveada no chassi.
- O 3,3 V do chicote fica **desligado**, então não há duas fontes no mesmo trilho, desde que Q3 confirme o isolamento.
- Uma fonte independente (bateria ou fonte de bancada com chave própria) cria um problema pior: a IMDB ligada antes ou depois da placa principal. Os sinais do J21 alimentariam o chip desligado pelas proteções, e o XRESETP poderia ser liberado antes de o 3,3 V da IMDB existir [fato, T1: XRESETP ≥ 2 ms com VCC válido]. **Não fazer.**

**Peças e limites:**
- LDO tipo **AMS1117-3,3** (módulo comum): queda máxima de **1,3 V na corrente máxima**, e a folha pede **22 µF de tântalo sólido** na saída para estabilidade em todas as condições [fato, datasheet AMS1117 via openimpulse/alldatasheet]. Com IM5 em 5,17–5,32 V, a folga é de ~0,6 V acima do pior caso de queda. Serve. A tolerância de saída (~±1–2 % [não verificado nesta folha]) cai dentro de 3,20–3,40 V.
- **Corrente da IMDB: desconhecida.** Nenhum documento lido dá o consumo do TSB43AA82. **Medir antes:** com o adaptador de F1, pôr o multímetro em série no fio de 3,3 V, na escala de **10 A** (a de mA tem queda maior e fusível pequeno; se o fusível abrir com o scanner ligado, a IMDB perde a alimentação de repente). Essa medida, sozinha, já é um dado novo.
- Dissipação: (5,25 − 3,3) × I. Com 0,3 A, ~0,6 W: o módulo esquenta, mas aguenta. Acima de 0,5 A (~1 W), usar dissipador ou outro regulador.
- Rejeição de ripple: boa em 120 Hz, piorando em alta frequência [dedução; conferir a curva na folha]. Por isso o LC de entrada (10 µH + 470 µF) fica **antes** do LDO.

**Montagem e ensaio fora do scanner (obrigatório):**
1. Montar o adaptador. Conferir com o multímetro: nenhum curto entre 3,3 V, 5 V e GND; o 3,3 V do chicote isolado; pinos na ordem do J2 (Q2).
2. Alimentar a entrada com 5,2 V de qualquer fonte de 5 V, com uma **carga falsa** de 10 Ω / 2 W na saída (≈ 330 mA). Deixar 30 min. Conferir 3,25–3,35 V, temperatura do LDO e ripple com o DSO152 (C2 e C3).
3. Desligar a entrada e ver a saída cair sem oscilar (C1 na descida).

**Risco que sobra [dedução]:** se o LDO falhar em curto entre entrada e saída, o 3,3 V da IMDB vai a ~5,2 V, acima do máximo absoluto de 4 V do chip [fato, T1 §14.1]. É raro, mas irreversível. O ensaio de 30 min reduz o risco de defeito de fabricação. Um zener de 3,9 V / 1 W na saída, com o fusível na entrada, ajuda pouco: o joelho do zener é mole, e ele grampeia acima de 4 V com corrente alta. Não conte com ele como proteção.

**Seguro e reversível?** **Reversível: sim** (tira o adaptador). **Seguro: sim, com condições:** Q3 provando o trilho separado, polaridade e pinagem conferidas, ensaio em carga falsa feito, corrente medida dentro da capacidade do LDO. Sem uma dessas condições, **não fazer**.

### 10.7 O que **não** fazer

- Ligar uma segunda fonte ou LDO no IM33 **com o J2 original ainda plugado** (duas fontes no mesmo trilho).
- Alimentar a IMDB por bateria ou fonte de bancada com **chave independente** (sequência e reset, §10.6).
- Aplicar tensão externa no **PWTST (1,8 V)** [fato, revisão §2: "Não aplicar alimentação externa ao PWTST"].
- Cortar trilha, levantar pino ou dessoldar componente da IMDB.
- Plugar ou desplugar o J2 ou o adaptador com o scanner ligado.
- Acrescentar capacitores direto nos pinos do IC6 (passo fino).

### 10.8 Protocolo e interpretação

Sequência **sem → com → sem** (o mesmo A–B–A, agora com o filtro), sempre com a PPQ, e o mesmo teste funcional do §7.1 passo 6 (5 tentativas, Linux com velocidade e mensagem do login). Em cada condição, C2 e C3 no IM33 para provar que o filtro limpou.

| Ripple no IM33 com o filtro | FireWire com o filtro | Leitura [dedução] |
|---|---|---|
| Caiu bastante (ex.: ÷3 ou mais no C2) | Igual (sem login, mesma velocidade) | **Hipótese do ripple vindo da fonte fica muito fraca.** Continua aberto só ruído gerado na própria IMDB, que este teste não alcança |
| Caiu bastante | **Melhor** (S400 aparece, login passa) e volta a falhar sem o filtro | **Evidência forte.** Solução definitiva: filtro permanente ou fonte melhor |
| Não caiu | — | O ruído não vem pelo J2: vem do terra, de captação na medição ou da própria placa. Rever a linha de base (§3.4) e o aterramento da IMDB |
| Caiu, e o FireWire muda nas duas direções de forma aleatória | — | Intermitência: ampliar para 10–20 tentativas por condição antes de concluir |

---

## 11. Onde isto entra na ordem da bancada

1. Linux no iMac (06 §7; roteiro 04). **Decide se vale continuar por aqui.**
2. Se der S100/S200, ou `management write failed` 0x14/0x10/0x05: este roteiro, §7 (A–B–A com DSO152).
3. Se o A–B–A apontar a fonte, ou não for conclusivo: Q1–Q3 e depois F1 → F2 → F3 (§10).
4. Se der S400 e `ORB reply timed out, rcode 0x00`: a camada física está absolvida para o login. A fonte continua merecendo reparo pela **partida**, mas sai da investigação do Código 10.

---

## Fontes

Documentos do projeto: `research/firewire-2026-12-08/06-camada-fisica-alimentacao.md` (§3–§10; matriz R1–R7, pontos P1–P12), `research/psu/08-load-requirements-and-ripple-measurement.md` (PPQ 100 mVpp; ATX 50 mVpp; regras de ponta da ADI AN-1144, SL Power, Bel, TI SSZTB25, Tektronix, LeCroy, TDK-Lambda), `research/psu/10-firewire-and-supply-noise.md` (TI SLLA117, TSB41AB1, FWDG), `docs/pt-BR/firewire-ti-estudo-chip.md` (pinagem PGE, M1–M6), `docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md` (T1: VCC 3,0–3,6 V, máx. abs. 4 V, XRESETP ≥ 2 ms; regra contra fontes em paralelo e contra alimentação no PWTST), `docs/pt-BR/hp815mfp-registro-de-testes.md` (pontos de teste da IMDB, J2 de 4 pinos, medições de 17h05–17h10), `research/noite-2026-12-06/20-osciloscopio-partida.md` (segurança, tolerâncias da placa principal), `hardware/maps/02_testpoints_tensao.png`, foto `hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg` (X2 24,576 MHz, região do cristal), `research/firewire/matriz-bancada.csv` (colunas).

Web (lidas em 7–8/dez/2026):
- FNIRSI DSO152, manual (botões, AUTO < 45 Hz, calibração com ponta em curto, especificações): https://manuals.plus/fnirsi/dso152-digital-oscilloscope-manual
- FNIRSI DSO152, manual de revenda (conteúdo da caixa com ponta de jacaré; MODE longo = borda; RUN longo = parâmetros): https://manuals.plus/asin/B0CD1WKP33
- FNIRSI DSO152, parâmetros de medição (Vmax, Vmin, Vpp, Vrms, Vavg, Freq, Duty, Cycle): https://manuals.plus/asin/B0C8N1ZV8Z
- FNIRSI, página do produto: https://www.fnirsi.com/products/dso-152
- AMS1117, datasheet (queda máx. 1,3 V na corrente máxima; 22 µF de tântalo sólido na saída): http://www.openimpulse.com/blog/wp-content/uploads/wpsc/downloadables/AMS1117-Linear-Voltage-Regulator-Datasheet.pdf e https://www.alldatasheet.com/datasheet-pdf/pdf/49118/ADMOS/AMS1117.html

Não encontrado: consumo de corrente do TSB43AA82 (nem na busca, nem nos documentos do projeto) e qualquer número de ripple máximo para o PLL do chip.
