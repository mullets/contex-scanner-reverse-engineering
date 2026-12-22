# HP 815mfp • R03 • etapa 17 do teste 27

**A R03 permanece experimental. Não recomendamos imprimir outra revisão para corrigir o SWU.** Em 58 percursos registrados com repetições e controles, a DLL chegou 40 vezes à decisão da etapa 17 e reprovou nas 40. Os demais percursos não decidiram a etapa 17. Os dados não demonstram como a máquina física vai responder.

## Correções e resultado

O motor inicia na entrada de validação em 10007343. A tabela original 1000B2C4 escolhe as funções de tela. A transição de 15 agora preserva a pilha do controlador quando o evento Avançar ocorre no laço de espera. Em avanco.py há também um evento depois do retorno da tela se a própria DLL deixou o botão habilitado. Não se escreve no campo da origem. Os endereços de código e deslocamentos são hexadecimais.

| Arquivo | Percursos | Chegaram à 17 | Observação |
|---|---:|---:|---|
| testes.csv | 25 | 15 | R03, perfis HP, dumps e variações |
| extra.csv | 10 | 4 | Repetição dos que pararam em 13 ou 15. Os quatro de 15 avançaram. |
| varredura.csv | 17 | 16 | Alturas de 54 a 66 mm e desfoque variável |
| triagem.csv | 6 | 5 | Variação de contraste e desfoque, incluindo controles repetidos |

Em 1000C5C9 e 1000C5CF, o assistente escolhe a tela 13 se o campo +29C for superior a 50 e +28C inferior a 10, com passo de 4 por câmera. Há outros caminhos, inclusive a resposta 25 em 1000C52A. No perfil sintético de desfoque gaussiano sigma 0,12 mm e níveis 45–195, os campos foram 168 e 8 nas duas câmeras. Em 13 o diagnóstico foi 32 nas duas e o pedido seguinte foi 19, com botão inativo no modelo. Mantendo sigma e mudando os níveis para 30–225, os campos passaram a 223 e 11. O assistente entrou em 14 e chegou a 17 com foco insuficiente. Isso não equivale a aprovar a tela 13. Não alteramos o contraste dos dumps.

Para sigma 0,05 mm e níveis 45–195 a R03 chegou à etapa 17 com foco 0,70 em ambas as câmeras na leitura a 60 mm. A 0,0525 mm observamos 0,66 e 0,6667. A 0,055 mm observamos 0,62 e 0,6267. Esses números pertencem à projeção a 1200 dpi. Não são tolerâncias de impressão. Em optica.csv, a função 11058C60 da Cam_Ajst.dll retornou 1 em todos os 17 perfis. A rotina do osciloscópio do teste 10 reproduziu as 21360 ordenadas de cada perfil sem divergências. Isso testa as rotinas de medição e desenho com saídas gráficas simuladas, sem certificar o ajuste físico.

## O que a etapa 17 decide

Em 1000CC24 a primeira função 100137B0 exige SWU de cada lado não negativo, soma de 5 a 7 e diferença absoluta até 1. O VPU de cada lado precisa estar entre 4 e 12, com diferença absoluta até 3. Em 1000CC36, 10013AA0 exige foco de pelo menos 0,65. Se não for a última câmera e o campo +40 superar 0,65, o foco da emenda precisa atingir 0,75. A terceira função 10013720 restringe a soma dos SWU a 5,75–6,25. Os intervalos incluem os limites. O verificador 10006260 pode impor ajuste vertical. O sucesso global exige que todas as câmeras passem, com desvio para 1000CD7A em vez de 1000CDA9.

Os 419 vetores de limites.csv foram usados em uma instância independente, sem conexão ao assistente. Os resultados de decisao.csv avaliam separadamente os três critérios com as medições reais da emulação. Na execução integrada o primeiro erro de SWU impede a chamada dos dois critérios seguintes. Em controle.csv, retiramos as sondas junto ao salto e repetimos R03, R03 com sigma 0,05 e HP. O diagnóstico não mudou. A verificação vertical não pediu ajuste nesses casos.

## Por que a referência também falha

O INI associa G6C2W42_OpticalAdjustpattern.CON ao HP 815mfp. A chave OpticalAdjust_Ref aparece em Cam_Ajst.dll, inclusive em 11064567. Não encontramos essa chave em CamAdjWz.dll. O arquivo é um perfil de osciloscópio identificado como hp 800mfp build 496. Não há comprovação de que esse registro seja um gabarito de aprovação do teste 27. Reproduzido com identificação 496 ou 1335, apresentou primeiro SWU negativo nas duas câmeras.

Nas 387 análises iniciais o endereço do operando em 1001A5DC correspondeu ao campo +34 de A. A DLL inicializou o campo em −1 e gravou zero duas vezes em cada análise. A origem do bloco difere do primeiro pixel ativo +3C. O teste em 1001A5D6 usa a origem, a escrita seguinte preserva os flags e JLE desvia para 1001A89E. A busca termina antes da câmera B. Os SWU permanecem em −1 e os VPU em −0,01 na interface. A decisão falha em 100137C6 com a mensagem 10034838. Alterar a altura ou nitidez da arte muda o perfil, mas não muda esse primeiro índice no caminho observado.

A causa do desvio foi reproduzida dentro deste modelo. Não estabelecemos se o aparelho real usa esse caminho, outra inicialização ou outro módulo. A próxima evidência necessária é uma aquisição real do teste 27 com versão da DLL, perfil RGB inicial, comprimentos FF/02 e log de validação. Não é indicado gravar parâmetros de ajuste com base neste ensaio.

## Repetição

Use as dependências e arquivos locais descritos em ../transporte27/README.md. Além deles, coloque Cam_Ajst.dll junto de ctx_scan_2000.dll. O runtime Windows, os controles de tela, o agendamento, consultas de identificação e sensores, a exportação de arquivos e partes do transporte são simulados. A análise começa em 11. Não houve execução física ou sessão integral do XP. A reconstrução do firmware usa FF nas lacunas do HEX, hipótese do ensaio anterior. As duas DLLs têm o código protegido contra escrita e conferido com o binário original.

Em um diretório fase17 sob a pasta de insumos, execute a partir da pasta dos insumos, sem otimização -O.

    python fase17/hex1335.py
    python fase17/banco.py
    python fase17/criterios.py
    python fase17/controle.py
    python fase17/extra.py
    python fase17/varrer.py
    python fase17/optica.py
    python fase17/triagem.py
    python fase17/verificar.py

A última verificação usa apenas os CSV. Não incluímos binários proprietários.
