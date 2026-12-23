# Comparar a prova impressa com a referência R220702

Use esta ferramenta para conferir medições **CIELAB, iluminante D50, observador de 2°**. A referência do lote especifica fundo branco. Mantenha essas condições ao medir e registre o instrumento, o modo de medição, o papel, a tinta e a data em suas anotações de laboratório.

A ferramenta calcula diferenças de cor da impressão. Ela não executa a calibração do scanner, não mede uma imagem RGB e não emite aprovação. Os arquivos do pacote não contêm leituras de uma prova física.

## Preencher e executar

1. Copie `modelo.csv` para `leitura.csv`. O modelo contém 288 identificadores da referência e os dois campos opcionais W e B do marcador. As colunas de medição estão vazias.
2. Preencha `LAB_L`, `LAB_A` e `LAB_B` com os números exportados pelo instrumento. Deixe os campos não medidos em branco. Zero é uma leitura numérica. Não use zero para indicar dado ausente. Mantenha as identificações A1–L22 e GS0–GS23.
3. Na raiz da R07, com as dependências de `r06/requirements.txt` disponíveis, execute o comando abaixo. A saída deve ser uma pasta nova. A opção `--d50-2` registra sua confirmação das condições de medição. Sem ela, o programa exibe um aviso. Não há conversão de iluminante ou observador.

```sh
python -B medicao/medir.py leitura.csv resultado_lab --d50-2
```

O comando também aceita um arquivo CGATS ou IT8 no lugar de `leitura.csv`. Para essa comparação não é necessária a DLL do fabricante. O código reutiliza a função `de00` de `r06/cor/conferir_de00.py`.

### Regras de importação

- O CSV usa ponto e vírgula, vírgula ou tabulação como separador. Decimais com vírgula funcionam diretamente no modelo com ponto e vírgula. Os cabeçalhos `campo;L*;a*;b*` também são reconhecidos.
- O CGATS deve conter uma tabela delimitada por `BEGIN_DATA_FORMAT`, `END_DATA_FORMAT`, `BEGIN_DATA` e `END_DATA`. As colunas Lab precisam estar presentes. Dados espectrais ou XYZ isolados não bastam. Um identificador numérico pode acompanhar o nome da posição em `SAMPLE_LOC` ou `SAMPLE_NAME`.
- O programa identifica os campos pelo nome, independentemente da ordem. Aceita zeros à esquerda em nomes como A01. Recusa identificadores ambíguos, repetidos ou estranhos à carta. Separe leituras repetidas em arquivos distintos.
- Triplas com alguma célula vazia são excluídas dos cálculos e marcadas como incompletas. São recusados valores não finitos e valores fora dos limites de importação de L* entre 0 e 100 e de a*, b* entre −250 e 250. Uma verificação simples detecta alguns metadados incompatíveis com D50/2°. Confira os parâmetros no instrumento.

## Interpretar os resultados

`comparacao.csv` contém a referência, a leitura e as diferenças por campo. Os sinais de ΔL*, Δa* e Δb* seguem **medido menos referência**. A coluna `no_grupo_108` vale 1 nas linhas A–L, colunas 1, 2, 3, 5, 6, 7, 9, 10 e 11.

`resumo.json` informa a cobertura, os nomes ausentes, as médias disponíveis, os dez maiores erros ΔE00 e os hashes SHA-256 da entrada e da referência. As estatísticas globais usam somente as triplas completas de IT8. **Uma média parcial representa apenas os campos medidos.** A média aritmética ΔE76 do grupo de 108 só aparece como número quando os 108 estão presentes. Se faltarem outras posições, a cobertura geral permanece parcial.

O ΔE76 é a distância euclidiana em Lab. O ΔE00 usa CIEDE2000 com fatores unitários. A seleção dos 108 campos segue o conjunto observado na verificação de cor do WIDEsystem. O programa do scanner avalia uma nova captura após o ajuste da matriz. Por esse motivo, o limite da DLL não foi aplicado às medições da impressão.

W e B são comparados separadamente com os valores Lab do marcador em `r06/marcador.json`. Só preencha essas linhas se puder associar a medição às áreas correspondentes. As posições W e B não fazem parte das médias da carta nem substituem os extremos GS.

| Campo | L* | a* | b* |
|---|---:|---:|---:|
| W | 95,4375 | −0,44921875 | 2,296875 |
| B | 23,98828125 | −0,0390625 | −0,828125 |

## Autoteste

```sh
python -B medicao/autoteste.py
```

O autoteste verifica três pares numéricos CIEDE2000, a referência comparada consigo mesma, o modelo vazio, um desvio de 3 e 4 unidades em um campo do grupo de 108, a importação parcial e os controles de erro. Os cálculos ficam em memória e não preenchem a planilha.
