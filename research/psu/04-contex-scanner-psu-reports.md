# 04 - Relatos publicados sobre defeitos de fonte e de partida em scanners fabricados pela Contex (HP 815mfp / 4200 / cc800ps e irmãos)

English version: [04-contex-scanner-psu-reports.en.md](04-contex-scanner-psu-reports.en.md)

## Resumo (pt-BR)

- A fonte PPQ-1003D (Mean Well) está confirmada em duas frentes: o adendo do manual Contex a lista para os modelos Sx 25 / XL 42, e um fórum sueco descreve exatamente essa fonte retirada de um HP cc800ps que "não ligava".
- O único técnico com experiência declarada nesses scanners (Copytechnet, "Kiran Otter") afirma que a fonte desses aparelhos é "notoriamente ruim" e recomenda trocá-la antes de qualquer outra coisa quando a partida é difícil, mesmo que ela pareça funcionar às vezes.
- Um caso publicado (815mfp, 2023) é quase idêntico ao nosso: só ligava depois de desconectar e reconectar a alimentação da placa principal; depois apareceram erros de placa SU*. Não há desfecho publicado.
- O manual manda medir na fonte: 3,3 V ±0,1 (CN3 pinos 6-8), 5,3 V +0/-0,1 (CN2 pinos 3-5), 12 V +1/-0, 24 V ±1; ajuste por SVR1 (5,3 V) e SVR2 (3,3 V); fusível F4A.
- Atenção: no tópico de 2024 deste mesmo equipamento está registrado 3,3 V = 2,9 V e 5 V = 5,5 V antes do ajuste - fora da tolerância do manual. Isso é coerente com falha de autoteste/FireWire.
- O mesmo técnico relata que o conector FireWire é frágil e que a placa de interface dele acabou morrendo; a peça HP é Q1278-60015 (FireWire), ainda anunciada como recondicionada.
- A peça HP da fonte é Q1278-60072; há unidade recondicionada à venda (LPS, US$ 80,96). A série PPQ-1003 está descontinuada pela Mean Well.
- NÃO encontrado: boletim de serviço da Contex sobre a fonte (área protegida por senha), o número de peça "058", esquema da PPQ-1003D, qualquer relato em português, espanhol, alemão, dinamarquês ou russo, vídeos, e taxas de falha numéricas.

Rótulos: **VERIFICADO** = lido na página obtida ou no manual local; **RELATO** = caso contado por uma pessoa numa página que li; **NÃO VERIFICADO** = só trecho de busca, página ilegível.

---

## 1. O que diz o manual de serviço da Contex (cópia local `/home/claude/agents/placa/man.txt`)

Documento: Contex FSG/MTM/001, data no rodapé 060511, cobrindo Cougar/Chameleon 25 e 36, Chameleon Premier 36, Chroma Tx 40, Crystal Tx 40, Magnum XL 54, Cougar/Chameleon/Premier Tx 36; mais um adendo para GQ67D, GR67D, GN67D, GP67D. Tudo VERIFICADO.

| Item | Afirmação do manual | Seção |
|---|---|---|
| Trilho de 3,3 V | +3,3 V ±0,1 V em CN3 pinos 6, 7, 8 | 3.3.2 |
| Trilho "5 V" | +5,3 V +0/-0,1 V em CN2 pinos 3, 4, 5 | 3.3.2 |
| Trilho de 12 V | +12 V +1/-0 V em CN2 pino 2 (marcado V3). A Fig. 3-1 imprime ±0,5 em vez disso | 3.3.2, Fig. 3-1 |
| Trilho de 24 V | +24 V ±1 V em CN2 pino 1 (marcado V4) | 3.3.2 |
| Terra | CN3 pinos 1-5 | 3.3 |
| Ajuste | As saídas vêm ajustadas de fábrica e "should normally not be adjusted". O 5 V deve ser no máximo 5,3 V na fonte chaveada (SMPS) e no mínimo 5,1 V na placa da câmera (C46 embaixo na CBE, C918 embaixo na CBF); caso contrário ajustar o SVR1 | 3.3.3 |
| Trimpot de 3,3 V | SVR2 marcado "+3.3V Adjust" no desenho; o texto não dá procedimento para ele | Fig. 3-1 |
| Fusível | F1, F4A, IEC 127-2/2 | 3.3.4 |
| Mapa de cargas | 3,3 V alimenta SUC, CBE/CBF, IMB/IMD, SKD. 5,3 V alimenta LME, CBE/CBF, SUC, IMB/IMD, MDA. 12 V alimenta LME, CBE/CBF, motor da câmera, ventilador, motor ATAC. 24 V alimenta o driver do motor de passo na LME | 3.3.7 |
| Verificações a jusante | 5V_CAM +5,3 V +0/-0,2 V, "+3" +3,3 V ±0,1 V, +5V +5,1 V +0,1/-0,2 V na SUC | 3.7 |
| Placa de interface | R34 em cima +5,3 V +0/-0,2 V; +3.3V_D1 +3,3 V ±0,1 V na IMB e IMD | 3.8, 3.9 |
| "Does not power-up" | Verificar as conexões da fonte, verificar se todos os conectores estão encaixados, verificar as tensões da fonte chaveada, depois verificar as tensões na LME, CBE/CBF, IMB/IMD e SUC | 7.4 |
| Autoteste | O autoteste de hardware cobre SUC, IMB/IMD e CBE/CBF com todos os indicadores acesos; erros 40/50/60 | 7.1 |
| Códigos de LED | Diagnostic piscando + Ready piscando 1x = erro na SUC, 2x = CBE/CBF, 4x = IMB/IMD; os três piscando = modo boot | 7.3.1 |
| Erros de interface | 60-85 = erro do chip 1394 da IMx; 60-82 = erro do chip USB | 7.3.2 |
| Perfil de luz | Causas listadas para o erro 30: sujeira, posição vertical, lâmpada apagada, calibração corrompida, placa de câmera ruim. A tensão de alimentação não está listada | 7.4 |
| Modelo da fonte | A tabela do adendo dá "PPQ-1003D" para GN67D, GP67D, GQ67D e GR67D e remete a FSG/TSM/001 | Adendo, seç. 2 |

Notas:
- A seção 3.3 do manual principal nunca cita o modelo da fonte. Os nomes dos conectores (CN1, CN2, CN3), os dois trimpots e o fusível F4A conferem com o datasheet Mean Well PPQ-1003 (seção 4), então é muito provável que seja a mesma unidade para todos os modelos listados, incluindo o Chroma Tx 40 (família GB67M). Isto é uma dedução, não uma afirmação do manual.
- Nenhum número de peça de reposição Contex para a fonte aparece neste texto. A lista de peças de reposição é um documento separado, SOG/PLS/013. Os únicos números de peça encontrados são itens 6799Dxxx sem relação com a fonte. O número relatado "058" não pôde ser confirmado em lugar nenhum.

## 2. Relatos de fórum

### 2.1 Copytechnet - "HP Designjet 815mfp Wide Format Scanner WON'T TURN ON" (2012, retomado em 2022-2023)
URL: https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help (páginas 1 e 2 lidas) - VERIFICADO como texto, conteúdo RELATO.

- 2012: um 815mfp estava morto no dia seguinte à calibração, com um leve tique-taque e nenhum LED nas placas. Nenhuma solução postada.
- Dez. 2022: um segundo dono com o mesmo sintoma trocou "the power board under the top cover" sem melhora. O monitor mostrava scanner não encontrado.
- O técnico Kiran Otter respondeu que a fonte dessas unidades é "notoriously bad" e aconselhou medi-la, mesmo que a unidade ligasse. Ele postou os diagramas de tensão do manual.
- O dono então mediu a fonte totalmente dentro da especificação. Os LEDs ficaram normais, mas o PC continuou sem ver o scanner.
- Kiran Otter apontou então o conector FireWire: certa vez precisou enfiar papel nele para manter o contato, e a placa de interface dele acabou morrendo. Sugeriu tentar SCSI, se houvesse.
- Jan. 2023, segundo 815mfp do mesmo dono: não parte. As duas placas de fonte mediram bem. Desconectar o conector de alimentação da placa principal fez o ventilador e a lâmpada partirem; reconectar fez o painel iniciar. O Scanner Maintenance então retornou "SUA board error" e um erro de placa SCU/SUC.
- Leitura de Kiran Otter: uma partida que precisa de reconexão sugere fonte fraca, e ele a trocaria primeiro "even if it appears to work at times". Ele também identificou o scanner do 815mfp como um Contex Chroma Tx 40.
- Desfecho: nenhum publicado. Uma pergunta de acompanhamento em nov. 2024 ficou sem resposta.

Relevância: é a correspondência publicada mais próxima do nosso sintoma de partida difícil. Opinião de um técnico, sem estatística de falhas.

### 2.2 Svenska ElektronikForumet - "Nätdel Mean Well PPQ-1003D" (jan.-fev. 2013, 26 posts)
URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 e `&start=15` (as duas páginas lidas) - VERIFICADO como texto, conteúdo RELATO.

- Um hobbista resgatou um scanner HP Designjet cc800ps descartado porque não partia: nenhum LED no painel, nenhum ventilador.
- A fonte tinha a etiqueta Mean Well PPQ-1003D. Nenhuma saída era estável; o LED da placa piscava.
- O comportamento era idêntico com e sem carga ligada.
- A inspeção visual não encontrou nada: nenhum capacitor estufado, nenhuma solda fria, diodos e fusível bons.
- Ele trocou todos os eletrolíticos das saídas de 3,3 V e 5 V. Não curou, mas a frequência do pisca diminuiu.
- Padrão medido: todas as saídas sobem a cerca de dois terços do nominal, caem a zero e repetem. Cerca de 70 ciclos por minuto, com tique-taque sincronizado.
- CIs identificados: FAN4803CP2 (combo PFC/PWM), HA17358A (amp-op duplo), optoacopladores PC123.
- Sugestões de outros: o pequeno eletrolítico de partida ao lado do controlador do primário; optoacoplador e malha de realimentação; retificador do secundário ou capacitor de snubber em curto. Um participante relacionou o tempo do ciclo ao soft-start do PFC na nota de aplicação do FAN4803.
- Preços citados: cerca de 2700 SEK num distribuidor Mean Well, cerca de 1000 SEK via Mouser; um contato da HP estimou cerca de 4000 SEK instalada. A HP se recusou a liberar um esquema.
- Desfecho: o tópico termina sem conserto. Nenhum esquema apareceu.

### 2.3 Copytechnet - "hp designjet scanner 4200 is not reconized" (2014)
URL: https://www.copytechnet.com/forum/tech-support/hp/90579-hp-designjet-scanner-4200-is-not-reconized - texto VERIFICADO, conteúdo RELATO.
- O PC do painel informa que não há scanner. Kiran Otter alerta que os cabos e soquetes FireWire deste modelo são "notoriously flimsy" e que um cabo pendurado força o soquete do lado do scanner. Sem solução.

### 2.4 Copytechnet e HP Community - os tópicos de 2024 sobre esta mesma unidade
URLs: https://www.copytechnet.com/forum/tech-support/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200 e https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/td-p/9241764 - VERIFICADO.

São posts do próprio dono (organização sem fins lucrativos de São Paulo, nov. 2024), então não são evidência independente. Dois pontos importam:
- O primeiro post registra que o trilho de 5,3 V media 5,5 V antes do ajuste e que o trilho de 3,3 V media 2,9 V, com a pergunta de como ajustá-lo. Os dois valores estão fora dos limites do manual da seção 1. Nenhum post posterior diz que o trilho de 3,3 V foi corrigido.
- Respostas de Kiran Otter: o Code 10 normalmente é questão de driver; verificar se o smart card está encaixado; a unidade dele parou de se comunicar com qualquer PC e foi descartada. Ele indicou Q1278-60015 como possível variante USB da placa de interface e Q1277-60004 como a FireWire, dizendo não ter certeza.
- O post na HP Community não recebeu respostas.

Correção ao palpite do fórum: a página da Wide Image Solutions para a Q1278-60015 a descreve como a placa com portas FireWire (seção 3), então ela não é uma variante USB.

## 3. Anúncios de peças

| Peça | Fonte | Achado | Rótulo |
|---|---|---|---|
| Fonte do scanner Q1278-60072 | https://www.lpscomputer.com/products/q1278-60001-designjet-815mfp-scanner-power-supply | Recondicionada, testada em funcionamento, garantia de 12 meses, US$ 80,96, 2 em estoque em 05/12/2026. Serve no 815mfp, scanner 4200, copiadora CC800. Fabricante da fonte não informado | VERIFICADO |
| Fonte do scanner Q1278-60072 | https://wideimagesolutions.com/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new | "New", US$ 217,53, esgotada. 100-240 VAC. O kit inclui a fonte e um filtro de rede. Também lista 5500mfp e scanner 4500 como compatíveis. Fabricante não informado | VERIFICADO |
| Q1278-60072 / Q1261-60001 | https://www.partshere.com/hppartslist/hpparts.asp?part=Q1279A | Ambas listadas como fontes do scanner do 815mfp. Q1277-60090 é a fonte da T1100 MFP / scanner 4500 / 820 MFP posteriores | VERIFICADO |
| Placa de interface Q1278-60015 | https://wideimagesolutions.com/products/interface-board-for-the-hp-designjet-815mfp-5500mfp-4200-series-q1278-60015-refurbished | Recondicionada, US$ 158,50, descrita como a placa de E/S FireWire, para 815mfp, 4200, 5500mfp | VERIFICADO |
| Q1278-60002 / -69002 | lista do partshere acima | Placa lógica principal do 815mfp / scanner 4200 | VERIFICADO |
| Mesmo anúncio da fonte no reach.dog | https://reach.dog/shop/wide-image-solutions/products/power-supply-for-the-hp-designjet-815mfp-5500mfp-4200-cc800-series-q1278-60072-new | A página retorna 410 Gone | ilegível |
| PPQ-1003D na SOS electronic | https://www.soselectronic.com/en-us/products/meanwell/ppq-1003d-198951 | Listada como 110 W, 3,3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V | NÃO VERIFICADO |
| PPQ-1003D na lista de uma oficina de reparo | https://www.iernc.com/manufactures/M/M/ | Uma empresa de reparo industrial lista a PPQ-1003D entre as unidades Mean Well da sua lista de reparos | VERIFICADO |

Não foi encontrado anúncio de peça usada que cite "PPQ-1003D" ou "Mean Well" junto com um número de peça HP ou Contex. A ligação entre Q1278-60072 e PPQ-1003D se apoia no tópico sueco e no adendo da Contex.

## 4. Datasheet Mean Well PPQ-1003D

URL: https://media.onlinecomponents.com/productfiles/mf-mw/581ppq-1003-spec.pdf (data do arquivo 14/07/2017). Lido por um resumo automático de um PDF mal extraído; tratar os números marcados como "deduzido" como dependentes de conferência no próprio PDF.

- VERIFICADO: saídas da variante D 3,3 V/10 A, 5 V/10 A, 12 V/2 A, 24 V/0,3 A; 114,2 W; entrada 90-264 VAC; PFC ativo; fusível F4A/250 V; placa 177,8 x 107,95 x 40 mm.
- VERIFICADO: conectores JST B3P-VH (CN1), B5P-VH (CN2), B8P-VH (CN3). Isso confere com o número de pinos do manual Contex.
- VERIFICADO: proteção de sobrecarga em 105-135 % com recuperação automática; a proteção de sobretensão trava até a rede elétrica ser religada.
- VERIFICADO: tempo de setup 800 ms, hold-up 18 ms, MTBF 150,6 mil horas.
- Deduzido de uma tabela truncada: faixa de ajuste 3,14-3,63 V na saída de 3,3 V e 4,75-5,5 V na saída de 5 V; faixa de corrente da saída de 5 V começando em 2 A, o que significaria uma carga mínima nesse trilho.
- Variantes: A termina em -5 V, B em -12 V, C é 15 V/-15 V, D é 12 V/24 V. Só a D serve no scanner.
- Situação: a Mean Well Australia marca a PPQ-1003 como descontinuada e não indica substituto direto (https://www.meanwellaustralia.com.au/node/1851) - VERIFICADO.

Observação: uma trava de sobretensão que exige religar a rede, e um trilho de 5 V ajustado pela Contex 0,3 V acima do nominal, são ambos coerentes com uma unidade que às vezes precisa de vários ciclos de liga/desliga. Isto é raciocínio meu, não uma afirmação publicada.

## 5. Quais modelos Contex usam a PPQ-1003D

- VERIFICADO (adendo do manual): GQ67D Cougar Sx 25, GR67D Chameleon Sx 25, GN67D Chroma XL 42, GP67D Crystal XL 42.
- RELATO (tópico sueco): scanner HP Designjet cc800ps.
- Deduzido (seção 1): Cougar/Chameleon 25 e 36, Premier 36, Chroma/Crystal Tx 40, Magnum XL 54, Cougar/Chameleon/Premier Tx 36 compartilham a seção 3.3 e, portanto, o mesmo desenho da fonte chaveada.
- Referência cruzada HP: os revendedores listam uma única peça de fonte para os scanners cc800ps, 815mfp, 4200 e 5500mfp (seção 3).
- Não estabelecido: se a fonte do scanner posterior HP 4500 / 820 / T1100 (Q1277-60090) é a mesma unidade. Irmãos com marca Océ, Vidar, Xerox e Colortrac: nada encontrado.

## 6. Pesquisado e não encontrado

Foram feitas cerca de 30 buscas distintas (inglês, português, espanhol, alemão, dinamarquês, russo, mais sueco por acaso do melhor resultado). Nada foi encontrado sobre:

- Boletins de serviço ou notas técnicas da Contex sobre a fonte. https://contex.com/support/service-information é protegido por senha.
- O número de peça Contex "058", ou qualquer número de peça Contex para a fonte.
- Um esquema da PPQ-1003D. A HP recusou um ao participante sueco.
- Qualquer taxa de falha numérica para a fonte ou para a placa de interface. Só o "notoriously bad" e o "notoriously flimsy" de um técnico.
- Documentos de suporte da HP sobre alimentação ou FireWire para o 815mfp/4200. O documento "Scanner Not Found" da HP (c04629165) é para a série posterior HD Scanner - NÃO VERIFICADO, só trecho.
- Relatos de técnicos brasileiros, portugueses, espanhóis, alemães, dinamarqueses ou russos; vídeos no YouTube; tópicos sobre este defeito em Océ CS40xx, Vidar, Xerox ou Colortrac.
- Um caso publicado em que trocar a fonte curou o sintoma de "reconectar para partir".

Páginas que não puderam ser lidas: ManualsLib (manuais Contex XD2490 e Gx67D, IP bloqueado), cópia do manual Contex no Manualzilla, Scribd FSG/TSM/001 rev 2.4 (só as páginas iniciais; confirma a lista de modelos), o PDF do manual de serviço HP no barrister.com, tópico 179088 do Copytechnet sobre o scanner 4500 HD (erro do servidor).

## 7. O que isso significa para a nossa unidade

1. Medir antes de comprar. Usar a tabela da seção 1 nos conectores da fonte e de novo na SUC (5V_CAM, "+3") e na placa de interface (R34, +3.3V_D1), com carga, na partida a frio.
2. Resolver primeiro a leitura de 2024 de 2,9 V no trilho de 3,3 V. Ele alimenta a SUC, as placas da câmera e a placa de interface, então um trilho de 3,3 V baixo poderia explicar juntos os defeitos de autoteste, perfil de luz e FireWire. O SVR2 é o trimpot; a faixa de ajuste deve permitir isso se a unidade estiver saudável.
3. Um plugue DC sensível a contato aponta para os conectores JST VH ou suas soldas tanto quanto para a fonte em si. Os dois primeiros passos de "does not power-up" do manual são verificações de conectores.
4. Se a fonte não conseguir manter 3,3 V e 5,3 V dentro da tolerância, a Q1278-60072 recondicionada da LPS é a única fonte com estoque encontrada.
5. A placa de interface tem um histórico de falhas publicado independente, então uma fonte boa não a descarta.
