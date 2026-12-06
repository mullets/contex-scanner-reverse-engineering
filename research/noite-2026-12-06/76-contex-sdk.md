# 76 — Contex/Global Scanning hoje: SDK, TWAIN/WIA, suporte a modelos antigos, troca com desconto (pesquisa de 6/dez/2026)

## Resumo
- Para o 815mfp, a Contex não tem **nada novo para oferecer**. A página da série XL & TX diz que esses modelos estão descontinuados e sem suporte. O último pacote é o WIDEsystem 3.6.3 (2009), só para Windows 32 bits até o Vista.
- O SDK atual (versão 15) exige o WIDEsystem 5.3.0 ou mais novo e cobre a 9ª geração. **Não serve** para o 815mfp. O protocolo útil (ICD) já está no relatório 04.
- Não existe driver TWAIN/WIA "genérico" da Contex. O TWAIN vem com o Nextimage ou com o WIDEsystem de cada geração.
- Programa fixo de troca com desconto (trade-in): **não achei nenhum**. A própria Contex disse num webinar que a troca é decidida caso a caso pela revenda. Também não achei desconto para entidades sem fins lucrativos, museus ou educação.
- A conversa que vale a pena é outra. Pedir à revenda no Brasil (Scansystem) um orçamento de equipamento atual **com troca dos antigos** e preço institucional. Use o orçamento num edital (tema 63), não como plano de conserto.

## Achados

### 1. Situação oficial da família do 815mfp
- **FATO.** A página "XL & TX Series" diz que os modelos estão descontinuados e sem suporte ("discontinued and no longer supported"). Ela lista 17 modelos com código GxxxD (ex.: Chroma Tx 40 = GE67D, Cougar 36 = GB67D). O código **GB67M** (HP 815mfp) **não aparece** na lista. https://contex.com/support/xl-tx-series/
- **FATO.** A mesma página oferece só três downloads: o firmware 60 build 1094 (é o mesmo 6G_1094 que já temos), o Scanner Maintenance 2.1 (2005) e o WIDEsystem 3.6.3 (jan/2009). Sistemas: Windows 2000, XP, Server 2003 e Vista, só 32 bits. Para Mac, só PowerPC 10.2.8–10.4 e só por FireWire. Mesmo link acima.
- **DEDUÇÃO.** O 815mfp não ganhou nada novo da Contex desde 2009–2011 (o 3.9.1 do relatório 02 é o último que cita HP). Pedir "driver novo" à Contex não deve dar resultado.

### 2. Política de ciclo de vida (o que a Contex garante)
- **FATO.** No webinar de março/2022, um técnico da Contex explicou o "life cycle": a Contex garante peças de reposição por **5 anos depois do fim da produção**. Depois disso, não há drivers para sistemas novos. Para um scanner antigo, a saída que eles indicam é voltar ao último Windows suportado, num PC antigo ou numa máquina virtual (citam VMware e Boot Camp). Transcrição do vídeo, trecho 07:55: https://www.youtube.com/watch?v=f7C9ox2dRM8 (índice em https://contex.com/new-watch-webinars/)
- **DEDUÇÃO.** O 815mfp (≈2003) já saiu do ciclo há muitos anos. A Contex não tem obrigação de vender peça nem de dar suporte. A indicação deles é a mesma que já estudamos: XP de verdade, ou uma VM (relatório 30, que avisa que repassar FireWire para a VM é delicado).

### 3. SDK
- **FATO.** O SDK atual é a versão 15. O ZIP fica num link público, mas a instalação pede um código de registro, enviado por e-mail depois de um cadastro com nome, empresa e telefone. https://contex.com/support/software-development-kit/
- **FATO.** A nota de versão diz que o SDK "suporta todos os scanners de 9ª geração e alguns outros". Ele roda nos Windows de 32 e 64 bits que o **WIDEsystem 5.3.0 ou superior** suporta. O pacote traz a API de baixo nível (exige o WIDEsystem instalado), a API One Touch e a documentação do **TWAIN do Nextimage**. https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SDK/Release%20Note15.pdf
- **FATO (relatório 02).** Desde o WIDEsystem 4.0.0, scanners sem suporte não são reconhecidos.
- **DEDUÇÃO.** O SDK 15 depende do WIDEsystem 5.3+, que não reconhece o 815mfp. Então **não serve** para ele. Para o **HD Ultra i3650** da CAMP, o SDK pode servir, se o modelo estiver na lista do ICD (NÃO VERIFICADO). O Open.NEXT (relatório 50) já cobre esse caminho sem cadastro.
- **Regra 3.** O cadastro do SDK é um formulário: não foi preenchido. O ICD e o LowLevelSDK 14 já estão públicos no repositório MerlijnWajer/contex-scanning (relatório 04). Não é preciso se cadastrar para ter o protocolo.

### 4. TWAIN/WIA "genérico"
- **FATO.** A página do SDK diz para usar o SDK quando "a interface TWAIN do Nextimage" não basta. Ou seja, o TWAIN atual da Contex faz parte do Nextimage (pago). https://contex.com/support/software-development-kit/
- **FATO (relatório 16).** No Hawk-Eye G36, os drivers STI/WIA/TWAIN vêm com o pacote do scanner (WIDEsystem da geração dele).
- **DEDUÇÃO.** Não existe driver TWAIN/WIA da Contex que sirva para qualquer modelo. Cada geração depende do WIDEsystem compatível. Para o 815mfp, isso é o 3.6.3/3.9.1, e o Code 10 acontece **antes** de qualquer TWAIN (relatórios 03 e 27).

### 5. Troca com desconto (trade-in) e preço institucional
- **FATO.** Num webinar de julho/2023, perguntaram se haveria troca para quem tinha IQ FLEX e quisesse o HD Apeiron. O representante da Contex disse que não sabia de um programa específico de troca. Disse também que **costuma haver alguma proposta** quando o cliente tem equipamento: troca, leasing ou recompra simbólica. E contou que, na prática, os clientes preferem a promoção do momento à troca. Transcrição, trecho 08:05: https://www.youtube.com/watch?v=I6G_vFa1vZg
- **FATO.** O FAQ da Contex diz que **preço e disponibilidade são definidos pelo distribuidor local**, e que o suporte técnico normalmente é dado pela revenda. https://contex.com/support-faq/
- **FATO.** Nas revendas dos EUA, a troca aparece como iniciativa da revenda (Source Graphics, TAVCO, Plotters.com), não da Contex. Ex.: https://sourcegraphics.com/product/contex-scanner-maintenance-package
- **FATO.** A Contex oferece "tender support": ajuda a preparar documentos e especificações para licitações. https://contex.com/tender-support/
- **NÃO ENCONTRADO.** Nenhum programa da Contex/Global Scanning de desconto para entidades sem fins lucrativos, museus ou educação. Também nenhum programa de "legacy support" pago para modelos fora do ciclo.
- **FATO (relatórios 17 e 18).** A Contex não tem escritório no Brasil. O atendimento vem da Global Scanning Americas (EUA). A revenda atual em SP é a **Scansystem**. A AKAD foi distribuidora e hoje não vende mais Contex.
- **DEDUÇÃO.** Qualquer troca ou desconto seria negociado com a Scansystem, caso a caso. Os scanners da CAMP têm valor de troca baixo (o relatório 26 mostra Contex antigos a R$ 1.200–2.500 em leilão). Uma troca dificilmente reduziria muito o preço de um scanner novo (o relatório 17 cita ~US$ 50 mil para um HD Ultra novo).

## O que isso muda para a CAMP
1. **Não esperar nada da Contex para o 815mfp.** Nem driver, nem peça, nem SDK. O caminho continua sendo o técnico (relatórios 03, 04, 24, 27). Não vale gastar tempo pedindo suporte oficial para o Tx.
2. **Não se cadastrar no SDK por enquanto.** O protocolo já está público (relatório 04). Só faria sentido para o HD Ultra, se o Open.NEXT não bastar. Nesse caso, o cadastro é feito pelo Rafael, não pelos agentes.
3. **Uma única conversa comercial útil, quando houver edital em vista.** O Rafael pede à Scansystem uma proposta para um scanner atual (ex.: HD Ultra X ou SD One X) que inclua: (a) troca dos antigos (815mfp, Hawk, HD Ultra), (b) preço para instituição sem fins lucrativos, (c) folha de calibração do HD Ultra como item à parte. Essa proposta serve de orçamento para Lei Rouanet/ProAC (relatório 63). Também vale perguntar se a Contex daria "tender support" para montar a especificação técnica do edital.
4. **Primeiro teste barato:** um e-mail à revenda perguntando se existe troca ou preço institucional, sem compromisso. Custo zero. A resposta diz se o item 3 vale a pena.

## Fontes
- Contex, XL & TX Series (descontinuado, downloads, sistemas): https://contex.com/support/xl-tx-series/
- Contex, suporte e downloads (lista de modelos legados): https://contex.com/technical-support/
- Contex, página do SDK: https://contex.com/support/software-development-kit/
- Contex, nota de versão do SDK 15: https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/software/SDK/Release%20Note15.pdf
- Contex, FAQ de suporte: https://contex.com/support-faq/
- Contex, apoio a licitações: https://contex.com/tender-support/
- Contex, índice dos webinars: https://contex.com/new-watch-webinars/
- Webinar de março/2022 (ciclo de vida, SO sem suporte, 07:55): https://www.youtube.com/watch?v=f7C9ox2dRM8
- Webinar de julho/2023 (troca, 08:05): https://www.youtube.com/watch?v=I6G_vFa1vZg
- Source Graphics (revenda dos EUA, troca e contratos): https://sourcegraphics.com/product/contex-scanner-maintenance-package
- Relatórios locais: 02-widesystem, 04-sem-windows, 16-hawk-g36, 17-folha-hd-ultra, 18-tecnicos-brasil, 22-nextimage, 26-mercado-usados, 30-vm-passthrough, 50-open-next, 63-editais.
