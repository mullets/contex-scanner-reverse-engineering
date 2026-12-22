# Teste 27 · Estado entregue aos ensaios seguintes

Executamos 58 percursos no assistente x86 do SCANtest 02885. O resultado de cada série é o estado geométrico da simulação. Nenhuma posição foi corrigida depois do veredito, nem foi aplicado o refino experimental do teste 11.

| Arquivo | Partida | Resultado no 27 |
|---|---|---|
| direto050.json | σ = 0,050 mm, sem pré-foco | 4/4 pares. Os 16 históricos de aquisição e as quatro geometrias finais coincidiram com a série de pré-foco |
| direto100.json | σ = 0,100 mm, sem pré-foco | 4/4 pares após regular o foco no próprio assistente. A aguardou o ajuste de B antes da aprovação conjunta |
| direto120.json | σ = 0,120 mm, sem pré-foco | 0/4. A primeira leitura do alvo óptico parou na etapa 13, antes da guia |
| estados.json | σ = 0,120 mm e foco prévio na R01, com conferência de traçado na R03 | 4/4 pares. O 27 iniciou com σ = 0,050 mm |
| controles.json | Posição central e foco prévio, com e sem movimentos no 27 | A montagem nominal chegou ao fim. A travada parou na etapa 48 ao selecionar B |

Em direto100, a primeira seleção de A terminou em 54 com A OK e B ainda pedindo ajuste. Essa linha tem ok igual a zero no CSV. O ensaio selecionou B, preservou a posição de A e só considerou o par aprovado após B e as duas releituras sem movimento, cada uma com duas indicações OK. Nos casos pp e pn, A conservou uma inclinação de +0,36 mm a 205 mm do eixo e σ de 0,060 mm. Em np e nn a geometria final foi a mesma de direto050. O resultado local do 27 não certifica a emenda ou a cor.

## Ordem e modelagem

1. As letras de cada par indicam os desvios de A e B. A posição positiva p inicia com +0,30 mm em X, +0,50 mm em Y e inclinação de +0,60 mm a 205 mm do eixo. A posição negativa n inverte os sinais. Os dois vetores de cada JSON seguem a ordem A, B. Cada vetor contém X, Y, inclinação, ampliação da projeção e σ do desfoque em mm. inicial precede o pré-foco onde ele se aplica. A coluna antes do CSV registra o estado na entrada do 27.
2. Cada seleção abre uma instância do assistente, mantendo os dois vetores geométricos. Após as telas 1 a 6 e 11, o modelo entrega o perfil da R03 ao exame óptico inicial em 11 e 12. O perfil vem do corte central a 60 mm do topo, rasterizado a 1.200 ppi. A representação tem duas linhas de 10.680 amostras RGB. Os limites ativos vêm da simulação do transporte.
3. Quando o assistente chega a 14, a guia original é representada por intensidade uniforme 195 em cada canal ativo. O modelo prevê o mesmo sinal em 40, se solicitado. Nos percursos que avançaram ocorreram 23 aquisições em 14. O byte de estado é 48. O sinal de presença usa 8 na primeira consulta de presença e após duas consultas na reinserção em 46. Nos demais casos usa zero. O relógio simulado avança 100 unidades por consulta. Essa representação fornece as leituras esperadas pelo código, sem medir a refletância da guia, reproduzir o tempo físico ou validar a persistência da calibração interna.
4. A R01 entra em 15, com o corte a 120 mm do topo. A seleção de câmera ocorre em 17. As etapas 42 a 45 recebem a R01 quando solicitadas. Em 44 o modelo reduz σ em 0,010 mm por ação de foco, até o mínimo de 0,050 mm. O restante do assistente recebe a R03, inclusive a reinserção em 46. A etapa 46 deve retornar 3. Os CSVs registram a sequência real de cada percurso e o total de aquisições por tela.
5. Conforme a decisão do código, o percurso pode incluir 36–39 para posição, 47–48 para ampliação e 51–54 para a verificação final. Os passos virtuais são 0,05 mm em X, 0,10 mm em Y, 0,12 mm de inclinação a 205 mm e 0,01% de ampliação. Os recursos 0x18A6 e 0x18A7 representam OK e necessidade de ajuste. A etapa 54 e dois OK são necessários na seleção final de B e nas duas releituras. Um controle travado é interrompido após 24 aquisições na tela de ajuste.
6. A transferência entre programas conserva os parâmetros ópticos, sem transportar a memória de um scanner físico. As rotinas x86, o firmware parcial, o transporte e as substituições de interface são os mesmos de re27 e serie27. Não houve comandos ao equipamento, alteração dos binários, imposição de origem ou gravação de ajustes.

## Reprodução

Use a raiz de trabalho e os mesmos insumos de re27, com as pastas irmãs serie9, serie27 e re27. O verificador requer apenas Python e os CSVs e JSONs. A comparação dos históricos usa hashes dos sinais em todas as leituras.

    export OPENBLAS_NUM_THREADS=1 EDICAO=02885
    python cadeia27/iniciar.py
    python cadeia27/iniciar.py --controles
    python cadeia27/direto.py
    python cadeia27/direto.py --050
    python cadeia27/conferir.py
