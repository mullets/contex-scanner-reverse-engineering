# Hawk-Eye G36 — Full Calibration R12 LAB (23/12/2026)

**Protótipo experimental 6799D171.** R12 corrige as três falhas de contraste R11 sem alterar a rotina original Scanner Maintenance 3185. Dimensão 1066,8 × 600 mm (altura assumida), campo nominal 914,4 mm, seta de entrada; prova de impressão em escala 100%. Não usar para gravação de parâmetros ou como referência de cor certificada.

[PDF R12](CAMP_Hawk_G36_Full_Calibration_R12.pdf) | [Prévia](CAMP_Hawk_G36_Full_Calibration_R12_Preview.png) | [R11 anterior](../R11/) | [Teste 9 dedicado](../../R08/)

## Causa e correção

O marcador 60 × 30 mm R11 vinha do alvo R19 HP: 206 módulos escuros, 800 posições de 1,5 mm. Em renderização de 200 dpi os módulos escuros tinham DN32 e a junção entre as duas linhas das barras horizontais apresentava DN84. A rotina 0x422d00 calcula o limiar de identificação como metade da média da janela. A busca de barras em 0x4258e2/0x425915 usa detecção de transição 0x42c720 e compara espessura com 20 pixels a 200 dpi (0x425939).

Em uma variante intermediária, os 206 módulos foram redesenhados em DeviceGray 0. As falhas 50–205 e 60–192 desapareceram, mas a separação entre dois retângulos introduzia uma linha antialias DN60. Sob contraste 70–180, essa linha chega aproximadamente a DN96, maior que limiar 89. A rotina mede 10,9467 pixels antes de encontrar essa falsa transição e rejeita a barra.

A R12 une cada barra de duas linhas em um único retângulo contínuo de 60 × 3 mm, sem mudança de dimensão, posição ou código. DN da junção fica 0. Na mesma aquisição degradada a espessura medida passa a 22,5038 px, maior que 20, e a decodificação original tem sucesso. Nenhuma alteração no binário, limiar ou dados de cor. Ensaios de translação ou espessamento externo não foram adotados.

## Resultados nativos com entradas digitais

| Contraste 8 bits (preto–branco) | R11 | Preto pleno, barras separadas | R12 |
|---|---|---|---|
| 0–255 | Aceita | Aceita | Aceita |
| 40–220 | Aceita | Aceita | Aceita |
| 50–205 | Falha | Aceita | Aceita |
| 60–192 | Falha | Aceita | Aceita |
| 70–180 | Falha | Falha | Aceita |

- Bateria histórica adicional R10 (marker_suite.py): 29 cenários com alturas 1600/2600/3200 px, deslocamentos ±80 px, desfoque, ruído, inclinação e contraste. R12 25/25 positivos, 4/4 negativos, zero divergências; veja marker_suite_r12.json.
- Regressão original: 21 cenários em R12, 19/19 positivos e 2/2 negativos rejeitados tanto no marcador quanto no IT8. Escala ±0,1% em X/Y, ±1% XY, deslocamentos laterais ±5/±10 mm e avanço ±10/+25 mm; contraste 20–235 até 70–180. Perturbações testadas isoladamente. Não é garantia de qualquer combinação, impressora, mídia ou iluminação.
- 7 resoluções de raster (100–1200 dpi), 800 bits cada, 0 divergências; 18 perturbações ROI conhecidas, 0 divergências. Códigos e 206 módulos preservados.
- 288/288 campos RGB idênticos na aquisição nativa R11/R12; matriz/Delta E R11 continua aplicável às mesmas entradas digitais, não representa calibração física nova.
- Oito perfis de faixas/régua/padrões ópticos têm raster idêntico a 1200 dpi; R08 dedicada continua necessária para Teste 9.
- Sem hardware, firmware, gravação ou medição física; não demonstrada calibração completa.

## Reprodução

Python: numpy, scipy, PyMuPDF, reportlab, pefile, unicorn. Original SM3185 SHA-256 aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc, extração em R09. Use os mesmos HP R24 e HP R19 da R11 (hashes verificados pelo gerador). Variáveis R11, R12, SM, HP e MARKER indicam os caminhos reais dos arquivos.

```sh
python build.py "$HP" "$MARKER"
python contrast_trace.py "$SM" "$R11" "$R12" "$HP" "$MARKER" contrast_trace.json
python ../R10/marker_suite.py "$SM" "$R12" marker_suite_r12.json
python ../R11/print_stress.py "$SM" "$R12" print_stress_r12.json
python compare_it8.py "$SM" "$R11" "$R12" it8_equivalence.json
python ../R11/optics_equivalence.py "$R11" "$R12" optics_equivalence.json
```

PDF SHA-256: d73fc424e2027d3e493b96d89ca40fc6363c6fe05f30e6a2df354464a551e996.

Em impressão de prova, não usar modo econômico, redimensionamento ou transformação de cor que clareie o marcador. Verificar dimensões e níveis reais antes de usar. Os patches de cor exigem medição de lote.

## Assistente original: nova tentativa

Veja [WIZARD.md](WIZARD.md). O handler original OnNext 0x44e9e0 foi chamado em 29 sondagens independentes. O caso folha ausente retornou normalmente com mensagem OEM; o nominal atingiu transporte e scanInquiryPage com handle não inicializado. As restantes foram interrompidas em dependências não emuladas. O replay CAMP em sequência executou identificação, aquisição de 288 RGB, transporte simulado, modelo de sinal e cálculo/reverificação digital das matrizes, mas encerrou bloqueado para gravação. Não houve execução integral do Windows/MFC nem aprovação física.
