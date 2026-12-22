# Marcador da folha R220702 · testes da CAMP

[Dados por ensaio](marcador_ensaios.csv) · [Resumo](marcador_resumo.json) · [Código](marcador.py)

**A digitalização de referência coincide com os 800 módulos.** A comparação foi executada sobre o TIFF de 26.322 × 13.992 px com o leitor da CAMP. As barras externas e os 32 campos de controle também coincidiram. O teste mede o marcador. Ele não valida a escala do restante da folha, a impressão, as cores ou a aceitação pelo WIDEsystem.

## O que o leitor detecta

Foram gerados 800 TIFFs sintéticos em memória e em arquivos temporários, cada um com uma posição diferente invertida. Todos foram rejeitados pela comparação bit a bit na interface de linha de comando. A regra inferida de contagem sozinha é insuficiente.

| Grupo | Inversões individuais | Alertas do controle | Alertas das barras | Diferenças na matriz |
|---|---:|---:|---:|---:|
| Dados | 512 | 303 | 0 | 512 |
| Campos de controle | 128 | 128 | 0 | 128 |
| Barras externas | 160 | 0 | 160 | 160 |

As 13 palavras de dados vazias aceitam qualquer uma das 16 inversões individuais pela regra de contagem. Também há uma palavra com apenas um bit preto cujo apagamento conserva o controle. Isso explica as 209 alterações que escapariam à conferência por controle e barras.

Em uma segunda varredura, o script inverteu em matrizes binárias cada um dos 319.600 pares possíveis. Os controles de contagem deixaram passar 67.374 pares. Ao exigir também as barras intactas, sobraram 21.214 pares com erros. A comparação direta marcou dois módulos divergentes em todos os pares. Aqui o teste opera sobre bits, sem simular uma nova imagem para cada par.

## O que acontece quando a leitura piora

Dos 179 cenários derivados do PDF, 107 tiveram leitura idêntica, 64 mostraram divergências e 8 foram rejeitados por contraste ou região inválida. Incluem casos deliberados de falha, como giro de 180°, espelhamentos, inversão de polaridade, branco uniforme e área insuficiente. Os números não estimam uma taxa de sucesso em uso real.

| Ensaio | Resultado observado |
|---|---|
| Leitura limpa | 12 resoluções entre 50 e 1.200 ppi, todas exatas |
| Erro de recorte em um eixo | Até ±0,625 mm nos pontos simulados. Em −0,7 mm no eixo Y já houve divergência |
| Rotação centrada | Leitura exata em ±1,4°. Divergência em ±1,5° |
| Erro uniforme de escala com janela fixa | Leitura exata em ±2%. Divergência em −2,5% |
| Desfoque gaussiano | Leitura exata com σ de 0,60 mm. Divergência em 0,65 mm |
| Ruído gaussiano | Todas as 25 simulações exatas, com σ de 5 a 80 níveis de cinza em 8 bits |
| Risco vertical no centro da coluna 15 | 1 e 3 px preservaram a leitura. A partir de 5 px, cerca de 0,42 mm a 300 ppi, houve divergências no preto e no branco |

Cada perturbação é aplicada separadamente a 300 ppi, com a janela de leitura fixada nas coordenadas nominais, exceto quando o próprio recorte varia. O ruído é aditivo com recorte em 0–255 e semente fixa. A expansão e a retração são simulações com janela quadrada. Os extremos dependem do enquadramento, do rasterizador e do leitor. Não são tolerâncias da Contex.

## Reprodução

Com as dependências instaladas, execute na pasta do modelo. O argumento opcional exige o TIFF original na orientação estudada. O arquivo é grande e o Pillow pode carregá-lo inteiro. Sem o argumento, a nova saída registra a conferência do TIFF como não executada. Use uma pasta separada para manter os resultados anteriores.

```sh
python testes/marcador.py --tiff referencia.tif --saida nova_verificacao
```

No CSV, saída 0 indica matriz exata, 1 indica diferença e 2 indica rejeição por contraste ou área inválida. Células em branco significam que a etapa de decodificação não ocorreu.
