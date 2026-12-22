# R04B · Testes adicionais da folha Full Calibration R04

**O PDF de impressão continua sendo a R04.** Este complemento reúne novas ferramentas e simulações. Os testes digitais não substituem a prova no papel ou a aceitação pelo WIDEsystem. A calibração de um scanner não foi modificada.

[Relatório e ficha de campo](CAMP_HD_Ultra_Ensaios_R04B.pdf) · [Folha no tamanho final](../CAMP_HD_Ultra_Full_Calibration_R04.pdf) · [Opção para bobina de 24 polegadas](../inspecao/CAMP_HD_Ultra_Plotter_24_R04.pdf) · [Prova A4](../testes/CAMP_HD_Ultra_Prova_Grafica_A4_R04.pdf)

## Sequência para a gráfica

1. Faça a prova A4 com o processo final. Na peça grande escolha apenas um PDF, em uma única folha a 100%. Preserve Lab até a conversão de saída. O formato final é 1.105 × 593 mm.
2. Na versão de bobina, antes de refilar, abra a [calculadora de escala e esquadro](geometria/CAMP_HD_Ultra_Medicao_R04B.html). As diagonais podem revelar uma deformação que não aparece nos comprimentos das quatro réguas. [Método e mapa](geometria/README.md).
3. Fotografe o marcador e use o [leitor de riscos e manchas](leitor/CAMP_HD_Ultra_Leitor_R04B.html). O aplicativo encontrou os 1.440 riscos simulados. Todas as 120 manchas de 0,15 mm e 20 das 120 de 0,30 mm escaparam da localização. Examine o papel com lupa. [Condições e limites](leitor/README.md).
4. Confira a régua interna e a trama nas duas pontas e no centro. [65.856 simulações de leitura](trama/README.md) mostram por que o contraste importa além da contagem.
5. Ajuste as leituras de cor às áreas úteis do impresso. Abertura efetiva de 4 mm deixa 1 mm de margem mínima no desenho centrado a 100%. [Ensaio de abertura](cor/README.md) · [Centros úteis em mm](cor/posicoes_uteis.csv).
6. Sem validar o papel, as cores e a recuperação da calibração anterior, restrinja o teste a digitalizações de controle. A reconstrução é experimental. Não foi executado o assistente de calibração no HD Ultra da CAMP.

As duas ferramentas HTML funcionam localmente após baixar e abrir no navegador com JavaScript. A visualização de código no repositório não as executa. Os scripts, parâmetros, arquivos de resultado e instruções de reprodução ficam nas respectivas pastas. O [manifesto deste complemento](SHA256SUMS) abrange o diretório estresse. O [manifesto original](../SHA256SUMS) abrange a edição R04 anterior ao complemento.
