# 16 – Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A)

Pesquisa da noite de 5→6/dez/2026. Só leitura. Nada foi instalado, comprado ou enviado.

## Resumo

1. O Hawk G36 usa a **mesma plataforma de software** do 815mfp: o firmware 6G_1094 do 815mfp já traz "HC68A" e "HAWKEYE" na tabela de modelos. As ferramentas, os códigos de erro e os LEDs são os mesmos. As placas são outras: SUF, IMG, CBM, LMF e uma "SMPS tipo 2".
2. A fonte do Hawk **não é uma PPQ-1003D**. Ela só tem três saídas (5,3 / 12,5 / 24 V) num borne TB2. O 3,3 V vem da placa LMF (lâmpada e motor). O fabricante não aparece em nenhuma fonte pública. É preciso fotografar a etiqueta.
3. O Hawk tem **USB 2.0 além do FireWire**, então dá para fugir do problema do Código 10.
4. Erro de câmera: o Hawk tem **uma câmera só (A)**. Se o SCANdump dele mostrar 30-141 (câmera B), é o mesmo artefato de programa visto no 815mfp, e não um defeito.
5. Folha de calibração: Contex **6799D171** ("SM Calibration Sheet 42"). Ela vem com um arquivo de referência IT8. Não serve para o HD Ultra.

---

## Achados

### 1. Identidade, suporte e software

- **FATO**: a página da Contex lista "Hawk-Eye G36 / Vidar Nova 36e (HC68A)". Na mesma página estão o Cx 36 / Nova XP36 (HA68A) e o Mx 36 / Nova MP36 (HB68A). Os três estão "descontinuados e sem suporte". https://contex.com/support/hawkeye/
- **FATO** (mesma página): os downloads oferecidos são:
  - firmware **Version 79 Build 1345** (jun/2008);
  - Scanner Maintenance **2.1 build 3185** (out/2005);
  - WIDEsystem **3.6.3 build 26795** (jan/2009);
  - guia do usuário de fev/2006.

  Sistemas suportados: Windows só de 32 bits (2000, XP, Server 2003, Vista). No Mac, só PowerPC (10.2.8 a 10.4) e só por FireWire.
- **FATO**: o link do firmware fica numa pasta chamada "HD Ultra" no servidor da Contex. O PDF de instalação que acompanha é genérico: o exemplo é um XD2490. Ele diz que o firmware se instala por USB, FireWire ou SCSI, nunca pela rede. https://contex.com/wp-content/uploads/2018/06/G600-Installation-Instructions.pdf
- **NÃO VERIFICADO**: o que tem dentro do zip do firmware 79. O proxy desta máquina bloqueou o download.
- **FATO**: a Contex UK põe o Hawk-Eye G36 (HC68A) na lista de "não compatíveis com Windows 11", junto com o WIDEsystem 5.7.3 e anteriores. https://contexscanners.co.uk/prepare-your-contex-scanner-for-windows-11/
- **FATO**: as notas do WIDEsystem 3.6.3 dizem que o SCANdump grava o conteúdo da memória não volátil do scanner num arquivo na pasta TEMP. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.6.3%20Build%2026795.pdf
- **FATO** (análise local, só leitura): os dois pacotes de firmware seguem o mesmo padrão de nome.
  - O firmware do 815mfp (`fw60060-1094`, Version 60 Build 1094) tem uma tabela de modelos com "HC68A", "HC68A+", "HAWKEYE Cx 36" e "HAWKEYE Mx 36". Também tem a string "Hawkeye 1 line compensation".
  - O pacote do Hawk se chama `fw60079-1345`.
  - O pacote 1094 só traz arquivos de FPGA para as placas SUCA e SUEA. Não há nenhum para a SUF.
- **DEDUÇÃO**: o Hawk roda a mesma família de firmware de 6ª geração do 815mfp, numa versão mais nova (79 contra 60). **Não** use o pacote do 815mfp no Hawk.
- **FATO** (local): o instalador SM 2.1-3185, o mesmo build que a página do Hawk oferece, traz perfis ICC para as câmeras CBCA, CBEA, CBFA, CBIA e CBKA. **Não tem perfil para a CBMA**, que é a câmera do G36.
- **DEDUÇÃO**: o SM 2.1 pode ser anterior ao G36. O passo a passo da AKAD mostra telas do SM **2.3.2**.
- **FATO**: o SM 2.4.2 roda do XP ao Windows 7 (32 e 64 bits). A versão 2.1.2 corrigiu o caso "scanner não detectado depois de Erase Parameter Block". https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScanMaint%20Release%20Notes/Version%202.4.2%20Build%2044461.pdf
- **NÃO VERIFICADO**: se o SM 2.4.2 aceita o HC68A.

### 2. Placas e fonte (guia técnico Contex FSH/TSG/001, rev. 1.0, 10/07/2006, cobre HA68A, HB68A e HC68A)

Fonte: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm (lido na página, sem baixar). Documento da Contex: resuma, não copie o PDF para o repositório.

- **FATO**: placas do HC68A:

| Placa | Função | Marcação |
|---|---|---|
| SMPS tipo 2 | Fonte (só no HC68A) | sem código no guia |
| LMF | Driver da lâmpada e do motor; fornece o 3,3 V | LMFAdd |
| CBM | Placa da câmera (CCD) | CBMAdd |
| SUF | Controladora (flash com todos os parâmetros) | SUFBdd |
| IMG | Interface IEEE 1394 + USB 2.0 | IMGAdd |
| SKD | Painel | – |
| CRB | Leitor de smart card e chave DIP | CRBCdd |

- **FATO** (SMPS tipo 2, borne TB2):
  - pinos 1 e 2: +5,3 V (+0/−0,1);
  - pinos 3 a 6: GND;
  - pino 7: +12,5 V ±0,5;
  - pino 8: +24 V ±1.

  O trimpot VR1 ajusta o 5,3 V. A regra é: no máximo 5,3 V na fonte e no mínimo 5,1 V na placa da câmera. A fonte não tem fusível trocável. O CON1 está na tensão da rede.
- **FATO**: o guia diz que o 3,3 V vem da LMF, passando pela SUF. O 5,3 V e o 12 V vêm da SMPS, também pela SUF.
- **DEDUÇÃO**: a SMPS do Hawk não é uma PPQ-1003D. A PPQ tem saída de 3,3 V e conector de outro tipo. O fabricante e o modelo **não aparecem** no guia nem em lojas ou fóruns encontrados.
- **FATO** (LMF):
  - pontos de teste: TP8 3,3 V; TP9 5,3 V; TP10 12 V; TP18 24 V; TP16 5,0 V; TP15 12 V; GND em TP4/12/13/17;
  - TP5–TP7 = ±200 V da lâmpada (**perigo**);
  - J1, J7 e a área hachurada estão na tensão da rede;
  - fusível F1 T2,0 AH/250 V;
  - jumper JP1 aberto (fechado, a lâmpada fica sempre acesa).
- **DEDUÇÃO fraca**: um anúncio do eBay chama a LMFA de "Power Supply Board ... Kohsel Transformer". Isso sugere que a LMF tem estágio próprio ligado à rede para gerar o 3,3 V. https://www.ebay.com/b/Contex-Scanner-Parts/170601/bn_7116594424
- **FATO** (pontos de teste da SUF):
  - 12V_CAM: 12 V (+1/−0);
  - 5V_CAM: 5,3 V (+0/−0,2);
  - "+3": 3,3 V ±0,1;
  - "+5": 5,1 V;
  - APEX_SUP: 1,8 V;
  - APEX_PLL: 1,8 V.

  Os nomes são os mesmos da SUCF01 do 815mfp. Os três LEDs da SUF servem só para depuração.
- **FATO** (CBM):
  - D3 lado de baixo: 5,3 V;
  - D3 lado de cima: 5,0 V;
  - D4 lado de baixo: 12 V;
  - C301: 3,3 V;
  - D308: 1,8 V.

  O ganho e o offset são ajustados pelo Scanner Maintenance.
- **FATO**: o Hawk tem **uma câmera só**, com um CCD quadrilinear (RGB + P&B). O guia só fala em "Camera A". https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- **FATO** (chave DIP da CRB):
  - padrão: 1 ON, 2 OFF, 3 ON, 4 ON, 5 a 8 OFF;
  - SW7 = forçar o modo boot;
  - SW8 = teste de fábrica;
  - a chave só é lida quando o scanner liga.

  É o mesmo esquema da chave do 815mfp.
- **FATO**: a chave "Scanner ID" do painel fica gravada na flash. Se ela mudar, o scanner apaga stitching e calibração. **Não mexer.**
- **FATO** (autoteste, na ordem):
  1. confere o Scanner ID e o smart card;
  2. testa as placas LMx, SUx, CBx e IMx;
  3. posiciona o original;
  4. aquece por cerca de 3 min (Forward + Reverse pula essa etapa);
  5. corrige o perfil de luz.
- **FATO** (códigos no painel, todos com o Diagnostic piscando):

| LED que pisca | Erro |
|---|---|
| Wait 1x | Correção da câmera A falhou |
| Ready 1x | SUx |
| Ready 2x | CBx (câmera) |
| Ready 3x | Scanner ID inválido |
| Ready 4x | IMx |
| Ready 5x | Smart card inválido |
| Os três juntos | Modo boot |

- **FATO** (guia, "o scanner não liga"):
  1. conferir as ligações da fonte;
  2. conferir se todos os conectores estão encaixados;
  3. medir a SMPS;
  4. medir as tensões nas placas LMF, CBx, IMx e SUx.
- **FATO** (códigos de erro):
  - **30-140 / 30-240** (perfil de luz, canais de cor / P&B): vidro ou fundo branco sujo, posição vertical, lâmpada apagada, calibração básica corrompida, CBx com defeito;
  - **40-xxx**: placa da câmera; ver se a lâmpada acende, se os cabos estão encaixados e não trocados, e as tensões;
  - **50-xxx**: SUx;
  - **60-xxx**: IMx;
  - **20221**: comunicação SUx–LMF; ver o cabo plano.

### 3. Interface e energia

- **FATO**: o Hawk tem FireWire e USB 2.0, com drivers STI/WIA/TWAIN. Consome 180 W em 110/220/240 V. https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- O guia técnico chama a IMG de "IEEE 1394 and USB2.0" e manda testar uma porta de cada vez.
- **FATO** (guia do operador de 2006): a Contex mandava uma placa FireWire junto com o scanner. Nos 36" HA/HB, os conectores (USB, AUX, 2× FireWire) ficam atrás da tampa lateral direita. https://contex.com/wp-content/uploads/2018/06/OPguideWFS_combined_vers003_feb2006.pdf
- **DEDUÇÃO**: o HC68A deve ser igual nesse ponto. A versão do guia que foi lida não lista o HC68A na tabela de modelos.
- **FATO** (mesmo guia): esses scanners ligam de dois jeitos.
  - **Hard power**: chave de tomada atrás. Só nesse caso o scanner roda a sequência Init completa.
  - **Soft power**: tecla Power do painel, segurando. LED vermelho quer dizer desligado por software.
  - Desligado por software, o scanner acorda pela tecla ou quando se insere papel.
  - O timer e o tempo ocioso do WIDEsystem ligam e desligam o scanner sozinhos.
- **FATO** (local): o firmware 6G do 815mfp tem um gerenciador de energia com timer e partida manual ou pela tecla. As strings são "ppw ... Power Up", "KBD power up" e "SoftPower system".

### 4. Calibração

- **FATO** (procedimento da AKAD para Hawk G36, Chameleon G600 e Cougar G600):
  1. Instale o Scanner Maintenance (a tela mostra a versão 2.3.2).
  2. Deixe o scanner ligado **mais de 1 hora** antes.
  3. Rode o assistente. Ele faz alinhamento e costura das câmeras, calibração básica, cinza e cor (sRGB).
  4. Insira a folha com a face impressa para baixo, com a seta central no zero da régua.
  5. Espere até 1 hora (só a calibração básica leva até 30 min). A folha vai e volta várias vezes.
  6. No fim aparece a tela de resultado.

  https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
- **FATO** (guia técnico): limpe o vidro, o fundo branco e os espelhos antes do SM.
- **FATO** (guia técnico): a "SM Calibration Sheet, 42"" tem áreas branca, preta e cinza e um alvo AGFA IT8. Ela traz o nome de um arquivo de referência `.it8`.
- **FATO** (notas do SM): o programa precisa do arquivo de referência IT8. Se ele faltar, o programa pede para procurar com o botão "Browse".
- **DEDUÇÃO**: uma folha usada sem o arquivo dela pode não servir.
- **FATO**: o número da folha é **6799D171**, "SM Calibration Sheet, 42", packed".
  - A Hess lista essa folha para Hawkeye G36 / Nova 36 e para G600 e HD3630/3650/4230/4250. https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html
  - O cadastro militar NSN 7050-01-558-4539 liga a peça Contex 6799D171 ao Hawk-Eye G36. https://www.wbparts.com/rfq/7050-01-558-4539.html
  - A Contexparts põe a 6799D171 na lista de descontinuados. https://www.contexparts.com/discontinued-model/
  - Preços nos EUA, só como referência: US$ 298 na Hess e US$ 425 na Amazon (https://www.amazon.com/Contex-SM-Calibration-Sheet-Packed/dp/B00UZOA18M).
- **FATO**: o HD Ultra usa outra folha, vendida como "HD Ultra only". A 6799D171 **não resolve** o i3650.
- **FATO**: o ajuste mecânico da câmera precisa de dois alvos: Optical Adjustment Pattern 6879A107 e Focus Pattern 6779D216. Só é necessário se alguém mexer na câmera.

### 5. Peças (referência)

- **FATO**: a LMFA (6834A001R01) serve em Hawkeye G36, nos G600, no Chroma/Crystal XL 42 e nos HD3630, 3650, 4230, 4250 e 5450 (Hess). Os doadores possíveis são, portanto, muitos.
- **FATO** (Contexparts, todas descontinuadas):
  - CBMA 6749D001R01 e CBMB 6749D002R01;
  - SUFB 6748D002RA1;
  - IMGA 6841A001R01.
- **FATO** (Hess, peças só do Hawk G36 / Nova 36): cartucho de lâmpada LCAA 6840A001R01 e vidro 6873A107R01.

### 6. Problemas conhecidos

- **FATO**: não achei **nenhum** relato público, em fórum ou vídeo, de Hawk-Eye G36 ou Nova 36e com falha de partida ou erro de câmera. Busquei por HC68A, Nova 36e e Hawk-Eye, além do Copytechnet. O que existe é o guia técnico acima e um anúncio japonês de sucata, já citado no repositório.

---

## O que é comum entre o Hawk e o 815mfp

| Item | 815mfp (GB67M) | Hawk G36 (HC68A) | Comum? |
|---|---|---|---|
| Firmware | 6G, v60 b1094 | 6G, v79 b1345 (a tabela do 1094 já tem HC68A) | **Sim**, a família |
| Ferramentas e erros | SCANtest, SM, WIDEsystem, SCANdump, LEDs Diag/Wait/Ready | Iguais | **Sim** |
| Controladora | SUCF01 (APEX, 5V_CAM, 12V_CAM, +3, +5) | SUFB (mesmos nomes de teste) | Mesma linhagem |
| Chave DIP | SW7 boot, SW8 teste | Igual (CRB) | **Sim** |
| Regra do 5,3 V | ≤5,3 V na fonte, ≥5,1 V na câmera | Igual | **Sim** |
| Origem do 3,3 V | Fonte PPQ-1003D | **Placa LMF** | Não |
| Fonte | Mean Well PPQ-1003D | "SMPS tipo 2", fabricante desconhecido, 5,3/12,5/24 V | Não |
| Câmeras | 2 (A e B), CBE/CBF | **1 (A)**, CBM | Não |
| Interface | Só FireWire (IMDB01) | FireWire **e USB 2.0** (IMG) | Não |
| Soft power no firmware | Sim ("ppw") | Sim, documentado | **Sim** |

**DEDUÇÕES** sobre os sintomas iguais:

- **Partida só reconectando**: o fator comum provável não é a fonte. A família de fonte é outra, e o 3,3 V nasce em lugares diferentes.
- **O que sobra em comum**:
  1. o jeito como a controladora (SUC/SUF) sai do reset quando as tensões sobem devagar ou fora de ordem (o firmware do 815mfp não tem watchdog);
  2. mau contato em conectores velhos;
  3. o estado de soft power gravado na memória.
- **Diferença útil**: no Hawk, o 3,3 V (LMF) e o 5,3 V (SMPS) vêm de **duas fontes diferentes**. Isso torna a ordem de subida uma suspeita mais forte do que no 815mfp.
- **"Mesmo erro de câmera"**: se for o 30-141 do SCANdump, ele **não pode** ser real no Hawk, porque o Hawk não tem câmera B. É o mesmo artefato do programa visto no 815mfp, provavelmente um arquivo de dump velho na pasta TEMP (NÃO VERIFICADO). Se for um padrão de LED no painel, a tabela do item 2 diz qual placa olhar.

---

## O que isso muda para a CAMP

1. **Use USB no Hawk.** Monte o kit XP 32 bits + WIDEsystem 3.6.3. O Código 10 do FireWire sai do caminho.
2. **Antes de qualquer teste**, faça um SCANdump do Hawk e guarde a cópia. Não publique: tem número de série. Não mexa na chave Scanner ID do painel.
3. **Fotografe**:
   - a etiqueta da SMPS tipo 2;
   - o borne TB2;
   - qual "conector de energia" está sendo reconectado: cabo da tomada traseira, TB2, entrada da SUF ou LMF.
4. **No estado "não parte"**, anote o LED Power:
   - **vermelho** = desligado por software. Segure a tecla Power, ou insira papel, e desative o timer e o tempo ocioso no WIDEsystem;
   - **apagado** = falha real;
   - **todos acesos parados** = travou no Init.
5. **Meça em partida boa e em partida ruim**, nos limites do item 2:
   - TB2 (5,3 / 12,5 / 24 V);
   - LMF TP8 (3,3 V);
   - SUF: "+3", "+5", 5V_CAM, 12V_CAM, APEX_SUP.
6. **Com o osciloscópio (semana de 7/12)**: dois canais na partida a frio (hard power), um no 3,3 V (LMF TP8 ou SUF "+3") e outro no 5,3 V (5V_CAM). Procure ordem trocada, subida lenta ou fonte reiniciando. Compare partida boa com partida ruim.
7. **Teste de troca de fonte, igual ao feito no 815mfp**: com tudo desligado, solte as saídas do TB2 e alimente 5,3, 12 e 24 V de fontes de bancada com limite de corrente e GND comum.
   - Se o Hawk passar a partir sempre, a culpa é da SMPS.
   - Se não, olhe a LMF (3,3 V e fusível F1) e o reset da SUF.
   - O 5,0 V de uma fonte ATX fica abaixo dos 5,1 V exigidos na câmera. Pode dar erro de câmera, mas serve para o teste de partida.
8. **Contatos**: com o scanner ligado e carregado, meça a queda de tensão (mV) entre os dois lados de cada conector de energia. Depois limpe e reencaixe.
9. **Erro de câmera no Hawk**:
   - Apague ou renomeie os dumps antigos da pasta TEMP e gere um novo só com o Hawk ligado. Confira a data do arquivo.
   - Anote se pisca **Wait 1x** (perfil de luz: limpeza, lâmpada, SM) ou **Ready 2x** (placa CBM: lâmpada, cabos, tensões na CBM).
10. **Fonte nova (design/psu-v2)**: a decisão 13 / item "etiqueta do Hawk" já pode ser atualizada.
    - Se a placa nova for alimentar o Hawk, ela deve dar só 5,3, 12 e 24 V, **sem 3,3 V**, que vem da LMF.
    - A reserva J5 (12 V + 5,3 V) **não tem 24 V**, e o Hawk precisa dele no TB2 pino 8.
11. **Calibração**: veja se o Hawk da CAMP ainda tem a folha 6799D171 **e** o arquivo `.it8` dela. Se não tiver, pergunte à AKAD (revenda Contex em São Paulo, autora do procedimento) se ela tem uma para vender ou emprestar. Compras só no Brasil.
    - Prefira um SM mais novo que o 2.1 (o 2.3.2 aparece no procedimento da AKAD). Teste depois do SCANdump.
    - Evite "Erase Parameter Blocks" com o SM 2.1.
12. **Firmware 79**: não grave por enquanto. Só depois do backup e se um erro da faixa 50-100 a 50-217 (firmware) pedir.

---

## Fontes

- Contex, página Hawk-Eye: https://contex.com/support/hawkeye/
- Contex, instruções de firmware G600: https://contex.com/wp-content/uploads/2018/06/G600-Installation-Instructions.pdf
- Contex, guia do operador 2006: https://contex.com/wp-content/uploads/2018/06/OPguideWFS_combined_vers003_feb2006.pdf
- Contex, guia técnico FSH/TSG/001 (HA68A/HB68A/HC68A), no Scribd: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- Contex, folheto Hawk-Eye G36 (2006): https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- Notas do WIDEsystem 3.6.3: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/widesystem/Release%20Notes/Version%203.6.3%20Build%2026795.pdf
- Notas do Scanner Maintenance 2.4.2: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/Scanner%20Maintenance/ScanMaint%20Release%20Notes/Version%202.4.2%20Build%2044461.pdf
- Contex UK, compatibilidade com Windows 11: https://contexscanners.co.uk/prepare-your-contex-scanner-for-windows-11/
- AKAD, calibração Hawk G36 / G600: https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
- AKAD (revenda Contex, São Paulo): https://akad.com.br/equipamentos/scanner-contex-sd-one/
- Hess Computers, peças e folha 6799D171: https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html
- WBParts, NSN 7050-01-558-4539 / 6799D171: https://www.wbparts.com/rfq/7050-01-558-4539.html
- Contexparts, peças descontinuadas: https://www.contexparts.com/discontinued-model/
- Amazon, folha SM 42" (lista de compatíveis): https://www.amazon.com/Contex-SM-Calibration-Sheet-Packed/dp/B00UZOA18M
- eBay, anúncio LMFA "Power Supply Board": https://www.ebay.com/b/Contex-Scanner-Parts/170601/bn_7116594424
- Local (só leitura, não publicar): `/home/claude/fw/out/fir_strings.txt` (tabela de modelos e strings "ppw" do 6G_1094), `/home/claude/fw/x_fw/` (FPGAs do pacote 1094), `/home/claude/fw/x_sm/ICC Profiles/` (perfis do SM 2.1-3185)
- Repositório: `docs/pt-BR/hp815mfp-registro-de-testes.md` (30-141 é artefato), `analysis/links/04-cameras-image-path.md` (último dígito = câmera), `design/psu-v2/12-decisoes.md` e `13-licoes-hackaday-e-conectores.md` (J5)
