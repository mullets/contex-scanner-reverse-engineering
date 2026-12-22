# HP 815mfp • teste 27 • da entrada de validação ao diagnóstico das câmeras

A R03 e o perfil de referência HP chegaram à etapa 17 com SWU inválido em A e B. Nenhum ensaio demonstrou aprovação integral. As etapas 13 e 14 são alternativas. A resposta 20, isoladamente, admite falsos positivos.

## Por que o branco recebe resposta 20

1. Em 10020BB8 e 10020BD3, a DLL converte em zero os valores 255 contínuos nas extremidades. Na entrada totalmente branca sobraram zero amostras verdes não nulas em A. Um papel uniforme com margens escuras e intensidade 195 se comportou de outra forma.
2. 10020380 zera os vetores +198 e +1A8. A busca de A começa em 10. Entre 1002045C e 10020495 a posição avança sobre zeros até o fim exclusivo 10680. O caminho 100207B8 devolve AL = 0. O primeiro campo permanece em 10680 e o segundo em 0.
3. Após CALL em 10005D39, 10005D3E carrega outro valor em EAX sem usar AL. Se o primeiro campo for não negativo ou o segundo positivo, grava 1 em controlador +340. 10005D70 repete o critério e devolve 20. Nem o limite superior nem a presença de dois extremos válidos são exigidos nesse trecho. Com B selecionada, os campos residuais 0 e 0 também satisfazem a primeira comparação.
4. Em 1000EA85 a interface reconhece 20 e a etapa 14 prossegue ao modo 6. Um controle constante 128 ou o campo uniforme 195 com margens zeradas produziu AL = 1 mesmo sem desenho de fios. Verificar AL sozinho também seria insuficiente.

## Caminhos medidos

| Entrada | Etapas do assistente | Resultado |
|---|---|---|
| R03, 1200 dpi, sigma 0,060 mm | 11 → 12 → 14 → 15 → 17 | Respostas 20 e 18. SWU negativo nas duas câmeras |
| Referência G6C2W42 da HP | 11 → 12 → 14 → 15 → 17 | Mesmo diagnóstico, valores de foco distintos |
| R03, sigma 0,120 mm | 11 → 12 → 13 | Diagnóstico 32 em A e B, ajuste grosseiro de foco |
| Branco 255 desde o início | 11 → 12 → 13 | Diagnóstico 58 em A e B, sem sinal |
| Campo 195 com margens pretas | 11 → 12 → 13 | Código 0 nos dois registros, ramo de ajuste vertical |
| R03, sigma 0,035 mm | 11 → 12 → 14 → 15 | Solicitada etapa 46, sem simular a intervenção seguinte |
| R03 com branco ou preto só na etapa 14 | 11 → 12 → 14 → 15 | Resposta 20 seguida de cinco respostas 19 ao comando 9. Limite do ensaio |

Na etapa 12, 1000C52A testa 25. Mesmo depois de escolher 14, 1000C581 ou a combinação de contadores maior que 50 e menor que 10 em 1000C5C9–1000C5D5 podem mudar a escolha para 13. Isso ocorreu na série com desfoque forte mesmo após respostas 24. A etapa 13 em 1000C7D0 solicita 19 e avalia sinal, foco, ajuste vertical e centragem por câmera. O código 14 nesse diagnóstico individual significa ajuste vertical OK. É diferente do número de tela.

A etapa 14 em 1000E8A0 espera resposta 2 ao comando 1. No estado simulado com bit 3 do byte 6 ativo a espera persistiu por quatro leituras. Com o bit limpo processou o comando 10. O modo 6 acumulou amostras com limite 20 em +274, mudou para modo 4 e a interface encerrou a tarefa. Na etapa 15 o comando 7 leu o byte 1 do estado. Modelamos 0x30 e 0x10 separadamente. Após reiniciar a aquisição, a resposta 18 ao comando 9 permite habilitar Avançar. O teste em 1000F0D5–1000F105 compara a diferença de dois valores com 0,02 e consulta +1D9 antes de solicitar 46.

## Origem da reprovação observada

O comando 4 lê +228 e +230 do registro da câmera em 10004AF1–10004B23. 1000C6F0 copia os valores com resposta 7 para a interface em +50 e +58, com passo de 0x48. Nos dois perfis a origem e a cópia já valiam −1 na etapa 12. O caminho não alcançou 1001A863 nos registros de origem. As posições de fios da etapa 14 são campos diferentes. Na etapa 17, 100137B8 compara o primeiro SWU com zero. O registro 10034838 identifica o retorno falso por SWU[0] negativo nas duas câmeras. 1000CDA9 é o ramo sem aprovação conjunta. A determinação de uma causa física exigiria comparar esses campos e as linhas RGB reais no mesmo instante. A falha comum à referência impede atribuí-la ao PDF.

## Limites e reprodução

O ensaio executa trechos x86 do CamAdjWz.dll do SCANtest 02746, com a seção de código protegida para leitura e execução e comparada ao arquivo. SHA-256 ca92381c504c11322860f151a1ddfbeb1d4cf4003499e0a970d10087879bdc9a. O PDF R03 permaneceu com SHA-256 0d46d354f050f8475ec1d3fabe2166937d50f000f84e04525ff8a30b46faa44c.

A reprodução começa na entrada de validação 11, com a câmera A. Simula Avançar após 11 e quando habilitado na espera de 15, administra pilhas separadas e despacha as telas nos limites de desenho. As respostas de dispositivo, relógio, MFC, desenho, exportação em 1001FFD0 e criação de tarefas são simuladas. A página +1D4 usa valor hipotético 256 em +24. As entradas repetem um perfil RGB de linha da faixa a 60 mm, sem deslocamento adicional em B. Não há transporte de papel, driver FireWire, firmware executado, motor, ajuste manual ou medição no scanner. A simulação termina no diagnóstico ou na próxima intervenção. Não executa todo o SCANtest desde o menu até o encerramento. Não gravar parâmetros com base no resultado.

Usar Python 3, Unicorn 2.1.4, NumPy, SciPy e PyMuPDF. Colocar CamAdjWz.dll, G6C2W42_OpticalAdjustpattern.CON e CAMP_HP815_Ajuste_Optico_R03.pdf junto aos scripts. Não incluir outra referência com o mesmo prefixo. Os arquivos proprietários não estão no pacote.

    python controle.py
    python serie.py
    python percurso.py
    python origem.py
    python troca.py
    python verificar14.py

O último comando confere apenas os CSV. controle isola a busca nas duas câmeras. serie começa em 12 e varia o sensor. percurso começa em 11. origem registra as cópias dos campos. troca altera a entrada só em 14. Em comandos cada tripla representa comando e respostas A e B. Os endereços são hexadecimais. O valor 4294967295 representa −1 em 32 bits. As contagens incluem ensaios repetidos e não estimam probabilidade de aceitação.
