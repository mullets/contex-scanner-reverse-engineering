# Contex HD Ultra i3650s · Full Calibration R08

**[Imprimir uma cópia deste PDF em escala de 100%](CAMP_HD_Ultra_Full_Calibration_R08.pdf?raw=true)**

![Seta de centralização na borda de entrada](CAMP_HD_Ultra_Folha_R08.png)

Formato final de 1.105 × 593 mm em peça única. A seta preta aponta para a borda de entrada e fica no eixo de 552,5 mm. A ponta termina a 3 mm do corte. Preservar margem de impressão em mídia maior e refilar, sem ampliar ou reduzir. Se necessário, girar a página 90° no programa de impressão, mantendo a escala nos dois eixos. A prova A4 da R07 continua disponível para testar tinta e papel. Só a folha integral deve entrar no assistente.

O [manual do HD Ultra, páginas 44 e 45](https://contex.com/wp-content/uploads/2018/06/UG_HD_Ultra-2.pdf#page=45) descreve uma folha para o ciclo completo. O procedimento inclui alinhamento, branco e preto e cor. Com a face impressa para cima, alinhar a seta central à do scanner e seguir o assistente. A mesma folha é relida durante o ciclo. Se o assistente na máquina indicar outra orientação, esclarecer a divergência antes de alimentar.

## O que foi conferido

A R08 acrescenta uma seta vetorial de 22 × 19 mm e muda a revisão no título. A seta é uma indicação de posicionamento da CAMP. O PDF tem uma página. Os desenhos técnicos da R07 foram preservados. A [conferência digital](conferencia.json) compara o fluxo vetorial e o conteúdo da página entre 25 e 593 mm, rasterizado em cinza a 600 ppi. A rotina de leitura do marcador da DLL x86 emulada voltou a identificar os 800 módulos sem erros e a referência R220702.it8. Os [ensaios da R08](ensaios/) repetiram os dez cenários da calibração básica e os 45 casos principais de cor da R07. O alinhamento preservou quatro emendas nas 475 leituras com desalinhamento inicial. Na série ampliada de cor, 93 de 125 casos chegaram ao fim. [Relatório de testes](ensaios/CAMP_HD_Ultra_Testes_R08.pdf). A resposta da impressão e o funcionamento no aparelho permanecem pendentes.

[Escolha de papel e impressão](../R07/IMPRESSAO.md) · [Análise da P8000](../R07/p8000/) · [Centros dos campos em mm](../R07/medicao/centros.csv)

## Reprodução

Executar nesta pasta com as dependências em ../R07/r06/requirements.txt. O primeiro comando confere o PDF fornecido. O segundo regenera os arquivos em uma pasta nova. Para repetir a leitura do código, acrescentar a opção --dll com o caminho da ScanTrustWorker.dll x86 indicada na R07. Uma nova gravação do PDF pode alterar o identificador interno do documento.

```sh
python -B seta.py
python -B seta.py --gerar nova_prova
```
