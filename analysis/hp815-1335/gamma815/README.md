# HP 815mfp • A curva da R24 no Scanner Maintenance 02747

22 de dezembro de 2026 | Firmware 6G 1335 | Prova digital da CAMP

**Na aquisição da carta IT8, o programa pede gama 1,0 e trabalha com RGB proporcional à luz.** A resposta física entre o papel e a entrada do cálculo depende da unidade. Para simular uma impressão ideal da R24, o ensaio converte os códigos sRGB em luz uma vez, antes da óptica. No PDF para a gráfica, os códigos permanecem sRGB.

A [cópia com perfil incorporado](gammaR24/CAMP_HP815_4200_Contex_R24_sRGB.pdf) conserva o marcador V2, as réguas, as faixas e os valores numéricos da carta. O acréscimo protege a interpretação das cores por um programa que respeite o perfil ICC. Para uma R24 já impressa com sRGB de entrada, estes resultados não justificam reimpressão.

## Resultado da verificação

O fluxo emulado usa os estados mecânicos preservados do teste 27, o alinhamento recalculado, a identificação, os dois cálculos de matriz e as duas verificações. O critério do SM empregado foi ALE ≤ 20 em cada modo, com os limites finais de matriz também verificados. ALE é a métrica interna do programa. Não representa uma medição independente da impressão.

| Entrada | ALE NTSC | ALE sRGB | Decisão simulada |
|---|---:|---:|---|
| R24 original tratada como sRGB | 2,058 | 9,015 | Passou nos 8 estados |
| R24 com sRGB incorporado | 2,061 | 9,016 | Passou nos 8 estados |
| Códigos do PDF usados diretamente como luz | 24,670 | Não executado | Parou em NTSC |
| Inversa de sRGB aplicada duas vezes | 29,853 | Não executado | Parou em NTSC |
| Perfil incorporado com faixa de reflexão sintética de 3,245% a 87,63% | 5,699 | 10,597 | Passou no controle |
| Perfil incorporado com gama 2,2 só na primeira aquisição | 2,794 | 9,016 | Passou no controle |
| Perfil incorporado com gama 2,2 nas quatro aquisições | 16,558 | 19,767 | Passou por margem pequena |
| Perfil incorporado e aplicação da matriz transposta | 17,093 | 14,188 | Passou no controle |

Por PDF, oito partidas geométricas produziram seis combinações distintas de estados e deslocamentos. Os pares coincidentes foram simulados uma vez. A carta fica na câmera A. Erros de junção na B não constituem uma nova amostra colorimétrica independente. Os controles de curva usam a partida 050pp. A taxa de aprovação digital não estima a probabilidade de aprovação física.

## Como se chegou à curva

1. [Pedidos do programa](gammaSM/README.md). O seletor +0xA81 começa zerado em 0x401F47, é lido em 0x4028D0 e zerado em 0x402913. Nas doze capturas normais observadas até SCAN, a tabela SEND 03/00 foi a mesma para as três cores, com 4096 posições por canal. Ativar o seletor antes da primeira aquisição mudou somente essa aquisição. Há 38 combinações de perfil e seletor de placa e 24 verificações da fase de avanço.
2. [Programação do firmware](gammaFW/README.md). As rotinas de SEND, SET WINDOW e configuração de SCAN usam uma tabela de gama e uma memória de linearidade separada. No índice 1024, a tabela normal emite 127, o controle 2,2 emite 185 e a inicialização sem o SEND emite 128. Os comandos FA/02 de 255, 276, 254 e 276 produzem referências internas de 214, 232, 213 e 232. O conteúdo real da memória de linearidade permanece desconhecido.
3. [Cálculo do SM](gammaCalc/README.md). Com 648 avaliações x86, o nível 128 produz 50,196% da luminância do nível 255 em ambos os modos. A transformação de XYZ para Lab vem depois. Para 108 amostras do desenho, a raiz do erro quadrático médio em XYZ frente à referência foi 0,002281 com a inversa sRGB, 0,003900 com potência 2,2 e 0,208993 com códigos diretos. A seleção da resposta foi independente do resultado de ALE. A [definição de sRGB do ICC](https://registry.color.org/rgb-registry/srgb) documenta a curva usada para a interpretação digital.
4. [Alinhamento](gamma11/README.md) e aquisição. O bloco em 0x423B7E pede o marcador a 200 ppi e reduz a janela inicial de 8 × 16 para 8 × 8 polegadas. Para a carta, a página C3 indica 424 ppi. A janela de cor mede 8 × 7 polegadas, com X igual a 3960 e Y nominal igual a 1200 em unidades de 1/1200 de polegada. O contador percorreu 1201 a 1204 e o controle alternativo usou 1208, 1209, 1200 e 1201. A emulação fornece essas janelas ao localizador e deixa o programa descobrir as posições dos pontos.
5. [Fluxo com as portas do firmware](gammaR24/portas.py). A leitura identifica a versão 2 e IT8DATA.it8, mede 312 posições por captura e recupera os 150 registros auxiliares por verificação. O SM calcula a matriz e a quantiza. A bancada passa os coeficientes a WRITE BUFFER do 1335 e usa na nova imagem os valores observados nas portas. O firmware arredonda de novo os coeficientes negativos. As duas verificações chegam a 0x16 com erro zero. Nos controles reprovados, o programa vai de 0x13 a 0x16 sem avaliar a segunda matriz.

## Limites da simulação

A bancada executa blocos x86 originais, com entradas e saídas de hardware emuladas e funções de sistema substituídas. Os blocos de aquisição e tratamento de pixels são exercitados em etapas. O programa conserva o mesmo objeto durante cada série de cor. A emulação de firmware recria o estado a cada chamada e reutiliza tabelas idênticas quando os comandos coincidem.

O modelo nominal aplica desfoque óptico e transformação geométrica em luz linear. Adota uma rampa de entrada de 0 a 2047, memória de linearidade ideal, correção de branco, matriz e tabela de gama. A sequência de programação dos registradores não determina sozinha a ordem elétrica entre matriz e tabela. Há controles para a ordem inversa e a transposição. A carta física, a resposta espectral da lâmpada e dos CCDs, o papel, as tintas e a memória real do equipamento não foram medidos. Não houve sessão completa de Windows XP e FireWire, gravação de calibração ou teste físico. Uma carta impressa precisa de conferência com a referência de cor para uso colorimétrico.

## Para a gráfica

Imprimir em escala de 100%, em uma peça de 1.066,8 × 600 mm, sem ajuste automático à mídia. Respeitar o sRGB incorporado nos 288 campos e fazer o gerenciamento de cor da impressora e do papel uma vez. Evitar correções automáticas de contraste, saturação ou gama. A potência inversa usada na simulação não deve ser aplicada ao arquivo de impressão.

O teste de integridade reverteu apenas o operador de cor e comparou todos os comandos de desenho, byte a byte. No Ghostscript 10.05.1, com saída sRGB a 60 ppi, mudar o padrão de entrada de sRGB para um perfil compatível com Adobe RGB 1998 afetou 286 dos 288 centros da R24 sem perfil, com desvio máximo de 88 níveis em um canal. A cópia marcada teve zero diferenças e coincidiu com a original interpretada em sRGB. No PyMuPDF, a diferença máxima nos recortes foi de um nível. É um teste de interpretação digital, sem prova impressa.

## Auditoria

[Resultados em CSV](resultados.csv) e [conferência independente](conferir.py). Na pasta extraída, execute `python -B conferir.py`. O script usa apenas a biblioteca padrão para verificar a integridade, as matrizes, a ligação entre etapas e as decisões gravadas. A coluna vazia em ALE sRGB indica uma interrupção antecipada.

| Série em gammaR24 | Registros | Finalidade |
|---|---:|---|
| portas.jsonl | 20 | Série final com FW 1335, 12 trajetórias e 8 controles |
| sensibilidade.jsonl | 4 | Seletor 2,2, faixa de reflexão e transposição no PDF etiquetado |
| acoplada.jsonl e variar.jsonl | 20 | Mesmas condições antes do segundo arredondamento |
| principal.jsonl e controle.jsonl | 20 | Comparação de resolução e de ganho, sem o ajuste inteiro de FA/02 |

## Repetição da emulação

O pacote não distribui binários, a referência IT8 ou a memória do aparelho. Para executar de novo use cópias locais com os hashes exigidos nos scripts, em uma pasta de trabalho separada. Configuração usada com Python 3.12, Unicorn 2.1.4, NumPy 2.3.5, SciPy 1.17, pefile, PyMuPDF 1.26.6 e Pillow 13. Os testes de perfil também usam Ghostscript e os dois arquivos ICC indicados em grafica.json.

- Coloque 1335ff.bin na raiz. Em alvo, coloque o PDF R24 original CAMP_HP815_4200_Contex_R24.pdf e SM.exe 02747. Execute grade.py nessa pasta para gerar a referência digital nominal a 200 ppi.
- Coloque SM.exe e it8data.it8 em gammaSM, gammaCalc e gammaR24. Para o alinhamento use SM.exe e Stitch.dll 02885 em gamma11. Os estados de partida em cadeia27 vêm da [simulação anterior](https://github.com/mullets/contex-scanner-reverse-engineering/tree/b4be70387c3c94e7a639e50d589fc8cf5b2f021a/analysis/hp815-1335/integrada). base421 contém o recorte a 421 ppi para comparação.
- Use OPENBLAS_NUM_THREADS=1. Execute medir.py em gammaSM, gamma.py em gammaFW e as etapas descritas em gammaCalc e gamma11. Cada programa usa a própria pasta como diretório de trabalho.
- Em gammaR24 execute c4.py, marcador.py, grafica.py, ensaio.py, ensaio.py controle, acoplada.py e acoplada.py variar. O PDF etiquetado já acompanha o pacote e perfil.py documenta sua criação. Execute retorno.py em gammaFW. De volta a gammaR24, execute portas.py e sensibilidade.py. O modo de alteração da matriz é uma hipótese de controle, sem mudanças nos executáveis.
