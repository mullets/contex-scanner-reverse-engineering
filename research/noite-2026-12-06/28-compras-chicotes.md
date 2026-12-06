# 28 · Lista de compras no Brasil: chicotes da psu-v2, cabo das câmeras e terminais VH (5/dez/2026)

## Resumo

- Os conectores Mini-Fit Jr. genuínos (Molex) e os terminais JST VH genuínos saem baratos na **Digi-Key**: as peças somam uns US$ 42. O problema é o frete fixo de **US$ 40** por pedido. Com o dólar a R$ 5,69, o pedido fica em uns **R$ 470 antes dos impostos**.
- No Mercado Livre há kits Mini-Fit genéricos baratos (R$ 30 a 50). Servem para treinar e para os chicotes internos da placa nova. **Para o plugue que vai no J18, use terminal Molex genuíno**, porque o defeito de partida está justamente nesse contato.
- **Achado novo:** contei os pinos de J13 na foto. São **25 pares = 50 vias, não 2x20**. Antes de comprar, confira no cabo: 50 vias dão 63,5 mm de largura. O cabo é cinza, com o fio 1 vermelho, e tem IDC com alívio de tensão.
- Baú da Eletrônica: tem o IDC e o flat de 50 vias no catálogo, mas os dois estavam **indisponíveis**. Não achei Mini-Fit no Baú. Eletrogate e FilipeFlop (hoje MakerHero) não têm nada útil para este pedido.
- Alicate: um alicate de catraca genérico SN-58B (uns R$ 113 no ML) cobre Mini-Fit e VH. A ferramenta oficial da Molex (63819-0900) **saiu de linha** na Digi-Key.

---

## Achados

### A. O que precisa ser feito (base do projeto)

- **FATO** (`design/psu-v2/13-licoes-hackaday-e-conectores.md`; `design/psu-v2/kicad/psu-v2-bom.csv`): a placa nova tem J1 (entrada de 24 V, 2x2), J2 (para o J18 da SUC, 2x4), J3 (para o J10 da LME, 2x3), J4 (para a interface FireWire, 2x2) e J5 (reserva, 2x2). Todos usam o footprint KiCad `Molex_Mini-Fit_Jr_5566-0xA_..._Vertical`.
- **FATO** (arquivo do footprint KiCad em `/usr/share/kicad/footprints/Connector_Molex.pretty/`): o footprint "5566-04A" **não tem furos para pino-guia** e cita o desenho 39-28-1043. A versão com pino-guia é a "5566-04A2" (39-28-904x). **FATO** (Digi-Key): 39-28-1043 / 1063 / 1083 têm como apelido 5566-04A / 06A / 08A. São esses os headers que casam com o footprint atual.
- **FATO** (`07-connectors-harness-mechanical.md` §1.3): o **J10 da LME é de uma fileira de 6 pinos**. A família do conector não é conhecida. **DEDUÇÃO**: o chicote J3 → LME **não fecha só com Mini-Fit**. Na ponta da LME, reaproveite o plugue original ou identifique a família antes de comprar.
- **FATO** (mesmo §1.3): o J2 da IMDB é um 2x2 "parecido com Mini-Fit". A família não foi confirmada: **NÃO VERIFICADO**.
- **FATO** (07 §1.4): o comprimento, a bitola e as cores do chicote original **não foram medidos**. As quantidades de fio abaixo são estimativas com folga (**DEDUÇÃO**).

### B. Cabo das câmeras (J13–J16)

- **FATO** (foto `/mnt/user-data/uploads/4927f9db-image.jpg`, recorte ampliado do J13): contei **25 fileiras de 2 pinos = 50 vias**, num header com caixa (box header) e chave de polaridade no meio. Usei o brilho dos pinos: passo constante de ~34,5 px entre as fileiras, 25 posições, conferidas uma a uma no recorte marcado. A grade é quadrada, o que é compatível com 2,54 mm.
- **DEDUÇÃO** (escala pela foto): comparando com o chip TSOP-II da ISSI (20,95 mm de corpo), o passo dá ~2,4 mm. Isso fica perto de 2,54 mm e longe de 2,0 mm. O comprimento ocupado pelos pinos (~57 mm) também combina com 2x25 a 2,54 mm (61 mm), e não com 2x20 (48 mm).
- Isso **corrige** a estimativa "cerca de 2x20" de `analysis/pt-BR-raw/componentes.md` e de `15-erro-camera.md` §4, que já diziam "contagem não confirmada".
- **FATO** (foto `hardware/photos/2026-12-05_camera-board-CBE.jpg`): o cabo é flat **cinza, com o fio 1 vermelho**. Do lado da CBE ele tem um conector IDC com trava ou alívio de tensão (barra preta sobre o cabo).
- **NÃO VERIFICADO**: o número de vias no lado da CBE (supõe-se o mesmo cabo, reto, pino a pino), a bitola (28 AWG é o padrão do flat cinza de 1,27 mm) e o comprimento.
- **FATO** (`15-erro-camera.md`): o erro de câmera do scandump é artefato. **DEDUÇÃO**: só faça cabo novo se a inspeção do passo 9 do roteiro achar dano (pino torto, IDC aberto, vinco). Os itens de câmera abaixo custam pouco e podem ficar como reserva.

### C. Pontos de qualidade que mudam a escolha da loja

- **FATO** (anúncios do ML, texto do vendedor): vários kits Mini-Fit genéricos dizem "suportam até 5 A". **FATO** (Mouser, página do 39-00-0039): o terminal Molex genuíno é especificado para **9 A**. **DEDUÇÃO**: genérico serve para treino e para ligações de pouca corrente. No J18 e nos trilhos de 3,3/5,3 V, use Molex.
- **FATO** (anúncios do ML): há "Kit Terminal Mini Fit Fêmea 100 peças" para **22–28 AWG**. Esse não serve para fio 18 AWG. Procure terminal **18–24 AWG** (5556T) ou **16–22 AWG**.
- **FATO** (anúncios do ML): muitos "Mini Fit macho" são carcaças **de cabo** (5559), não headers de placa. Para a placa, procure "PCI 180°" ou compre o Molex 39-28-10x3.
- **FATO** (Digi-Key): o terminal Mini-Fit para **16 AWG** é outro, o Molex **39-00-0078** (858 em estoque). O 39-00-0039 vai só até 18 AWG. **DEDUÇÃO**: use **18 AWG em todo o Mini-Fit**. O J1 já tem dois contatos por polo, então 2 fios de 18 AWG por polo bastam para os ~5–6 A do barramento de 24 V (estimativa do 07 §4.2). Deixe o 16 AWG para um chicote novo do lado da fonte, com JST SVH-41T-P1.1 (16–20 AWG), se um dia for feito.
- **FATO** (Digi-Key): SVH-21T-P1.1 = 18–22 AWG; SVH-41T-P1.1 = 16–20 AWG. No ML, os terminais "VH 3,96" são clones, quase todos de vendedor internacional. **DEDUÇÃO**: para o plugue original da PPQ, compre JST genuíno.
- **FATO** (Digi-Key, página do 0638190900): o alicate oficial Molex para Mini-Fit Jr. aparece como **Obsolete**. O substituto e o preço atual **não foram verificados**.

### D. Frete, impostos e câmbio

- **FATO** (Digi-Key BR, "Prazo e custo de entrega"): frete fixo de **US$ 40** em todo pedido para o Brasil, com prazo de 1 a 5 dias. Os preços aparecem em USD.
- **FATO** (Mouser BR, página inicial e de novos clientes): frete de **US$ 35**, sem pedido mínimo. Os impostos de importação e as taxas alfandegárias são cobrados **na entrega**. O preço do terminal 39-00-0039 na Mouser é igual ao da Digi-Key (US$ 0,17 a unidade).
- **NÃO VERIFICADO**: se a Digi-Key cobra os impostos no checkout ou na entrega, e quanto dá de imposto para a CAMP.
- **FATO** (Banco Central, PTAX de 4/dez/2026, fechamento): US$ 1 = **R$ 5,6934**. Usei R$ 5,69 nas conversões.

---

## Lista de compras

Os preços foram vistos em 5/dez/2026. **ML** = Mercado Livre. O ML bloqueia a leitura automática da página (pede captcha), então os preços do ML vêm do **trecho que aparece na busca**. Confira no anúncio antes de comprar. "—" = preço não apareceu.

### 1. Mini-Fit Jr. (4,2 mm): chicotes da psu-v2

Quantidades para 5 conectores na placa (J1–J5) e para os plugues das duas pontas, com cerca de 2x de reserva.

| # | Item | Peça | Qtd | Loja | Preço (5/dez) | Link |
|---|---|---|---|---|---|---|
| 1.1 | Header de placa vertical 2x2 | Molex **39-28-1043** (5566-04A) | 6 | Digi-Key | US$ 0,85 un. (US$ 0,722 de 10 em diante) | https://www.digikey.com.br/en/products/detail/molex/0039281043/61400 |
| 1.2 | Header de placa vertical 2x3 | Molex **39-28-1063** (5566-06A) | 3 | Digi-Key | US$ 1,10 un. | https://www.digikey.com.br/en/products/detail/molex/0039281063/61404 |
| 1.3 | Header de placa vertical 2x4 | Molex **39-28-1083** (5566-08A) | 3 | Digi-Key | US$ 1,49 un. | https://www.digikey.com.br/en/products/detail/molex/0039281083/61407 |
| 1.4 | Carcaça de cabo 2x2 | Molex **39-01-2040** (5557-04R) | 10 | Digi-Key | US$ 0,31 un. | https://www.digikey.com.br/en/products/detail/molex/0039012040/61376 |
| 1.5 | Carcaça de cabo 2x3 | Molex **39-01-2060** (5557-06R) | 5 | Digi-Key | US$ 0,37 un. | https://www.digikey.com.br/en/products/detail/molex/0039012060/61379 |
| 1.6 | Carcaça de cabo 2x4 (inclui o plugue do J18) | Molex **39-01-2080** (5557-08R) | 5 | Digi-Key | US$ 0,70 un. | https://www.digikey.com.br/en/products/detail/molex/0039012080/61382 |
| 1.7 | Terminal fêmea 18–24 AWG, estanhado | Molex **39-00-0039** (5556T) | 100 | Digi-Key | US$ 11,91 o cento | https://www.digikey.com.br/en/products/detail/molex/0039000039/61448 |
| 1.7b | O mesmo terminal (alternativa) | Molex 39-00-0039 | 100 | Mouser BR | US$ 11,80 o cento | https://br.mouser.com/ProductDetail/Molex/39-00-0039?qs=jsoPY5EnoNukaZLXtX9KoA%3D%3D |
| 1.8 | (Opcional) terminal fêmea 16 AWG | Molex **39-00-0078** | 25 | Digi-Key | US$ 0,19 un. (US$ 3,76 por 25) | https://www.digikey.com.br/en/products/detail/molex/0039000078/284604 |
| 1.9 | Genérico para treino: carcaça 8 vias + terminais, 10 kits | sem marca, "até 5 A" | 1 kit | ML | R$ 33,00 | https://www.mercadolivre.com.br/nbby-conector-mini-fit-8-vias-terminal-femea-10-kits/p/MLB2118120959 |
| 1.10 | Genérico: header 2x2 PCI 180°, 25 un. | anúncio diz "até 9 A" | opcional | ML | R$ 46,56 | https://www.mercadolivre.com.br/25x-conector-mini-fit-4-vias-2x2-42mm-180-graus-macho-pci/up/MLBU3761082623 |
| 1.11 | Genérico: kit carcaça 6 vias fêmea + macho + terminais | sem marca | opcional | ML | — | https://www.mercadolivre.com.br/conector-mini-fit-femea-e-macho-6-vias-terminais-2-kits/p/MLB70420025 |
| 1.12 | Genérico: terminal fêmea 18–24 AWG, 100 un. (JS-1149-T) | sem marca | opcional | Achei Componentes (fora da lista, loja BR) | R$ 16,00 | https://www.acheicomponentes.com.br/diversos/kit-10-pecas-terminal-para-crimpar-femea-conector-mini-fit-18-24-awg-js-1149-t |

- Baú da Eletrônica: a busca no site não trouxe nenhum Mini-Fit (FATO, busca de 5/dez).
- Eletrogate e FilipeFlop/MakerHero: não encontrei Mini-Fit, terminais nem fio AWG. A busca da MakerHero só mostrou alicate de RJ45 (FATO).

### 2. Fio

| # | Item | Qtd sugerida | Loja | Preço (5/dez) | Link |
|---|---|---|---|---|---|
| 2.1 | Fio 18 AWG silicone, kit de 6 cores, 7,6 m (25 pés) por cor | 1 kit | Amazon BR (fora da lista, vendedor de importado, entrega ~17/dez) | R$ 261,22 | https://www.amazon.com.br/dp/B089CW7YSR |
| 2.2 | Fio 18 AWG silicone, 6 cores, 1,5 m por cor (pode ser curto) | alternativa | Amazon BR | R$ 99,11 | https://www.amazon.com.br/dp/B08P5NB1XC |
| 2.3 | Fio 18 AWG silicone, kit de 6 cores | alternativa | ML | — | https://www.mercadolivre.com.br/silicone-wire-6-colors-18-awg-165ft-tinned-copp/p/MLB2119269607 |
| 2.4 | Cabinho automotivo 0,75 mm² (~18 AWG), rolo de 25 m, várias cores | 1 rolo preto + 1 por trilho | ML | — | https://www.mercadolivre.com.br/fio-cabinho-automotivo-075mm-18awg-rolo-25-metros-cores/up/MLBU4903289111 |
| 2.5 | (Opcional) fio 16 AWG silicone, kit de 10 cores | só se for usar 16 AWG | Amazon BR | R$ 165,84 | https://www.amazon.com.br/dp/B01M7NWX7A |
| 2.6 | (Opcional) fio 16 AWG silicone, 5 cores, 20 m | alternativa | ML | — | https://produto.mercadolivre.com.br/MLB-5583707991-kit-de-fios-bojack-16-awg-silicone-flexivel-5-cores-20m-_JM |

- Cores, **DEDUÇÃO / sugestão**: siga o padrão ATX para os trilhos comuns: laranja = +3,3 V, vermelho = +5,3 V, amarelo = +12 V, preto = GND. Para +24 V, use uma cor que não exista no padrão ATX, por exemplo **marrom**.
- **DEDUÇÃO**: 0,75 mm² fica um pouco abaixo do 18 AWG (0,82 mm²), mas dentro da faixa de 18–24 AWG do terminal. **Evite cabinho de 1,0 mm²** no terminal 39-00-0039: é mais grosso que 18 AWG.
- **NÃO VERIFICADO**: o diâmetro máximo de isolação que a carcaça Mini-Fit aceita. Confira na especificação Molex PS-5556-001 antes de comprar silicone grosso.

### 3. Alicates e ferramentas

| # | Item | Loja | Preço (5/dez) | Link | Nota |
|---|---|---|---|---|---|
| 3.1 | Alicate de catraca **SN-58B**, 0,25–1,5 mm² (anúncio cita Molex e JST) | ML | R$ 113,09 | https://www.mercadolivre.com.br/alicate-de-crimpagem-de-terminal-sn58b-02515-mm/up/MLBU5313895149 | Serve para Mini-Fit e VH, segundo o anúncio. Qualidade da crimpagem: NÃO VERIFICADO |
| 3.2 | Alicate de catraca "Jrready" para Mini-Fit Jr. | ML | — | https://www.mercadolivre.com.br/catraca-de-crimpagem-jrready-mini-fit-jr/p/MLB2122980788 | Específico para Mini-Fit |
| 3.3 | Kit DXCRIMP: alicate + conectores Mini-Fit, 18–26 AWG | Amazon BR | R$ 322,47 | https://www.amazon.com.br/dp/B0DTJFCV6S | Vem com carcaças genéricas |
| 3.4 | Alicate oficial Molex 63819-0900 | Digi-Key | — (Obsolete) | https://www.digikey.com.br/en/products/detail/molex/0638190900/1873804 | Substituto e preço: NÃO VERIFICADO |
| 3.5 | Prensa para IDC TL-214 | Mamute Eletrônica (fora da lista, loja BR) | R$ 110,00 (esgotado) | https://www.mamuteeletronica.com.br/alicate-para-crimpar-conectores-idc-latch-e-db-flat-tl-214-16883 | Um torno de bancada com mordente liso também prensa IDC (DEDUÇÃO, prática comum) |

- **DEDUÇÃO**: depois de crimpar, faça um teste de puxar cada terminal com força firme. Confira também que a aba de isolação abraça a capa e não o cobre. Um terminal mal crimpado no J18 repete o defeito que se quer eliminar.
- Extrator de terminal Mini-Fit (para corrigir erros sem quebrar a carcaça): é útil, mas **o preço não foi levantado**.

### 4. Cabo das câmeras (50 vias, a confirmar no cabo)

| # | Item | Qtd | Loja | Preço (5/dez) | Link |
|---|---|---|---|---|---|
| 4.1 | Flat cinza 50 vias, passo 1,27 mm, 28 AWG (por metro) | 2 m | ML | R$ 19,88/m | https://www.mercadolivre.com.br/flat-cable-50-vias-cinza-28-awg-metro/up/MLBU603265372 |
| 4.2 | O mesmo, no Baú | 2 m | Baú da Eletrônica | R$ 19,86 (**indisponível**) | https://www.baudaeletronica.com.br/produto/cabo-flat-50-vias-cinza-28-awg.html |
| 4.3 | IDC fêmea 2x25, 2,54 mm, **com alívio de tensão**, 10 un. | 1 kit | ML | R$ 22,05 | https://www.mercadolivre.com.br/10-pecas-conector-femea-latch-idc-cabo-flat-50-vias-c-alivio/up/MLBU1417887774 |
| 4.4 | IDC fêmea 50 vias (latch) | 6 | Baú da Eletrônica | R$ 2,99 un. (**indisponível**) | https://www.baudaeletronica.com.br/produto/conector-latch-femea-50-vias.html |
| 4.5 | (Opcional, genuíno) IDC 3M 3425-7650, 50 vias, contato dourado, com alívio de tensão | 4 | Digi-Key | US$ 11,92 un. | https://www.digikey.com.br/en/products/detail/3m/3425-7650/1237674 |
| 4.6 | Se a contagem der 40 vias: IDC latch 40 vias | 6 | Baú da Eletrônica | R$ 2,25 un. | https://www.baudaeletronica.com.br/produto/conector-latch-femea-40-vias.html |

- **DEDUÇÃO**: monte o cabo novo reto (pino 1 com pino 1), com o fio vermelho do mesmo lado do original. Use o mesmo comprimento e a mesma dobra do cabo antigo, e copie a posição do alívio de tensão. Fotografe o original antes de soltar.

### 5. Terminais JST VH de reposição (plugue original da PPQ-1003D)

| # | Item | Qtd | Loja | Preço (5/dez) | Link |
|---|---|---|---|---|---|
| 5.1 | Terminal **SVH-21T-P1.1** (18–22 AWG), tira de 100 | 100 | Digi-Key | US$ 0,0811 un. (tira de 100 ≈ US$ 8,11) | https://www.digikey.com.br/en/products/detail/jst-sales-america-inc/SVH-21T-P1-1/26213756 (ver "Alternate Packaging: Strip 100") |
| 5.2 | (Opcional) terminal **SVH-41T-P1.1** (16–20 AWG), tira de 100 | 100 | Digi-Key | US$ 0,0881 un. (≈ US$ 8,81) | https://www.digikey.com.br/en/products/detail/jst-sales-america-inc/SVH-41T-P1-1/26215555 |
| 5.3 | Carcaça **VHR-8N** (reserva do plugue do CN3) | 2 | Digi-Key | US$ 0,22 un. | https://www.digikey.com.br/en/products/detail/jst-sales-america-inc/VHR-8N/608610 |
| 5.4 | Carcaça **VHR-5N** (reserva do plugue do CN2) | 2 | Digi-Key | US$ 0,16 un. | https://www.digikey.com.br/en/products/detail/jst-sales-america-inc/VHR-5N/608627 |

- **NÃO VERIFICADO** (07 §1.2): se os plugues do scanner são VHR-xN ou VHR-xM, e a bitola dos fios originais. Leia a marca impressa na isolação (ex.: "UL1007 18AWG") antes de escolher entre 21T e 41T. Se estiver em dúvida, compre os dois. São baratos.
- No ML só achei clones de VH (anúncios internacionais, vários indisponíveis). Não recomendo para esta fonte (DEDUÇÃO).

### 6. Total estimado do pedido Digi-Key (sem os opcionais)

| Linha | US$ |
|---|---|
| 1.1 (6 un. × 0,85) | 5,10 |
| 1.2 (3 × 1,10) | 3,30 |
| 1.3 (3 × 1,49) | 4,47 |
| 1.4 (10 × 0,31) | 3,10 |
| 1.5 (5 × 0,37) | 1,85 |
| 1.6 (5 × 0,70) | 3,50 |
| 1.7 (100) | 11,91 |
| 5.1 (100) | 8,11 |
| 5.3 + 5.4 | 0,76 |
| **Peças** | **42,10** |
| Frete fixo Brasil | 40,00 |
| **Total antes de impostos** | **82,10 ≈ R$ 467** |

- **DEDUÇÃO**: o frete é quase igual ao valor das peças. Vale juntar neste mesmo pedido o que mais a psu-v2 precisar da Digi-Key, por exemplo os B8P-VH e B5P-VH genuínos citados no 07 §4.1.
- Somando a parte nacional (alicate SN-58B, fio 18 AWG, flat e IDC do ML), dá uns **R$ 300 a 450**, conforme o kit de fio escolhido.

---

## O que isso muda para a CAMP

1. **Antes de comprar o cabo das câmeras:** meça a largura do flat original com uma régua. 63,5 mm = 50 vias; 50,8 mm = 40 vias. Ou conte os pinos no header J15, que está vazio, sem mexer em J13/J14. A foto indica 50.
2. **Antes de comprar os chicotes:** faça a medição do chicote original (07 §2: pinagem, cores, bitola, comprimento). Isso define quantos metros de cada cor comprar e qual terminal VH usar.
3. **Identifique o conector do J10 da LME** (6 vias, uma fileira). O Mini-Fit não serve na ponta da LME.
4. **Um pedido Digi-Key** com os itens 1.1–1.7 e 5.1–5.4 (e, se quiser, os headers VH genuínos da placa nova). **Uma compra no ML** com o alicate SN-58B, o fio 18 AWG, o flat de 50 vias e os IDC de 50 vias com alívio.
5. Use os genéricos do ML (1.9) para **treinar a crimpagem** antes de montar os chicotes de verdade. No J18, só Molex.
6. Não ligue nenhum chicote novo no scanner antes da pinagem medida (regra OD-2 de `13-licoes-hackaday-e-conectores.md`).
7. Sugestão para o repositório (não escrevi lá): corrigir "aprox. 2x20" para "2x25 pela foto, confirmar no cabo" em `analysis/pt-BR-raw/componentes.md` e `15-erro-camera.md` §4.

---

## Fontes

Arquivos locais:
- `/mnt/user-data/uploads/4927f9db-image.jpg` (J13–J16, J18, J19); recortes em `/tmp/crops28/j13.png` e `/tmp/crops28/j13_marked.png` (temporários; refazer recortando x 690–820, y 100–850 da imagem exibida a 2000 px).
- `/home/claude/repo/hardware/photos/2026-12-05_camera-board-CBE.jpg` (cabo flat cinza com fio vermelho).
- `/home/claude/repo/design/psu-v2/07-connectors-harness-mechanical.md`, `13-licoes-hackaday-e-conectores.md`, `kicad/psu-v2-bom.csv`.
- `/usr/share/kicad/footprints/Connector_Molex.pretty/Molex_Mini-Fit_Jr_5566-04A_2x02_P4.20mm_Vertical.kicad_mod` e `..._5566-04A2_...`.
- `/home/claude/agents/noite/15-erro-camera.md`; `/home/claude/repo/analysis/pt-BR-raw/componentes.md`.

Lojas e fabricantes (consultados em 5/dez/2026):
- Digi-Key BR, páginas de produto listadas nas tabelas; frete: https://www.digikey.com.br/pt/help-support/delivery-information/delivery-time-and-cost
- Mouser BR, 39-00-0039: https://br.mouser.com/ProductDetail/Molex/39-00-0039?qs=jsoPY5EnoNukaZLXtX9KoA%3D%3D ; condições: https://br.mouser.com/pt/new-customers/
- Baú da Eletrônica: páginas listadas; categoria de flat: https://www.baudaeletronica.com.br/acessorios/cabos/cabo-flat
- Mercado Livre: anúncios listados (preços pelo trecho da busca).
- Amazon BR: páginas listadas (preços lidos pelo provedor de dados da Amazon BR).
- Banco Central, PTAX USD 1–4/dez/2026: https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/
