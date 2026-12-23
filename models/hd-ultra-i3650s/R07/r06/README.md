# CAMP · HD Ultra i3650s · Ensaio R06

**A verificação final da cor retornou sucesso nas condições simuladas.** A R06 analisa a mesma arte R04 do kit R04B. O conjunto reproduz rotinas da DLL x86 em memória por tarefa, com o perfil ToW42/FullCalib.ini. A calibração básica ficou parcial e as tarefas seguintes foram executadas separadamente. A aceitação física da folha está em aberto.

[Relatório](CAMP_HD_Ultra_Calibracao_R06.pdf) · [Reprodução interativa local](CAMP_HD_Ultra_Replay_R06.html) · [Resumo da execução](resumo.json)

## Impressão e inspeção

- [Folha completa de 1.105 × 593 mm](folhas/CAMP_HD_Ultra_Full_Calibration_R04.pdf)
- [Mesma folha girada para bobina de 24 polegadas](folhas/CAMP_HD_Ultra_Plotter_24_R04.pdf), página de 609,6 × 1.145 mm com marcas de corte
- [Prova A4 com detalhes em tamanho real](folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R04.pdf), apenas para a gráfica
- [Tabela de referência](r05/entradas/R220702.it8) e [kit R04B original com SVG e medições](r05/entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip)

Use um dos dois PDFs grandes, impresso a 100% sem redimensionamento. Confira as medidas e a nitidez do padrão. A prova A4 é útil para inspeção dos traços e medição das cores, não serve para alimentar o assistente. Os PNGs e a visualização HTML são prévias. A trama pode parecer sólida na tela.

O assistente identifica a referência R220702.it8. A cópia de distribuição analisada em R05 não a incluía. A estação da CAMP pode já ter recebido o arquivo. A simulação o forneceu em memória. Sem essa referência o teste de verificação devolveu 0x8037020A. Uma reprodução digital da carta não garante que tinta e papel correspondam ao lote original. Recomenda-se medir a prova e confirmar uma forma de recuperação antes de uma calibração que grave ajustes no aparelho. O perfil completo prevê escrita em flash na calibração básica, no alinhamento e na cor. Nenhuma dessas gravações físicas foi tentada.

## O que foi executado

| Ordem | Componente | Resultado e escopo |
|---|---|---|
| 1 | [ReadBarCode](marcador.json) | 800 de 800 módulos corretos. Versão 7, lote 180119. |
| 2 | [CalibrateBasic](basico/README.md) e [preto](basico/PRETO.md) | Recortes nativos. Janelas dentro das faixas. Busca do preto avançou a 600 e 1.200 ppi. Sem retorno global da tarefa. |
| 3 | [OscilloscopeStitchAndAlignment](alinhamento/README.md) | Controle nativo dos cinco canais e conferência das quatro emendas com atuadores e sensores simulados. 475 leituras no cenário assimétrico, retorno 0. |
| 4 | [EmptyScan](perfil/README.md) | Contagem virtual de 600 linhas e retorno 0. |
| 5 | [CalibrationColor](cor/CALIBRACAO.md) | O código calculou a matriz e solicitou duas gravações em RAM. Erro médio de ajuste compatível com ΔE00 de 1,13191 em 288 amostras. |
| 6 | [VerifyColor](cor/README.md) | A segunda leitura modelada usou os coeficientes da primeira. Média ΔE76 de 1,53226 em 108 amostras, limite inclusivo de 20. Retorno 0 nas cinco resoluções testadas. |

A condição de cor usa uma aproximação linear obtida com a inversa de sRGB. As duas passagens têm origem na mesma arte. A verificação sem correção também passou com média 1,45090. O ensaio não comprova melhora da reprodução. A maior diferença ΔE76 no conjunto de 288 foi 22,385 em L13, que fica fora da média decisória.

A identificação da família, geometria estimada, versão e dados do equipamento estão em [R05](r05/README.md). Os diagnósticos históricos são anteriores à criação da folha e não contêm todos os parâmetros atuais. Os padrões externos K, transporte, sinais brutos e movimento dos motores dependem das hipóteses detalhadas nos relatórios de cada etapa. A R06 não executa o assistente completo do Windows, inicialização do scanner, persistência, reinicialização ou restauração. Os retornos vêm das rotinas indicadas, sem código geral de aprovação.

## Repetir em laboratório

Use Python 3.12 de 64 bits no Linux e uma cópia da ScanTrustWorker.dll x86 do WIDEsystem 5.7.4 build 97539. A distribuição não acompanha o ensaio. [Suporte da Contex](https://contex.com/support/hd-ultra-2/) · [ZIP de instalação](https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/WIDEsystem-5.7.4-build-97539.zip) · [Referências da Contex](https://contex.com/support/it8-data-files/).

Para extrair a DLL sem abrir o instalador, o programa unshield deve estar no PATH. Se tiver a DLL da versão correta, aponte a variável DLL para a cópia local e dispense a extração. O código confere o SHA-256 da DLL antes de interpretar as instruções em Unicorn.

```bash
sha256sum -c SHA256SUMS
python -m pip install -r requirements.txt
python -B r05/preparar.py WIDEsystem-5.7.4-build-97539.zip core
DLL="$(find core -iname 'ScanTrustWorker.dll' -print -quit)"
KIT="r05/entradas/CAMP_HD_Ultra_Full_Calibration_R04B.zip"
python -B executar.py "$DLL" ensaio_novo
```

A pasta de saída deve ser nova. O script interrompe a reprodução se as verificações do cenário nominal ou os controles negativos divergirem. Ele inclui casos de falha deliberada. O teste de sinal histórico com os arquivos .con é opcional e exige os dois originais privados. O pacote contém apenas seus resultados resumidos. O arquivo cor/encadeado.json produzido na saída corresponde a cor/calibracao.json neste pacote. A leitura de perfil em separado utiliza os campos R05 arquivados para conferência independente. A execução encadeada volta ao PDF e transfere a matriz capturada na primeira passagem para a segunda.
