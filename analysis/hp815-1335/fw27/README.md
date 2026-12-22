# HP 815mfp • Inicialização de buffers e comandos do teste 27

A R03 reprovou nas dez simulações RGB. A referência HP também reprovou. Não liberar a folha. A decisão emulada não prevê com certeza o resultado no equipamento.

## Escopo e resultado

28 execuções, 928 comandos e 522 leituras de imagem emuladas. O motor inicia a validação em 10007343. A DLL escolhe as telas. Em RGB, a R03 e a referência passaram por 11, 12, 14, 15 e 17, com 58 comandos e 35 leituras por caso. O desvio de reprovação foi 1000CDA9. Os demais 17 percursos terminaram na tela 13, sem decisão da 17. Incluem seis R03 em cinza, referência de um canal, dois controles zerados e oito perfis de osciloscópio. 800000 é o endereço de retorno da chamada simulada.

As seis R03 RGB estáticas combinam sigma de 0,05 e 0,06 mm com três estados iniciais de memória. As quatro mov usam esses dois sigmas e os perfis RGB corrigidos de 1523 e 1527 como modulação multiplicativa dividida por 237. Amostramos o PDF a 1200 dpi desde y=60 mm, decrementando 25,4/421 mm por leitura, reiniciando a sequência em cada SCAN. Resultaram quatro perfis distintos por execução mov. Essa trajetória curta e o ganho são hipóteses. Não há aquisição da folha inteira. A referência G6C2W42 é um perfil de controle com o mesmo transporte simulado.

## Transporte

A versão [anterior](../dumps27) emulava o retorno em 1001AC35. Agora ctx_scan_2000.dll constrói os descritores e processa a conclusão em 1001C711. A fronteira simulada fica na chamada indireta 1001C70E. São usados os trechos de READ, SEND, WRITE BUFFER, SET WINDOW, SCAN e TEST UNIT READY. A conclusão simulada informa estado 2 e ILI com residual em transferências curtas e estado 1 nas demais. Um SEND 80/01 com tamanho zero mantém 1 no tamanho do descritor e 0 no CDB. Na leitura RGB o pedido de 302355 vira 65536 no CDB. O residual de 1456 deixa 64080. O campo +1C contém os bytes recebidos. O verificador compara todos os comprimentos e hashes com o registro do dispositivo simulado.

Nos percursos RGB da R03 o assistente envia 83/04 com 00 em dois ciclos. O SET WINDOW tem 76 bytes, a largura é 50400 em unidades de 1/1200 de polegada e o byte de SCAN é FD. Em cinza é FC. Cada novo SET WINDOW invalida o estado SCAN. O modo interno pode alternar dentro de um ciclo. Os valores FF/02 são modelados pelos comprimentos das capturas. Para R03 aplicamos os limites do [modelo anterior do 1335](../transporte27) de acordo com o 83/04 efetivamente enviado. Com 00, A ocupa [676,9714) e B [966,10004) localmente. Não há escrita na origem. Os perfis de controle mantêm suas bordas.

Não foi possível recuperar nesta execução o FIR ou os drivers de kernel. O firmware foi representado pelo modelo anterior e pelos dumps. A montagem dos comandos no lado do aplicativo não demonstra a sequência física de ORBs SBP-2, DMA, tempos, respostas ou páginas de capacidades reais. A comunicação de baixo nível, estados de papel, APIs externas, interface e escalonamento são simulados. A DLL em disco é conferida por SHA-256 e o código em memória comparado com o original. A tabela de importações da cópia emulada aponta para adaptadores. Não alteramos instruções da DLL nem o resultado das comparações.

## Buffers e SWU

O ramo inicial aloca planos em 1001F9E6, 1001FA0E e 1001FA36. O bruto em +20 é limpo em 100207F0. No RGB o desentrelaçamento em 100209FC repõe os três planos. Em cinza 100209D9 escreve apenas +160. A análise auxiliar consulta +164. Os controles 00, A5 e FF preenchem somente novas alocações dos planos no alocador simulado. A5 levou o primeiro ativo de A em cinza de −1 para 0, sem validar a folha. Em RGB os registros de decisão e as passagens pelo cálculo foram idênticos para os três preenchimentos em cada sigma.

No segundo quadro da R03 RGB estática, o retorno 1000463F identifica a primeira chamada. Entre 10019CBF e 10019CC6, a rotina subtrai 25 em 18076 posições de +164. O retorno 100061B0 identifica nova chamada no mesmo quadro. A diferença nessa segunda passagem é zero nas 21360 posições. Não limpar esse plano artificialmente entre análises. Nos perfis mov o primeiro quadro não sofre a mesma subtração e ainda assim reprova.

O início do bloco A continua em zero e o primeiro ativo em 676. O desvio em 1001A5DC leva a 1001A89E. Não há entrada em 1001B216 nas execuções com decisão. O SWU permanece em −1. Não há evidência de que alterar a arte resolva essa condição. Para distinguir comportamento da versão e estado de aquisição, comparar em máquina real o primeiro SET WINDOW, SCAN, READ, FF/02, páginas de capacidades e os valores antes de 1001A5DC.

## Reprodução

Usar os [insumos da rodada anterior](../dumps27) e a pasta fw27 no mesmo nível de CamAdjWz.dll. Executar sem -O.

    OPENBLAS_NUM_THREADS=1 python fw27/banco.py
    python fw27/verificar.py

A verificação isolada usa apenas Python, arquivo.py e trace.json.gz.b64. O registro compactado contém a sequência de comandos, hashes dos primeiros 21360 bytes por plano, amostras das decisões e diferenças entre passagens. Em comandos.csv, o último campo traz dados curtos, parâmetros de controle ou SHA-256. Os endereços estão em hexadecimal. Nenhum executável proprietário acompanha o pacote.
