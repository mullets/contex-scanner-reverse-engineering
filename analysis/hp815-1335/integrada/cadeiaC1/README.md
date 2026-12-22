# INQUIRY C1 no firmware 6G 1335

As duas linhas hp 815mfp do firmware 1335 geraram **3** em C1 + 0x44 e **1** em C1 + 0x08. O programa Scanner Maintenance 1.1 build 02747 recebeu a página produzida pela rotina original e retornou 3 em 0x42F690 e verdadeiro em 0x42F6D0. Esse resultado identifica uma capacidade declarada pelo firmware. Não comprova que o programa tenha concluído uma calibração.

| Campo | Valor | Origem |
|---|---|---|
| +0x03 | 112 | 0x43A60D grava 0x70, total de 116 bytes com o cabeçalho |
| +0x08 | 1 | 0x43A632 e 0x43A638 copiam o byte baixo de 0x488F8 |
| +0x10 a +0x13 | 2 | Leitura de 0x49398 em 0x43A655 e escrita em ordem de byte mais significativo primeiro |
| +0x1C a +0x1F | 50.400 | Leitura de 0x488E4 em 0x43A6B5 |
| +0x44 | 3 | 0x43A782 grava uma constante |
| +0x55 | 1 | 0x43A80F e 0x43A815 copiam o byte baixo de 0x488FC |

A tabela em 0x4CB0E8 usa entradas de 92 bytes. Os índices 38 e 39, em 0x4CBE90 e 0x4CBEEC, identificam hp 815mfp. Ambos indicam o perfil 0x4CA5E0. O trecho original de 0x437DA3 até antes de 0x437DE7 seleciona o registro e copia o perfil para 0x488E4. O script carrega também os dois registros de inicialização presentes nos deslocamentos 0xBC56C e 0xBC584 do arquivo para 0xD718 e 0xD770.

Em 0x42C4F3 o firmware chama o gerador de páginas 0x43A318. O índice de C1 na tabela 0x43AF60 vale 2 e o vetor de destinos 0x43AF38 leva a 0x43A601. A simulação executa o gerador inteiro e transfere o conteúdo resultante para o cache do SM. O consumidor está em 0x42F690. Se o tamanho declarado mais quatro for inferior a 65, o SM usa 1. Caso contrário lê o byte +0x44. A verificação em 0x42F6D0 aceita 2, 3, 4 ou superior. Os controles usam cópias da resposta para verificar casos de comprimento reduzido e valores nos dois lados da transição.

A simulação não inicializa o equipamento completo nem consulta o aparelho por FireWire. Os índices simulam a escolha do modelo. Outros campos do estado de inicialização podem ficar zerados e não devem ser tratados como uma captura de uma página real. O arquivo c1.json contém somente os valores verificados e os resultados dos controles.

Para repetir, use Python 3.12 e Unicorn 2.1.4. Coloque 1335ff.bin no diretório pai e execute o script a partir da raiz de trabalho, informando o caminho do SM.exe original. Os códigos executáveis são protegidos contra escrita.

    python cadeiaC1/consultar.py serieSM/SM.exe
