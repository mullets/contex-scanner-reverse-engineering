# Leitura da referência de cor R220702

Duas rotinas x86 do ScanTrustWorker.dll do WIDEsystem 5.7.4 leram as 288 amostras do [arquivo R220702.it8 da Contex](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/it8files/R220702.it8) na emulação. O instalador examinado contém 142 arquivos .it8. R220702.it8 estava ausente desse conjunto. O conteúdo da estação da CAMP ainda precisa ser conferido.

Para o lote R220702, a pasta IT8 do WIDEsystem é o local que funcionou com as duas rotinas testadas. A segunda pasta, em ProgramData, funcionou somente com uma delas. O ensaio não instalou a tabela nem verificou se o assistente tenta obtê-la pela internet. A identificação do lote da carta é distinta do número 180119 impresso na legenda.

| Condição em memória | ReadIT8RefFile | Leitura de perfil |
|---|---|---|
| Referência completa em IT8 do programa | 288 amostras, êxito | 288 amostras, êxito |
| Só na pasta complementar TouchImage | 288 amostras, êxito | 0x80370400 |
| Ausente nos dois locais | Estado 3, falha | 0x80370400 |
| Arquivo vazio | Estado 4, falha | 0x84370365 |
| Só o cabeçalho, até antes de NUMBER_OF_SETS | Estado 5, falha | 0x84370365 |
| Última amostra GS23 omitida na cópia de teste | 287 amostras, sinalizou êxito | 287 amostras e 0x84370365 |

Essa diferença entre os dois leitores é um motivo para conferir a integridade da tabela inteira. O SHA-256 do arquivo original é `a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163`. Os códigos na tabela são internos do ensaio e podem aparecer com outra apresentação na interface.

## O que foi observado no executável

- A função em `0x100fb1d0` contém um caminho de leitura de oito caracteres do marcador a partir de `0x100fb311`. Nesse caminho, o programa encerra o nome no espaço e acrescenta a extensão .it8. A referência resultante é R220702.it8. A rotina em torno de `0x1000b1b0` obtém a pasta do executável e monta um caminho com a subpasta IT8. Em `0x1000b4c9`, o código chama uma função de consulta de existência do arquivo. Estes trechos foram inspecionados estaticamente.
- Em `0x101a4eb0`, ReadIT8RefFile recebe o caminho primário. Se a abertura falhar, pede ao Windows a pasta comum de dados e tenta `Contex\TouchImage\it8\` com o mesmo nome. A função localiza a seção de dados, percorre as linhas e atribui a cada registro o nome e oito valores de precisão simples. O ensaio verificou nome, ordem e conteúdo de todos os registros na memória.
- Em `0x100ab920`, o leitor de perfil monta o caminho a partir de uma pasta configurada e do nome da referência. Ele procura NUMBER_OF_SETS, BEGIN_DATA e END_DATA e gera os identificadores A1 a L22 e GS0 a GS23. Lê XYZ e Lab e mantém as três componentes Lab em precisão dupla. O ensaio comparou as 288 trincas em memória com a respectiva linha da tabela. Esse leitor pode pertencer a outra tarefa do mesmo programa. A ordem em que as duas rotinas são chamadas no HD Ultra não foi estabelecida.
- O erro interno `0x80370400` corresponde à orientação para instalar manualmente o arquivo. O identificador `0x365` que produz `0x84370365` remete ao registro da verificação de diferença de cor.

## Reprodução e limites

O programa Python usa Unicorn para executar o código x86 das duas funções isoladamente, com o contexto inicial e os caminhos de teste fornecidos. A imagem da DLL é conferida por SHA-256. A interface simulada fornece arquivos somente em memória, serviços de pastas do Windows, memória, registros de atividade, formatação e conversão de texto em números. Para o segundo leitor, também simula operações de texto do MFC. O retorno das duas rotinas, o número de registros e os dados de saída são lidos do ambiente emulado. Os resultados confirmam a leitura da referência sob essas condições. Não avaliam o papel, o resultado colorimétrico de uma impressão ou a conclusão do assistente.

Para reproduzir, use Python 3.12, unicorn 2.1.4 e pefile 2024.8.26. Forneça as cópias originais da DLL do build 97539 e da tabela. Execute na pasta deste arquivo. Compare a saída com [resultado.json](resultado.json).

```sh
python verificar.py ScanTrustWorker.dll R220702.it8 > repeticao.json
```

O ensaio não usa o hardware, não chama as rotinas do Windows local e não modifica os arquivos de entrada. As pastas de exemplo do JSON são caminhos fictícios do ambiente de teste.
