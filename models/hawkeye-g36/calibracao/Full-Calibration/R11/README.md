# Hawk-Eye G36 — Full Calibration R11 LAB (23/12/2026)

**Protótipo experimental da 6799D171, não certificado.** A R11 é a revisão indicada para os ensaios digitais de Full Calibration; não usar para gravar calibração no scanner. Folha vetorial 1066,8 × 600 mm, altura assumida, campo nominal 914,4 mm, seta central, impressão de prova somente a 100%. Não substitui R08/Teste 9.

[PDF R11](CAMP_Hawk_G36_Full_Calibration_R11.pdf) | [Prévia](CAMP_Hawk_G36_Full_Calibration_R11_Preview.png) | [R10 anterior](../R10/) | [Teste 9 dedicado](../../R08/)

## Correção R10 → R11

O teste de deslocamento lateral de -10 mm expôs falha do localizador IT8. O alvo moveu-se de X=93 a 99 mm e sua largura passou de 186 a 180 mm (extremo direito mantido em 279 mm, altura 112,64 mm). Os 288 valores RGB extraídos pela rotina original continuam idênticos. Faixas, marcador, régua e padrões inferiores preservados. Não se alterou o marcador com base em hipótese de ganho fotométrico.

## Matriz de ensaios

| Ensaio | Método | Resultado |
|---|---|---|
| Geometria e identificação | Raster + detector x86 SM3185 | 7 resoluções ×800 módulos sem erro; 18 perturbações da ROI sem divergência. |
| Deslocamento, escala, contraste | Detector e IT8 nativos, 21 cenários por revisão | R11 IT8 19/19 positivos, marcador 16/19; branco e invertido rejeitados por ambos; marcador falha nos três contrastes comprimidos 50–205, 60–192, 70–180 DN. R10 IT8 falhava a -10 mm. |
| Identificar e extrair IT8 | Original x86, 200 dpi | 288/288 RGB idênticos R10/R11 na janela nativa; orientação via GS é controle independente, não garantia OEM. |
| Alimentar, prontidão, ler estado, enviar níveis, scan e remover | Wrappers originais x86, ctx_ldr simulado | Quatro cenários: nominal, sem papel, indisponível e falha de câmera; chamadas e retornos registrados. Payload de 6 bytes apenas capturado, nunca gravado. |
| Basic calibration / branco, preto, ganho, offset, pixel | Modelo independente de sensor, não código firmware | Oito cenários: nominal e desequilíbrio de canais corrigível passaram; seis problemas sinalizados (offset, ganho, pixels mortos, saturação, deriva, inversão). |
| Gray test | Três níveis da folha e modelo independente | Incluído nos oito cenários; firmware e Gray Test OEM completos não executados. |
| Stitching / registro | Modelo independente de duas câmeras hipotéticas, 5 deslocamentos | 5/5 recuperados em modelo ideal sem ruído; nenhuma confirmação de topologia. |
| Régua dimensional | Centro de linha original Cam_Ajst.dll e medição digital independente | 914,4 mm X; 99,99947 mm Y (nominal 100); não é medida física. |
| Teste 9 MTF | Cam_Ajst.dll original SCANtest 7.9.3, 16 chamadas | G02 dedicado aceito nas duas configurações simuladas; todos os 14 perfis Full Calibration rejeitados. R10 e R11 têm raster de todas as 8 linhas relevantes rigorosamente idêntico a 1200 dpi. Não usar esta folha no Teste 9. |
| Cálculo sRGB/NTSC | Rotinas originais x86, 16 execuções | 14 ajustes terminam; 2 controles planos alcançam caminho singular; depois emulação para em ostream não implementado. |
| Delta E | Original x86 + cálculo independente | Média Delta E76 concordante, 108 amostras selecionadas de 288. |
| Verificação sRGB/NTSC | Comparações originais x87 | 10/10 ramos esperados com limiar injetado: até limite sem aviso, acima com aviso. Limiar físico/OEM não recuperado. |
| Sequência de assistentes | Dispatcher nativo de nomes | 51 estados nomeados (0–50), 51 desconhecido; não executa os corpos de cada Next, MFC nem fluxo completo de firmware. |
| Check Calibration, ACS, PC Basic OEM | Estados identificados; ensaios parciais acima | Pendente execução integral, aquisição real, parâmetros e limites originais. |
| DONE / gravação / restauração / apagar PMB | Não executado | Nenhum parâmetro, firmware ou PMB foi alterado. |

### Cor: valores reais do código, entrada simulada

SM3185: construtor 0x41e9e0, extração de registros 0x41e210, Delta E 0x41eb10, cálculo matricial 0x41f100. Modo 0 NTSC, 1 sRGB. 288 registros com referências do arquivo IT8DATA.it8; seleção nativa de 108 amostras (sem GS, colunas 1–12, exclui múltiplos de quatro). CRT, alocação, logs e _CIpow modelados no emulador; código original intacto. A segunda aquisição é simulada por matriz 3×3, aplicada por linhas aos pixels e limitada a 0–255. Não representa medição de um impresso.

| Entrada hipotética | NTSC antes → depois | sRGB antes → depois |
|---|---:|---:|
| DN digital direto | 21,376 → 20,099 | 20,163 → 19,751 |
| Sensor linear escalado 255 | 6,914 → 4,224 | 4,366 → 4,368 |
| Sensor linear escalado 214 | 8,580 → 7,762 | 7,902 → 7,903 |
| Gamma 1,6 | 7,763 → 5,672 | 6,053 → 5,623 |
| Offset/mistura de canais | 8,885 → 8,536 | 10,372 → 8,682 |
| Outro lote | 9,664 → 8,311 | 8,603 → 8,437 |
| Espelhado | 49,186 → 36,394 | 43,912 → 36,430 |
| Plano | 34,921 → singular | 34,921 → singular |

Esses valores não satisfazem por si qualquer tolerância OEM. A entrada espelhada pode ser localizada mas a cor fica muito errada. A amostragem digital não mede refletância, gamut, tinta, iluminação, envelhecimento ou lote físico.

## Evidência e reprodução

Dependências Python: numpy, scipy, PyMuPDF, reportlab, pefile, unicorn. Extraia SM.exe e os dois IT8 do instalador pelo procedimento R09. SHA-256:
- SM.exe: aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc
- IT8DATA.it8: d0ba3a13845e3bc9d638622a388d4320ebedabb4c7e2f4ad305a531f401b2c5e
- C90701xx.it8: 970e2584f517d341e5e9d608bf1b57a34779a83031f857ebe69e2617ee6ee79f
- Cam_Ajst.dll (do SCANtest793-33937.exe, CAB externo a partir de 296392 e CAB interno InstallShield): e54ac7e2a7a2ea210ed997ef9e95662716408eb4d70dc6c19f93928751ef4744
- G02: LAB_G02_N7500.con (R08), SHA-256 ee3a52223b7e27ed6c5714b68984a87e7e2ae150de70cbb60c5ccf44c8a6a8a0

No diretório R11, use os caminhos reais dos arquivos extraídos (SM, REF, ALT, DLL, CON, R10 e R11). Comandos:
```sh
python build.py HP_R24.pdf HP_R19.pdf
python print_stress.py "$SM" "$R11" print_stress_r11.json
python final_color.py "$SM" "$R10" "$R11" final_color.json
python native_color.py "$SM" "$REF" final_color.json native_color_r11.json
python color_suite.py "$SM" "$REF" "$ALT" final_color.json color_suite_r11.json
python verify_native.py "$SM" verify_native.json
python transport_native.py "$SM" transport_native.json
python wizard_states.py "$SM" wizard_states.json
python sensor_model.py "$R11" sensor_model.json
PYTHONPATH=../../R08/source python optics.py "$DLL" "$R10" "$CON" optics.json
python optics_equivalence.py "$R10" "$R11" optics_equivalence.json
```
As rotinas de transporte usam respostas sintéticas, geração 6 e HC68A injetados; nenhuma comunicação USB real. O caminho de erro singular para após a chamada de log C++ não emulada; as etapas destrutivas 40–49 só tiveram seus nomes identificados. Nenhuma evidência de execução integral do wizard MFC, firmware ou teste físico.

PDF SHA-256: 469dfb7e9129122b6117ea84ba6eb525c46f06eae9577f6fe95c9535e0ee4913.

## Pendências de bancada

Reparar alimentação e câmera, confirmar topologia, guardar backup restaurável, obter referência física IT8 medida por lote, conferir dimensões e contraste, capturar imagens e transações reais em leitura, executar assistentes completos e confirmar limites OEM antes de qualquer gravação. Não iniciar calibração de produção com a folha LAB.
