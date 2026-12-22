# SCANtest 02885 · Teste 27

Executamos 84 percursos em emulação. O arquivo resultados.csv distingue a etapa final do resultado apresentado para cada câmera. Houve 67 chegadas à etapa 54, com 66 pares OK/OK. Um caso de redução horizontal de 0,1% pediu ajuste em B ao selecionar A. Os demais percursos incluem controles e paradas documentadas. A fração de aprovações dessa bateria não estima a probabilidade de sucesso em campo.

## Sequência com as duas câmeras

1. Cada letra em pp, pn, np e nn indica o sentido do desvio inicial de A e de B. Para p, usamos +0,30 mm horizontal, +0,50 mm vertical e uma inclinação de +0,60 mm a 205 mm do eixo. Para n, os sinais são opostos. Os valores descrevem a projeção no plano do alvo.
2. O teste 9 mede a R01 com desfoque gaussiano decrescente de 0,120 a 0,050 mm. Esperamos as três indicações OK na leitura 11 ou 12. A etapa seguinte usa o mesmo desfoque e os mesmos deslocamentos para a R03. A faixa central da R01 está a 120 mm do topo e a da R03 a 60 mm.
3. Em par.py, a geometria de A é preservada ao selecionar B. O programa começa uma nova instância do assistente a cada seleção. Os registros antes e depois documentam o que se conservou. Os processos não compartilham memória de dispositivo. Após ajustar A e B, repetimos ambas as seleções com os movimentos desabilitados. Nas oito releituras houve dois recursos 0x18A6 na etapa 54. O recurso 0x18A7 indicaria necessidade de ajuste. As séries par_*.csv também mostram a conferência de foco e do traçado a cada seleção.
4. Na etapa 48 de B, seis passos de ampliação simulada de 0,01% reduziram o desvio de aproximadamente 0,5504 a 0,0838–0,0843 em unidades da rotina. A tolerância aplicada é 0,1. Em 37 e no ajuste fino, os passos adotados foram de 0,05 mm em X, 0,10 mm em Y e 0,12 mm de inclinação a 205 mm. Os sensores de presença, a troca de alvos e as ações na interface são simulados. O modelo usa duas linhas de 10.680 amostras e renderização a 1.200 dpi.
5. Após o ensaio de emenda, refinar.py testa uma hipótese adicional. Define a assimetria de cada câmera como SWU esquerdo menos direito. Se a diferença entre as assimetrias de B e A exceder 0,5 em módulo, aplica um único deslocamento de 0,10 mm no eixo X da projeção de B, com o sinal da diferença. Isso ocorreu em pn e np. O limiar e o passo são escolhas experimentais. O resultado está em refino.csv. O foco e a etapa 54 continuaram com OK nas duas câmeras. O resultado no teste 11 está em ../serie11/refino11.csv.

Não há correspondência medida com giro de parafuso, sentido de rotação ou folga do mecanismo. A ampliação ocorre na óptica virtual. Não redimensione os PDFs. A R03 é um molde experimental para suporte de ajuste óptico. O ensaio não valida a alimentação de uma folha solta.

## Controles e limitações

- controle, sem movimentos e com desvio positivo, aguardou centralização de A em 37 e ampliação de B em 48. fixo começa sem deslocamento e B ainda pede ajuste. Na posição nominal de A o veredito global pode indicar OK antes de passar pelo percurso mais exigente de B. Por isso conferimos cada seleção.
- mecanica, inverso, nominal, centro, vertical, menor e maior alteram uma câmera por vez ou a escala da R03. Nesses casos iniciais o foco varia na R01 e fica em 0,05 mm na R03. Para isolar o efeito da nitidez, acoplado e reverso aplicam 0,120 mm também à R03 na câmera selecionada. Ambos param em 13, tal como o controle branco. pos050 a pos110 e neg050 a neg110 começam com desfoques de 0,050 a 0,110 mm e chegam a 54 neste modelo. Esses pontos não são uma especificação óptica da HP.
- R20preto, R20regua e R20diag usam cortes a 340, 508 e 528 mm em substituição à R03. Eles pararam em 13. A R01, também usada indevidamente como controle óptico, chegou a 46 com código 4. Os casos positivos retornaram 3. Os sinais e origens vêm da rotina original. O verificador checa a inicialização da origem de A em zero e a busca com deslocamento de 400 amostras.
- O emulador usa as rotinas x86 de SCANtst6.exe e CamAdjWz.dll da instalação Contex, trechos de 6G 1335 e funções de transporte. A seção executável da DLL é protegida e comparada com o arquivo. A origem e os vereditos não são impostos. A comunicação física FireWire, leitura de sensores, transporte do papel e persistência não foram testados. O nome xp.py é histórico. Os módulos de transporte vêm da imagem HP, série Windows 2000.

## Reprodução

Execute python verificar.py sem otimização para auditar os registros. O arquivo evidencia.json.gz.b64 contém o JSON compactado dos 84 percursos. movimentos.csv registra as sucessivas posições, inclusive aquisições sem mudança. Os CSVs de resultado podem ser reconstituídos após repetir a emulação com --empacotar.

Para repetir com os originais, use uma cópia de trabalho da pasta que contém serie27 e serie9 e prepare também os arquivos indicados em serie9. Os hashes estão em hashes.txt. As pastas orig e cd2, o firmware, as capturas e os PDFs ficam na pasta de trabalho. Para a extração dos originais consulte a seção par27 do repositório. Use as dependências de requirements.txt. Os comandos abaixo partem da pasta de trabalho e regeneram os registros.

    python serie27/hex1335.py
    export EDICAO=02885 OPENBLAS_NUM_THREADS=1
    python serie27/lote.py acoplado reverso R20regua R20diag branco mecanica nominal inverso fixo controle centro vertical menor maior R20preto R01
    python serie27/lote.py pos050 neg050 pos060 neg060 pos070 neg070 pos080 neg080 pos090 neg090 pos100 neg100 pos110 neg110
    python serie27/par.py
    python serie27/refinar.py
    python serie27/verificar.py --empacotar
    python serie27/verificar.py
