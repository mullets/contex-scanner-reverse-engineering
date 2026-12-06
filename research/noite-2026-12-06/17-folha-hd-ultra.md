# 17 — Folha de calibração do Contex HD Ultra i3650 (36")

Pesquisa feita em 5–6/dez/2026. Só leitura. Nenhum contato, compra ou login.

## Resumo

1. A folha certa para o HD Ultra "i" (código RA67G) é a **Calibration Sheet 42" HD Ultra, P/N 6798G016** (na caixa). A folha impressa dentro dela traz outro número, **6779G014**. É a única folha que as lojas listam para essa série, inclusive para os modelos de 36".
2. A **2852D112 (36") é a folha do IQ Quattro** (scanner CIS), não do HD Ultra. Não comprar essa.
3. A folha **não é feita para um número de série**. Ela muda por **lote de fabricação**, e a Contex publica de graça o arquivo de cores (.it8) de cada lote. Uma folha usada ou emprestada serve.
4. Todo HD Ultra "i" tem o mesmo corpo de 42". O i3650 é um 42" limitado por licença. Por isso a folha de 42" serve no i3650 (dedução forte).
5. Ninguém publicou uma cópia caseira da folha que funcione no WIDEsystem. Existe um programa livre (Open.NEXT) que faz a calibração no PC e dispensa a folha oficial, mas ele é novo e foi testado por uma pessoa só.

## Achados

### 1. Qual é o número de peça

- **FATO.** Na Contex Scanner Parts, a "Calibration Sheet 42″ HD Ultra" diz "42″ HD Ultra only!" e está ligada ao modelo **RA67G** (HD Ultra). Há duas entradas do mesmo item: uma sem SKU (US$ 481,58) e outra com SKU **6798G016** (US$ 534,00). https://www.contexparts.com/shop/consumable/calibration-sheets/calibration-sheet-42-hd-ultra/ e https://www.contexparts.com/scanner-model/ra67g/
- **FATO.** Na Wholesale Scanners, a seção "HD Ultra Consumables" (lâmpada "42" (Rx67G)", padrão óptico "5C42 (Rx67G)") lista **uma única folha**: "Calibration Sheet, 42" HD Ultra, 6798G016", US$ 445. Não aparece folha de 36" nessa seção. https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html
- **FATO.** Na mesma loja, a **2852D112 (36", packed)** está na seção "IQ Quattro Consumables". A A/E Graphics vende a "Contex IQ Quattro 36" CALIBRATION SHEET" com o código CS2852D112. https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html e https://aegraphics.store/products/contex-iq-quattro-x-36-calibration-sheet-1
- **FATO.** A GISI diz que a 6798G016 é "Compatible with: Contex HD Ultra scanner only". Para a 2852D112 ela diz só "Select Contex scanners" (põe as etiquetas HD Ultra e IQ Quattro, sem explicar). https://www.graphicimaging.net/product/contex-calibration-sheet-42-packed/ e https://www.graphicimaging.net/product/contex-calibration-sheet-36-packed/
- **FATO.** A Hess Computers lista "6798G016 — Calibration sheet, 42" HD Ultra — Contex: HD Ultra Scanners". https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html
- **FATO (só pelo resumo da busca; o Reddit pede login).** Um dono de HD Ultra i4250s comprou uma folha usada: a caixa dizia P/N 6798G016 e a folha dizia "67796G14". https://www.reddit.com/r/sysadmin/comments/1219gq7/contex_hd_ultra_scanner_need_calibration_help/
- **FATO.** O projeto Open.NEXT (para HD Ultra) usa como referência a "Contex Calibration Sheet p/n **6779G014**", lote ("Charge") **R170829**. https://github.com/Axotopia/contex_scanner_open
- **DEDUÇÃO.** 6798G016 é o número da embalagem e 6779G014 é o número impresso na folha. O "67796G14" do Reddit deve ser erro de digitação de 6779G014. É o mesmo padrão do 815mfp: folha 6779D126, embalagem 6799D116 (ver research/equivalentes-erros/09-ingles-rebrands.md).
- **Não confundir com outras séries:**
  - HD Ultra **X** (2018 em diante, códigos RC67G/RB67G) usa outra folha: "Ultra X42" **2867G150** e 60" **2867G114** (FATO, Wholesale Scanners). A Scanner Shop (Reino Unido) vende uma "HD Ultra X 36"" sem dar o número. https://www.thescannershop.com/contex-large-format-scanner-calibration-sheets/
  - O **HD3650** antigo (série HD, sem "Ultra") usa a "SM Calibration Sheet 42"" **6799D171** (FATO, Hess). Essa folha também serve no **Hawk-Eye G36** e no Vidar Nova 36, segundo a mesma lista. Isso interessa à CAMP por causa do G36.
- **FATO (repositório).** O repositório já registra o scanner da CAMP como "HD Ultra (RA67G)". Arquivo `docs/pt-BR/modelos-e-suporte.md`, linha 17.

### 2. A folha é ligada a um número de série?

- **FATO.** A Contex explica que as folhas variam um pouco **de um lote de fabricação para outro**. Cada folha traz o número do lote impresso (por exemplo C90317xx ou R170829). O WIDEsystem usa um arquivo .it8 com o mesmo nome do lote, que se baixa no site e se copia para `C:\Program Files (x86)\Contex\WIDEsystem\IT8`. A lista está atualizada: o arquivo mais novo é R261104, de nov/2026, e o R170829 também está lá. https://contex.com/support/it8-data-files/ e https://contex.com/support/it8-data-files-page-2/
- **FATO.** As lojas vendem a folha como consumível avulso, sem pedir número de série. A Scanner Shop só pede o número de série para conferir qual modelo é o scanner. https://www.thescannershop.com/contex-large-format-scanner-calibration-sheets/
- **DEDUÇÃO.** A folha é genérica para o modelo, e o ajuste fino vem do lote. Qualquer folha 6798G016/6779G014 em bom estado serve, nova, usada ou emprestada, desde que se instale o .it8 do lote dela.
- **FATO (só pelo resumo da busca).** O manual do HD Ultra no Scribd tem a mensagem "The calibration sheet was not recognized as the right sheet" (a folha não foi reconhecida como a folha certa). https://ru.scribd.com/document/162457355/Contex-HD-Ultra-Manual
- **DEDUÇÃO.** O software confere se a folha é a certa. Então uma folha de outra série, como a 2852D112, provavelmente seria recusada, ou pior, aceita com resultado errado.

### 3. Dá para usar a folha de 42" num scanner de 36"?

- **FATO.** Na tabela da DES Repro, todos os HD Ultra "i" (i3610s, i3650s, i3690s, i4210s, i4250s, i4290s) têm o mesmo peso e tamanho (48 kg, 134 × 47,5 × 20 cm) e a mesma largura máxima de papel (44", 1120 mm). Os de 36" vêm marcados como "Upgradable to 42 inch scan width" (dá para passar a 42"). https://desrepro.com/contex-scanners/
- **FATO.** O manual do HD Ultra X diz que existem só dois tamanhos de corpo: 60" e 42". O corpo de 42" serve tanto para o 4200 quanto para o 3600. https://contex.com/wp-content/uploads/2018/05/UG-1C-HDU-X_EN.pdf (seção "Main specification")
- **FATO.** A Scantastik vende licença para passar um HD Ultra X 3650 a 4290. https://www.scantastik.com/hardware/contex-scanners/scanner-license.html
- **FATO.** O Open.NEXT descreve o HD Ultra como 5 câmeras costuradas em 12.600 px, ou seja 42" a 300 dpi. Ele diz que a mesma lógica serve para i3650, i4250 e i4290. https://github.com/Axotopia/contex_scanner_open
- **DEDUÇÃO forte.** O i3650 tem a mesma mecânica e as mesmas câmeras do 42". A folha de 42" HD Ultra cabe nele e é a folha certa, porque não existe folha "HD Ultra 36"" na série "i". **NÃO VERIFICADO:** ninguém publicou um relato de "usei a 6798G016 num i3650 e deu certo". Vale pedir à revenda que confirme antes de comprar.

### 4. Como funciona a calibração (WIDEsystem / Nextimage / Scanner Maintenance)

- **FATO (manual do HD Ultra).** No HD Ultra a calibração é feita no **WIDEsystem**. É preciso limpar a área de leitura e deixar o scanner ligado pelo menos 5 minutos. Depois se clica em "Calibrate" e se escolhe:
  - **Camera Alignment:** só a costura entre câmeras.
  - **Full Calibration:** alinhamento, preto e branco, e cor.

  A folha entra com a face impressa para cima e a seta central alinhada com a seta do scanner. Ela é lida várias vezes. A guarda é no envelope, em lugar seco e longe da luz. O manual também manda recalibrar depois de trocar o vidro, o fundo branco ou a lâmpada, e diz que folha riscada ou amassada causa riscos na imagem. https://contex.com/wp-content/uploads/2018/06/UG_HD_Ultra-2.pdf (seção "Camera Alignment and Calibration")
- **FATO.** O antigo programa **Scanner Maintenance** (versão 2.3.2) é usado nas séries **HD (sem Ultra), SD e G600**. O procedimento da AKAD pede mais de 1 hora de aquecimento. A folha entra com a face impressa **para baixo**, e o processo faz Basic Calibration, alinhamento e costura, cinza e cor (sRGB). Pode levar até 1 hora. https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-o-HD-SD-e-G600.pdf
- **DEDUÇÃO.** No HD Ultra da CAMP o caminho é o WIDEsystem, não o Scanner Maintenance. O Nextimage só digitaliza; a calibração é feita pelo WIDEsystem. O procedimento da AKAD vale para o Hawk-Eye G36 e para HD3650/G600, não para o i3650.
- **DEDUÇÃO (alinhada com a regra de segurança do README do repositório).** Não rodar "Full Calibration" com folha errada ou improvisada. Ela grava novos parâmetros no scanner e pode piorar o que está guardado lá hoje.

### 5. Quem vende ou empresta no Brasil

- **FATO.** A Contex não tem escritório no Brasil. A América do Sul é atendida pelo escritório das Américas (Global Scanning Americas, Chantilly, EUA; SalesAmericas@contex.com). https://contex.com/contact-us/
- **FATO.** A **Scansystem** (Brasil) mostra no site a linha Contex atual, incluindo a série HD Ultra X. https://www.scansystem.com.br/app.smart_equipamentos%26s=Scanner%26t=Grande%2BFormato%26m=CONTEX
- **FATO.** A **AKAD** foi representante Contex no Brasil (prêmio de distribuidor em 2010–2011). O site de suporte dela ainda hospeda procedimentos Contex, mas a página inicial atual não mostra scanners Contex (já registrado em research/equivalentes-erros/01-portugues.md). https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-o-HD-SD-e-G600.pdf
- **FATO.** A **Imagens e Impressões** anuncia o Contex SD4450, um modelo antigo, o que indica que trabalhou com Contex. https://www.imagenseimpressoes.com.br/p/70/scanner-de-grande-formato-colorido-contex-sd4450-scanners-de-grandes-formatos
- **Não encontrado:** nenhuma loja brasileira com a 6798G016 à venda, e nenhuma oferta de empréstimo. Uma única folha avulsa apareceu, num anúncio em Portugal, para Cougar 36 (outra série, não serve). Não achei assistência brasileira que diga ter folhas de HD Ultra.
- **Referência de preço (EUA, só para comparar; a compra tem de ser por canal brasileiro):** folha 6798G016 entre US$ 445 e US$ 534 nas três lojas acima. Pelos resumos de busca, um HD Ultra **X** 3650 novo custa entre US$ 9.950 e US$ 11.073 em lojas dos EUA (plotterpro.com, sourcegraphics.com). Isso fica muito abaixo dos ~US$ 50 mil citados pela Contex.

### 6. Alguém já reproduziu a folha?

- **Não encontrado:** nenhuma cópia caseira da folha HD Ultra que o WIDEsystem aceite.
- **FATO.** O **Open.NEXT** (GitHub Axotopia/contex_scanner_open, licença GPL-3.0, criado em out/2026, última mudança em 5/nov/2026) trata o HD Ultra como sensor bruto pela rede Ethernet. Ele faz no PC, em Linux, a correção de preto e branco, a cor (IT8) e a costura das 5 câmeras. Segundo o autor, ele bloqueia gravação na memória do scanner. O modo padrão usa a folha oficial 6779G014, mas o código aceita qualquer alvo IT8 (Kodak, Wolf Faust, ColorChecker). https://github.com/Axotopia/contex_scanner_open
- **FATO.** O autor do Open.NEXT contou no Reddit que começou a calibrar colando várias folhas tamanho carta impressas, e só depois achou uma folha oficial. https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- **FATO, ligado ao 815mfp.** No mesmo tópico, outra pessoa procura a folha da família Tx (6779D126 / 6799D116) e cita o HP 815mfp. Ela descreve a folha assim: alvo IT8 Agfa, um bloco legível por máquina, faixas de cinza e um padrão tipo régua embaixo. Não recebeu cópia.
- **DEDUÇÃO.** Copiar a folha oficial é difícil por três motivos: o bloco legível por máquina, a checagem "folha certa", e os valores de cor medidos por lote. Uma impressão caseira pode servir para alinhar câmeras, mas não para cor confiável no WIDEsystem. O caminho prático sem folha oficial é o Open.NEXT (cor feita no PC), com os riscos de software novo, não oficial e testado em uma só máquina.

## O que isso muda para a CAMP

1. **Conferir a etiqueta do scanner** (sem publicar o número de série). Se o modelo for RA67G / "HD Ultra i3650s", a folha é a **6798G016**. Se for HD Ultra **X** (RC67G), a folha é a **2867G150**. Se for "HD3650" sem "Ultra", a folha é a **6799D171**.
2. **Procurar antes na própria CAMP** uma folha longa (cerca de 1,1 m) num envelope ou tubo, marcada **6779G014** ou com lote "R" + 6 dígitos. Ela pode estar junto com as coisas do Hawk-Eye.
3. **Pedir orçamento da 6798G016 a revendas brasileiras** (Scansystem primeiro, depois AKAD e Imagens e Impressões). No pedido, dizer "HD Ultra RA67G, i3650s, corpo 42"" e pedir que confirmem a compatibilidade. Em paralelo, pedir à Contex Américas (SalesAmericas@contex.com) uma revenda brasileira autorizada. Na conversa, contestar a orientação de "comprar um scanner novo": a peça existe e custa cerca de US$ 500 lá fora.
4. **Empréstimo:** perguntar às mesmas revendas e a bureaus de digitalização em SP que tenham HD Ultra. Como a folha não é presa ao número de série, um empréstimo de um dia resolve: limpar, aquecer, rodar Full Calibration, devolver. Baixar antes o .it8 do lote da folha emprestada.
5. **Não comprar a 2852D112** (é do IQ Quattro).
6. **Até ter a folha, não rodar "Full Calibration"** com qualquer outra folha. Se o scanner digitaliza hoje, guardar uma cópia dos parâmetros antes de qualquer coisa.
7. **Plano B, só para teste:** avaliar o Open.NEXT num PC Linux ligado pela Ethernet do HD Ultra, como experimento e sem mexer no Windows/Nextimage de produção. Ver primeiro se o i3650 da CAMP tem a porta Gigabit ativa.
8. **Bônus para o Hawk-Eye G36:** a Hess lista a "SM Calibration Sheet 42"" **6799D171** como compatível com o Hawkeye G36 / Vidar Nova 36. Dá para incluir no mesmo pedido de orçamento.

## Fontes

- Contex Scanner Parts — folhas de calibração: https://www.contexparts.com/product-category/consumable/calibration-sheets/
- Contex Scanner Parts — 42" HD Ultra: https://www.contexparts.com/shop/consumable/calibration-sheets/calibration-sheet-42-hd-ultra/
- Contex Scanner Parts — 36" packed 2852D112: https://www.contexparts.com/shop/consumable/calibration-sheets/calibration-sheet-36-packed/
- Contex Scanner Parts — modelo RA67G: https://www.contexparts.com/scanner-model/ra67g/
- Wholesale Scanners — peças Contex por série: https://www.wholesalescanners.com/Contex-Large-Format-Scanners-Parts-and-Accessories.html
- Hess Computers — consumíveis Contex: https://www.hesscomputers.com/Contex_ideal_wide_format_large_format_scanners_parts_consumables.html
- GISI — 6798G016: https://www.graphicimaging.net/product/contex-calibration-sheet-42-packed/
- GISI — 2852D112: https://www.graphicimaging.net/product/contex-calibration-sheet-36-packed/
- A/E Graphics — IQ Quattro 36 (CS2852D112): https://aegraphics.store/products/contex-iq-quattro-x-36-calibration-sheet-1
- The Scanner Shop (Reino Unido): https://www.thescannershop.com/contex-large-format-scanner-calibration-sheets/
- Contex — arquivos IT8: https://contex.com/support/it8-data-files/ e https://contex.com/support/it8-data-files-page-2/
- Contex — manual do HD Ultra: https://contex.com/wp-content/uploads/2018/06/UG_HD_Ultra-2.pdf
- Contex — manual do HD Ultra X: https://contex.com/wp-content/uploads/2018/05/UG-1C-HDU-X_EN.pdf
- Contex — contato: https://contex.com/contact-us/
- DES Repro — especificações do HD Ultra: https://desrepro.com/contex-scanners/
- Scantastik — licença de upgrade: https://www.scantastik.com/hardware/contex-scanners/scanner-license.html
- AKAD — calibração das séries HD, SD e G600: https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-o-HD-SD-e-G600.pdf
- Scansystem — linha Contex: https://www.scansystem.com.br/app.smart_equipamentos%26s=Scanner%26t=Grande%2BFormato%26m=CONTEX
- Imagens e Impressões — SD4450: https://www.imagenseimpressoes.com.br/p/70/scanner-de-grande-formato-colorido-contex-sd4450-scanners-de-grandes-formatos
- Open.NEXT (GitHub): https://github.com/Axotopia/contex_scanner_open
- Reddit r/ScanSnap (folha Tx e Open.NEXT): https://www.reddit.com/r/ScanSnap/comments/1wzqn46/looking_for_photos_and_a_few_details_on_a_contex/
- Reddit r/sysadmin (HD Ultra, só o resumo da busca): https://www.reddit.com/r/sysadmin/comments/1219gq7/contex_hd_ultra_scanner_need_calibration_help/
- Scribd — manual do HD Ultra (só o resumo da busca): https://ru.scribd.com/document/162457355/Contex-HD-Ultra-Manual
- Repositório local: `docs/pt-BR/modelos-e-suporte.md`, `research/equivalentes-erros/09-ingles-rebrands.md`, `research/equivalentes-erros/01-portugues.md`
