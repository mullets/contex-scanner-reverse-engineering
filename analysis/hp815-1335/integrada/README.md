# HP 815mfp • Sequência integrada com R03, R01 e R24

22 de dezembro de 2026 · SCANtest 6 build 02885 · Scanner Maintenance 1.1 build 02747 · Firmware 6G 1335

**O alinhamento convergiu. A aprovação da cor dependeu da resposta simulada do sensor.** Com o RGB da arte reproduzido diretamente, a verificação NTSC excedeu em 0,174 o limite de 20 e o assistente encerrou antes da verificação sRGB. Com a curva inversa de sRGB aplicada à captura simulada, as duas verificações passaram. A R24 continua como prova de bancada. Ainda falta medir a resposta da cópia impressa no equipamento.

## Ordem e continuidade

O [manual de serviço HP, capítulo 5](https://www.scribd.com/document/518970983/cc800-815-4200-series) descreve a troca dos padrões no assistente 27. Os códigos R03, R01 e R24 são das nossas reproduções. O manual não certifica a equivalência delas.

| Fase | O que entrou | Resultado da simulação |
|---|---|---|
| Teste 27 | R03 no suporte, guia original simulada, R01 na faixa central e retorno à R03 | Os quatro pares em 0,050 mm e os quatro em 0,100 mm concluíram com releitura positiva de A e B. |
| Saída do SCANtest | Preservação dos dois vetores de posição, inclinação, ampliação e desfoque | A abertura da manutenção recebeu os vetores finais do ajuste. O reinício físico e a memória não volátil ficaram fora da emulação. |
| Identificação | R24 em posição normal, com a geometria herdada | Marcador V2, classe 2 e IT8DATA.it8. A página C1 gerada pelo firmware expõe capacidade 3 nas duas entradas do 815mfp. A capacidade do aparelho e a versão do marcador são campos diferentes. |
| Vertical e emenda | R24, deslocamento vertical fracionário e dois comandos horizontais | 40 de 40 cenários no modelo principal. Maior erro vertical de 0,152 pixel e maior resíduo de junção de 0,4735 pixel. |
| Cor | Marcador à direita, carta à esquerda, captura de 200 ppi | Os dois modos foram calculados na mesma instância, com o resultado de cada decisão preservado. O assistente só verificou sRGB quando NTSC passou. |

A série de estresse em 0,120 mm parou na etapa 13 em 4 de 4 casos. Ainda não havia chegado ao foco. Como recuperação independente, o pré-foco com R01 e a conferência com R03 permitiram reiniciar o 27 e concluir nos quatro pares. A geometria final coincidiu com a de 0,050 mm. Esses quatro casos não aumentam o total de partidas diretas bem-sucedidas. Os valores de desfoque são parâmetros da simulação, sem equivalência estabelecida com o giro de um ajuste no aparelho.

## Cor e contraprovas

| Resposta da captura simulada | ALE NTSC | ALE sRGB | Decisão |
|---|---:|---:|---|
| RGB direto | 20,174 | Não verificado | Falhou em NTSC |
| Inversa da curva sRGB | 3,908 | 8,969 | Passou nos dois modos |
| Faixa de 40 a 230 | 24,095 | Não verificado | Falhou em NTSC |
| Faixa de 60 a 190 | Não verificado | Não verificado | Coeficiente sRGB de 2,364 excedeu 2 no cálculo |

As primeiras duas respostas foram testadas nos oito pares aprovados no 27. Seis estados de saída eram distintos. Os pares np e nn da segunda série chegaram às mesmas saídas dos correspondentes da primeira. Os dois controles de contraste usam o caso pp da série 050. Foram executadas 14 sessões de cor com os campos de capacidade do firmware e 14 de comparação com a capacidade mínima. Estados físicos coincidentes compartilham o resultado da mesma sessão. O CSV identifica a linha de origem, inclusive para os casos de recuperação.

A comparação antes e depois manteve a mesma resposta tonal. Nas oito partidas diretas que chegaram à cor, a decisão não mudou. As seis imagens da carta após o ajuste têm hashes distintos por curva, mas a extração das médias de cada curva chegou à mesma grade. Mover a câmera alterou as bordas e a posição da carta sem alterar os valores internos medidos após a regulagem. Nos controles com desfoque de 0,120 mm, a leitura isolada da carta linearizada falhou em pp e pn antes do pré-foco. Essas leituras foram contraprovas, fora da sequência interrompida.

Os ensaios anteriores usavam a matriz em ponto flutuante na releitura. Nesta rodada, o programa converte os nove coeficientes em inteiros, a simulação aplica esses coeficientes e o programa grava e relê 150 posições do arquivo de medidas. São 312 medições por captura, com duas leituras dos 24 cinzas. As contagens descrevem operações diferentes. O ALE de 20,174 substitui o valor de 20,011 do modelo anterior para a mesma hipótese de RGB direto.

## Limites e decisão de bancada

O movimento do canal vertical 0 foi atribuído à câmera A. Foram simulados o ganho do atuador, o transporte, a guia e a resposta da eletrônica aos comandos. O modelo alternativo com B móvel também fechou os 40 cenários de alinhamento. Se o modelo aplica somente a correção horizontal fina, há falha em np a 600 ppi nas duas séries. Os limites originais foram mantidos. Os 40 cenários são oito pares em cinco resoluções. Só os resultados em 200 ppi foram encaminhados para o ensaio de cor.

A execução usa blocos originais emulados do assistente, das DLLs, do firmware e do Scanner Maintenance. O modelo passa dados entre processos. A calibração básica de ganho e branco é representada pela resposta simulada. Não houve sessão integral no XP com transporte FireWire, medição do impresso, gravação de calibração ou teste de persistência depois de desligar. A aprovação numérica de uma curva não determina a exatidão colorimétrica da folha. Para avaliar a prova física, comparar os registros de captura e verificação NTSC e sRGB e a identificação IT8 com as medições da própria carta impressa. Não alterar a arte com a curva inversa só porque esse cenário passou.

## Conferência e reprodução

- [Resultados por par](resultados.csv) · 050 e 100 são as partidas diretas, 120 registra o bloqueio, rec é a recuperação. Células de ALE vazias indicam ausência de verificação.
- [Teste 27](cadeia27/README.md) · registros completos de ajuste e releitura.
- [Página C1](cadeiaC1/README.md) · resposta do firmware e testes negativos no consumidor.
- [Alinhamento e junção](cadeia11/README.md) · controlador vertical e comparação com a Stitch.dll.
- [Scanner Maintenance](cadeiaSM/AUDITORIA.md) · caminho dos estados, medidas, matrizes e verificações.
- [Registro principal](cadeiaSM/firmware.jsonl) · uma linha por combinação distinta de geometria e resposta.

Execute `python conferir.py` na pasta extraída para conferir integridade, estados, decisões e totais. A validação de registros usa só a biblioteca padrão. A reprodução x86 exige insumos privados. Os executáveis, DLLs, firmware, respostas binárias, arquivos IT8 e PDFs de impressão não estão neste pacote.

Em uma cópia de trabalho, complete as dependências descritas nos documentos de cada etapa. Use Python 3.12 com Unicorn 2.1.4, pefile, NumPy, SciPy e PyMuPDF. As pastas alvo, re27, serie27, serie9 e serie11 ficam ao lado de cadeiaSM. As rotinas de apoio estão documentadas em [bateria02885](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/bateria02885) e [sm02747](https://github.com/mullets/contex-scanner-reverse-engineering/tree/main/analysis/hp815-1335/sm02747). Reproduza primeiro cadeiaC1, cadeia27 e cadeia11. Para a cor, coloque SM.exe e it8data.it8 em cadeiaSM e SM.exe também em alvo, junto da R24 e de smalvo.py. Em cadeiaSM, execute os comandos abaixo.

    export OPENBLAS_NUM_THREADS=1
    python capacidade.py
    python executar.py
    python dupla.py
    python minimo.py
    python integrar.py

executar.py produz sequencia.jsonl, com 80 ensaios de modos isolados antes e depois, usando o modelo anterior de emenda na comparação. dupla.py gera oito controles com e sem ganho de branco proporcional. minimo.py produz integrada.jsonl com a capacidade mínima 2. integrar.py gera firmware.jsonl com os campos 112, 1 e 3 confirmados em cadeiaC1 e os deslocamentos de pacoteA. O verificador exige igualdade entre as duas séries de 200 ppi para os estados usados na cor.
