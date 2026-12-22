# R20 · Controle independente de cor

**A leitura do marcador da R20 não comprova a exatidão de cor da impressão.** Este ensaio compara a arte digital com as 288 medições da carta de referência usada pelo Scanner Maintenance 1.1 build 02747. O cálculo independente usa LittleCMS 2.16. O programa HP, a impressora e o scanner físico ficam fora deste ensaio. A versão 02885 pertence ao SCANtest.

## O que se perde no arquivo

A carta da R20 usa DeviceRGB sem perfil nem intenção de saída incorporados. A hipótese sRGB reproduz a conversão aplicada no PDF. A gráfica pode interpretar esses valores de outra forma. As 264 cores e os 24 tons de cinza foram associados por identificador e posição, com conferência de todos os retângulos. O referencial da comparação é o Lab da carta original, com ΔE00 calculado pelo LittleCMS e pesos unitários. Os cortes 1, 2 e 5 servem para descrever os erros. Nenhum deles é um limite de aprovação atribuído à HP.

| Entrada digital | Média ΔE00 | P95 | Máximo | Acima de 2 |
|---|---:|---:|---:|---:|
| XYZ original convertido para Lab D50 | 0,049 | 0,104 | 0,310 | 0 |
| XYZ original em Lab D50 codificado em 16 bits | 0,049 | 0,104 | 0,312 | 0 |
| RGB vetorial da R20 sob sRGB | 0,479 | 3,853 | 10,118 | 23 |
| R20 rasterizada a 200 ou 600 dpi | 0,670 | 3,866 | 10,155 | 23 |
| Somente as 254 amostras em gama, raster | 0,264 | 0,477 | 0,811 | 0 |
| Somente as 34 amostras recortadas, raster | 3,706 | 8,278 | 10,155 | 23 |

Ao converter os XYZ D50 da referência para sRGB linear, 26 amostras exigem componente vermelho negativo e oito exigem azul negativo. As 34 sofreram recorte para zero. Todas as sete diferenças acima de 5 no raster estão nesse grupo. A rasterização com PyMuPDF em 8 bits retornou os mesmos valores médios a 200 e 600 dpi no retângulo central de cada amostra, com metade da largura e da altura. A quantização reduziu os 288 trios RGB distintos da arte a 286 no raster. Os dois pares coincidentes têm diferenças pequenas na referência, de 0,101 e 0,222 ΔE00. O problema dominante é o recorte anterior à rasterização.

O controle Lab de 16 bits usa os XYZ da referência diretamente no espaço de conexão de perfis ICC. Ele demonstra que uma nova preparação a partir da referência pode evitar a perda digital do sRGB. Não é uma simulação da tinta no papel. Aumentar a resolução do arquivo já recortado não recompõe essas cores. Para julgar a cópia, é preciso medir o material impresso com espectrofotômetro, inclusive as áreas branca e preta, e comparar sob condições compatíveis com a referência. O marcador não mede o lote de papel.

## Validação fora da amostra

O script ajusta uma matriz RGB linear → XYZ D50 por mínimos quadrados, com as curvas do sRGB. Constrói um perfil de entrada ICC v4.3 temporário em memória e executa a transformação relativa para Lab D50. O cálculo matricial direto verifica o resultado em cada execução. Nenhum perfil é gravado. A validação usa 12 blocos, cada um com uma linha inteira de 22 cores e dois cinzas consecutivos. Cada previsão exclui o próprio bloco do ajuste. Isso avalia a generalização entre cores da mesma carta sintética. Um ensaio em outra impressão ou em um scanner real continua necessário.

| Cenário | sRGB sem ajuste | ICC ajustado no nominal | ICC reajustado no cenário |
|---|---:|---:|---:|
| Raster nominal | 0,670 | 0,750 | 0,750 |
| Desfoque de 0,5 mm | 0,670 | 0,750 | 0,750 |
| Erro lateral de 2 mm | 1,208 | 1,188 | 1,293 |
| Inclinação residual de 0,4° | 2,892 | 2,863 | 2,661 |
| Contraste comprimido | 10,378 | 10,283 | 8,726 |
| Dominante simulada | 4,345 | 4,323 | 0,824 |
| Expoente de 1,10 | 2,719 | 2,644 | 1,897 |

A tabela mostra médias ΔE00 das 288 amostras. No nominal, o ajuste por todas as cores piorou a média e ainda deixou sete diferenças acima de 5. Excluir as 34 cores recortadas do treino produziu média de 0,638 e máximo de 10,233 no conjunto completo. A dominante evidencia o risco de transferir a correção digital para a cópia física. Reajustar com dados da própria condição ajudou nesse exemplo sintético. Não há como inferir essa condição do PDF sozinho.

As perturbações são isoladas no raster de 200 dpi. O desfoque gaussiano tem σ de 0,5 mm. O deslocamento e a inclinação simulam erros residuais nos centros de leitura, com janelas paralelas aos eixos e rotação em torno do centro da borda de entrada. A compressão usa 0,52 × canal + 60 na escala de 8 bits, a dominante usa ganhos RGB de 1, 0,955 e 0,87, e o expoente incide nos canais normalizados. Esses cenários de estresse não estimam o erro de registro do algoritmo HP.

## Repetição

O verificador de coerência usa só Python 3.10 ou posterior e os resultados agregados.

    python verificar.py

Para repetir os cálculos, disponibilize o PDF original em `../CAMP_HP815_4200_Contex_R20.pdf` e a referência particular em `../serieSM/it8data.it8`. Os dois SHA-256 são conferidos. O arquivo de medições e os perfis temporários ficam fora da distribuição. O ambiente usou Python 3.12, liblcms2 2.16, PyMuPDF 1.26.6, NumPy 2.3.5 e SciPy 1.17.0.

    python controle.py --verificar

Sem a opção de verificação, o script gera os agregados `controle.csv` e os metadados `controle.json`. A verificação integral compara os arquivos byte a byte em texto, incluindo versões. Outras versões podem alterar arredondamentos.

No CSV, `ICC_todas_CV` ajusta o cenário atual e `ICC_nominal_CV` usa a leitura nominal para treino e testa a perturbação. `ICC_sem_recorte_CV` exclui da aprendizagem as cores fora de gama. O sufixo `treino` identifica a avaliação do modelo ajustado sem separar blocos. O grupo `cinzas` é um subconjunto das 288 amostras.
