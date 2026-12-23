# Cor e localização da carta em condições simuladas

**A moldura da R04 é vulnerável à perda de definição. Mesmo quando a verificação passa, podem restar diferenças de cor grandes.** A varredura abaixo mede a sensibilidade das tarefas de cor do WIDEsystem 5.7.4 x86. Todas as imagens da série vêm do PDF. Os parâmetros são casos de teste escolhidos para revelar o comportamento da rotina. Eles não foram medidos na impressora ou no scanner.

## Onde a R04 parou

| Resolução | Casos | Falha de moldura inicial | Falha de moldura na verificação | Média acima de 20 | Retorno final 0 |
|---|---:|---:|---:|---:|---:|
| 200 ppi | 98 | 35 | 2 | 8 | 53 |
| 600 ppi | 27 | 5 | 0 | 1 | 21 |

Os grupos têm composições diferentes. A soma de 74 aprovações em 125 cenários **não estima a probabilidade de sucesso**. As resoluções foram definidas pelo ensaio. A medição da moldura também foi repetida separadamente a 1200 ppi. A comparação da espessura usou cinco resoluções.

| Cenário a 200 ppi | Desfecho | ΔE76 médio de 108, DLL | ΔE00 médio de 288, conferência |
|---|---|---:|---:|
| Sem alteração adicional | Passou | 1,532 | 1,134 |
| Combinado leve | Passou | 4,009 | 2,941 |
| Branco limitado a 125/255 | Passou | 14,694 | 12,349 |
| Expoente 1,67 | Passou | 19,964 | 12,930 |
| Expoente 1,68 | Erro 0x80370212 | 20,128 | 13,049 |
| Ganhos R/G/B de 0,5 / 1 / 0,6 | Passou | 18,688 | 13,775 |
| Saturação reduzida à metade | Passou | 2,002 | 1,444 |
| Faixa branca interna nas duas imagens | Passou | 11,975 | 8,545 |
| Mesma faixa só na segunda imagem | Passou | 1,532 | 4,825 |
| Desfoque de 0,10 mm | Moldura inicial, erro 0x8037020B | — | — |

**Um defeito que a média não percebe.** Uma região branca de 20 × 78 mm entre x = 126–146 e y = 70–148 mm, introduzida só na segunda passagem, deixou a média nativa idêntica à de referência. Em 200 e 600 ppi, 42 campos ficaram acima de ΔE00 10. O maior erro foi 55,96 em L14. A média da DLL usa as colunas 1, 2, 3, 5, 6, 7, 9, 10 e 11 de A a L. Os campos atingidos estão fora desse conjunto. Um defeito presente já no ajuste também altera a matriz, afetando outros campos. Se a faixa percorrer toda a altura da imagem e cruzar a moldura, o detector a 200 ppi rejeita a carta antes do ajuste.

**Aprovação e fidelidade.** No ensaio com branco 125, 200 dos 288 campos ficaram acima de ΔE00 10. Com saturação a 50%, a média ΔE76 antes da matriz foi 11,974 e depois ficou em 2,002. A compensação depende do tipo de alteração. Os cortes de ΔE00 5 e 10 usados no levantamento são estatísticas descritivas. O critério nativo desta etapa é a média ΔE76 de 108 campos até 20, inclusive, seguida da verificação da matriz descrita em `../r06/cor/README.md`.

## Por que a moldura importa

O detector A em `0x101296B0` usa duas buscas com comparações em `0x1012BC46` e `0x1012CB2F`. Procura resultados inteiros abaixo de 10 para a média local dos canais. Em um dos eixos, a janela da busca inicial tem quatro pixels. Os comprimentos reconhecidos precisam atingir 3 × ppi nas laterais e 5 × ppi em cima e embaixo. O script mede os registradores em `0x10129E6C`, `0x1012A14B`, `0x1012A3BD` e `0x1012A527`. Alguns erros da DLL reutilizam o mesmo texto para dois lados. A localização foi identificada pelo endereço da comparação.

- A 200 ppi, 0,50 mm correspondem a cerca de 3,94 pixels. Ao deslocar a geometria verticalmente em meio pixel antes da rasterização, a borda inferior reconhecida caiu de 1220 para 810 pixels, abaixo dos 1000 exigidos. A 600 ppi esse deslocamento passou.
- A 200 ppi, o parâmetro de preto 2 passou e 3 falhou. Neste último caso, a lateral direita reconhecida teve só 130 dos 600 pixels necessários. A 600 e 1200 ppi, o detector ainda reconheceu preto 5. Com preto 10 falhou nas três resoluções.
- A 200 ppi, escalas de 95%, 96% e 99% passaram, enquanto 97% e 98% falharam. A posição da linha em relação à grade de pixels mudou. Não há uma tolerância geométrica contínua inferível desses casos.

## Controle de espessura em memória

A R04 contém um retângulo externo 100% K de 156,5 × 105 mm na posição (45, 425) do fluxo PDF e uma abertura de 155,5 × 104 mm. Para simular 0,75 mm, o teste amplia apenas o retângulo externo para 157 × 105,5 mm a partir de (44,75, 424,75), mantendo a abertura, os campos e a tabela. A origem do fluxo PDF fica embaixo à esquerda. O controle não salva nem altera o PDF original.

| ppi | R04 0,50 mm | Controle 0,75 mm | Ganhos | Regressões |
|---|---:|---:|---:|---:|
| 200 | 1/9 | 8/9 | 7 | 0 |
| 300 | 6/9 | 8/9 | 2 | 0 |
| 400 | 7/9 | 8/9 | 1 | 0 |
| 600 | 7/9 | 8/9 | 1 | 0 |
| 1200 | 7/9 | 8/9 | 1 | 0 |

O detector passou de 28 para 40 acertos em 45 pares, com 12 ganhos e nenhuma regressão observada. O parâmetro de preto 10 falhou nas cinco resoluções, com ambas as espessuras.

A comparação pareada mede o detector. Os nove casos por resolução incluem a base, deslocamento vertical de meio pixel, rotação de 0,25°, preto 5 e 10, desfoque de 0,10 e 0,15 mm, escala de 98% e expoente de 0,9. O controle adicional de 1,00 mm a 200 ppi obteve os mesmos oito acertos de 0,75 mm. Em uma rodada separada, a versão de 0,75 mm sem perturbação adicional completou as duas tarefas de cor com retorno 0 e média nativa 1,53226 nas cinco resoluções. Esses resultados justificam uma prova comparativa em papel. A impressão, a leitura e a persistência no equipamento ainda precisam de verificação.

## Modelo e limites

O recorte tem 203,2 × 177,8 mm a partir de (19,1 mm, 50,8 mm) do canto superior esquerdo do PDF. Escala e rotação usam uma nova rasterização vetorial com pivô no centro dessa janela. O deslocamento em pixels muda a fase de amostragem. A curva inversa sRGB da R06 gera a entrada linear aproximada de 8 bits. Em seguida vêm o desfoque aproximado por GaussianBlur do Pillow, as falhas brancas e a transformação de tons. O raio do filtro em pixels é o parâmetro em mm multiplicado por ppi/25,4.

Para um canal de entrada v, a curva é `preto + (branco − preto) × (v/255)^expoente`. Os valores padrão são 0, 255 e 1. O parâmetro de preto é o intercepto dessa curva. O tom efetivo da moldura depende também do PDF e da amostragem. Depois aplicam-se ganhos RGB e saturação em torno de `Y = 0,2126R + 0,7152G + 0,0722B`, pela fórmula `Y + saturação × (RGB − Y)`, com arredondamento e limitação ao intervalo 0–255. O combinado leve usa preto 1, branco 240, ganhos (1, 0,99, 0,96), saturação 0,90 e expoente 1,05. Os demais parâmetros estão em `ensaios.json`.

Cada cenário recalcula a matriz executando `CalibrationColor` e transfere o resultado capturado em `Set(1)` para `VerifyColor`. O modelo da segunda imagem aplica essa matriz aos pixels e arredonda para 8 bits. Exceto nos casos `apenas_2_*`, as duas entradas compartilham a mesma alteração. Nos casos `apenas_2_*`, só a segunda imagem recebe a alteração antes da aplicação da matriz. As chamadas de aquisição e gravação são simuladas. A resposta óptica, a trama real da impressão, os perfis ICC e o ruído não foram caracterizados. Ver detalhes da emulação em `../r06/cor/CALIBRACAO.md`.

## Reproduzir e auditar

Na raiz da R07, com a DLL compatível e as dependências de `r06/requirements.txt`, use uma pasta nova para os resultados. O resumo vincula cada caso à etapa de parada e ao código. O JSON inclui os hashes dos pixels, eventos e matrizes. O CSV de campos inclui apenas as imagens que chegaram ao cálculo da verificação. O arquivo de moldura registra distâncias em pixels efetivamente comparadas pela DLL. `primeiro_minimo` é o menor valor inteiro visto até a primeira busca lateral terminar.

```sh
python -B cor/ensaios.py /caminho/ScanTrustWorker.dll saida_cor
python -B cor/moldura.py /caminho/ScanTrustWorker.dll saida_cor/moldura.csv
python -B cor/espessura.py /caminho/ScanTrustWorker.dll saida_cor/espessura.csv
python -B cor/espessura.py /caminho/ScanTrustWorker.dll saida_cor/espessura_cadeia.csv --modo cadeia
python -B cor/conferir.py saida_cor
```

## Avaliar uma imagem externa

O modo externo lê PNG ou TIFF RGB de 8 bits por canal, com a carta em pé e a mesma janela de 8 × 7 polegadas. Tolera um pixel de diferença por dimensão. Em 600 ppi isso equivale a aproximadamente 4800 × 4200 px. Não há redimensionamento ou correção de perspectiva. Use `--codificacao linear` para valores lineares e `--codificacao srgb` para aplicar a curva inversa a uma prévia sRGB. O programa não converte perfis ICC. Os dados devem chegar no espaço declarado.

```sh
python -B cor/avaliar_imagem.py /caminho/ScanTrustWorker.dll primeira.tif externa --ppi 600 --codificacao linear
```

Sem `--segunda`, o programa prevê a segunda imagem a partir da primeira. A opção `--segunda corrigida.tif` usa outra imagem, já corrigida e com a mesma codificação, sem reaplicar a matriz. A consulta da matriz permanece simulada com a matriz calculada a partir da primeira imagem. A procedência dos arquivos e sua correspondência com essa matriz não são verificadas pelo programa. Os resultados vão para `externa.json` e, se houver cálculo, `externa_campos.csv`. Esse caminho foi conferido com PNG e TIFF gerados para o teste, sem captura de um scanner real.

## Repetição com o PDF final R07

A série descrita anteriormente usou a R04 e alterações da moldura em memória. Depois de gerar os PDFs, a execução de cadeia_r07.py recalculou ajuste e verificação nas 45 situações usando a R07 final. O programa verifica a igualdade dos pixels com os do teste de espessura. Cada resolução teve seis resultados com média nativa ΔE76 de 1,53226, um de 4,09256 (expoente de 0,9), um de 4,34455 (piso de preto 5) e uma falha no primeiro detector com código 0x8037020B (piso de preto 10). Oito de nove cenários por resolução e 40 de 45 no total chegaram ao fim. São duas passagens da mesma imagem simulada, com aplicação da matriz na segunda. Os resultados estão em ../checagens/cadeia_*.json.

A prova A4 R07 contém a janela de cor integral. Na conferência digital a página foi rasterizada com PyMuPDF a 600 ppi em RGB e salva em PNG. Os programas recortar_a4.py e avaliar_imagem.py processaram esse arquivo em modo srgb, sem segunda leitura independente. Os resultados estão em ../checagens/a4_digital. O caminho de reprodução e de leitura de impressões está no README da raiz.
