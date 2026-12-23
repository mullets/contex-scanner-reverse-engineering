# CAMP · HD Ultra i3650s · WIDEsystem R05

**23 de dezembro de 2026. A etapa de identificação do marcador aceitou a R04 no código x86 emulado da Contex.** O PDF original permanece na R04. A R05 documenta o ensaio, traz o material da R04B para reprodução e permite testar a imagem de uma nova impressão. Não houve comunicação com o scanner, instalação na estação ou alteração de calibração.

[Relatório de três páginas](CAMP_HD_Ultra_WIDEsystem_R05.pdf) · [Kit R04B preservado](entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip) · [Tabela R220702](entradas/R220702.it8)

## O que fazer com a prova

1. Manter o marcador e o desenho como estão. Imprimir uma única cópia a 100%, sem ajuste à mídia. Usar o tamanho final de 1.105 × 593 mm. Na versão de bobina, medir as quatro réguas e as duas diagonais antes de refilar. A prova A4 permite examinar tinta e traços. Ela não substitui a folha grande.
2. Conferir a tabela na estação, normalmente em `C:\Program Files (x86)\Contex\WIDEsystem\IT8\R220702.it8`. O instalador de referência contém 142 tabelas, sem a R220702. A estação pode já ter recebido uma cópia. Se estiver ausente, a cópia em entradas é idêntica à [referência oficial](https://contex.com/support/it8-data-files/). Conferir o arquivo não exige rodar o assistente. O identificador da referência IT8 é R220702. O campo Batch do marcador contém 180119.
3. Examinar a nova impressão com o leitor de fotos do R04B e, se disponível, uma digitalização comum do canto direito em um equipamento que o alcance. O teste por imagem descrito abaixo independe do assistente e de comunicação com o i3650s.
4. Verificar branco, preto e carta com instrumento apropriado. A tabela descreve o lote fotográfico original. Uma impressão em outro processo exige conferir as cores com espectrofotômetro. Sem medir, permanece o risco de introduzir uma dominante ou perder detalhe nas digitalizações do acervo.
5. Antes de iniciar um procedimento que grave ajustes, confirmar uma forma de recuperar o estado anterior. Os perfis FullCalib e MechCalib trazem StoreToFlash=1 no alinhamento. MechCalib traz DoBackupRestore=0. O diagnóstico usado neste estudo não foi validado como cópia restaurável. Para o procedimento físico consultar o [manual do HD Ultra, páginas 43 a 45](https://contex.com/wp-content/uploads/2018/06/UG12198.pdf).

## Como o teste funcionou

O [suporte da Contex](https://contex.com/support/hd-ultra-2/) indica versões até 5.7.4. Os dois diagnósticos da CAMP de 09/11/2026 registraram o mesmo WIDEsystem 5.7.4, build 97539, firmware 57947, geração 9, família 5 e cinco câmeras. São 16 perfis da mesma máquina. O código do driver vincula a família 5 a TopWing42. O seletor do Worker retorna ToW42. A largura interna registrada é 50.400 unidades de 1/1.200″, ou 42″. Essa medida de serviço não altera a especificação comercial de 36″. A resposta da consulta C1 foi reconstruída a partir desses dados. Não foi capturada por USB.

O emulador Unicorn executou as instruções de funções específicas do ScanTrustWorker.dll x86 da versão verificada. O ensaio inicializou os objetos em memória, forneceu campos do equipamento e do perfil, substituiu a aquisição e as funções auxiliares de sistema, registro, cálculo e memória. Os testes da referência forneceram o sistema de arquivos em memória e conversões de texto. O programa original fez a localização e a interpretação do marcador e decidiu o retorno da tarefa. Os scripts não injetam um resultado de reconhecimento. A interface completa do Windows não foi iniciada.

### Marcador

- Tarefa de leitura em `0x1008c240`. A chamada de aquisição em `0x100f7650` pediu x = 33,6″, largura de 8,4″, início a 25 mm e altura de 120 mm, a 200 ppi. Para a folha centrada, a origem de 42″ fica 19,1 mm à direita da borda do papel. A janela começa em x = 872,54 mm e acaba em 1.085,90 mm. O marcador ocupa x = 955,5 a 1.015,5 mm e y = 64,5 a 94,5 mm.
- A função `0x1008db10` encontrou a matriz. A função `0x100facf0` interpretou os dados. Os oito indicadores ficaram ativos. A tarefa alcançou a validação de tipo em `0x1008d766` e terminou com retorno zero. A versão 7 deixa o identificador numérico da folha em zero. Nesse ramo o programa segue sem comparar um código comercial com uma lista. Isso limita a conclusão sobre a legenda 6779G014. O leitor isolado também acertou os 800 módulos a 300 ppi.
- A hipótese de soma de bits para a palavra `0x0029` no estudo anterior deve ser descartada. Há um [contraexemplo em outro lote](externo/README.md). No código, a palavra é tratada como sinalizadores. Neste caminho, o tratamento do primeiro R limpa o bit 0 em `0x100fb031`, restando `0x0028`. O bit 5 habilita o campo Batch de seis caracteres. A referência com extensão é formada em `0x100fb1d0`.
- A rotina em `0x100f9df0` usa frações de 1/256. Os valores Lab extraídos antes dos ajustes da tarefa foram W = (95,4375, −0,44921875, 2,296875) e B = (23,98828125, −0,0390625, −0,828125). A legenda usa arredondamentos. O perfil tem deslocamentos de preto de −6,5 nos três canais.
- [Série principal](resultados/ensaios.csv) com 103 casos. Os três nominais foram exatos, incluindo a imagem em cinza de outra folha original. Os oito controles negativos foram rejeitados. Ao todo houve 74 leituras exatas e 29 rejeições. Nenhuma aceitação divergente nesta série. A janela hipotética de 36″ causou 101 divergências e o código interno 853. A alteração de escala de 85% a 120% em torno do centro do recorte passou nos valores amostrados. **Uma leitura correta não garante a escala.**
- [Série combinada](resultados/transporte.csv) com 43 cenas em dois estados da exigência de IT8. A cena nominal e 36 combinações passaram em ambos. Usei rotações de −0,5°, 0° e +0,5°, escalas de 99%, 100% e 101%, deslocamentos horizontais de ±5 mm e verticais de ±2 mm. Apliquei desfoque gaussiano de 1,4 px, tons de 45 a 215 e ruído com desvio padrão 8, com semente fixa. Rotação em torno do meio da borda superior, aplicada à janela da câmera. Nos seis testes angulares adicionais, ±2° passaram e ±3° e ±4° falharam em ambos os estados. São variações sintéticas com parâmetros escolhidos para o ensaio. Elas não estabelecem tolerâncias de fabricação ou probabilidades de sucesso.

### Carta de cor e referência

O teste de imagem usa uma janela de 8 × 7″ com origem em x = 19,1 e y = 50,8 mm. A origem combina o perfil com a suposição de centralização. As dimensões são as usadas no ensaio com base nos valores do código. O assistente pode substituir parâmetros ao executar uma etapa específica. As rotinas A e B foram chamadas separadamente. Não foi comprovado que ambas sejam usadas na mesma sessão.

| Imagem | A, 0x101296b0 | B, 0x1012d3e0 |
|---|---|---|
| PDF em RGB de visualização | 0/5 | 5/5 |
| Mesma imagem com transferência sRGB inversa | 5/5 | 5/5 |
| Referência original em cinza | 0/2 | 2/2 |
| Referência em cinza linearizada | 2/2 | 2/2 |
| Imagem branca ou recorte de 36″ | 0/2 | 0/2 |

A rotina A sinaliza êxito com AL = 1. A B usa EAX = 0. O PDF foi testado a 200, 300, 400, 600 e 1.200 ppi. A digitalização de referência foi testada a 200 e 600 ppi. No ramo A, a comparação em `0x1012bc46` precisa encontrar um valor interno abaixo de 10. Os pisos 9 e 10 deram decisões opostas a 400 ppi. O modelo linear é uma aproximação. A curva efetiva, o ruído e a iluminação do i3650s ainda precisam ser observados. Esses níveis digitais não especificam a densidade da tinta.

Em cada leitura bem-sucedida do PDF, os centros A1–L22 e GS0–GS23 caíram nos 288 retângulos previstos. Nos 15 conjuntos, os 4.320 trios de canais lidos coincidiram com os valores dos centros nominais da mesma renderização, à precisão exportada. O desvio vertical máximo nos 264 campos coloridos foi 0,80 mm. Na escala de cinza, chegou a 4,35 mm em campos com 13 mm de altura. Não foi determinada toda a área integrada em cada leitura. Não se mediram ΔE, uniformidade física ou resposta de uma impressão.

A [leitura do arquivo de referência](it8_ref/README.md) foi ensaiada à parte. As duas rotinas carregaram os 288 registros quando o arquivo estava no diretório IT8 da aplicação. Foram testadas também a ausência, a cópia incompleta, o arquivo vazio e outra pasta. O arquivo oficial tem SHA-256 `a00812548b8dacc2c76e07f77f16383dcc4398e84ea9640c8de602c35fca9163`.

## Repetição em laboratório

Ambiente usado com Linux, Python 3.12 de 64 bits e unshield instalado. Os scripts não precisam de acesso ao scanner. Use uma cópia do [ZIP do WIDEsystem 5.7.4 build 97539](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem-5.7.4-build-97539.zip). O extrator confere o SHA-256 e abre os arquivos de distribuição sem executar o instalador. O pacote não contém binários da Contex. Para o teste de uma prova em outro sistema com Python, basta fornecer o caminho da DLL verificada.

```bash
python -m pip install -r requirements.txt
python -B preparar.py WIDEsystem-5.7.4-build-97539.zip core
DLL="$(find core -iname 'ScanTrustWorker.dll' -print -quit)"
KIT="entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip"
python -B diagnostico/validar_largura.py core
python -B perfil/verifica_perfil.py core diagnostico/diagnostico.json
python -B it8_ref/verificar.py "$DLL" entradas/R220702.it8
python -B bateria.py "$DLL" "$KIT" repeticao
python -B transporte.py "$DLL" "$KIT" repeticao
python -B testar_carta.py "$DLL" "$KIT" repeticao
python -B conferir_campos.py "$KIT" repeticao
python -B autoteste.py "$DLL" repeticao
```

Sem a imagem de referência opcional, a bateria principal reproduz 102 dos 103 casos e o teste da carta reproduz 42 dos 50 casos. Para repetir os demais, forneça a bateria.py e testar_carta.py a opção `--cinza intensidades.bin`. A imagem deriva da digitalização de referência a 600 ppi, com 26.322 × 13.992 pixels. Cada byte é a parte inteira de (R + 2G + B) / 4 em ordem de linhas. A soma SHA-256 está em [resultados.json](resultados/resultados.json). O arquivo bruto e os registros individuais da máquina foram excluídos. O [resumo de diagnóstico](diagnostico/LEIA-ME.md) descreve a extração dos campos.

### Prova nova

Use uma digitalização comum sem correção de perspectiva, redimensionamento, rotação automática ou limpeza de fundo. O exemplo pressupõe 300 ppi reais, cor RGB ou cinza de 8 bits, sem transparência. Ajuste o argumento à captura. Faça o topo e a lateral direita da imagem coincidirem com as bordas da folha refilada. Inclua ao menos 235 × 150 mm do canto superior direito. É possível usar um scanner de mesa que comporte esse canto.

```bash
python -B prova.py "$DLL" canto.png --canto --ppi 300
```

Como alternativa, forneça apenas a janela correta de 213,36 × 120 mm em TIFF ou PNG, a partir de x = 872,54 e y = 25 mm. A 200 ppi, ela mede 1.680 × 945 pixels. Omita `--canto` nesse caso.

```bash
python -B prova.py "$DLL" janela.tif --ppi 200
```

O programa informa `marcador_R04_exato`, divergências e retorno nativo. O resultado depende da orientação, do enquadramento, da resolução e do processo usado para capturar o papel. O [autoteste](resultados/autoteste.json) usa quatro resoluções e dois tipos de recorte. Os oito recortes corretos passaram e os oito espelhados falharam. Nenhuma dessas entradas era uma prova nova impressa.

## Arquivos para auditoria

- [Perfil do modelo](perfil/resultado_perfil.json), [largura](diagnostico/largura.json) e [resumo técnico](diagnostico/diagnostico.json).
- [Resultados do marcador](resultados/resultados.json), [intensidades](resultados/amostras_200.csv), [série principal](resultados/ensaios.csv) e [ensaio combinado](resultados/transporte.csv).
- [Resultados da carta](resultados/carta.json), [pontos de leitura](resultados/centros.csv), [comparação de amostras](resultados/cores_pdf.csv) e [arquivo IT8](it8_ref/resultado.json).
- O manifesto SHA256SUMS permite conferir a integridade dos arquivos distribuídos. O R04B em entradas é uma cópia inalterada do pacote anterior, inclusive com as hipóteses históricas corrigidas nesta nota.
