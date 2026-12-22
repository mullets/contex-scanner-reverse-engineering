# SCANtest 02885 · Teste 11 com R24, R03 e R01

A R24 atingiu o critério de emenda em todas as cinco resoluções nominais e nas vinte combinações com a geometria refinada do teste 27. Em 600 ppi, uma inclinação de +0,15° fez o erro vertical ultrapassar um pixel. Reduzir a inclinação simulada para +0,05° trouxe o erro absoluto de 1,316073 para 0,658515 pixel. Este ensaio não mede a tolerância do transporte físico.

## Primeira série

Foram feitas 95 execuções em todas11.csv, com imagens rasterizadas novamente a 200, 300, 400, 421 e 600 ppi. Cada resultado inclui capturas, comandos e decisão da rotina.

| Prova e condição | Critério de emenda |
|---|---:|
| R24 nominal | 5/5 |
| R24 somente com a janela de reserva | 5/5 |
| R24 com desfoque gaussiano de 0,14 mm | 5/5 |
| R24 com inclinação local de +0,15° | 4/5 |
| R24 com inclinação e desfoque juntos | 5/5 |
| R24 com as quatro regulagens simuladas | 20/20 |
| R03 nominal e com as quatro regulagens | 0/25 |
| R01 nominal e com as quatro regulagens | 0/25 |

O teste 11 mede a emenda. A R03 de ajuste óptico e a R01 de foco foram usadas como controles. Em todos esses casos o programa tentou as duas janelas e parou em 0x1D0A antes da correção. A R24 nominal forneceu três marcas de cada lado. Ao ocultar a janela principal, o programa encontrou duas de cada lado na reserva. Esse controle não altera o PDF.

O modelo 3 aplica as quatro geometrias finais da série 27 às câmeras A e B. Para cada nova captura, projeta a folha com a posição corrigida de B usando os comandos calculados pelo programa. A R24 precisou de uma tentativa em 14 casos, duas em cinco e três em um. Os máximos absolutos foram 0,477459 pixel vertical e 0,393373 pixel de resíduo.

## Verificação da inclinação

O segundo CSV contém 40 execuções, incluindo repetições do cenário de +0,15°. Usamos os ângulos ±0,05° e ±0,15° com e sem resposta simulada de B. Nos 38 casos dentro do critério, as marcas e as diagonais foram detectadas. Nas duas execuções a +0,15° e 600 ppi o controlador também terminou em 0x1ACE, mas o erro vertical excedeu o limite de bancada de um pixel. O resíduo foi apenas 0,005441 pixel. Os deslocamentos aplicados a B permaneceram em zero em ambas. O giro bilinear é feito em torno do centro de cada janela. O resultado combinado com desfoque depende da rasterização e não justifica desfocar a impressão.

## Escopo e reprodução

Os scripts usam a rotina original da Stitch.dll da instalação 02885 e a emulação de serie11. O código é protegido contra escrita e conferido ao final. Conservam o limite de dispositivo simulado FF/01 de ±4 e o mesmo critério de bancada, com término em 0x1ACE, nenhuma saída por 0x765D, pelo menos duas marcas de cada lado, erro vertical absoluto até um pixel, resíduo absoluto até 0,75 pixel e nenhuma repetição solicitada. Não executam a interface completa, o transporte FireWire nem a gravação no equipamento.

Para conferir os resultados sem os originais, execute `python verificar.py`. Para reproduzir, mantenha as pastas irmãs serie11, serie27 e alvo. Use as dependências de serie11 e coloque uma cópia privada da Stitch.dll extraída conforme aquela pasta junto de todas11.py. Deixe a R24 em ../alvo e a R01 e a R03 no diretório pai. A série mecânica usa ../serie27/evidencia.json.gz.b64.

    export OPENBLAS_NUM_THREADS=1
    python todas11.py
    python inclinacao11.py
    python verificar.py
