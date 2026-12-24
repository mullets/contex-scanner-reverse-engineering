# Base para 4 reguladores (HP 815mfp, fonte nova 12 V)

16/dez/2026. Placa de 156 × 131 × 3 mm para 4 módulos LM2596 com display (ZX-052 V2.0), fixada na chapa preta com 4 furos que fica sobre o cabo flat e o ventilador.

**Medidas ESTIMADAS por foto** (IMG_6303–6311, esquadro em polegadas; sem paquímetro):
- chapa: furos esq./dir. ~112 mm, par vertical ~21 mm → viraram **rasgos de ±4 mm**;
- módulo: ~66 × 36 mm, furos ~60 × 30 mm → **rasgos curtos** (M3 com folga).

Etiquetas: 24 V e 12 V (fileira de cima), 5.3 V e 3.3 V (de baixo) — relevo 0,6 mm no STL; camada GRAVAR no DXF. Os 4 módulos são iguais: o 24 V vem de um elevador ligado na fonte, e o LM2596 desse lugar fica só para o display ficar igual aos outros (decisão do Rafael, 16/dez).

Arquivos: `base-4-reguladores.dxf` (corte a laser, acrílico 3 mm), `base-4-reguladores.stl` (impressão 3D), `base-4-reguladores.png` (conferência). Para refazer com medidas reais: editar os parâmetros no topo de `gerar.py` e rodar `python3 gerar.py`.

Montagem (dedução): espaçadores M3 de ~10–15 mm entre a base e a chapa, para a base passar por cima do cabo flat; módulos sobre espaçadores M3 de 5–8 mm; janelas sob cada módulo e o ventilador abaixo para o ar circular; não tapar a grade do ventilador; manter os reguladores longe dos cabos das câmeras e da placa FireWire (ruído de chaveamento). Antes de imprimir, conferir a base em papel 1:1 sobre a chapa.

Folha 1:1 e alturas (`folha-1-1-A4.pdf`, 2 páginas): página 1 = base em tamanho real com cotas e barra de 100 mm para conferir a impressão; página 2 = vista lateral 1:1 com todas as alturas (chapa 1,5 + espaçador 12 + base 3 + espaçador 6 + placa 1,6 + componentes ~13 ≈ **37 mm**, estimado). Precisa de ≥ 42 mm livres até a tampa. `montagem-3d.stl` abre em 3D no Mac (barra de espaço / Visualização Rápida). Módulo agora 66 × 39 mm (est.), furos 60 × 33 mm.

## v2 (16/dez 17h31) — vale esta
Correção do Rafael: **só a área preta da chapa pode ser usada** (retângulo ~170 × 44 mm, estimado). A v1 (156 × 131 mm) passava por cima do cabo flat e do ventilador e fica **obsoleta**.
- Dois andares iguais de **146 × 42 × 3 mm**, cada um com 2 módulos: andar 1 = 5.3 V e 3.3 V (com os rasgos dos 4 furos da chapa, parafuso M3 escareado); andar 2 = 24 V e 12 V.
- Entre andares: 2 espaçadores M3 de 28 mm no vão entre os módulos.
- Altura total ≈ **56 mm** acima da chapa (estimada) → precisa de ≥ 61 mm livres até a tampa.
- Arquivos: `v2-folha-1-1-A4.pdf` (planta 1:1 + vista lateral com alturas), `v2-andar1.dxf/.stl`, `v2-andar2.dxf/.stl`, gerador `gerar_v2.py`.

## v3 (16/dez 17h35) — vale esta (substitui v1 e v2)
Pedido do Rafael: **"0000" — 4 em série, deitados, girados 90°**, para ver os displays e alcançar os trimpots (v2 em dois andares escondia o de baixo).
- Base **169 × 70 × 3 mm**; módulos com 39 mm ao longo da faixa preta e 66 mm de fundo; ordem 24 V, 12 V, 5.3 V, 3.3 V.
- Os 66 mm de fundo passam da faixa preta (~44 mm): a base avança ~13 mm para cada lado, **elevada 10 mm** em espaçadores M3 presos nos 4 furos da chapa. Conferir na folha impressa se o avanço bate em algo.
- Altura total ≈ **35 mm** acima da chapa → precisa de ≥ 40 mm livres.
- Arquivos: `v3-folha-1-1-A4.pdf`, `v3-base.dxf`, `v3-base.stl`, gerador `gerar_v3.py`.

## Saídas no mesmo conector de hoje (16/dez 17h38)
Pedido do Rafael: o chicote original (13 fios, CN3 + CN2 da Mean Well PPQ-1003D) tem que encaixar sem mudança. Solução: uma **plaquinha de saída** com os mesmos headers machos **JST B8P-VH (CN3)** e **JST B5P-VH (CN2)**, passo 3,96 mm, na mesma ordem física da fonte (CN3 à esquerda). Os 4 módulos ligam nela por fio.

Ordem física (a partir da ponta do CN3), segundo datasheet + manual (`design/psu-v2/07-connectors-harness-mechanical.md` §1.2), **NÃO MEDIDA**:

| Posição | Conector | Ligar em |
|---|---|---|
| 1–3 | CN3 | saída do módulo **3,3 V** |
| 4–8 | CN3 | **GND** (negativo de todos os módulos e da fonte 12 V) |
| 9–11 | CN2 | saída do módulo **5,3 V** |
| 12 | CN2 | saída **12 V** |
| 13 | CN2 | saída **24 V** |

**Antes de ligar:** fotografar a marca de pino 1 da placa da PPQ original e conferir esta tabela com o multímetro no chicote (continuidade até J18/J10/J2), porque datasheet e manual numeram os pinos em sentidos opostos. Posição da plaquinha: onde o chicote alcança (a definir na foto); no 3D ela aparece na ponta do 3,3 V.

## Decisão 16/dez 17h42: fonte ATX no lugar da PPQ-1003D
Rafael: a PPQ-1003D vai para o lixo. No lugar dela entra uma **fonte ATX**, usada só no **12 V**, que alimenta os 4 reguladores (mesmo esquema de `docs/pt-BR/solucao-barata-fonte.md`). Há também um cooler (o uso ainda não está definido).

- FATO (padrão ATX/PS2): a caixa mede 150 × 86 × 140 mm e é fixada só pela face traseira, com 4 furos de rosca #6-32.
- FATO (datasheet PPQ): a original ocupa 177,8 × 107,95 × 40 mm, com 4 furos de Ø3,96 mm no padrão 165,1 × 95,25 mm.
- Rafael: a ATX vai **dentro**, no lugar da PPQ; cabe.
- **v4 (atual):** `gerar_v4.py`. Base de 177,8 × 148 × 3 mm presa nos 4 furos da PPQ, com 4 cantoneiras de 12 mm, 2 fitas de 25 mm e janelas de ar. Arquivos: `v4-suporte-atx-A3.pdf` (folha 1 = gabarito 1:1, folha 2 = projeções 1:2), `v4-suporte-atx.png`, `v4-suporte-atx.dxf/.stl`.
- Os reguladores continuam na base v3 (faixa preta).

## 16/dez 18h25: saídas no padrão atual dentro da base v3
A base passou para 184 × 70 mm. Ganhou uma aba de 15 mm do lado do 3,3 V, com a plaquinha de saída: **JST B8P-VH (CN3) + B5P-VH (CN2)**, os mesmos conectores da PPQ e na mesma ordem física, presa por 2 parafusos M2,5. A projeção está em `v3-projecao-A3-1-1.pdf` / `v3-projecao.png` (`projecao_v3.py`). O pino 1 e a posição ainda precisam ser conferidos na placa antiga.

## 16/dez 18h35: fiação com cores padrão
O diagrama está em `fiacao-A3.pdf` / `fiacao.png` (`fiacao.py`), com as cores do padrão ATX: 12 V amarelo, 5,3 V vermelho, 3,3 V laranja, GND preto, PS_ON verde. O 24 V usa branco, porque o ATX não tem cor para ele, e o 27 V interno usa marrom. O 12 V e o 24 V saem do step-up de 27 V, porque um buck não consegue regular 12 V a partir de 12 V. Os fusíveis são provisórios. LIMITE: cada LM2596 dá ~2–3 A; medir a corrente de cada trilho antes de ligar.

## Material (16/dez 18h57)
A base v3 é uma peça única impressa. Use **ASA ou ABS** (amolecem perto de 95–100 °C). PETG (~75 °C) só como segunda opção. **PLA não** (amolece com ~55 °C). Para imprimir: 4 perímetros, 40% de preenchimento e 100% em volta dos furos, deitada.

## Gabarito para acrílico (16/dez 19h)
O Rafael vai furar uma chapa de acrílico de 3 mm usando o gabarito impresso: `gabarito-acrilico-A4-1-1.pdf` (`gabarito_acrilico.py`). A chapa mede 214 × 70 mm e leva os 4 módulos, o step-up (aba de 26 mm) e a plaquinha CN3/CN2 (aba de 19 mm). São 24 furos: A Ø3,2 ×16, B Ø3,2 ×2, C Ø2,7 ×2, D Ø3,4 ×4.

## Conversor 12→24 V (16/dez 19h01), decidido em 24/dez (veja v5)
O Rafael vai usar o conversor CPOWER 12→24 V fixo: 5 A / 120 W, entrada de 12–14 V, encapsulado em alumínio, 63 × 60 × 22 mm, 100 g (dados do anúncio, R$ 94,90). Ele **substitui o step-up**.
- DEDUÇÃO: o LM2596 não consegue tirar 24 V de 24 V (precisa de ~2–3 V de folga). Então o 24 V sai direto do conversor, e o módulo de 12 V passa a ser alimentado pelos 24 V.
- Proposta: fixar o conversor no chassi de metal, e não no acrílico. A chapa de acrílico perde a aba do step-up (fica com ~188 mm).
- DECIDIDO (24/dez): voltímetro de painel na posição do 24 V. Desenhos refeitos na v5, abaixo.

## v5 (24/dez/2026): CPOWER no chassi + voltímetro do 24 V
Decisão do Rafael (24/dez): na posição do 24 V vai um **voltímetro de painel**. O conversor **CPOWER 12→24 V** (63 × 60 × 22 mm) fica preso no chassi de metal, fora da chapa, e substitui o step-up.
- A chapa encolhe para **188 × 70 mm** (sem a aba do step-up). Furação: A Ø3,2 ×12 (3 módulos), C Ø2,7 ×2, D Ø3,4 ×4, e o **recorte E de 30 × 11 mm** para um voltímetro mini 0,36" (corpo ~30 × 11 mm).
- O voltímetro 0,56" (recorte 26,5 × 45,5) **não cabe**: o recorte comeria o furo D da fixação na chapa do scanner. Com outro modelo, mudar `VM` em `gerar_v5.py` e conferir.
- Fiação: ATX 12 V → CPOWER → +24 V (branco) → CN2 pino 13, voltímetro e entrada do módulo do **12 V**; os módulos de 5,3 V e 3,3 V continuam no 12 V da ATX. Sem fio de 27 V.
- Arquivos: `gerar_v5.py` (geometria, `v5-base.dxf/.stl`), `v5-gabarito-acrilico-A4-1-1.pdf`, `v5-projecao-A3-1-1.pdf`, `v5-fiacao-A3.pdf`. Os arquivos v3 ficam como histórico.
- NÃO VERIFICADO: medidas dos módulos e do voltímetro (estimadas por foto); corrente de cada trilho (o LM2596 dá ~2–3 A).
