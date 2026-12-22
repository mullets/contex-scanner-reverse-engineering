# R01 • Sensibilidade da transição AB no teste 9

A aprovação no limite em dois estados da série 100 dependia da grade de rasterização do emulador. Nos pares pp e pn, com desfoque simulado de 0,060 mm em A e 0,050 mm em B, a Cam_Ajst.dll 02885 mediu **0,800000 e OK** a partir da imagem de 1.200 ppi. Ao calcular a resposta óptica diretamente sobre os retângulos da folha, a DLL mediu **0,794393 e Failed**. Os dois valores estão a menos de um centésimo um do outro. O limite nominal é 0,80 e a margem de arredondamento é 0,005.

Há duas contribuições. A grade de 1.200 ppi introduziu um erro numérico suficiente para trocar a decisão. Mesmo com a integração contínua, deslocar a folha altera a fase das barras em relação às amostras discretas dos CCDs. O primeiro efeito é evitável no modelo. O segundo mostra a sensibilidade de um par de câmeras com pouca margem de foco. Não há fundamento, nesse resultado, para alterar o passo impresso ou compensar a escala da R01.

## Estado de referência e controles

Os vetores são os finais de `replica/direto100.json` anteriores à revisão do modelo óptico. Nos controles de pp e pn, manteve-se a posição, a inclinação, a ampliação e o desfoque de B. Mudou-se somente o desfoque de A para 0,050 mm. Essa mudança testa uma hipótese de melhor foco. O valor de σ caracteriza a imagem e não define um giro de parafuso. O novo percurso guiado do teste 27 é verificado em separado.

| Perfil do par pp | Último contraste de A | Primeiro contraste de B | AB com σ de A em 0,060 mm | AB com σ de A em 0,050 mm |
|---|---:|---:|---:|---:|
| MuPDF 1.200 ppi | 84 | 105 | 0,800000 | 0,990566 |
| Cobertura exata 1.200 ppi | 83 | 105 | 0,790476 | 0,990566 |
| MuPDF 4.800 ppi | 85 | 107 | 0,794393 | 0,990741 |
| Cobertura exata 9.600 ppi | 85 | 107 | 0,794393 | 0,990741 |
| Integral gaussiana contínua | 85 | 107 | 0,794393 | 0,990741 |

As colunas de contraste são do perfil com σ de A em 0,060 mm. No perfil contínuo a 0,050 mm, os contrastes passaram a 108 e 107. A mesma comparação nominal de AB vale para pn. Em np e nn, ambos já com σ de 0,050 mm, o método contínuo mediu AB de 0,990741 e os três critérios foram satisfeitos. A e B receberam OK individualmente nas 707 leituras da série principal.

| Variação de pp | Com σ de A em 0,060 mm | Com σ de A em 0,050 mm |
|---|---:|---:|
| Fase de rasterização MuPDF a 1.200 ppi com a folha imóvel | 6/16 | 16/16 |
| Fase de rasterização MuPDF a 4.800 ppi | 0/16 | 16/16 |
| Fase de rasterização por cobertura a 9.600 ppi | 0/16 | 16/16 |
| Posição horizontal na projeção contínua, de −0,030 a +0,030 mm, passo de 0,001 mm | 28/61 | 61/61 |
| Escala horizontal contínua, de 99,9% a 100,1%, passo de 0,01 ponto percentual | 10/21 | 21/21 |
| Combinação de 5 escalas e 13 posições em toda a mesma faixa | 34/65 | 65/65 |

Na última linha, o intervalo de AB para A a 0,060 mm foi de 0,772727 a 0,803738. Com A a 0,050 mm, ficou entre 0,972727 e 1. Os totais são resultados de uma varredura determinística com cenários repetidos entre grupos. Não estimam probabilidades físicas de aprovação. A bancada não inclui medições da tinta, do papel, da abertura do sensor ou do conjunto óptico real.

## Como a leitura foi verificada

1. A rotina em 11058C60 recebe uma linha de 21.360 bytes. Para cada grupo de 30 máximos e 30 mínimos locais, o código em 11058FB4–110590D8 calcula a diferença entre o oitavo maior pico e o oitavo menor vale válido. Os campos +0x40 e +0x58 conservam o último contraste válido de A e o primeiro de B. Em 11059314–11059348 a DLL divide o menor pelo maior. O histórico de dez leituras começa vazio para cada ensaio. O script registra os textos que a DLL seleciona e confirma a razão separadamente.
2. O observador em 110590D2 registrou os intervalos efetivos sem selecionar os locais de leitura. Em pp a 0,060 mm, o último bloco de A passou de [9167, 9314) para [9068, 9214) entre o método anterior e o contínuo. O primeiro bloco de B passou de [11642, 11779) para [11642, 11781). A mudança de amostras altera a contagem dos extremos. Em `janelas.csv`, o fim é exclusivo e os erros comparam o sinal de cada bloco com a mesma faixa do perfil contínuo. Variar a primeira amostra útil de B em até cinco posições para cada lado mudou a borda reconhecida mas manteve as duas decisões nominais, conforme `bordas.csv`.
3. O cálculo em `continuo.py` valida o hash da folha numerada e os 3.480 retângulos da faixa B. Cada um mede 0,15 mm de largura nominal e o passo é de 0,30 mm, com o fator de conversão do PDF preservado. Não há outro objeto na faixa de 120 ± 25 mm. Todas as trajetórias, incluindo a inclinação e uma margem de nove σ, ficam nesse intervalo. A integração inclui as margens brancas laterais. Para cada intervalo preto [a,b] e posição x, soma-se Φ((b−x)/σ) − Φ((a−x)/σ), em que Φ é a distribuição normal acumulada. A soma dá a fração preta. O sinal é 195 menos 150 vezes essa fração, arredondado para oito bits. O modelo conserva a projeção e as máscaras do kit9.
4. O método CDF dispensa a grade intermediária, por isso aparece com ppi igual a zero. No controle por área, o script calcula a cobertura de cada pixel antes da convolução e da interpolação linear. No controle MuPDF, as coordenadas do raster incluem a translação da grade, compensada ao ler as amostras. A fase varia de 0 a 15/16 de pixel. A escala horizontal se aplica em torno do centro. Um deslocamento positivo move a folha para a direita.
5. As funções `continuo.linha` e `continuo.rgb` alimentam respectivamente os testes 9 e 27. A primeira usa as máscaras de leitura do teste 9. A segunda produz três canais iguais sem aplicar a máscara posterior. O cálculo vale apenas dentro da faixa central de barras da R01. A seção de código da DLL é verificada na memória e no disco em cada medição. O transporte, o sistema operacional e a formação dos sinais continuam emulados.

## Reprodução

Para conferir o relatório salvo, execute `python verificar.py` com a biblioteca padrão. A reprodução exige as pastas irmãs `kit`, `kit9` e `kit27`, a DLL privada já recuperada em `kit9/orig02885` e as asserções ativas. Nenhum binário foi copiado. Versões utilizadas no ensaio foram PyMuPDF 1.26.6, NumPy 2.3.5, SciPy 1.17.0 e Unicorn 2.1.4.

    export OPENBLAS_NUM_THREADS=1
    python -B auditoria.py
    python -B janelas.py
    python -B verificar.py

`leituras.csv` reúne as 707 medições e `resumo.csv` os 55 grupos. O script de janelas repete 10 condições para observar os blocos e acrescenta 22 controles de borda. A conferência por hash da linha original cobre os quatro estados nominais a 1.200 ppi.
