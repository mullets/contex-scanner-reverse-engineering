# HP 815mfp • Estados do teste 27 e firmware 1335

A R03 RGB e o perfil HP chegam ao pedido de ajuste das câmeras A e B. A etapa 17 avalia as câmeras. A interpretação anterior dessa mensagem como rejeição da folha foi imprecisa. Não houve confirmação de ajuste concluído, aprovação para impressão ou execução física.

## O que mudou na bancada

O modelo anterior recebia a divisão A/B em bytes e escrevia o equivalente em amostras no quadro de pilha de 47D188. A associação 2/4 usada nessa parte não seguia o despacho do comando SCAN. A nova versão roda os trechos de seleção e os laços de contagem do firmware. O tamanho esperado serve apenas de conferência após a leitura FF/02.

| SCAN | Tarefa | Modo do firmware | Amostras por câmera | Bytes por câmera |
|---|---|---|---|---|
| FD | 2000h | 7 | 10680 | 32040 |
| FC | 4000h | 9 | 10680 | 10680 |

Em 42F82C o firmware lê o seletor e limpa o indicador de prontidão. De 42F8B1 segue para 42FA6A ou 42F9CF. O despacho em 4AAC5B leva a 4AB3C5 ou 4AAF1C e grava o modo em 577DC. A estrutura começa em 577BC. A bancada modela os campos decodificados da janela, usa 476EFC e 476F22 para copiá-los e executa 48415C até 484189. Em 47B96C, os modos 7 e 9 levam a 47BCA1. A janela normal vai de 64 a 10744 para cada câmera. Esses são limites do firmware. A DLL trabalha com índices dos blocos recebidos.

4841D8 seleciona 47C77C ou 47D36C. Testamos as duas rotas com o seletor da rotina 47A63C. O firmware calcula os tamanhos, sinaliza prontidão e entrega a resposta FF/02. As portas são emuladas por registradores locais. O valor 421 para a resolução de base, a configuração de duas câmeras, a tabela de geometria, as páginas de consulta e o estado disponível foram modelados. O boot, o DMA, o sistema operacional e os eventos físicos não foram reproduzidos integralmente. Não houve escrita no scanner.

Em 16 controles isolados variamos o seletor, SCAN, a janela especial em 59854 e o parâmetro 83/04. No teste 27 observado, a DLL enviou 00. Com 01, a instrução 47AEC2 acrescenta 30 ao limite final de B, de 10004 para 10034, sem mudar o tamanho FF/02 nesse ensaio. Os perfis RGB dos dois dumps apresentam esse acréscimo de 30 no último ativo. Isso não identifica por si só o comando que gerou os dumps. A janela especial produz 9038 amostras por câmera e foi usada somente como controle.

## Como a decisão ocorre

1. 100198EB e 100198EE zeram os estados no construtor. A cada análise, 10019B14 registra duas câmeras. 10019B1E grava 1 em +10h e +14h. A rotina 100199B0 reinicializa os blocos de 4000 bytes. O estado anterior 7 não persiste na entrada seguinte.
2. Em 1001A461, o retorno de 1001A200 vem em AL. O teste seguinte usa EBX, a quantidade de câmeras. O laço começa em A independentemente da seleção visual. 1001A483 exige estado 1. Os controles com imagem zerada chegam com estados 5 e 5.
3. Nas 468 comparações com A em estado 1, 1001A5B3 leu o início do bloco A, zero. Nos casos RGB da R03 e HP, a primeira amostra ativa foi 676 e a soma em ECX foi 2378. O salto em 1001A5DC leva a 1001A89E, grava 6 e retorna da função inteira. B permanece em 1 e a busca de marcas não ocorre nela.
4. O cálculo de B em 1001DD49 usa os campos +44h e +48h ainda em −1. Na R03 RGB o resultado em amostras foi (−1 − (−1)) + 20683 − 11646 = 9037. No perfil HP os dois extremos mudam uma posição e a diferença é igual. A conversão dá 545,225 mm. A soma de referência de 62,6 e 72,7 mm, com fatores de 0,85 e 1,10, dá limites de 115,005 e 148,830 mm. A comparação falha em 1001DDEB. Esse valor de 545,225 mm resulta de marcas ausentes e não mede o desalinhamento físico de B.
5. Com estados 6 e 7, 1001B20B pula 1001B216. O SWU permanece em −1. A etapa 17 registra SWU negativo em 10034838 e usa o recurso 18A7 para as duas câmeras. O recurso 18A6 indicaria câmera OK. 1000CDA9 segue para a indicação de ajuste. Em 1001DEA2 ambos os estados passam a 7 depois da verificação de SWU.

## Cobertura e limites

34 execuções, 1276 comandos, 732 leituras de imagem e 494 análises. As 17 execuções RGB da R03 e da referência percorreram 11, 12, 14, 15 e 17. As outras 17 terminaram em 13. Os seis controles extras alternam a câmera selecionada e o caminho do firmware. O ensaio nativo repete trechos de instruções em x86-64 em 15 casos RGB do lote principal com comparação disponível. O código da DLL permanece intacto e o início do bloco é calculado pela DLL.

O arquivo G6C2W42 indicado pelo INI foi gravado em hp 800mfp, build 496. Os dumps 1523 e 1527 identificam hp 815mfp, build 1335. Nenhum é registro de uma aprovação física da R03. Há perfis estáticos e de avanço curto derivados do PDF. O ensaio executa a lógica disponível do assistente até sua decisão, sem completar os ajustes mecânicos. Para distinguir uma limitação da versão da DLL de um caminho específico da bancada, falta uma captura no equipamento de uma execução conhecida com leitura dos estados e da base em 1001A483 e 1001A5B3.

## Reprodução

comparacao.csv reúne os 34 casos. estados.csv mostra a primeira análise e a entrada seguinte. Os arquivos b64 guardam os rastros completos de observação. comandos.csv, resultados.csv e origens.csv cobrem os 28 casos principais. Os seis extras estão em extras.json.gz.b64. controle_fw.csv registra os 16 controles isolados.

Para auditar só os registros com Python 3, rode verificar.py e auditar.py. Para repetir a bancada em Linux x86-64 use binutils, Python 3, pefile, Unicorn, dissect.util, PyMuPDF, NumPy e SciPy. A partir da pasta contendo estados27 e os arquivos identificados em hashes.txt, use os comandos abaixo em cópia de trabalho. Pule as duas primeiras linhas se já tiver os originais extraídos. O executável, o INI e os perfis devem ser fornecidos separadamente. O código não inclui binários proprietários.

    python estados27/recuperar.py HP80_CD1.iso
    cp orig/6G_1335.fir orig/CamAdjWz.dll .
    python estados27/identificar.py
    python estados27/hex1335.py
    export OPENBLAS_NUM_THREADS=1
    python estados27/banco.py
    python estados27/nativo.py
    python estados27/extras.py
    python estados27/controle_fw.py
    python estados27/verificar.py
    python estados27/auditar.py

nativo.py troca os planos transitórios por hashes. Para repeti-lo, execute banco.py novamente antes.
