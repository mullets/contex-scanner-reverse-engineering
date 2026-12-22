# Riscos, manchas e resolução do marcador

[Leitor R04B para baixar](CAMP_HD_Ultra_Leitor_R04B.html) · [Resumo](resumo_leitor.json) · [Script](defeitos.py) · [Regressão](regressao.json)

O R04B conserva a decisão sobre os 800 bits do [leitor R04](../../inspecao/CAMP_HD_Ultra_Leitor_R04.html) e acrescenta uma inspeção do interior das células. O código identifica o padrão desta folha, lote R220702 / Batch 180119. O programa não se comunica com o scanner. A prova PDF permanece idêntica.

## Como testar um impresso

Salve o HTML e abra-o em um navegador com JavaScript. Escolha **Simular risco** para observar a diferença entre o bit lido e a área danificada. Na foto da impressão, mantenha as duas barras pretas inteiras, com a legenda abaixo e uma margem clara. Procure obter pelo menos 600 pixels no comprimento das barras. Use JPEG, PNG ou WebP. Confira os pontos verdes nos cantos externos. Se precisar apontá-los manualmente, comece pelo superior esquerdo e prossiga em sentido horário.

- Vermelho indica diferença de bit. Amarelo indica bit próximo do limiar. Roxo indica uma região irregular, mesmo quando o bit coincide. A prioridade da cor no mapa segue essa ordem. As três listas podem se sobrepor no JSON.
- Em caso de dúvida, faça outra foto perpendicular à folha com iluminação uniforme. Um alerta repetido no mesmo ponto sugere examinar o papel com lupa. Se houver poucos pixels, a leitura dos bits continua disponível e a inspeção de área fica inconclusiva.
- O programa limita o maior lado a 2.800 pixels. O resultado só vale para o recorte processado. Uma cópia reduzida da folha também pode ter os 800 bits corretos.

## Área observada

Cada bit continua baseado em nove pontos no centro. O segundo teste amostra os 70% centrais de cada eixo, de 15% a 85% do módulo. Isso deixa de fora o contorno, onde os vizinhos e o desfoque mais interferem. O menor passo é estimado pela menor altura projetada de células nos quatro cantos. Abaixo de 11,95 pixels o segundo teste é suspenso.

A grade tem até 48 pontos por eixo, com quantidade igual a 1 mais o arredondamento para cima de 0,8 vez o menor passo, limitada ao máximo. Uma amostra é oposta ao bit lido quando cruza o limiar em mais de 3,5% do contraste. O aviso exige simultaneamente pelo menos seis amostras opostas e 3% da grade. São parâmetros experimentais da CAMP. O procedimento é sensível ao enquadramento, iluminação e textura.

## Comparação reproduzível

O ensaio rasterizou o marcador do PDF a 508 ppi, com 30 pixels por módulo. Ambos os leitores partiram dos mesmos dados de luminância. A geometria de cada risco ocupa uma célula de ponta a ponta, com cor oposta à original. Usamos oito células de cada um de cinco grupos, duas direções, três posições e seis espessuras. Cada condição foi testada com cantos conhecidos e com nova detecção automática. O total de condições distintas é 1.440.

| Desafio | R04 localizou | R04B localizou |
|---|---:|---:|
| Riscos de 0,05 mm | 0/240 | 240/240 |
| Riscos de 0,10 a 0,45 mm | 240/1.200 | 1.200/1.200 |
| Manchas de 0,15 mm | 0/120 | 0/120 |
| Manchas de 0,30 mm | 0/120 | 100/120 |
| Manchas de 0,45 mm | 1/120 | 120/120 |
| Manchas de 0,60 mm | 37/120 | 120/120 |

As manchas são discos binários em posições pseudoaleatórias dentro das células. A contagem exige que o leitor indique a própria célula alterada em alguma lista, não apenas que mostre um alerta geral. As dimensões são nominais. Uma linha de um pixel em alto contraste é um sinal idealizado. A folha impressa tem desfoque, textura e outras interferências.

[Dados de riscos R04](riscos_R04.csv) · [R04B](riscos_R04B.csv) · [Manchas R04](manchas_R04.csv) · [R04B](manchas_R04B.csv)

**Atenção às bordas.** Os 63 controles por leitor incluem imagem limpa, superfícies uniformes, orientação, sombra, ruído e 28 supressões de borda. Ao clarear os primeiros 0,05, 0,10 ou 0,20 mm de qualquer uma das quatro bordas, os dois leitores ainda indicaram coincidência. Com 0,50 mm, o R04B sinalizou irregularidade nos quatro casos. A perda é simulada preenchendo uma faixa com branco dentro do marcador. Isso difere de recortar a própria imagem sem margem. [Controles R04](controles_R04.csv) · [R04B](controles_R04B.csv).

**Digitalização existente.** Um recorte de luminância do TIFF foi reamostrado em quatro larguras, cinco ângulos e três formatos. Para cada combinação, testamos o recorte original, uma célula invertida, um risco e uma mancha em L7 C18. Das 60 versões intactas, os 800 bits coincidiram em todas. O R04B concluiu a inspeção de área nas 30 maiores, com 892 ou 1.784 px de largura total do recorte, e pediu maior resolução nas demais. Nas 30 maiores, localizou os 30 riscos e as 30 manchas. A inversão foi localizada nas 60 variantes. O R04 anterior aceitou todos os riscos e manchas parciais desse grupo. As 240 variantes têm a mesma origem. [Dados R04](digitalizacao_R04.csv) · [R04B](digitalizacao_R04B.csv).

## Reprodução

Na raiz da R04, instale as dependências da revisão e Playwright com Chromium. Se necessário, defina a variável CHROMIUM com o executável. O HTML funciona sozinho. Verifique o relatório de saída para o resultado das simulações.

```sh
python -m pip install playwright
python -m playwright install chromium
python -B estresse/leitor/defeitos.py . --saida novos_defeitos
python -B estresse/leitor/regressao.py --saida nova_regressao
```

Quem possui a digitalização conhecida pode acrescentar `--referencia referencia.tif` ao primeiro comando. O [teste de regressão](regressao.py) confere os 800 erros isolados e 16 projeções com cantos conhecidos, cinco recortes de PDF, exportação, controles e tela estreita. O ensaio de defeitos verifica também uma falha de arquivo e o bloqueio da exportação até uma nova leitura.
