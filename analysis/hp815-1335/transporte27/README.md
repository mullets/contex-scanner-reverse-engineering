# HP 815mfp • Teste 27 • transporte e origem de A

A R03 chegou ao diagnóstico de reprovação em 1000CDA9. A referência G6C2W42 também. O resultado não valida a folha e não determina se o scanner físico a rejeitaria.

## O que mudou

O carregador de 6G_1335.fir confere SHA-256 e checksums dos 28.150 registros HEX. No trecho 47D188 a 47D367 há uma lacuna em 47D31F. Com preenchimento 00, AND ECX,0 zera o contador a cada volta e a soma não termina. Com FF, AND ECX,255 mantém o byte inferior e a soma chega a 64.080. Nos primeiros 0xA0000 bytes todas as 1.134 omissões ficam nos três últimos bytes de blocos de 32. FF é uma hipótese de reconstrução de flash, sem leitura independente da memória instalada. Preservamos o FIR.

O descritor candidato tipo 7 em A9FDC do binário, com largura em A9FFC, alimenta 48A28. O ensaio seleciona duas câmeras. Em 4A98D5, 47AE1C e 47AE3C o firmware guarda limites multiplicados por três. 47AE5C e 47AE8C recuperam as posições. A tabela mostra intervalos com fim exclusivo descontando 64 do descritor, em amostras por canal.

| Opção 83/04 | A | B local | Largura ativa somada |
|---|---|---|---|
| 0 | 676–9714 | 966–10004 | 18076 |
| 1 | 676–9714 | 966–10034 | 18106 |

A DLL consulta geração e build em 1002A370. Para geração 6 a condição é build >=393. 10004076 passa zero a 1002A3B0. O registro de R03_FW mostra duas chamadas 83/04 com 00, antes da leitura inicial e depois de 39 leituras. O código 42BDE8 extrai tipo e qualificador. 42FB8E despacha para 430200 e 4302A7, que chama 47A61C e atualiza 1A498. 47AEC2 soma 30 somente no fim da última câmera com opção ligada. 47B8CC calcula limites acumulados, inclusive início zero em A. A alternância 0,1,0 foi um controle isolado do firmware. A DLL comandou os ensaios integrados. Não demonstramos que essa opção estava ligada na produção dos dumps. A largura observada neles é compatível com ela.

## Transporte

O modelo de leitura usa 1001AD80 e 1001AB30 de ctx_scan_2000.dll no ramo de 64 KiB. O retorno curto usa ILI e residual simulados em lugar da chamada a 1001C670. O restante do cálculo de retorno roda no binário. O código 1083C de scsiscan.sys recebe o comprimento do segmento. 15911 a 15946 de sbp2port.sys copiam até 12 bytes do SRB+30 para ORB+14. Os 377 comandos de dez bytes saíram intactos, seguidos por dois zeros. A requisição de 302355 bytes gera segmento de 65536 com residual simulado de 1456. As outras leituras têm 8 e 21 bytes.

Em 47D188 usamos comprimentos de entrada em pixels, modo RGB 2, sem recuo ou sobra, e executamos a conversão e soma até 47D327. Isolamos a sinalização de pronto em 47D35D, sem portas físicas. FF/02 devolve os quatro comprimentos em ordem de rede em 42DCA7. Para 10680 pixels por câmera saiu 7D287D2800000000. Sem pronto saíram oito zeros em controle independente. O protocolo observado nesse comando descreve comprimentos. Não há campo de origem de A nesses oito bytes.

## Resultado e limites

R03_FW usa a linha a 60 mm do PDF a 1200 dpi com desfoque simulado de 0,06 mm, projeção estimada da referência e máscara calculada pelo firmware. R03 mantém a máscara anterior. O início ativo de B passou de 965 a 966 local. A começa em 676. A referência é um perfil CON identificado como hp 800mfp build 496 reproduzido no cenário 1335. Os demais controles deslocam os pixels, redistribuem comprimentos ou reproduzem quatro perfis de 1523 e 1527. Os quatro últimos saíram na etapa 13 e não representam aprovação. Os demais chegaram a 17.

Das 543 escritas em A+34, 181 são reinicializações a −1 em 100199C8 e 362 gravam zero em 10019E9F e 1001A105. A+3C é distinto e acompanha os deslocamentos. Na R03_FW, 1001A5D6 testa zero e 1001A5DC salta para 1001A89E, estado local 6. O estado posterior é 7 e SWU continua em −1. O diagnóstico de 17 foi negativo. Não há intervenção na origem. A seção de código da DLL ficou RX e foi comparada com o original. As diferenças postprocess_deltas comparam buffers de trabalho da DLL com a entrada após processamento, sem inferir corrupção no transporte.

Executamos os manipuladores 11, 12, ramo 14, 15 e 17 da R03 até o retorno. O teste usa trechos x86 em instâncias separadas, interfaces e agendamento simulados, páginas de identificação, sensores, resposta curta, chamadas de apresentação e exportação simuladas. Não é arranque integral do scanner ou do Windows. Sem captura de barramento não se confirma a seleção do caminho de leitura, o modo do CCD ou a sequência completa real. A próxima comparação útil é o registro da inicialização e da primeira aquisição real com o mesmo build, especialmente 83/04, FF/02 e o primeiro perfil RGB.

## Repetição

Com Python 3.12, unicorn 2, numpy, scipy e PyMuPDF, coloque estes arquivos em link27 dentro do diretório dos insumos. Ali são necessários 6G_1335.fir, CamAdjWz.dll, G6C2W42_OpticalAdjustpattern.CON, SCANdump-1523.con, SCANdump-1527.con, CAMP_HP815_Ajuste_Optico_R03.pdf e a subpasta drv com scsiscan.sys e sbp2port.sys. ctx_scan_2000.dll fica um nível acima dos insumos. Binários de terceiros não acompanham os resultados.

    python link27/hex1335.py
    python link27/firmware.py
    python link27/banco.py
    python link27/verificar.py

O último comando funciona apenas com os CSV. Endereços e deslocamentos no texto são hexadecimais. Contagens e medidas são decimais.
