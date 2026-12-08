# Casos de 815mfp / 4200 / 4500 no Copytechnet (levantamento de 7/dez/2026)

Resumo feito por busca na web, sem login. Tópicos lidos por meio de cópias em cache; as datas são aproximadas.

| Tópico | Sintoma | O que foi dito | Resultado |
|---|---|---|---|
| 70307 "815mfp won't turn on" (~2022) | não liga; "No scanner found" | Plotterguy: desplugar e replugar a placa principal faz dar boot (origem da dica do J18). Kiran: fonte "notoriously bad", trocar antes de tudo; num aparelho dele, mau contato no FireWire do lado do scanner | sem solução confirmada |
| 90579 "scanner 4200 is not recognized" | software não acha o scanner | Kiran: cabos e conectores FireWire "notoriously flimsy"; trocar o cabo e não deixar pendurado puxando o conector do scanner | sem solução |
| 1588840 (tópico da CAMP, 2024–25) | Código 10 | Kiran: Código 10 = driver; conector FireWire frágil (já calçou com cartão dobrado); **a placa de E/S dele acabou falhando e ele sucateou o scanner, que tinha parado de comunicar**; checar o smart card na bandeja atrás da faixa frontal; placa de interface USB Q1278-60015 × FireWire Q1277-60004 (não tem certeza de que a Q1278 é USB) | sem solução |
| 99935 "hp 815mfp" | sair do PC original (Win2000) | WIDEsystem não traz driver; SBP2port.sys deu tela azul em XP/Vista/7; driver do Crystal Tx 40 indicado pela Contex não funcionou; funcionou uma vez num HD antigo com Vista | sem solução |
| 107270 "815mfp camera darkness" (jul/2025) | câmeras com brilho diferente, alinhamento não fecha | Kiran: anel O-ring (correia) do motor de ajuste da câmera quebrado ou faltando; fio de costura acima da lâmpada central intacto; horas da lâmpada (> 18 mil, trocar); trocar as placas CCD entre câmeras para ver se o defeito acompanha | sem solução |
| 179088 "Designjet 4500 HD scanner" | não dava boot | **fonte nova resolveu**: deu boot até a tela do HP e seguiu | resolvido pela fonte |
| HP c00123715 (documento HP, não fórum) | erros de costura / ajuste de câmera | sujeira na região de ~21" interfere na imagem do fio; régua da placa-guia em "2"; conferir o fio; calibração de branco ruim na partida estraga as outras até religar | — |

## O que isso muda para nós (dedução)
1. **Fonte:** dois casos de "não liga" com a mesma família de fonte; num 4500 (outro modelo, mesma linha HP/Contex) a troca da fonte resolveu o boot. Reforça a fonte para a **partida**. Nenhum caso liga a fonte ao Código 10.
2. **FireWire:** o que se repete é o **conector físico** do lado do scanner (frágil, mau contato) e a **placa de E/S que falha com o tempo** (Kiran perdeu uma). Bate com a inspeção do J21/conector da IMDB e com a troca do conector FireWire da IMDB como suspeito.
3. **Câmera A (com motor):** conferir o **O-ring/correia do motor de ajuste** e o **fio de costura** antes de qualquer ajuste. Barato e sem SCANtest.
4. **Driver:** SBP2port.sys instável fora do Win2000/XP original; nosso caso (XP SP3 + WIDEsystem 5.0.1) é dos mais próximos do original.
5. **Smart card:** já sugerido pelo Kiran em 2025; o Rafael respondeu que não resolveu. [a confirmar] o que exatamente foi verificado.
