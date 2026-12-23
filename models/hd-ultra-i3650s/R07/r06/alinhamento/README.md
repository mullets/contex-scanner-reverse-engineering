# Cinco câmeras e quatro emendas no i3650s

A entrada do ciclo emulado foi 0x101531F0 de ScanTrustWorker.dll x86 5.7.4, build 97539. A função chegou ao retorno em dois casos. Os códigos da DLL aparecem como valores hexadecimais. Nenhum resultado representa uma calibração gravada na CAMP.

## Entradas e hipóteses

- A função solicita imagem de 42 polegadas por 2,5 polegadas a partir de Y = 440 mm. O emulador renderiza 25.200 × 1.500 pixels em cinza a 600 ppi no centro do PDF. O modelo divide a largura em cinco partes de 5.040 pixels. A largura bruta adotada por canal é de 5.368 amostras por câmera, a partir de 16.104 bytes RGB por câmera nos diagnósticos. A distribuição em 164 amostras extras de cada lado e o registro físico dos CCDs são hipóteses.
- A análise da horizontal em 0x10151840 devolve posição central de 550,495 pixels na janela. A variação de 0,00423 mm é uma diferença numérica na arte rasterizada. O limite da horizontal de 5 mm é distinto do limite vertical em pixels usado no fim do processo. A chamada de avanço retorna a posição 24.014 em unidades de 1/1.200 de polegada, ou 508,296 mm na hipótese de transporte usada. O pedido de modo do osciloscópio é 3.
- A aquisição do osciloscópio usa três linhas do zigue-zague do PDF separadas por oito pixels, com desfoque gaussiano horizontal σ = 0,5 pixel. O modelo usa uma imagem em cinza para as três linhas, sem ruído espectral. Os 155 primeiros e últimos pixels representam alvos K externos sintetizados, com dois traços escuros de oito pixels, fundo 220 e nível escuro 25. A distância inicial de centro a centro foi modelada em cerca de 0,86 mm. Os sinais reais desses alvos e o passo dos motores não estavam disponíveis.
- Os parâmetros do padrão reproduzem 8,20 mm de período, 8,65 mm e correção de −0,45 mm. Os objetos em memória recebem a configuração necessária da família e das regiões de medição. Os scripts mostram os valores preenchidos e as funções substituídas. Os limites derivados do ensaio não são especificações mecânicas da Contex.
- A cada leitura o relógio virtual avança 100 ms. Um movimento contínuo vale 0,15 pixel por passo. O modelo implementa deslocamento discreto de 0,10 pixel por unidade quando solicitado. Os comandos são registrados em ciclos.json. Não há USB, firmware em execução, inércia, folga mecânica, aquecimento ou realimentação de um scanner.

## Caminho executado

| Ponto de retorno na DLL | Valor observado no ensaio assimétrico |
|---|---|
| 0x101532B1, captura da régua | 0 |
| 0x101532C2, horizontal | 0 |
| 0x1015335B, posicionamento | 0 |
| 0x10153368, osciloscópio e controle | 0 |
| 0x10153375, cálculo das tabelas e armazenamento virtual | 0 |
| 0x10153382, verificação após o ajuste | 0 |

A sequência chama 0x10151140, o laço 0x101802F0, a extração 0x1017C790, as medições em 0x10182260 e a decisão dos motores em 0x1017A9C0. A função 0x10153840 produz tabelas para 600 e 1.200 ppi. O driver virtual registra essas tabelas em RAM por modo. A verificação em 0x10153E00 passa por 0x10144AF0 e 0x101498E0. A nova captura usa a mesma arte e os deslocamentos finais. As tabelas arredondadas no ciclo principal têm valores zero. As duas resoluções de tabela não correspondem a duas aquisições ópticas.

- **Assimétrico.** As posições iniciais do modelo foram 0, +1, −1,5, +2 e 0 px. Cada motor atua sobre a sua região, por interpolação entre linhas do PDF. Os motores A e E também atuam nos alvos externos. Na verificação final a imagem é deslocada em pixels inteiros por câmera. Houve estados diferentes entre as câmeras em 35 leituras. Na leitura 425 todos os estados chegaram a 10. O retorno ocorreu após a leitura 475. A amplitude das cinco estimativas Y caiu de 3,48069 para 0,09424 px. O valor comum em torno de −1,25 não representa uma emenda de 1,25 pixel.
- **Simétrico.** As posições iniciais são iguais e os sinais internos ficam fixos. Os dois alvos externos variam em resposta aos motores. As cinco trajetórias coincidiram ao longo das 465 leituras. Esse controle simplificado serve para comparar com o caso assimétrico.
- **Desfoque.** Alterar somente σ de 0,5 para 1 na entrada do caso simétrico deu erro 0x80370401 já na primeira leitura dos traços. A verificação posterior não foi executada nesse caso.

## Controles independentes

Em controles.json, a seção grade usa somente uma passagem pelo laço de análise de cada sinal. O teste varia a posição entre 505 e 513 mm em passos de 0,4 mm, com barras K fixas, para seis níveis de desfoque. Considera leitura válida quando o erro é zero e as quatro emendas possuem indicador ativo. As contagens para σ = 0, 0,5, 0,7, 0,8, 1 e 1,2 foram 20, 20, 20, 20, 0 e 12 em 21. O resultado depende também de fase, reamostragem e quantização. Não se pode extrair um limite de impressão dessa série.

A seção deslocamentos inclui uma mudança de 2 px na amostragem horizontal de B. As duas primeiras emendas mudaram de −0,035 e +0,037 para −2,035 e +2,037. As demais ficaram estáveis. O teste vertical em C também isolou a resposta dessa câmera. A seção verificacao_final desloca C depois do ajuste. Com +2 px a DLL mediu 0, −2, +2 e 0 px. Com ±5 aceitou e com ±6 rejeitou com 0x8037040D. São medições da janela a 600 ppi no perfil emulado.

Os CSVs mostram o relógio virtual, os cinco estados e estimativas Y, quatro medidas X, quatro indicadores de emenda, alvo e contador internos e as cinco posições do modelo de motores. O arquivo de desfoque contém zeros de inicialização nos canais que falharam. O erro impede interpretá-los como medidas válidas.

Para repetir a partir da raiz use `python -B alinhamento/bancada.py "$DLL" nova_bancada`. A biblioteca é verificada por SHA-256. Execute sem otimização de Python para preservar as verificações do ensaio.
