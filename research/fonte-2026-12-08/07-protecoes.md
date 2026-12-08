# 07 — Proteções da PPQ-1003D e o sintoma "replugar o J18 sem cortar a rede faz partir"

Data: 8/dez/2026 (escrito na noite de 7→8). Só leitura de arquivos do repositório, da foto do primário e de páginas web. **Nada foi medido nem tocado na fonte nesta tarefa.**

Lido antes: `research/psu/01`, `03`, `07`, `12`, `13`, `14`, `15`; `research/equivalentes-erros/02`, `06`, `07`, `08`; `research/noite-2026-12-06/24-teoria-partida.md`; `docs/pt-BR/hp815mfp-registro-de-testes.md`; `design/psu-v2/01-requirements.md`; `research/fonte-2026-12-08/01-inventario-e-historico.md`; foto `hardware/photos/psu-crops/primary-controller-area_FAN4803_SCR1_C9_ZD8_RTH1_bulk-cap.jpg`.

Rótulos: **[fato]** = lido numa fonte citada ou visto na foto. **[relato]** = afirmado por terceiros (fórum). **[dedução]** = raciocínio meu, a confirmar na bancada.

---

## ALTA TENSÃO — ler antes de qualquer teste

- **O primário da PPQ-1003D é rede elétrica.** Tudo do lado do CN1 (entrada AC), do FAN4803, do **SCR1**, dos dois TO-220 e do capacitor principal até o rasgo de isolação sob U1/U2 está ligado à rede. Depois do PFC o barramento fica em **~380–400 V DC**, e o capacitor principal pode guardar carga **por minutos** depois de tirar da tomada. [fato: `research/psu/07` §8; TDK manda esperar alguns minutos para os capacitores descarregarem, `research/psu/14` §4.1]
- **Nunca** ligar o DSO152, o ESP32, a fonte ATX ou a garra de terra de nada em ponto do primário. A garra de terra liga o primário ao terra. Medições no primário: **só com a fonte fora da tomada** e o capacitor principal descarregado (medir com o multímetro em DC antes de tocar; descarregar com resistor de ~2,2 kΩ 5 W com pontas isoladas, nunca com chave de fenda).
- Fonte na bancada: sobre superfície isolante, presa por espaçadores, com uma tampa de acrílico ou plástico sobre o primário, alimentada por régua com chave e fusível, em tomada com DR. Transformador isolador 1:1 é o ideal para qualquer coisa além do secundário.
- Resistores de carga fictícia **esquentam até queimar a pele** (11–13 W no 5 V). Montar sobre chapa metálica ou cerâmica, longe de fios e dos eletrolíticos da fonte.
- **Parar de replugar o J18 com a fonte ligada** como rotina: estanho não deve abrir/fechar corrente, a ordem dos pinos é aleatória e há pico por ressonância do cabo [fato: `research/psu/07` §6]. Além disso (seção 2.2 abaixo) **desconectar** a carga com a fonte ligada é justamente o que pode disparar a OVP.

---

## Resumo (10 linhas)

1. Proteções da PPQ-1003D: **OVP com trava** (3,3 V e 5 V; zeners no secundário → 2º optoacoplador → **SCR1 BT169D no primário**), **sobrecarga/curto** por limite de corrente no primário (corrente constante nas fichas de 2012+, **hiccup na ficha antiga da CUI**, mais próxima da nossa placa de 2001–2003), **limites internos do AN7924** no 24 V, proteções internas do FAN4803 (UVLO, OVP de VCC do PFC, limite pulso a pulso). **Não há proteção de temperatura.** "Carga mínima" não é proteção: é condição de regulação.
2. **O SCR1 está no primário** [fato, foto]. A trava é alimentada pela rede (circuito de partida/VCC). **O que a rearma é tirar a CA** até a corrente no SCR cair abaixo de ~5 mA. Desconectar o J18 não tira essa energia.
3. Logo, **OVP travada, SCR com fuga e zener de OVP derivado são incompatíveis** com "replugar o J18 sem cortar a rede faz partir". Todos eles dariam **0 V na saída da fonte**; numa falha medida havia **+5 = 4,95 V**.
4. Única ressalva: com rede de 127 V, a trava pode **não segurar** (corrente de manutenção marginal) e virar "religa sozinha". Isso se testa na bancada (T3).
5. Sobrecarga/curto: **pouco compatível** (exigiria a placa puxar >105–135 % de 114 W na partida, e a ATX parte); só encaixa se a fonte da nossa época for do tipo hiccup **e** a falha mostrar saídas pulsando, o que não foi visto.
6. **Carga mínima é o único item "de proteção/especificação" compatível** com o sintoma, mas não é exclusivo da PPQ (o Hawk, com outra fonte, faz o mesmo).
7. Ninguém mediu a corrente do scanner. [dedução] Em reset, o 5 V provavelmente fica **abaixo de 2 A** e o 12 V perto ou abaixo de 0,2 A; os resistores internos da fonte (51 Ω e 270 Ω, relatados) dão só ~0,1 A e ~0,04 A.
8. Primeiro teste, grátis: **em cada falha, medir o 5 V no CN2 da fonte antes de tocar no J18**. Com tensão presente, todas as hipóteses de trava saem daquela falha.
9. Resistores de carga mínima: **vale como teste A‑B‑A** (5 V: 2,5 Ω ≈ 2,1 A, 11 W, ex. 4 × 10 Ω 10 W em paralelo; 12 V: 56 Ω 10 W ≈ 0,21 A, 2,6 W). **Permanente só se o teste mostrar melhora**, dimensionado pela corrente medida em reset.
10. 3,3 V e 24 V: sem carga mínima na ficha; no 3,3 V um 10 Ω 10 W (0,33 A, 1,1 W) é opcional para o mag-amp; no 24 V nada.

---

## 1. Inventário das proteções

| # | Proteção | Onde fica / como é feita | O que a rearma | Rótulo |
|---|---|---|---|---|
| P1 | **OVP com trava** no 3,3 V (3,6–4,3 V) e no 5 V (5,75–6,75 V) | Zeners no secundário (relatados 3,6 V e 5,4 V; na nossa, candidatos ZD7, ZD10 e um perto de C48/R53/D18) acendem o LED do 2º optoacoplador (relatado PC123); o transistor do opto, no primário, dispara o **SCR1 = BT169D**, que mantém o controlador parado | Tirar a CA ("shut down o/p voltage, re-power on to recover") | Limiares e "re-power on": [fato, datasheet, `psu/01` §2]. Cadeia zener→opto→BT169D: [relato, elforum, `psu/12` §1.2]. SCR1 no primário ao lado do FAN4803: [fato, foto]. Designadores dos zeners: [fato/dedução, `fonte-2026-12-08/01` §4.5] |
| P2 | **Sobrecarga** 105–135 % da potência nominal (114,2 W) | Limite de corrente pulso a pulso no primário (pino ILIMIT do FAN4803, ~1,5 V); talvez uma segunda metade do LM358 (U5) no secundário | Automático. Fichas 2012/2015: "corrente constante". **Ficha antiga CUI VPPQ-1003D: "hiccup"** | [fato, `psu/01` §2; FAN4803 em `psu/07` §1]. Papel do LM358: [dedução, `psu/14` §5] |
| P3 | **Curto-circuito** | Mesmo mecanismo de P2 (não há item separado na ficha) | Automático | [dedução a partir da ficha] |
| P4 | **24 V: limite de corrente, limite de área segura e desligamento térmico** | Regulador linear AN7924 montado "invertido" (relatado). A família 79xx tem proteção térmica, de curto e de área segura; pico de saída ~2,2 A (LM79) | Automático, ao esfriar / tirar o excesso | AN7924 na placa: [relato, `psu/12` §1.2]. Proteções da família 79xx: [fato, datasheets TI LM79 e ST L79, links na seção 9]. Que o AN7924 da Panasonic tem as mesmas: [dedução] |
| P5 | **UVLO do FAN4803** (liga ~12 V, desliga ~9,1 V) | Interno ao CI | Automático: novas tentativas se o VCC cai ("soluço de VCC") | [fato, `psu/07` §1; `psu/13`] |
| P6 | **OVP de VCC do FAN4803** (~16,2 V; desliga só o acionamento do PFC; o VCC serve de indicador indireto do barramento) e grampo interno ~17,5 V | Interno | Automático, sem trava | [fato, `psu/07` §1] |
| P7 | Limite de corrente do PFC | Interno (ISENSE) | Automático | [fato genérico do CI, `psu/02`] |
| P8 | Fusível F4A/250 V e NTC RTH1 (limitador de inrush) | Entrada | Fusível: troca. NTC: esfria | [fato, `psu/01` §3; foto] |
| P9 | **Temperatura** | **Nenhuma** listada em nenhuma revisão da ficha | — | [fato, `psu/01` §2] |
| — | "Carga mínima" 2 A no 5 V, 0,2 A no 12 V | Não é proteção: abaixo disso a ficha não garante tensão nem estabilidade | — | [fato, `psu/01` §2; FAQ Mean Well Q3] |

Notas:

- [fato] BT169D (WeEn): IGT ≤ 200 µA; IL (corrente de travamento) ≤ 6 mA; IH (corrente de manutenção) ≤ 5 mA a 25 °C; fuga ≤ 0,1 mA a 400 V e 125 °C; dV/dt crítico típico de **25 V/µs com portão aberto** contra 500–800 V/µs com 1 kΩ entre portão e catodo; o fabricante diz que acima de 110 °C pode ser preciso resistor portão‑catodo de 1 kΩ ou menos. As curvas normalizadas mostram IL e IH **subindo com o frio**. Fonte: https://www.ween-semi.com/datasheet/BT169D.pdf
- [dedução] Portão de microampères + dV/dt baixo sem resistor portão‑catodo = SCR fácil de disparar por ruído se a rede do portão (resistor e capacitor perto de R27/C25/C27 na foto, designadores não confirmados) envelheceu.
- [fato] PC123: CTR 50–400 % a 5 mA (relatório `psu/15` §B.5). [dedução] Para disparar o SCR o opto precisa entregar IGT mais a corrente do resistor portão‑catodo (com 1 kΩ, ~0,5–0,8 mA). Isso pede ~0,5–2 mA no LED, ou seja, o zener conduzindo perto da sua tensão nominal. Por isso o limiar real é "Vz em ~1 mA + ~1 V do LED".
- [fato] Zener de 3,6 V tem joelho mole: BZX79‑C3V6 tem impedância de até 90 Ω no ponto de teste e fuga de até 5 µA a 1 V (https://www.digikey.com/en/products/detail/nexperia-usa-inc/BZX79-C3V6-113/1155974). [dedução] Em ~1 mA ele já conduz bem abaixo de 3,6 V; com o LED somado, o limiar fica perto de 3,9–4,4 V, o que bate com a janela de 3,6–4,3 V da ficha. A conta "3,6 + 1 = 4,6 V" do `psu/14` §4.2 superestima.

### 1.1 Onde está a trava e o que a mantém (o ponto central da tarefa)

- **[fato]** Na foto do primário, o SCR1 (marcação `?T169D / W 31`) fica colado ao FAN4803, ao lado de ZD8, R27, C25, C27, R37, no mesmo canto do CN1 "AC/N" e da inscrição "...PROTECTION AGAINST FIRE REPLACE..." do fusível. É o lado da rede.
- **[relato]** O transistor do 2º opto dispara o BT169D no primário (elforum, `psu/12` §1.2).
- **[fato]** Esquema clássico de trava no primário: o SCR descarrega o capacitor de polarização do controlador, o controlador para no UVLO; se os resistores que alimentam a trava fornecem mais que a corrente de manutenção, ela fica travada até ciclar a energia; se não, a unidade tenta de novo (R. Kollman, TI Power Tip 38, citado em `psu/14` §4.1).
- **[relato]** Na PPQ-1003-R4 a partida é um 2SC4242 alimentado por 15 kΩ a partir da **rede retificada pulsante, antes do diodo do boost**, com zener de 13,6 V na base; depois o VCC vem de um enrolamento do indutor do PFC (`psu/12` §1.1).
- **[dedução]** Então a corrente que segura o SCR vem **da rede**, pelo circuito de partida (e talvez pelo enrolamento do PFC, que continua podendo funcionar com o PWM parado). Nenhuma parte dela passa pelo secundário. **Tirar o J18 não muda nada na trava.** Ela se solta quando a CA some e a corrente no SCR cai abaixo de IH (≤ 5 mA). Como a partida é tirada antes do diodo do boost, o capacitor principal (que segura 300+ V por minutos) provavelmente **não** alimenta a trava; o rearme pode levar só um ou poucos segundos sem rede. Isso é dedução e se mede (T3).
- **[dedução, ressalva importante para 127 V]** Com 15 kΩ a partir de rede pulsante, a corrente média disponível em 127 V fica na casa de poucos mA (≈ (0,9 × 127 − 13) / 15 k ≈ 6–7 mA de média, quase zero perto de cada passagem por zero da rede). O IH máximo é 5 mA e sobe no frio. **É possível que, em 127 V, a "trava" se solte sozinha a cada semiciclo** e a fonte se comporte como "desliga e religa sozinha". A Mean Well especifica tudo em 230 V. Se isso acontecer, uma falha por OVP pareceria um soluço lento, não uma fonte morta, e uma reconexão do J18 poderia **coincidir** com uma nova tentativa. Teste T3 resolve.

---

## 2. Cada proteção contra o sintoma

Fatos do sintoma usados [fato, `docs/pt-BR/hp815mfp-registro-de-testes.md` e `noite-2026-12-06/24` §A]: (a) muitas vezes não liga com a PPQ; (b) replugar o J18 com a rede ligada faz partir, às vezes depois de várias vezes; (c) ATX parte de primeira (com o mesmo plugue J18); (d) numa falha, **+5 = 4,95 V presente**, painel apagado; numa partida boa, +5 = 5,03 V; (e) o Hawk G36, com outra fonte, faz o mesmo.

| Proteção / item | Compatível com (b)? | Por quê | Compatível com (d)? |
|---|---|---|---|
| P1 OVP travada (disparo limpo por sobressinal) | **Não** | A trava é mantida pelo primário; só tirar a CA solta [dedução de 1.1, fato da ficha] | **Não**: travada daria ~0 V |
| P1 com trava que não segura em 127 V | Só por coincidência | Viraria auto‑religamento; a fonte voltaria sozinha, com ou sem replug | Não durante o desligamento; sim depois que religa |
| SCR1 envelhecido com fuga A‑K | **Não** | Fuga no primário rouba corrente da partida/VCC: fonte não parte ou parte atrasada, dependendo de temperatura. Nada disso depende da carga DC | **Não**: daria 0 V ou soluço |
| Portão do SCR com disparo espúrio (rede do portão seca, opto com fuga) | **Não** | Disparou, travou: só CA solta | **Não** |
| Zener de OVP derivado para baixo | **Não** | Baixa o limiar; o sobressinal normal da partida passa a travar a fonte | **Não** |
| P2/P3 sobrecarga/curto, tipo corrente constante | **Fraco** | Exigiria a placa em reset puxar >120–154 W; a ATX também tem limite e parte. Só com um defeito no lado da carga | Sim (tensão afunda, mas não zera) — porém 4,95 V é "normal", não afundado |
| P2/P3 tipo **hiccup** (ficha antiga) | **Parcial** | "Não parte com a carga ligada, parte em vazio, depois aceita a carga reconectada" é exatamente o que um hiccup na partida faria. Um relato espanhol do 815mfp diz que o LED verde da fonte só acende desconectando as tensões da driver board [relato, `equivalentes-erros/02`] | **Não**: hiccup dá saídas pulsando, não 4,95 V estável |
| P4 limites do AN7924 (24 V) | **Fraco** | Afetaria só o 24 V (motores); a CPU depende do 5 V | Sim, mas irrelevante para "painel apagado" |
| P5 UVLO / soluço de VCC | **Não** (para o replug) | Não depende da carga DC | **Não** (0 V ou dente de serra) |
| P6/P7 internas do PFC | **Não** | Auto‑rearmáveis, não dependem da carga DC | — |
| P9 temperatura | Não há proteção | Temperatura só agrava (ESR, zener, Vbe, IH/IGT/fuga do SCR) | — |
| **Carga mínima** (não é proteção) | **Sim** | O replug dá uma carga momentânea grande e uma borda rápida; a placa em reset pode puxar < 2 A no 5 V [`psu/07` §3, `psu/14` §3] | **Sim**: fonte funcionando fora da faixa garantida |

### 2.1 Conclusão da seção

- [dedução] **Nenhuma proteção com trava explica a falha medida.** Elas só podem explicar falhas em que **o CN2 da própria fonte mostra 0 V** e **só tirar da tomada** resolve. Se esse tipo de falha nunca aparecer, P1 e o SCR saem da lista.
- [dedução] O hiccup de sobrecarga é a única proteção com encaixe parcial, e só se a fonte da nossa época for do tipo hiccup (ficha CUI) e houver uma falha com saídas pulsando. A falha medida (4,95 V estável) contradiz.
- [dedução] A pergunta útil não é "qual proteção atuou", e sim "**a fonte estava ligada durante a falha?**". O registro diz que sim pelo menos uma vez.

### 2.2 Um efeito colateral do ritual do J18 (risco, não causa)

- [fato] Saída de mag-amp tem sobressinal com carga leve e na partida; a patente Alcatel cita desligamentos espúrios por sobretensão por isso (`psu/14` §2.4). [fato] Degrau grande de carga causa sobressinal mesmo com boa margem de fase (Jamerson, `psu/14` §2.4).
- [dedução] **Desconectar** o J18 com a fonte rodando derruba a carga do 5 V e do 3,3 V para ~0,1 A de uma vez. O sobressinal desse degrau é o candidato mais provável a disparar a OVP. Margens: 5 V em 5,3 V → 0,45 V até 5,75 V; **com o 5 V em 5,5 V (como já esteve) → só 0,25 V**; 3,3 V → 0,30 V até 3,6 V (`psu/14` §4.3).
- [dedução] Sinal a observar: se alguma vez, durante o ritual, a fonte "morre" (CN2 em 0 V) e só volta tirando da tomada, isso é a OVP disparando no degrau. Anotar quando acontecer.
- [fato] Uma capacitância descarregada ligada numa saída já regulada pode levar a fonte à proteção e fazê‑la reiniciar (white paper TDK, `psu/07` §3). [dedução] Então o replug pode provocar um pequeno afundamento ou reinício da própria fonte, dando à placa uma **segunda borda de subida, rápida**. Isso explicaria o "cura" sem envolver proteção nenhuma. Captura de 1 canal no DSO152 no 5 V durante o replug (Single, 1 ms/div) mostra.

---

## 3. Como provocar ou descartar cada uma com segurança

Ferramentas: multímetro, DSO152 (1 canal, só secundário), ESP32 com divisores (`tools/esp32-monitor`, só secundário, terra no COM), fonte ATX como fonte de bancada de 5/12 V para testar peças fora do circuito. Cargas fictícias da seção 5.

### T0 — Classificar cada falha (grátis, com o scanner)

1. Deixar duas pontas de prova presas por trás do CN2 (pino de +5 V) e do CN3 (COM), no lado da fonte, ou ligar o ESP32 nesses pontos.
2. Em cada falha, **antes** de tocar no J18, anotar: 5 V no CN2 (presente / 0 V / oscilando), LED Power do painel, ruído de tique‑taque.
3. Depois tentar, nesta ordem: esperar 2 min sem mexer → replug do J18 → tirar da tomada 30 s.

| Visto no CN2 | Conclusão para aquela falha |
|---|---|
| 5,2–5,35 V estável | Fonte funcionando: P1, SCR, zener, UVLO, hiccup **descartados**. Sobra carga mínima, rampa/reset, ordem dos trilhos |
| 0 V, só CA resolve | Trava (P1) ou não‑partida (P5). Ir para T3/T4/T5 |
| 0 V, volta sozinho em segundos/minutos | Trava que não segura em 127 V, ou soluço de VCC |
| Pulsando (dente de serra) | Hiccup (P2) ou soluço de VCC (P5). Repetir com a carga fictícia em vez do scanner (T2) |

### T1 — Fonte sozinha com carga mínima (bancada)

- Cargas: 5 V 2,5 Ω (~2,1 A), 12 V 56 Ω (~0,21 A), 3,3 V 10 Ω (~0,33 A), 24 V 240 Ω 5 W (~0,1 A, 2,4 W) ou nada.
- 30 partidas a frio (10 min desligada entre elas, ou pelo menos 1 min com a fonte fria). Medir cada trilho no CN2/CN3 com multímetro; DSO152 no 5 V com Single, borda de subida a 1 V, 10 ms/div; segunda rodada no 3,3 V com disparo em **3,5 V** para pegar só sobressinal.
- Esperado [fato, ficha]: 5 V 4,85–5,15 V (ou o 5,3 V ajustado), 3,3 V 3,20–3,40 V, 12 V ~11,76–12,84 V, 24 V 22,6–25,4 V; nenhum pico ≥ 3,6 V / ≥ 5,75 V.
- Se falhar aqui, o defeito é da fonte, independente do scanner.

### T2 — Fonte sozinha **sem** carga externa (provocação da OVP por sobressinal)

- Só os resistores internos da fonte. 20 partidas. Mesmo disparo em 3,5 V e depois em 5,6 V no DSO152.
- **Assinatura de OVP**: pico acima do limiar e depois **todos os trilhos caem juntos a 0 V e ficam lá** até tirar da tomada [dedução, `psu/14` §4.4].
- Se a fonte travar sem carga e não travar com carga: margem de OVP estreita → baixar o 5 V para 5,30 V (manual Contex: 5,3 +0/−0,1) e conferir o 3,3 V em 3,30 V; considerar pré‑carga permanente.
- Também provocar o degrau do item 2.2 na bancada: com a fonte ligada e carga de 2,5 Ω, **soltar** a carga do 5 V (chave de 10 A, não o conector) e ver se trava. Repetir 10 vezes.

### T3 — Função da trava e o que a rearma (provocação deliberada, só secundário)

Objetivo: provar que a trava existe, que **desconectar a carga não a solta**, quanto tempo sem CA a solta, e se ela segura em 127 V.

1. Com a fonte desligada e descarregada, achar pela continuidade os dois pinos do **lado LED** do optoacoplador de OVP (o lado com continuidade para o COM do secundário) e o zener do 5 V que o alimenta. **Não tocar nos pinos do lado do transistor (primário).**
2. Provocação suave: girar o trimpot do 3,3 V até o máximo (faixa da ficha vai a 3,63 V, que **encosta** na OVP a partir de 3,6 V), devagar, com multímetro no 3,3 V. Marcar a posição original antes. Algumas unidades travam aqui; outras não. Voltar para 3,30 V.
3. Provocação garantida: com a fonte ligada e carregada (T1), encostar por 1 s um resistor de **470 Ω** entre o +5 V e o anodo do LED do opto de OVP (desvia o zener; ~9 mA no LED). Fazer com um cabo com ponta de prova isolada, presa antes de ligar, e um botão. Esperado: todos os trilhos a 0 V.
4. Com a fonte travada: (a) desconectar todas as cargas DC por 10 s e reconectar → **esperado: continua em 0 V**; (b) esperar 5 min com a CA ligada → continua em 0 V? (se voltar sozinha, a trava **não segura em 127 V**); (c) tirar a CA por 1 s, 3 s, 10 s, 30 s → menor tempo que rearma.
5. Resultado (a) confirma por medição a conclusão da seção 2. Resultado (b) diz se a ressalva de 127 V é real.

### T4 — SCR1 envelhecido / com fuga (caso P25A‑14E)

- O caso [relato, `psu/03` #8]: Mean Well P25A‑14E desligava depois de minutos e só voltava depois de ficar desligada; o SCR **MCR100‑6** usado como crowbar de OVP sobre o TL431 media **8 Ω** anodo‑catodo, com valor dependente da temperatura; achado com ar quente; trocado por MCR22‑8. Lá o SCR estava no **secundário** (sobre o TL431); aqui está no **primário**, então o efeito seria outro: roubar corrente da partida/VCC e impedir a partida — não "parte com replug".
- [relato] Fórum francês: tiristor de proteção com fuga portão‑catodo pode "carregar o circuito e impedir a partida"; 62 mV G‑K no modo diodo foi tomado como SCR morto (`equivalentes-erros/06`).
- No circuito (**fonte fora da tomada, capacitor principal descarregado e medido**): resistência A‑K nos dois sentidos e G‑K. A‑K deve ser alta (o valor depende do que está em paralelo; comparar com o mesmo ponto antes/depois de aquecer com secador a ~60 °C). Uma A‑K que cai muito com o calor é suspeita.
- Fora do circuito (ATX 12 V como fonte; nada de rede): anodo ← 1 kΩ ← +12 V; multímetro em µA em série. (1) Portão ligado ao catodo por 1 kΩ: fuga deve ser praticamente zero (µA). (2) Portão a +12 V por 47 kΩ (~0,25 mA): deve disparar (corrente de ~11 mA). (3) Tirar o portão: continua conduzindo. (4) Abrir o anodo: desliga. Repetir (1) aquecido com secador.
- Troca: BT169D custa poucos reais; vale como seguro **só se a fonte já estiver aberta** por outro motivo. Atenção: a ordem dos pinos do TO‑92 muda entre fabricantes (há fichas K‑G‑A e outras); o MCR100‑6 da onsemi é K‑G‑A. Conferir a ficha da peça comprada contra a serigrafia antes de soldar. Comprar de distribuidor sério (Mouser/Digi‑Key Brasil, ou lojas grandes); BT169D genérico de marketplace pode ser remarcado.

### T5 — Zener de OVP derivado

- Não invasivo (fonte ligada, só secundário): medir a tensão sobre o **LED** do opto de OVP com multímetro em DC com a fonte rodando com carga. Esperado **< ~0,7 V** (LED apagado). Se der **0,9–1,1 V**, o zener já está conduzindo em operação normal e a margem acabou.
- Fora do circuito: levantar um terminal do zener; ATX 12 V → 10 kΩ → zener (~0,7 mA) e depois → 2,2 kΩ (~3 mA). Ler Vz. Referências relatadas: 5,4 V e 3,6 V. [dedução] Se o do 5 V der menos que ~5,0 V a 1 mA, o limiar total cai para ~6 V ou menos e a margem com 5,5 V no trilho fica perigosa: trocar. Para o de 3,6 V, comparar com um novo do mesmo tipo na mesma corrente (o joelho mole torna o número absoluto pouco útil).
- Medida mais completa (avançado): com o terminal do zener do 5 V levantado do trilho, alimentá‑lo por uma tensão ajustável externa (ATX 12 V → potenciômetro 1 kΩ → 100 Ω), terra da ATX no COM do secundário, e subir devagar até a fonte travar. Esse é o **limiar real da OVP do 5 V**; comparar com 5,75–6,75 V. Ressoldar no fim.

### T6 — Sobrecarga / curto / hiccup

- **Não fazer teste de curto** numa fonte de 20 anos: estressa os Schottky do secundário e o MOSFET, e não é hipótese principal.
- Teste de partida com carga pesada e capacitiva, que é o que importa: 5 V com 2,5 Ω **mais** um eletrolítico de 4.700–10.000 µF 16 V (polaridade!) no CN2. 20 partidas. Se a fonte não sobe, ou sobe pulsando, e sobe sem o capacitor, a partida dela contra a capacitância da placa é marginal. Descarregar o capacitor com resistor antes de soltar.
- Se tiver vontade de ver o tipo de limite (corrente constante ou hiccup): subir a carga do 5 V por degraus só até ~10 A (0,5 Ω, 50 W — exige resistor de alumínio grande em dissipador) é caro e quente; **dispensável**.

### T7 — Temperatura (não há proteção; só agravante)

- Partidas com a fonte fria (manhã, 10+ min desligada) contra morna (depois de 20 min ligada). Aquecer o canto do FAN4803/SCR1 com secador **com a fonte fora da tomada**, ligar logo em seguida e anotar. Nada de spray congelante no primário energizado.
- [fato] A oficina espanhola cita "partida aleatória ou dependente da temperatura" como defeito típico da PPQ‑1003‑R4 (`psu/12` §2).

---

## 4. Carga mínima: o scanner em espera puxa menos que o mínimo?

### 4.1 O que se sabe

- [fato] Mínimos da ficha: **5 V ≥ 2 A; 12 V ≥ 0,2 A**; 3,3 V e 24 V: 0 A (`psu/01` §2).
- [relato] Resistores internos da placa irmã: 27 Ω (3,3 V), 51 Ω (5 V), 270 Ω (12 V) → ~0,12 A, ~0,10 A, ~0,044 A (`psu/12` §1.2; contas em `psu/14` §1). [dedução] Muito abaixo dos mínimos: a fonte depende do scanner.
- [fato] **A corrente do scanner nunca foi medida** (`design/psu-v2/01` §5; questão aberta 8).
- [fato] Cargas do 5 V: SUC (CPU 386EX em "+5", câmeras e MDA em 5V_CAM), placas de câmera, placa de lâmpada/motor (LMx), placa de interface. Cargas do 12 V: câmeras (CCD e motorredutor), ventilador via LMx, MDA (`design/psu-v2/01` §3).
- [fato] O 386EX segurado em reset puxa até 250 mA a 25 MHz (`noite-2026-12-06/24` §B2).
- [fato] A ficha da HP do scanner 4200 (mesma família) dá só "180 W máximo", sem número de espera: https://www.hpplotter.co.uk/sites/default/files/printers/documentation/designjet_4200scanner.pdf

### 4.2 Estimativa (dedução, a substituir por medição)

- 5 V em reset: CPU ~0,25 A + lógica TTL/CMOS, buffers e flash + câmeras ainda paradas → **provavelmente 0,5–1,5 A**, abaixo de 2 A. Em operação e varrendo, deve passar de 2 A (CCD, FPGAs configuradas, motores lógicos).
- 12 V em reset: ventilador (se ligado desde o início pela LMx, ~0,1–0,2 A) + polarização dos CCD → **perto ou abaixo de 0,2 A**; se o ventilador for controlado por NTC e estiver parado a frio, abaixo.
- Caso parecido documentado: Supermicro, placa só com CPU e memória não parte com fonte que exige 3 A no 5 V; acrescentar carga resolve [fato, `psu/14` §3.2]. Corsair CX600: 3,3 V do mag‑amp desaba com o trilho principal sem carga [relato, idem].
- Contra: o Hawk, com outra fonte (sem mag‑amp de 3,3 V), tem o mesmo sintoma (`noite-2026-12-06/24` §E). Carga mínima pode ser um agravante da PPQ, não a causa comum.

### 4.3 Como medir (barato)

- **Melhor ferramenta**: alicate amperímetro **DC** (ex. classe Uni‑T UT210E, ~R$ 250–350 no Brasil). Abraçar **juntos os três fios de +5 V** do CN2 (mesmo sentido), depois o fio de 12 V. Não abraçar o COM.
- Alternativa com o ESP32: módulo **INA226** (I²C) com shunt de 10 mΩ em série num cabo de 5 V montado à parte (conversão de ~140 µs, dá para registrar a partida). Terra do ESP32 no COM do secundário.
- Alternativa com multímetro: resistor shunt de 0,01 Ω 3 W em série no feixe do 5 V e medir mV (10 mV/A). **Não** usar a escala de 10 A do multímetro em série no 5 V durante a partida: os fios e o shunt interno somam 0,1–0,3 V de queda a alguns ampères e mudam o próprio fenômeno.
- Medir em 4 estados: (1) primeiros 2 s depois de ligar; (2) falha (painel apagado); (3) parado depois de uma partida boa; (4) varrendo. Para 5 V e 12 V.
- Decisão: se (1) ou (2) < 2 A no 5 V ou < 0,2 A no 12 V, a placa deixa a fonte fora da faixa garantida justamente na hora do reset.

---

## 5. Vale colocar resistores de carga mínima permanentes?

### 5.1 Resposta curta

- **Como teste: sim, já.** É barato e testa diretamente a hipótese (A‑B‑A: 20–30 partidas sem, 20–30 com, 20–30 sem de novo).
- **Permanente: só se o A‑B‑A mostrar melhora**, e dimensionado pela corrente medida em reset, não pelo mínimo cheio. Custo: 7–13 W de calor contínuo dentro do scanner, numa fonte que sem ventilação só entrega 70 % [fato, `psu/01` §2]. Não conserta uma fonte envelhecida; só tira a dependência do consumo da placa e devolve folga ao mag‑amp.
- Estatística simples [dedução]: se a taxa de falha sem carga é p, a chance de n partidas boas seguidas por acaso é (1 − p)^n. Com p = 50 %, 10 boas seguidas é 0,1 %; com p = 20 %, são precisas ~25–30 boas seguidas para ficar abaixo de 0,5 %.

### 5.2 Valores (contas minhas, 5 V ajustado em 5,3 V)

| Trilho | Para teste (mínimo cheio, sem contar a placa) | Corrente / potência | Realização prática | Permanente (se aprovado) |
|---|---|---|---|---|
| **5 V** | R ≤ 5,3/2 = 2,65 Ω → **2,5 Ω** | 2,12 A / **11,2 W** | **4 × 10 Ω 10 W fio/cimento em paralelo** (2,8 W cada, 28 % da nominal, mais frios) ou 1 × 2R5 50 W carcaça de alumínio parafusado em chapa (sem dissipador vale só ~20 W) | R = 5,3 / (2,0 − I_reset + 0,3 A de margem). Ex.: I_reset = 1,0 A → ≤ 4,1 Ω → **2 × 8,2 Ω 10 W em paralelo** (4,1 Ω; 1,29 A; 6,9 W) |
| **12 V** | R ≤ 12/0,2 = 60 Ω → **56 Ω** | 0,214 A / **2,6 W** | **56 Ω 10 W** (26 % da nominal) | O mesmo, ou maior se o ventilador já puxa > 0,2 A desde o início |
| 3,3 V (opcional) | sem mínimo na ficha | 10 Ω: 0,33 A / 1,1 W | 10 Ω 10 W | [dedução] só ajuda o mag‑amp em carga leve (ST pede "centenas de mA", `psu/14` §2.3); somado aos 27 Ω internos dá ~0,45 A |
| 24 V | sem mínimo; regulador linear | — | nada | nada |

Montagem:

- Ligar **no lado da fonte** (um rabicho com carcaça JST VH extra ou soldado no chicote junto ao CN2/CN3, fio 18 AWG), para a carga existir mesmo com o J18 solto. Com isso, o próprio ritual do J18 deixa de derrubar a fonte para carga zero (item 2.2).
- Resistores sobre chapa metálica do chassi, afastados ≥ 3 cm de fios e dos eletrolíticos da fonte; nunca dentro da fonte.
- Depois de instalar, **reajustar o 5 V para 5,30 V no CN2 com a carga ligada** (regulação de carga ±2 % da ficha muda o ponto). Conferir 3,3 V em 3,30 V.
- Compras no Brasil: resistores de fio 10 W (cimentados/porcelana) em casas de componentes (Santa Ifigênia, Mamute, Baú da Eletrônica, Eletrogate); resistores de carcaça de alumínio 50 W ("RX24") em marketplace, com cuidado com valor real (medir antes).

---

## 6. Ordem sugerida

1. **T0** em toda falha a partir de agora (grátis). Uma falha com 5 V presente no CN2 já tira as proteções com trava daquela falha.
2. **Medir a corrente** do 5 V e do 12 V nos 4 estados (4.3).
3. **T1 + T2** na bancada (fonte sozinha, com e sem carga): diz se a fonte tem sobressinal/trava sem o scanner.
4. **A‑B‑A com a carga fictícia** ligada no scanner (5.1).
5. **T3** só se aparecer falha com 0 V no CN2, ou para responder de vez a ressalva dos 127 V.
6. **T4/T5** (SCR e zeners) quando a fonte for aberta para o primário por outro motivo (inventário `fonte-2026-12-08/01` §5).

---

## 7. O que muda nos documentos anteriores

- Confirma `psu/07` §3 e `psu/14` §4.3: OVP travada não explica o replug; acrescenta o **porquê físico** (SCR no primário, alimentado pela partida a partir da rede) e a ressalva de **127 V** (a trava pode não segurar).
- Acrescenta: a **ficha mais antiga (CUI) diz hiccup**, não corrente constante — para uma placa de 2001–2003 a sobrecarga pode ser hiccup. Só importa se uma falha mostrar saídas pulsando.
- Acrescenta: **desconectar** o J18 com a fonte ligada é o evento mais provável para disparar a OVP (degrau de carga + mag‑amp + 5 V já ajustado em 5,5 V no passado).
- Acrescenta: o 24 V tem proteções próprias (família 79xx), irrelevantes para o painel apagado.

---

## 8. Não encontrado / não verificado

- Esquema da PPQ‑1003D e o ponto exato onde o SCR1 atua (VCC, pino ILIMIT ou VDC do FAN4803) — **não encontrado**. A conclusão "a CA rearma, o DC não" vale para qualquer um deles, porque todos são alimentados pelo primário [dedução].
- Valores reais da rede do portão do SCR1 e dos zeners de OVP da nossa placa — **não lidos** nas fotos.
- Ficha específica do AN7924 da Panasonic — não aberta; usei a família 79xx.
- Consumo do scanner por trilho em espera — **não existe** em fonte pública encontrada; só "180 W máximo" na ficha HP do 4200.
- Se o técnico que recapeou mexeu no SCR, nos zeners ou nos optos — pergunta em aberto (`fonte-2026-12-08/01` §6).

## 9. Fontes web lidas nesta tarefa

- WeEn, ficha BT169D (IGT, IL, IH, fuga, dV/dt, nota de 1 kΩ G‑K): https://www.ween-semi.com/datasheet/BT169D.pdf
- Philips/NXP, BT169 series (IL/IH com RGK = 1 kΩ; curvas normalizadas por temperatura): https://panda-bg.com/resources/prod_2204_814-083011-thyristor-bt169d-philips.pdf
- TI LM79xx (proteção térmica, de curto e de área segura; pico 2,2 A): https://www.ti.com/lit/ds/symlink/lm79.pdf
- ST L79 (proteção térmica e SOA): https://www.st.com/resource/en/datasheet/l79.pdf
- Nexperia BZX79‑C3V6 (Zzt 90 Ω, fuga 5 µA a 1 V), via Digi‑Key: https://www.digikey.com/en/products/detail/nexperia-usa-inc/BZX79-C3V6-113/1155974
- HP Designjet scanner 4200, ficha técnica (180 W máximo): https://www.hpplotter.co.uk/sites/default/files/printers/documentation/designjet_4200scanner.pdf
- As demais fontes (ficha Mean Well, FAN4803, Kollman PT38, ST AN1007, Alcatel, TDK, casos de fórum) estão citadas nos relatórios do repositório indicados em cada linha.
