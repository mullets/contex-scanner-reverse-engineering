# HP 815mfp • Teste 27 • R03 e dumps 1523 e 1527

A R03 não passou no assistente emulado. Não liberar impressão com base neste ensaio. A referência HP em RGB falhou no mesmo ponto. Não há validação física.

## 69 execuções

| Entrada | Total | Resultado |
|---|---:|---|
| R03 RGB com A e B | 12 | 11 → 12 → 14 → 15 → 17, reprovação em 1000CDA9 |
| R03 cinza com A e B | 8 | 11 → 12 → 13, sem decisão final |
| Referência HP | 2 | RGB reprovado na 17 e cinza derivado encerrado na 13 |
| Quatro perfis por dump | 8 | Até 13 |
| Dados zerados | 2 | Até 13 |
| Controles sem sinal de A | 37 | Até 13, com cálculo parcial em B no RGB |

O número de execuções inclui alternativas de seleção de câmera, página de capacidades, desfoque e extensão da área ativa. Não são observações físicas independentes. A projeção da R03 usa uma linha a 60 mm, 1200 dpi, sigma 0,05 ou 0,06 mm, níveis 45 a 195 e o mapeamento anterior de perfis.py. Repetimos a linha por quadro. Não há varredura física ou movimento longitudinal real. A entrada é a validação 10007343 do assistente com a tabela de telas da DLL. O retorno 800000 termina a chamada simulada. Não indica sucesso.

## Leitura e limites

Os arquivos em dumps/scandump-2026-12-15 contêm perfis de osciloscópio do build 1335, sem histórico completo de transações do teste 27. Nos dois RGB corrigidos e brutos, os intervalos com sinal são 676–9713 em A e 966–10033 em B, índices locais inclusivos. São 9038 e 9068 amostras. O cinza bruto de B contém milhares de zeros internos. As bordas desse perfil não estimam bem a largura ativa.

Para os perfis, o emulador responde a FF/02 com os comprimentos de câmera dos arquivos. O envio 83/04 é observado, sem efeito físico. Estado, presença, página de capacidade e respostas do dispositivo são hipóteses. Usamos os trechos de leitura de ctx_scan_2000 e código x86 de CamAdjWz com APIs externas, relógio, interface, importações e escalonamento emulados. Arquivo e código executável da DLL conferidos antes e depois. Nenhuma escrita do emulador na origem ou alteração da decisão. Não executamos a pilha FireWire do XP nem o firmware integral.

Em cinza, 21360 bytes entram no modo 4. O campo +3C continua em 64080 e +38 em 21360. O campo +3C não mede os bytes entregues. Em 10019CA7 o ponteiro de análise aponta para +160. Em 1001A024 a segunda passagem usa +164, que o caminho cinza não abasteceu com esse perfil. Os limites ativos ficaram em −1 (4294967295 no CSV). Falta observar em aparelho o histórico de modos e buffers antes dessa passagem. A página simulada longa usa comprimento 52h e indicador +55h zero para cinza ou um para RGB. A opção padrão RGB usa a página curta.

## Por que o SWU fica em −1

A rotina 1001A055 zera ESI para A, 1001A105 guarda esse início de bloco em +34 e 1001A116 guarda em +3C a primeira amostra acima de 1. Em RGB na R03 são 0 e 676. A origem de B é 10680. A instrução 1001A5B3 lê +34, 1001A5D6 testa o valor e 1001A5DC desvia para 1001A89E. Com estados 6 e 7, 1001B20B impede o cálculo nas duas câmeras. O −1 é o valor deixado sem cálculo. Verificar a versão da DLL e a sequência real de inicialização antes de atribuir o desvio à arte.

## Controle isolado de B

Zeramos apenas o sinal de A em entradas de diagnóstico separadas. A DLL deixou B em estado 1. Para o ramo 1001B91D–1001B95E, a borda esquerda usa transição menos início ativo e a direita usa fim ativo menos transição. Multiplica-se cada distância por 25,4 / (421 × 0,7). A constante em 1002FED0 é 0,7 / 25,4. Verificar.py confere as duas medidas e a inclinação nos 31 finais consecutivos de 10003 a 10033 com sigma 0,05 mm.

| Fim local B | SWU esquerdo | Direito | Soma | Diferença absoluta |
|---|---:|---:|---:|---:|
| 10003 | 3,324 | 3,227 | 6,550 | 0,097 |
| 10033 | 3,324 | 5,813 | 9,136 | 2,489 |

Pelos critérios da [etapa 17](../fase17), mesmo o menor total excede 6,25. A comparação é aritmética. O controle termina antes da decisão. Não se comprovou que o assistente real use o mesmo fim do osciloscópio. Não recortar 30 amostras nem modificar a arte com base nessa hipótese.

## Reprodução

Com Python, Unicorn, NumPy, PyMuPDF e SciPy, executar sem -O na pasta que contém dumps27, CamAdjWz.dll, os dois SCANdump-NNNN.con, CAMP_HP815_Ajuste_Optico_R03.pdf e G6C2W42_OpticalAdjustpattern.CON (SHA-256 aecb550bb1a0b2732168bbd38e8b3ff25b414bb19e14eb234a81df97e8646cf4). Colocar ctx_scan_2000.dll um nível acima. Binários proprietários não incluídos.

    python dumps27/medidas.py
    OPENBLAS_NUM_THREADS=1 python dumps27/banco.py
    python dumps27/verificar.py

O último comando só requer Python e trace.json. resultados.csv usa o primeiro retorno 10019D0E e a decisão da execução inteira. Em trace.json, gates registra quadro, PC, estados A e B, origem e início ativo de cada câmera, quatro SWU, índice do laço, transições de B, fim de B e resolução. Endereços em hexadecimal.
