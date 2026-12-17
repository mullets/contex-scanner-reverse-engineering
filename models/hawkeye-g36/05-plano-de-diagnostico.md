# 05 – Plano de diagnóstico do Hawk-Eye G36

Ordem do mais barato e seguro para o mais caro. **Nada disto foi feito ainda no G36** (ver `registro-de-testes.md`). Antes de propor um passo de novo, conferir o registro.

Regras que valem aqui (as mesmas do 815mfp):
- Dupla cópia antes de qualquer gravação, apagamento ou calibração.
- Não mexer na chave Scanner ID do painel.
- Não mexer em placa com o scanner ligado na tomada, salvo medição planejada.
- LMF: TP5–TP7 (±200 V), J1, J7 e área hachurada na tensão da rede. SMPS: CON1 na rede.

## Passo 0 – Fotografar (custo zero)

- Etiqueta do scanner (modelo, data; série fica fora do git).
- Etiqueta da **SMPS tipo 2** e o borne **TB2**.
- O **chicote LMF ↔ SUF ↔ IMG** nas três pontas; procurar "6833A106" impresso no cabo ou na etiqueta.
- Marcações das placas (SUFBdd, LMFAdd, CBMAdd, IMGAdd).
- A chave DIP da CRB (só fotografar, não mudar).

## Passo 1 – Qual conector "conserta"?

- Anotar **exatamente** qual conector o Rafael reencaixa para o scanner ligar: cabo da tomada, TB2, entrada da SUF, chicote da LMF.
- Se for o chicote LMF–SUF–IMG → forte indício do cabo 6833A106 ou dos conectores dele.
- Se for o TB2 ou a entrada da SUF → aponta para o reset da SUF ou a ordem 3,3 V × 5,3 V (relatório 49).

## Passo 2 – Observar uma partida ruim (sem ferramenta)

- LED Power: **vermelho** = desligado por software → segurar a tecla Power ou inserir papel antes de reencaixar qualquer coisa; desativar timer e tempo ocioso no WIDEsystem. **Apagado** = falha real. **Todos acesos parados** = travou no Init. Três piscando = modo boot.
- O **ventilador gira?** (dica do Graham).
- A lâmpada acende?

## Passo 3 – Inspecionar e limpar o chicote LMF–SUF–IMG

- Com tudo desligado e fora da tomada: soltar, olhar pinos (escuros, oxidados, frouxos), trava, fios partidos perto do conector, isolação derretida.
- Limpar contato com álcool isopropílico, reencaixar firme.
- Se houver dano visível: pedir o cabo ao Graham (Reprotec) ou refazer com conector igual (identificar a família pela foto).

## Passo 4 – Medir tensões (multímetro)

Em uma partida boa **e** em uma ruim:
- TB2: 5,3 / 12,5 / 24 V.
- LMF TP8 (3,3 V).
- SUF: "+3", "+5", 5V_CAM, 12V_CAM, APEX_SUP.
- **Queda de tensão em cada conector de alimentação** (mV entre os dois lados do conector, com o scanner ligado e carregado). Mais de ~100 mV num pino de 3,3 V ou 5,3 V = mau contato.

## Passo 5 – USB num PC com Linux (sem driver)

- `lsusb`: nada / 0CEF:0000 (boot) / 0CEF:0050 ou 0051 (bom). Separa "controladora não sobe" de "firmware parado" e de "scanner bom".

## Passo 6 – SCANdump e erro de câmera

- XP 32 bits + WIDEsystem 3.6.3 por USB. Fazer o SCANdump (2 cópias) antes de qualquer outra coisa.
- Anotar o código exato do erro de câmera e o padrão de LED (Wait 1× = perfil de luz; Ready 2× = placa CBM).
- Antes de concluir "câmera ruim": limpar vidro e fundo, deixar 1 h ligado, conferir se a lâmpada acende por inteiro, conferir as tensões da CBM (D3, D4, C301, D308).

## Passo 7 – Osciloscópio na partida a frio

- Canal 1 no "+3" (LMF TP8 ou SUF "+3"), canal 2 no 5V_CAM ou "+5". Comparar partida boa × ruim: ordem trocada, subida lenta, fonte reiniciando.

## Passo 8 – Trocar a fonte por fontes de bancada

- Com tudo desligado, soltar o TB2 e alimentar 5,3 / 12 / 24 V de fontes com limite de corrente e GND comum (o 3,3 V continua vindo da LMF).
- Se passar a partir sempre → SMPS. Se não → LMF (3,3 V, F1) ou reset da SUF.
- A ATX dá 5,0 V, abaixo dos 5,1 V mínimos na câmera: serve para o teste de partida, pode dar erro de câmera.

## Passo 9 – Calibração

- Só com o scanner partindo sempre e sem erro de placa. Folha 6799D171 + arquivo .it8 (ver 03-calibracao.md).
