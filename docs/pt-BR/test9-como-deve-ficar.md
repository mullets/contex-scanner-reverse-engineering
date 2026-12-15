# SCANtest 6, Test 9: como deve ficar (HP 815mfp)

15/dez/2026. Guia rápido para conferir a costura entre as câmeras A e B.

![Câmeras A e B no scanner e na tela](../../hardware/maps/cameras/cameras-a-b-scanner-e-tela.png)

![Test 9: certo e errado](../../hardware/maps/cameras/test9-certo-e-errado.png)

## Qual câmera é qual

- **[fato, manual FSG/MTM/002 e Test 9]** Câmera **A**: lado do painel de operação, **com motor** (no Test 9 os botões do motor só se habilitam com a A). Câmera **B**: lado oposto, **fixa**.
- **[fato]** No Test 9 o traço de cima mostra a A à esquerda e a B à direita, com um vão sem dados entre elas. Os quadros de baixo mostram o fim da A e o começo da B.

## O que procurar (sem alvo óptico)

1. Lâmpada acesa e aquecida (1 h).
2. Test 9 → Corrected → verde → Light Profile.
3. Certo: traço alto e reto nas duas câmeras, com **um** dente estreito (3–4 px) no fim da A e **um** no começo da B. Esses dentes são o fio de costura.
4. Errado: a B mostra o dente e a A não. **[dedução]** O fio caiu na máscara da A (pixel > 9714) ou fora da janela de busca; a correção é a alavanca de centro da A (ver [passo a passo](camera-alinhamento-passo-a-passo.md), 3.4).
5. Três dentes na B (como no boot 7) apontam fundo ruim atrás do fio (placa branca dobrada ou com emenda).

## Números

| Item | Câmera A | Câmera B | Fonte |
|---|---|---|---|
| Pixels úteis | 676–9713 | 965/966–10002 | log 1627 e referência do SCANtest |
| Fio, referência de fábrica | ~9620 | ~1080 | arquivo `G6C2W42_OpticalAdjustpattern.CON` do SCANtest 6 (2 câmeras, 42") |
| Fio, padrão do PMB | 9600 | 1250 | log 1627 |
| Fio achado nesta unidade | nenhum (7/dez, provavelmente sem lâmpada boa) | 1088 | logs de 7/dez |
| Nível de ajuste / limiar do fio | 230 / 170 | 230 / 170 | log 1627 |

**[fato]** No arquivo de referência, o fio da A fica a só ~90 px da máscara: pouca folga.

## Save e Load no Test 9

- **Save** (Save Light Profile File): grava a tela num arquivo `*_LPF.CON` no computador. Seguro; salvar antes e depois de cada ajuste.
- **Load / Reference Image**: só abre um arquivo para comparar na tela. Os arquivos `*_OpticalAdjustpattern.CON` são traços **com o alvo óptico** na mesa; sem o alvo, as barras não aparecem. Para este scanner, o certo é o **G6C2W42**.
- **Cuidado (outro teste, Basic Calibration):** "Restore Light Profiles to scanner" e "Save to Flash" gravam na flash do scanner. Não usar sem decisão.

O arquivo de referência é da Contex/HP e não é publicado aqui; só as posições foram anotadas.

## Mais desenhos (15/dez 19h33)

- Quem é quem, o que cada câmera vê e como aparece no Test 9: ![](../../hardware/maps/cameras/cameras-a-b-tudo.png)
- Ajustes da câmera e o que cada um muda: ![](../../hardware/maps/cameras/ajustes-da-camera.png)
- Efeito da alavanca de centro da A no Test 9: ![](../../hardware/maps/cameras/test9-efeito-do-centro.png)
- Paralaxe: por que A e B veem o fio contra pontos diferentes do fundo: ![](../../hardware/maps/cameras/paralaxe-fio-fundo.png)

Fatos: lado, motor, conector, número de série, pixels úteis, posição do fio. Deduções: campo de ~640 mm, sobreposição de ~140 mm, sentido dos pixels, efeito do centro e paralaxe (do manual §5.1).
