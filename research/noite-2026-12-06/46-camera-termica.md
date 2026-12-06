# 46 — Câmera térmica: achar conector ou peça esquentando (PPQ, J18, SUCF01)

Madrugada de 6/dez/2026. Só pesquisa. Nada foi medido na unidade da CAMP.
Base lida: REGRAS, ONDA2, relatórios 07, 13 (B2), 23 e 24 desta pasta; `design/psu-v2/01-requirements.md`, `07-connectors-harness-mechanical.md`; `research/psu/06`.
Rótulos: **FATO** (com fonte), **DEDUÇÃO**, **IDEIA** (com o primeiro teste barato), **NÃO VERIFICADO**.

## Resumo

1. Resposta honesta: a câmera térmica **não vê a falha de partida em si**. A falha acontece em milissegundos; calor leva segundos a minutos. Ela não substitui o osciloscópio (T4/T5 do relatório 24).
2. Ela serve para três coisas úteis: (a) achar contato ou solda ruim em CN2/CN3/J18 com o scanner **rodando** há 20–30 min (hipótese H7); (b) achar peça anormalmente quente na PPQ e na SUCF01 sem tocar (inclusive no primário, com segurança); (c) apoiar o teste de **frio/calor** (spray congelante e secador) no circuito de reset, que é a ideia "fora da caixa" deste relatório.
3. Melhor custo: **alugar uma FLIR por 7 dias (R$ 300–490)** ou pegar emprestada. Comprar só se a CAMP for usar depois (psu-v2, adaptador ATX, outros scanners): InfiRay P2 Pro ou Hikmicro Mini2Plus, ~R$ 1.600–3.300.
4. Metal brilhante engana a câmera. Cole um pedaço de fita isolante (ou um ponto de tinta fosca) sobre os pinos e soldas que quer medir, e compare **peças iguais entre si** (pino com pino), não a temperatura absoluta.
5. Não compre nada antes do osciloscópio e dos testes T0–T3. A câmera entra como teste complementar barato de um dia.

---

## Achados

### A. O que a câmera pode e não pode ver aqui

- **DEDUÇÃO**: a hipótese favorita (H1/H2/H4 do relatório 24: forma da subida, reset) é um evento elétrico de poucos ms. Não gera calor visível. Uma partida falha deixa a placa parada em reset, puxando **menos** corrente (relatório 24, H7), então nada esquenta "a mais" na falha.
- **DEDUÇÃO**: a câmera é útil para H7 (contato ruim/solda trincada), que o relatório 24 trata como agravante. Contato ruim só esquenta **com corrente**, isto é, com o scanner ligado e funcionando um tempo.
- **FATO**: o boletim Contex FSF/TSB/002 descreve exatamente o caso que a câmera pega: terminal crimpado frouxo, o pino esquenta, a solda do conector de saída da fonte trinca e, em casos extremos, o conector escurece; a trinca no início é difícil de ver a olho nu (relatório 13, B2; https://archive.org/details/manualzilla-id-7248958). Era outra família e outra fonte, mas o mecanismo é o mesmo.

### B. Quanto um contato ruim esquenta (conta)

- **FATO**: Mini-Fit Jr (tipo do J18, relatório 12/`07-connectors`): resistência de contato de no máximo 10 mΩ; corrente nominal definida por elevação máxima de 30 °C sobre o ambiente (especificação Molex PS-5556-001; resumo em https://www.jameco.com/Jameco/Products/ProdDS/882322.pdf).
- **DEDUÇÃO (conta minha; corrente real ainda não medida, item OD-1 do psu-v2)**: com 3 A num pino, um contato bom (≤10 mΩ) dissipa ≤0,09 W. Um contato degradado de 100 mΩ dissipa 0,9 W, dez vezes mais, concentrado num ponto: isso aparece como pino claramente mais quente que os vizinhos. Um contato de 30 mΩ (0,27 W) já deve dar alguns graus de diferença.
- **FATO**: o critério usado em termografia elétrica (ANSI/NETA MTS) compara componentes iguais sob carga igual: 1–3 °C = possível deficiência; 4–15 °C = provável; acima de 15 °C = grave (https://www.controware.com/glossary/ir-thermography-delta-t.html). Foi feito para painéis elétricos, não para placas, mas a lógica "comparar pino com pino" serve.

### C. Emissividade: o erro clássico

- **FATO**: metal polido reflete como espelho; com emissividade abaixo de 0,5 a medida tende a ser errada; fita isolante, de alta emissividade, permite medir a superfície metálica (FLIR: https://www.flir.com/discover/professional-tools/how-does-emissivity-affect-thermal-imaging/).
- **DEDUÇÃO prática**: o plástico do conector (alta emissividade) mostra bem o pino quente por dentro. Nas soldas estanhadas da PPQ, cole fita isolante ou pinte um ponto com marcador preto fosco antes de ligar. Cuidado com reflexos: a mão, o rosto e lâmpadas aparecem "quentes" refletidos no metal.

### D. Teste de frio/calor no reset (IDEIA fora da caixa)

- **FATO**: spray congelante é usado para achar falhas intermitentes que dependem da temperatura, esfriando uma área pequena; a mudança de comportamento é pista, não prova; cuidado com condensação, rachar cerâmica (capacitores SMD) e plásticos (https://mtesolutionsinc.com/blogs/default-blog/freeze-spray-for-electronics-how-to-use-it-for-fault-isolation-and-component-testing).
- **FATO**: em eletrolíticos de alumínio, o ESR sobe mais de 10 vezes até o limite inferior de temperatura (guia da Cornell Dubilier: https://www.cde.com/resources/technical-papers/KNO_CD_AEappGuide_R2.pdf).
- **RELATO (já no repositório)**: fonte LG que falhava a frio e partia quando aquecida com soprador; capacitores suspeitos (`research/psu/06`, link badcaps).
- **IDEIA**: o relatório 24 (H1) suspeita de um reset por RC com capacitor envelhecido. Se for isso, **esfriar** a região do gerador de reset (IC57/IC12/IC73, ainda não identificado) deve piorar a partida, e **aquecer** de leve deve melhorar. A câmera confirma que só a região-alvo mudou de temperatura.
  - Primeiro teste barato: 10 partidas pela tomada com a SUCF01 à temperatura ambiente; 10 depois de 2 min de secador morno (≤50 °C na câmera) na região do reset; 10 depois de esfriar a mesma região. Diferença clara na taxa de sucesso aponta peça sensível à temperatura ali. Sem diferença, H1 por eletrolítico perde força (não por cerâmico).
  - Mesma ideia na PPQ: esfriar/aquecer os eletrolíticos de saída do 3,3/5 V e a malha do mag-amp (relatório 07, etapa 1).
  - Cuidados: só no secundário, scanner desligado durante o spray, esperar a condensação sumir antes de ligar, nunca spray no primário energizado.

### E. Onde arranjar a câmera

Alugar (São Paulo):

| Onde | O quê | Preço | Observação |
|---|---|---|---|
| SEG Instrumentos | FLIR C2 / C3-X / C5, 7 dias | R$ 300 / 350 / 490 | **FATO**; aprovação de cadastro e contrato; "disponível em 7 dias úteis" na página do C5. https://www.seginstrumentos.com.br/locacao/locacao-termovisor-flir-c5- |
| Bilbos (Penha) | FLIR C5, diária a mensal | sob consulta | **FATO**; diária só com retirada na loja da Penha. https://bilbos.commercesuite.com.br/locacao/locacao-flir-c5-camera-termografica-compacta |
| Casa do Construtor | "câmera térmica", diária a mensal | consultar loja | **FATO**; muitas lojas na Grande SP; modelo não informado (NÃO VERIFICADO se foca a 10 cm). https://casadoconstrutor.com.br/pt-br/produto/aluguel-de-camera-termica |
| Powertest | câmera termovisora | R$ 429 a diária (trecho da busca) | NÃO VERIFICADO além do trecho. https://www.powertest.com.br/product/aluguel-de-camera-termovisora |
| Gama Instrumentos, ThermoStore, Alcatoner | FLIR | sob consulta | Só vi a página de busca. |

- **FATO**: a FLIR C5 tem 160 × 120 pixels, foco fixo e distância mínima de 0,1 m (página da SEG acima). **DEDUÇÃO**: a 10 cm, cada pixel cobre ~0,6–0,7 mm. Basta para pinos de 4,2 mm (J18) e 3,96 mm (CN2/CN3), para peças TO-220 e eletrolíticos; é pouco para SMD pequenos. A C2 (80 × 60, NÃO VERIFICADO nesta rodada) é fraca demais para placa.

Comprar (lojas no Brasil; preços de trechos de busca, 5–6/dez/2026):
- InfiRay P2 Pro (256 × 192, acessório USB-C de celular; existe versão com lente macro e versão iOS): de ~R$ 1.600 (Ponoshop) a ~R$ 2.700–4.400 (Shopee/Magalu). https://ponoshop.com.br/product/camera-termica-infiray-p2-pro-visao-noturna-caca-pesca-termal/ ; https://www.mercadolivre.com.br/camera-termica-infiray-p2-pro-android-256x192-25hz/p/MLB2110162997
- Hikmicro Mini2Plus V2 (256 × 192, foco manual, macro anunciado): ~R$ 3.300 (Magalu); revendas RCBI, Salcas, Instrucorp. https://www.salcas.com.br/camera-termica-mini2plus-v2-hikmicro-com-foco-manual-para-ios-e-android-hikmicro-mini2plus-v2
- **NÃO VERIFICADO**: se funcionam ligados a Mac/PC (a CAMP usa Mac); conferir antes se há celular Android ou iPhone compatível na equipe.
- Emprestar: eletricistas, instaladores de energia solar e empresas de manutenção predial usam câmera térmica no dia a dia. Hackerspaces e faculdades: ver relatório 61.

### F. O que olhar, ponto por ponto

Sempre: scanner ligado e **funcionando** 20–30 min (parado em espera e depois digitalizando), tampa aberta só o necessário, ambiente sem vento. Fotografar com e sem a câmera térmica, mesma posição, para comparar depois.

| Ponto | O que é normal (DEDUÇÃO) | O que é suspeito |
|---|---|---|
| CN2/CN3 da PPQ (pinos e soldas, com fita) | Pinos do mesmo trilho com temperaturas parecidas | Um pino 4 °C ou mais acima dos irmãos do mesmo trilho; solda quente com escurecimento em volta (boletim FSF/TSB/002) |
| Plugue do J18 e header na SUCF01 | Idem, 8 pinos parecidos por trilho | Um pino isolado mais quente; plástico amarelado |
| Ramal J2 da IMDB e J10 da LME | Morno | Pino quente = mesmo problema de contato |
| PPQ, secundário | Diodos retificadores, núcleo do mag-amp e indutores de saída mornos/quentes; eletrolíticos de saída pouco acima do ambiente | Eletrolítico **mais quente que os vizinhos** (ESR alto); trimpot ou TL431 quente |
| PPQ, primário (só olhar de longe, sem tocar) | MOSFETs/dissipadores e o NTC quentes | Resistor de partida (15 kΩ) ou snubber muito quente; um MOSFET bem mais quente que o outro |
| SUCF01 | APEX, FLEX e reguladores de 1,8 V mornos | CI ou capacitor quente em área que deveria estar fria (fuga, curto parcial) |
| "Elemento" 5V_CAM → +5 da SUCF01 (queda de 0,24–0,33 V, relatório 23) | Esquenta um pouco (0,24 V × corrente) | Ajuda a **localizar** a peça. Se a queda subir junto com a temperatura, é PTC (teste 2 do relatório 23) |

Também útil depois: medir o resistor de carga do T7 e os relés do T8 (relatório 24) e, no futuro, a placa psu-v2 (teste térmico já pedido em `design/psu-v2/03-rail-5v3.md`).

---

## O que isso muda para a CAMP

1. **Não comprar agora.** Primeiro osciloscópio e testes T0–T4 do relatório 24.
2. **Se o osciloscópio não fechar a questão, ou para fechar H7**: alugar uma FLIR C3-X ou C5 por 7 dias (R$ 350–490, SEG) e fazer num só dia a tabela F + o teste de frio/calor (D). Pedir a reserva com 1–2 semanas de folga (a SEG fala em 7 dias úteis).
3. **Comprar** (P2 Pro ~R$ 1.600, Mini2Plus ~R$ 3.300) só se a CAMP quiser a ferramenta para psu-v2, adaptador ATX e os outros scanners (Hawk, HD Ultra). Conferir antes se há celular compatível.
4. **Kit do dia** (barato): fita isolante preta, marcador preto fosco, secador de cabelo, um spray congelante para eletrônica (loja de eletrônica no Brasil), termômetro de contato do multímetro para conferir uma leitura.
5. **Resultado que muda a decisão**: pino ou solda quente → refazer soldas de CN2/CN3 e crimpar terminais novos (relatório 24, H7; relatório 28). Partida que piora com frio na região do reset → reforça H1 e a correção por supervisor de reset (tema 48) ou relé de partida atrasada (tema 43). Nada quente e frio/calor sem efeito → a câmera termina aí; foco no osciloscópio.

---

## Fontes

- Contex FSF/TSM/001 com boletim FSF/TSB/002: https://archive.org/details/manualzilla-id-7248958 (via relatório 13)
- Molex Mini-Fit Jr, especificação PS-5556-001 (30 °C de elevação): https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/productspecificationpdf/555/5556/PS-5556-001-001.pdf ; resumo com 10 mΩ máx.: https://www.jameco.com/Jameco/Products/ProdDS/882322.pdf (só trechos da busca)
- Critério de ΔT NETA: https://www.controware.com/glossary/ir-thermography-delta-t.html (trecho da busca)
- FLIR, emissividade: https://www.flir.com/discover/professional-tools/how-does-emissivity-affect-thermal-imaging/ (trecho da busca)
- Spray congelante, método e cuidados: https://mtesolutionsinc.com/blogs/default-blog/freeze-spray-for-electronics-how-to-use-it-for-fault-isolation-and-component-testing
- Cornell Dubilier, guia de eletrolíticos (ESR no frio): https://www.cde.com/resources/technical-papers/KNO_CD_AEappGuide_R2.pdf (trecho da busca)
- Locação: SEG Instrumentos (C5, com C2/C3-X/E8XT relacionados): https://www.seginstrumentos.com.br/locacao/locacao-termovisor-flir-c5- ; Bilbos: https://bilbos.commercesuite.com.br/locacao/locacao-flir-c5-camera-termografica-compacta ; Casa do Construtor: https://casadoconstrutor.com.br/pt-br/produto/aluguel-de-camera-termica ; Powertest: https://www.powertest.com.br/product/aluguel-de-camera-termovisora
- Compra: Ponoshop P2 Pro, Mercado Livre P2 Pro, Salcas Mini2Plus V2 (links na seção E); Magalu Hikmicro: https://www.magazineluiza.com.br/marcas/hikmicro/
- Arquivos locais: relatórios 07, 13, 23, 24 desta pasta; `/home/claude/repo/design/psu-v2/01-requirements.md`, `07-connectors-harness-mechanical.md`, `03-rail-5v3.md`; `/home/claude/repo/research/psu/06-optocoupler-tl431-feedback.md`
