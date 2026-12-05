# 11 - Tópicos de fórum lidos por inteiro (rodada 2)

English version: [11-threads-read-in-full.en.md](11-threads-read-in-full.en.md)

Data da pesquisa: 2026-12-05. Escopo: todas as páginas e todos os posts dos tópicos listados nos relatórios 03 e 04, mais tópicos novos encontrados por busca. Tudo abaixo é relato: RELATO de terceiros, não medido na nossa unidade, e nenhuma causa está estabelecida para a nossa PPQ-1003D.

## Resumo (pt-BR)

- Todos os tópicos-alvo foram lidos por inteiro: copytechnet (8 tópicos), elektronikforumet (2 páginas, 26 posts) e HP Community (2 tópicos; um terceiro está arquivado e ilegível). Nenhum deles termina com uma peça defeituosa identificada na fonte.
- Achado novo 1: tópico romeno (elforum.info, 3 páginas, 36 posts, 2011) sobre uma PPQ-1003D com placa marcada "PPQ-1003-R4". Traz a lista de componentes mais completa já publicada (MOSFETs, diodos, optoacopladores PC123S, amplificador 6358, TL431, tiristor BT169D da proteção, zeners de 3,6 V e 5,4 V, eletrolíticos pequenos do primário) e medições (14,6 V no pino 7, 33 kHz). Terminou sem conserto.
- Achado novo 2: oficina espanhola (Electronica Pascual, 2013) consertou várias PPQ-1003-R4 de scanners HP 815mfp e lista como defeitos mais frequentes: não liga, tensões erradas e "partida aleatória ou dependente da temperatura". Não diz qual peça.
- Achado novo 3: tópico do próprio dono de jan/2026: a fonte foi revisada e recapeada por profissional e a placa de interface foi trocada, mas o scanner continua exigindo religar o conector na placa SUC. O tópico de nov/2024 confirma 5,5 V (ajustado para 5,3 V) e 3,3 V em 2,9 V.
- No caso do outro 815mfp (2023), o ventilador e a lâmpada partiram quando o conector da placa principal foi DESLIGADO, e o painel só subiu ao religar. Isso é observação do autor do post, sem medição.
- Nos dois casos de fonte em soluço/tensão baixa (sueco e romeno), os eletrolíticos pequenos do primário (2 x 1 µF/50 V, 4,7 µF/50 V, 470 µF/25 V) foram apontados por terceiros, mas nunca foram trocados: a hipótese ficou sem teste público.
- Anúncios ligam a placa PPQ-1003-R4 também ao código HP Q1277-60090 (scanners posteriores), o que amplia as fontes de reposição.
- Não lidos: anexos (fotos, PDF) do copytechnet, imagens da HP Community e do blog espanhol, e um tópico HP arquivado (5708909). Buscas em Reddit, badcaps, EEVblog, fóruns russos, poloneses, alemães e chineses não acharam nada novo.

Rótulos: **VERIFICADO** = texto lido na página obtida. **NÃO VERIFICADO** = só trecho de resultado de busca ou resumo de anúncio. **RELATO** = afirmação de quem postou; **DEDUÇÃO** = minha leitura, não afirmação de uma fonte.

---

## A. Copytechnet (fórum HP)

Kiran Otter é um membro "Service Manager" que diz ter tido e feito manutenção num destes scanners; Plotterguy é um dono que está consertando três scanners 815mfp; os posts de nov. de 2024 e jan. de 2026 são do dono da nossa unidade ("o dono", abaixo).

### A1. "HP Designjet 815mfp Wide Format Scanner WON'T TURN ON! HELP!"
- URL: https://www.copytechnet.com/forum/tech-support/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help (página 2: mesma URL + `/page2`)
- Páginas: 2. Posts: 16. Lido: as duas páginas, todos os 16 posts. VERIFICADO. Anexos (2 diagramas do manual, 10 fotos): não puderam ser baixados.

| # | Data | Apelido | Conteúdo (RELATO) |
|---|---|---|---|
| 1 | 2012-12-10 | jdichter | O scanner desligou depois da calibração; morto no dia seguinte. A placa de potência menor sob o vidro foi testada à procura de peças queimadas, nada encontrado. Outros cabos e tomadas testados. Leve tique-taque; nenhum LED de placa. Nunca mais postou |
| 2 | 2012-12-10 | JustManuals | Anúncio de um manual de serviço |
| 3 | 2022-12-18 | Plotterguy | Mesmo sintoma no seu 815. Trocou "the power board under the top cover": nenhuma melhora |
| 4 | 2022-12-18 | D Hook | Pergunta se o monitor acende |
| 5 | 2022-12-18 | Plotterguy | O PC de painel inicia e mostra que nenhum scanner foi encontrado. LEDs do console acesos, não piscando. Lâmpada acesa. A alimentação de papel só avança aos trancos. FireWire encaixado. 2 fotos |
| 6 | 2022-12-18 | Kiran Otter | Acha que o scanner não inicia, então provavelmente a PCA principal; mas diz que a fonte destes é "notoriously bad" e que é preciso conferir as tensões dela mesmo que ela ligue. Anexa dois diagramas de tensão do manual de serviço |
| 7 | 2022-12-18 | Plotterguy | Vai testar |
| 8 | 2022-12-20 | Plotterguy | A fonte "checked out 100%" (sem valores). O console agora mostra energia verde e ampulheta âmbar. O PC de painel ainda não vê o scanner. Na placa à direita: LED âmbar piscando na posição 04, verde fixo na 05, nenhum vermelho na 03. Ventilador gira, lâmpada acesa. Pergunta o que é o suporte de cartão. 4 fotos |
| 9 | 2022-12-21 | Kiran Otter | Diz que agora está iniciando. Sugere segurar o cabo FireWire em posições diferentes; uma vez ele teve de calçar papel no conector; a placa dele acabou falhando. Testar SCSI se houver. Indica a LPS para a placa Q1278-60015. Se não for isso, a PCA principal, embora os LEDs descritos sejam normais |
| 10 | 2022-12-21 | Plotterguy | Vai trabalhar na máquina toda antes de comprar peças; tem mais dois scanners |
| 11 | 2023-01-04 | Plotterguy | **815mfp nº 2**: nada ao ligar. As duas placas de potência "checked out good". Desligar o conector de alimentação da placa principal (lado direito) fez o ventilador girar e a lâmpada acender; religá-lo fez os LEDs do console acenderem e o scanner iniciar até o painel (LEDs da placa verde e laranja). Ele chama isso de um truque que descobriu "lately". Depois do aquecimento: o LED de alimentação de papel pisca verde a cada 3 s, ícone de "homem" vermelho. Scanner Maintenance: mensagem de stitching, depois "SUA board error", "SCSI Status good", erro interno "SCU board error", em ciclo. 4 fotos |
| 12 | 2023-01-04 | Kiran Otter | Não consegue identificar SUA/SCU. Ordem das placas da esquerda para a direita: SMPS, LME, SUC, IMB; câmeras CBE/CBF. O scanner do 815mfp é um Contex Chroma Tx 40. Pela descrição do religamento, ele "maybe suspect" uma fonte fraca e a trocaria primeiro, mesmo que ela funcione às vezes. Acha que os erros de placa podem vir de conectar a alimentação com tudo ligado |
| 13 | 2023-01-04 | Plotterguy | Lê no manual da Contex que a placa de interface do Tx 40 se chama SUCx e vai se concentrar nela por causa do religamento; vai reconferir a fonte. O scanner nº 1 inicia, mas não vê o painel de controle; trocar os painéis não ajudou |
| 14 | 2023-01-04 | dalewb74 | Pergunta sobre atualização de firmware |
| 15 | 2023-01-05 | Plotterguy | Tem só os 2 CDs originais |
| 16 | 2024-11-22 | o dono | Pergunta se o problema de conexão foi resolvido. Sem resposta |

- Medições: nenhuma numérica. "Checked out" duas vezes sem valores; estados de LED como acima.
- Peças citadas ou trocadas: "power board under the top cover" trocada, sem mudança (#3); placa de interface Q1278-60015 sugerida; troca da fonte sugerida, não feita.
- Hipóteses: PCA principal (Kiran, opinião de técnico); fonte fraca (Kiran, opinião de técnico, explicitamente tentativa); conector FireWire/placa de interface (Kiran, a partir da própria unidade); placa de interface/SUC (Plotterguy, palpite de dono).
- Desfecho: nenhum. Plotterguy prometeu informar e não informou.
- DEDUÇÃO: no post 11, o ventilador e a lâmpada partiram quando o conector da placa foi puxado, não quando foi recolocado. Ventilador e lâmpada são cargas de 12 V na placa LME, segundo o manual. Uma leitura é que a fonte (ou a LME) só subiu quando a carga da SUC foi removida; outra é que a LME é mantida desligada por um sinal vindo da SUC. O post não permite escolher. É a única descrição publicada da ordem dos eventos.

### A2. "Issue connect with HP DesignJet 815MFD Scanner (Scanner 4200?)" (tópico do dono, nov. de 2024)
- URL: https://www.copytechnet.com/forum/tech-support/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200
- Páginas: 1. Posts: 9. Lido: todos. VERIFICADO. Não é evidência independente (é a nossa unidade).
- Medições (RELATO do dono, 2024-11-20): o trilho de "5.3 V" marcava 5,5 V antes do ajuste e 5,3 V depois; o trilho de 3,3 V marcava 2,9 V, com a pergunta de como ajustá-lo. Nenhum post posterior no tópico diz que os 3,3 V foram corrigidos.
- Outras afirmações do dono: PC de painel original com Windows 2000, software HP 3.0.1; dispositivo listado pelo nome com Código 10; o software WIDE não o encontra; cabo FireWire trocado; segundo PC e placa FireWire testados; porta FireWire verificada com multímetro; placa de interface recapeada, sem mudança; um MacBook Pro de 2011 reconhece o dispositivo; o painel frontal mostra a luz âmbar de "esperando"; na placa principal o LED verde fica fixo e o amarelo pisca devagar; está pensando em trocar o CI da Texas Instruments na placa de interface.
- Kiran Otter (técnico): o Código 10 é assunto de driver; desinstalar, desconectar, redetectar. Os soquetes FireWire do scanner são frágeis; ele calçou um cartão dobrado sob o plugue; depois a placa de E/S dele falhou de vez. Conferir se o cartão inteligente atrás da tira frontal está encaixado; ele acredita que o PC não reconhece o scanner sem ele. A luz âmbar provavelmente significa que o scanner quer o stitching das câmeras e não deveria bloquear a comunicação. O scanner dele parou de falar com qualquer PC e foi descartado. Diz que outras versões da placa de interface têm USB; dá Q1278-60015 como "the USB version" e Q1277-60004 como FireWire, ressalvando que pode estar errado. Recomenda um scanner Contex/HD Pro mais novo no lugar. Cita widescansystems.com como fornecedor.
- Desfecho: nenhum.
- Nota: o relatório 04 achou o anúncio da Wide Image Solutions para a Q1278-60015 descrevendo-a como a placa FireWire, e em A3 o próprio Kiran chama a Q1278-60015 de "the interface board". A identificação como USB não está confirmada.

### A3. "HP 815MFP - Scanner problem :/" (tópico do dono, jan. de 2026) - NOVO, não estava na rodada 1
- URL: https://www.copytechnet.com/forum/tech-support/hp/1648425-hp-815mfp-scanner-problem
- Páginas: 1. Posts: 3. Lido: todos. VERIFICADO. Não é evidência independente (é a nossa unidade).
- 2026-01-28, o dono (RELATO): o mesmo quadro de Código 10. Acrescenta que o scanner não liga normalmente e só inicializa depois que o cabo de alimentação é desconectado e reconectado "directly on the main board (SUC)". Passos desde 2024: placa de interface trocada, sem mudança; fonte enviada para serviço profissional, testada, declarada dentro da especificação e recapeada; esperando uma placa FireWire nova.
- 2026-01-29, dalewb74: link para um vídeo genérico sobre Código 10 (não assistido).
- 2026-02-22, Kiran Otter (técnico): nas unidades dele, o peso do cabo FireWire foi soltando aos poucos o conector da placa; levantar o cabo restaurava a comunicação; a tentativa dele de consertar a placa falhou. Sugere outra placa de E/S e diz que a placa principal ainda pode ser suspeita. Part numbers dados: interface Q1278-60015, principal Q1261-60002.
- Medições: nenhuma numérica.
- Desfecho: nenhum.
- Notas: (1) o sintoma do religamento é declarado como persistente depois de um recapeamento profissional da fonte; não se diz quais capacitores foram trocados. (2) O número da placa principal dado por Kiran, Q1261-60002, difere da lista da partshere no relatório 04 (Q1278-60002 / -69002).

### A4. "hp designjet scanner 4200 is not reconized"
- URL: https://www.copytechnet.com/forum/tech-support/hp/90579-hp-designjet-scanner-4200-is-not-reconized
- Páginas: 1. Posts: 5 (2014, mais uma pergunta do dono em 2024). Lido: todos. VERIFICADO.
- javier4065: o software não detecta o scanner; depois diz que só o painel informa que não há scanner. NeoMatrix pede detalhes. Kiran Otter: cabos e conectores FireWire são "notoriously flimsy"; testar outro cabo, não deixá-lo pendurado, principalmente do lado do scanner.
- Sem medições, sem peças, sem desfecho.

### A5. "HP 815mfp" (tópico sobre driver)
- URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp
- Páginas: 1. Posts: 4 (ago. de 2015). Lido: todos. VERIFICADO. 2 imagens não vistas.
- pgodfrey: o 815mfp dele funciona no PC de painel original com Windows 2000. Em XP/Vista/7, com a placa FireWire transferida, o driver SBP2 genérico dava tela azul toda vez; o WIDEsystem não continha driver utilizável; a Contex sugeriu o driver do Crystal Tx 40, que não funcionou; um disco antigo com Vista funcionou uma vez. Itanic (diz que já trabalhou com estes): sem driver mais novo, é beco sem saída. pgodfrey depois resolveu (ver A6).
- Nenhum conteúdo sobre fonte. Desfecho: resolvido pela escolha manual do driver.

### A6. "How to install an HP4200/815mfp scanner on Windows 7"
- URL: https://www.copytechnet.com/forum/tech-support/hp/99971-how-to-install-an-hp4200-815mfp-scanner-on-windows-7
- Páginas: 1. Posts: 1 (2015-08-06). Lido. VERIFICADO. Anexo PDF (819,7 KB) não pôde ser baixado.
- Procedimento de pgodfrey (RELATO de que funciona no Windows 7 64 bits): instalar o WIDEsystem 3.9.1 build 38072; no Gerenciador de Dispositivos o scanner aparece como "Contex hp815mfp IEEE 1394 SBP2 Device"; atualizar o driver manualmente, classe Dispositivos de imagem, fabricante Contex A/S, modelo "HP Scanner (1394)"; aceitar os avisos. O link antigo de download da Contex no post não foi testado.
- Relevância: dá o texto exato com que uma unidade sadia enumera e mostra que só a associação ao driver errado já produz um dispositivo que não funciona.

### A7. "HP Designjet 815MFP Scanner error"
- URL: https://www.copytechnet.com/forum/tech-support/other-brands/56890-hp-designjet-815mfp-scanner-error
- Páginas: 1. Posts: 1 (2011-11-17, jonbonse). Lido. VERIFICADO. Pergunta sobre o erro 32 do scanner; sem respostas.

### A8. "Designjet 4500 HD Scanner" (fonte do PC de painel, não a SMPS do scanner)
- URL: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/179088-designjet-4500-hd-scanner
- Páginas: 1. Posts: 14 (fev. de 2024). Lido: todos (a rodada 1 não conseguiu obtê-lo). VERIFICADO. 3 fotos não vistas.
- D Hook: PC de painel em ciclo de inicialização, depois bipes longos e tela escura após 8 meses sem uso. Uma oficina testou a fonte do PC como OK. RAM reencaixada e trocada, bateria do CMOS trocada: sem mudança. Ao abrir a fonte, havia capacitores estufados; uma fonte nova resolveu na hora. Unidade original: Kentek FATX250 (250 W).
- Lance15: PC de painel de um T1100 MFP sem energia; a FSP180-50PLA (180 W) dele tinha o trilho de 5 V em curto; trocada pelo mesmo modelo. Diz que a LPS mandou a fonte errada de PC de painel duas vezes.
- Kiran Otter: suspeitou do encaixe da RAM, depois do disco rígido.
- Relevância: fonte diferente (ATX no PC de painel). Mantido só como mais um caso em que uma fonte passou num teste de oficina e mesmo assim era o defeito.

---

## B. Svenska ElektronikForumet - "Nätdel Mean Well PPQ-1003D"

- URL: https://elektronikforumet.com/forum/viewtopic.php?t=64015 e https://elektronikforumet.com/forum/viewtopic.php?t=64015&start=15
- Páginas: 2. Posts: 26 (28 de jan. - 8 de fev. de 2013). Lido: as duas páginas, todos os 26 posts, até o fim. VERIFICADO.
- Fotos: nenhuma foi postada. rikkitikkitavi pediu fotos em 3 de fev.; o dono respondeu só com as marcações das peças. Nenhuma lista de componentes além de três CIs. Nenhum esquema.

Cronologia (RELATO):
1. Sforskarn (amador, sem experiência com SMPS, segundo ele mesmo): scanner HP Designjet cc800ps descartado porque não ligava; nenhum LED no painel, nenhum ventilador. Fonte etiquetada Mean Well PPQ-1003D. Nenhuma saída fica estável, todas "flutuam"; o LED da placa pisca. Igual com os conectores de saída ligados ou removidos. Supõe defeito no primário porque todos os trilhos são afetados. Preço no distribuidor: 2700 SEK.
2. maDa: substituí-la por uma fonte de PC mais uma unidade separada de 24 V. hcb (moderador): procurar eletrolíticos estufados.
3. Sforskarn: nenhum capacitor estufado ou vazando. Prefere consertar. A HP forneceu um manual do usuário, mas recusou o esquema; um contato da HP estimou cerca de 4000 SEK instalada.
4. PHermansson: verificar as soldas. Sforskarn: nenhuma solda fria, nenhuma peça queimada, nenhuma trilha partida, todos os diodos verificados com ohmímetro, fusível intacto.
5. Mathias@Åland (diz ter consertado várias SMPS, nenhuma deste modelo): medir ou trocar o eletrolítico pequeno ao lado do CI de chaveamento do primário, que alimenta o CI na partida; costuma falhar quando montado num ponto quente.
6. bizon: a Mouser vende a unidade por cerca de 1000 SEK; senão, trocar os capacitores das saídas de 5 V e 3,3 V, já que essas parecem ser as reguladas.
7. Sforskarn para Mathias: a fonte parte, só não regula. kimmen: capacitores podem estar ruins sem sinal visível. ElectricNooB / rikkitikkitavi: discussão paralela sobre um kit de medidor de ESR (um instrumento lendo 22 mΩ em peças especificadas para 60 mΩ no máximo; não é sobre esta fonte).
8. 1º de fev., Sforskarn: trocou todos os eletrolíticos das saídas de 3,3 V e 5 V. Sem resultado. Ouve um tique-taque fraco.
9. RoPa: o tique-taque significa tentativas repetidas de partida; verificar as proteções de sobrecorrente e de sobretensão; um osciloscópio mostraria isso; os defeitos podem estar no primário ou no transformador; verificar os diodos de flyback e os capacitores cerâmicos de snubber nos diodos.
10. Sforskarn: as proteções não deveriam importar sem carga; o comportamento é idêntico com carga ou sozinha. Sem osciloscópio.
11. RoPa: uma proteção pode estar com defeito e disparando à toa, ou disparando corretamente e mascarando o defeito. Pergunta: valores das saídas, ritmo do tique, diodos, 400 V no capacitor do primário, um polyfuse travado aberto. Usar as notas de aplicação dos CIs.
12. Danny: ou um curto no secundário ou falta de realimentação. Medir os catodos dos retificadores em relação ao terra do secundário; trocar o optoacoplador.
13. rikkitikkitavi: também acha que é curto no secundário com disparo por sobrecorrente e nova partida; o tique é o transformador sendo magnetizado a cada partida. Argumenta que um laço de realimentação aberto daria tensão total ou zero.
14. 3 de fev., Sforskarn: os optoacopladores são PC123; dois CIs, FAN4803CP2 e HA17358A.
15. 5 de fev., Sforskarn: todas as saídas sobem a cerca de dois terços do nominal, caem a zero e repetem sem parar. Depois da troca dos capacitores, o LED pisca num ritmo claramente mais lento.
16. 7 de fev., Sforskarn: o tique e o piscar do LED são sincronizados, cerca de 70 por minuto.
17. 8 de fev., RoPa (último post): esse período lembra o tempo de soft-start do PFC no exemplo de aplicação da datasheet; depois do soft-start ela deveria começar a chavear, mas cai. Ele mediria cada peça do laço de realimentação do optoacoplador.

- Medições: as saídas chegam a cerca de 2/3 do nominal e depois a 0; cerca de 70 ciclos por minuto (período de aproximadamente 0,86 s); ritmo do piscar mais lento depois do recapeamento das saídas do que antes (sem valor); idêntico com e sem carga.
- Peças citadas: FAN4803CP2, HA17358A, PC123 (plural). Peças trocadas: todos os eletrolíticos das saídas de 3,3 V e 5 V (valores não informados).
- Peças sugeridas e nunca informadas como verificadas: eletrolítico pequeno ao lado do CI do primário; optoacoplador; diodos retificadores (curtos) (os diodos tinham passado no ohmímetro antes); cerâmicos de snubber; 400 V no capacitor de reserva.
- Desfecho: nenhum. O tópico para depois do post de RoPa; o dono nunca informou conserto ou substituição.

---

## C. HP Support Community

### C1. "Problem with DesignJet 815MFD Scanner 4200: Device Recognized but Not Communicating"
- URL: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/td-p/9241764
- Páginas: 1. Posts: 1 (2024-11-19, post do dono). Lido. VERIFICADO. 4 fotos não vistas. Tópico trancado, zero respostas.
- Conteúdo (RELATO): a mesma descrição de Código 10 de A2. Afirma que a fonte foi testada e todas as saídas estavam dentro da especificação. Isso foi escrito um dia antes do post do copytechnet que registra 5,5 V e 2,9 V, então as duas afirmações do mesmo autor não concordam; a do copytechnet traz os números.

### C2. "Designjet 4200 wide format scanner drivers"
- URL: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Designjet-4200-wide-format-scanner-drivers/td-p/5484238
- Páginas: 1. Posts: 5 distintos (fev. - ago. de 2016; o post de "solução" aparece duas vezes). Lido: todos. VERIFICADO.
- 610bob: o PC de painel morreu; não consegue obter o CD de software do scanner Q1279-61001. jasonmiamifl: a HP não oferece mais o driver. Mais dois usuários pedem drivers para XP. Mikeg81 (funcionário da HP, falando em caráter pessoal): não há drivers; sem o painel de toque original, contatar a Contex para software licenciado; remete a outro tópico (C3).
- Nenhum conteúdo de fonte ou hardware.

### C3. "HP DesignJet 4200 Scanner" (mensagem 5708909)
- URL: http://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-and-Digital-Press/HP-DesignJet-4200-Scanner/m-p/5708909
- NÃO LIDO. O site redireciona para uma página "Archived" sem conteúdo. A Wayback Machine não tem captura para nenhuma das formas da URL (verificado por consulta ao arquivo); a obtenção direta no arquivo foi bloqueada.

### C4. Outros resultados da HP Community
- Não foi encontrado nenhum outro tópico de scanner 815mfp / 4200 / cc800ps sobre Código 10, fonte ou "reconhecido mas não funciona". Os resultados da busca eram tópicos de impressoras (Designjet 800ps que não liga, T1600, T520, 110plus) e estão fora do escopo; não foram lidos.

---

## D. Fontes novas encontradas nesta rodada

### D1. elforum.info (Romênia) - "FAN4803 (ML4803)" - uma PPQ-1003D com saídas baixas
- URL: https://www.elforum.info/topic/33851-fan4803-ml4803/ (páginas 2 e 3: acrescentar `page/2/`, `page/3/`)
- Páginas: 3. Posts: 36 (15 + 15 + 6; abr. de 2010 - dez. de 2013). Lido: as três páginas, todos os posts. VERIFICADO. Os anexos mencionados no texto (datasheet do FAN4803, três oscilogramas, duas fotos de osciloscópio do pino 7, um esquema desenhado à mão da alimentação do CI, fotos de um testador de capacitores, um livreto em PDF) não estão mais presentes no HTML da página.
- Quem: Cat6 é quem conserta (metódico, tem osciloscópio, não tem medidor de ESR, e, nas palavras dele, pouca experiência com transformadores). nostrom é um técnico experiente de TV. danb1974 abriu o tópico sobre outra fonte e parece ter experiência com este CI.

Cronologia (RELATO):
1. 2010-04-02, danb1974: uma fonte chinesa de 230 V para 48 V com um CI PFC+PWM de 8 pinos com a marcação lixada, compatível com a pinagem do FAN4803; morreu com o tempo pelo calor, que estragou todos os eletrolíticos pequenos e médios. Pede um CI equivalente.
2. 2011-03-25, Cat6: fonte com FAN4803, saídas 3,3 V 10 A, 5 V 10 A, 12 V 2 A, 24 V 0,3 A. As tensões estão baixas e ela não entrega potência quando ligada ao seu equipamento (equipamento não citado). Mediu peças passivas e ativas dos dois lados, depois trocou o FAN4803 (custo de 39 lei): mesmo defeito. Suspeita de espiras em curto no transformador.
3. 03-28, Cat6: diferenças em relação ao circuito da datasheet na página 10: um MOSFET aciona o transformador principal; a partida é um único resistor de 15 k vindo da tensão retificada de 100 Hz (tomada antes do diodo CR1), alimentando um transistor com um zener de 13,6 V na base, cujo emissor alimenta o C11. Todas as peças do primário verificadas boas. Injetou 4-5 V e 10-11 V nos secundários para testar os diodos duplos: bons.
4. nostrom: SMPS em geral não funcionam sem carga; verificar o circuito de monitoração da tensão de saída.
5. Cat6, descrição completa: resistores de carga de teste de 27 Ω no 3,3 V, 51 Ω no 5 V, 270 Ω no 12 V (2-3 W cada). Primário: o 2SK2850 chaveia o transformador principal; o 2SK1940 é a chave do PFC no indutor/transformador L2, cujo secundário alimenta o FAN4803; o 2SC4242 é o transistor de partida. Secundário: 2 x SBL3040PT (3,3 V e 5 V), BYQ28X200 (12 V), regulador AN7924 para 24 V ligado com a saída no terra e o pino de terra no +24 V; estes quatro no dissipador. O 3,3 V é derivado do mesmo enrolamento que o 5 V, usando um PNP 2SA1020 e um TL431. Regulação: o CI "6358" (amplificador operacional duplo, pinagem do LM358) aciona o LED de um optoacoplador PC123S. Um segundo optoacoplador é alimentado pelos trilhos de 3,3 V e 5 V através de dois zeners, de 3,6 V e 5,4 V, e conduz em sobretensão. Todos os zeners, resistores, capacitores (capacímetro, retirados da placa) e diodos pequenos testados. O transformador esquentava; primário com 0,6 Ω.
6. 03-29, Cat6: a placa é marcada PPQ-1003-R4 nos dois lados e no capacitor C1 (400 V); pela especificação ele a identifica como PPQ-1003D.
7. nostrom: não acredita que o transformador esteja danificado. Verificar ou trocar os capacitores de saída e os optoacopladores; verificar o circuito de OVP.
8. 04-01, Cat6: oscilogramas do primário do transformador e dos secundários de 5 V e 12 V mostram 33 kHz, enquanto ele lê na datasheet 67 kHz / 134 kHz para o sufixo CP2. Interpreta a frequência baixa como sinal de enrolamento em curto.
9. danb1974: sem medidor de ESR, trocar todos os eletrolíticos menos o C1; os pequenos podem estar ruins sem estufar. Ver o pino 7 no osciloscópio para saber se fica estável ou oscila entre os limiares de liga e desliga do CI; ver se as saídas baixas são estáveis ou flutuantes; verificar o snubber do primário se o transformador superaquece; procurar picos no pino 6; por último, o circuito de realimentação.
10. 04-04, Cat6: o pino 7 fica estável em 14,6 V, sem flutuar, mas muito ruidoso. O pino 6 não mostra tensão, e nada na partida que travaria o CI desligado. Snubber bom (resistor em série com um diodo, 10 nF em paralelo com o diodo). Saídas estáveis, baixas e ruidosas. Um optoacoplador fica ligado o tempo todo; o outro só em sobretensão. No primário, o transistor do optoacoplador de sobretensão dispara um tiristor BT169D.
11. 04-05, Cat6: encomendou uma fonte nova (250 lei, dois meses, da Tailândia).
12. danb1974: pergunta se o capacitor de filtro do CI foi trocado; suspeita que o CI está funcionando em rajadas por falta de filtragem.
13. 04-08, Cat6: em autoescala, o pino 7 não mostra forma periódica. Postou o pino 7 ao ligar na tomada e ao desligar, e um desenho da alimentação do CI: o capacitor ao lado do CI "está bom"; partida pelo 2SC4242, depois alimentação pelo circuito do PFC. Transformador retirado para ser desenrolado.
14. nostrom: acha que o transformador está bom; mandar testar numa oficina de TV primeiro.
15. danb1974: trocaria os dois de 1 µF/50 V e o de 4,7 µF/50 V antes de qualquer outra coisa, e o de 470 µF/25 V na mesma etapa; os dois de 1 µF são os mais suspeitos se a alimentação do CI se comporta mal. Observa a escolha incomum de alimentar o CI pelo indutor do PFC em vez de um enrolamento no transformador principal.
16. 04-12, Cat6: os dois de 1 µF, o de 4,7 µF e o de 470 µF leem corretamente no capacímetro dele, então ele os considera bons. O transformador, depois de aberto, está bom: 36 espiras no primário, secundários em fita de cobre.
17. 04-13, danb1974: Cat6 entendeu errado; sem medidor de ESR, esses capacitores precisam ser trocados seja qual for a leitura de capacitância, porque o ESR pode estar dez vezes maior com a capacitância ainda perto do nominal.
18. 04-28 e 05-03, Cat6: chegou a ferrite nova. Todas as peças dos dois lados verificadas, nenhuma defeituosa, em curto ou seca. Ele desenhou um esquema a partir da placa (não postado na página que sobreviveu). Desiste: "Il las balta". Transformador não remontado.
19. Dez. de 2013, catalin004: tem uma fonte (modelo não informado) com um FAN4803 morto; já trocou os eletrolíticos. danb1974: resistência muito baixa na alimentação do CI significa que o CI morreu; substitutos por cerca de 6 USD da China ou 13 GBP na Europa; de novo aconselha trocar ou testar o ESR de todos os eletrolíticos pequenos; vende um FAN4803CP1.

- Medições: pino 7 (VCC) 14,6 V estável, ruidoso; pino 6 sem tensão; chaveamento de 33 kHz visto no transformador; saídas baixas e estáveis (sem valores); primário do transformador 0,6 Ω, 36 espiras; cargas de teste 27 / 51 / 270 Ω; zeners de OVP 3,6 V e 5,4 V; zener de partida 13,6 V; resistor de partida 15 k.
- Peças trocadas: FAN4803 (sem mudança). Transformador desenrolado (achado bom). Nenhum capacitor foi trocado.
- Desfecho: não resolvido; unidade abandonada e uma fonte nova encomendada.
- DEDUÇÃO: (1) esta é a única descrição pública, em nível de componente, da placa PPQ-1003 "R4", e ela bate com as marcações do caso sueco (FAN4803CP2, PC123, amplificador operacional duplo tipo 358). A nossa placa deve ser comparada com ela antes de encomendar peças. (2) A descrição bate com o diagrama de blocos da datasheet no relatório 01: circuito de partida ativo, dois optoacopladores, trava de OVP no primário (aqui um tiristor BT169D). O 2SA1020 + TL431 na saída de 3,3 V é provavelmente o controle do pós-regulador de 3,3 V; quem postou não mencionou um núcleo de mag-amp. (3) O comportamento aqui, de saída baixa sem ciclar, difere do soluço sueco e da nossa partida intermitente. (4) Os eletrolíticos pequenos do primário foram apontados duas vezes pelo participante mais experiente e nunca foram trocados, então este tópico nem apoia nem refuta a suspeita sobre eles.

### D2. Blog Electronica Pascual (Espanha) - "Reparar Fuente PPQ-1003-R4"
- URL: http://electronicapascual.com/blog/?p=2133
- Post único, 4 de junho de 2013, sem comentários. Lido por inteiro. VERIFICADO. As cinco imagens são links mortos (antiga pasta pública do Dropbox), então as placas fotografadas e a tabela de dados não puderam ser vistas.
- Conteúdo (RELATO de uma oficina de conserto): o post mostra o conserto de várias fontes chaveadas de quatro saídas, modelo PPQ-1003-R4, usadas nos scanners de grande formato HP 815mfp; uma legenda menciona quatro unidades na bancada. Lista os defeitos mais frequentes: não liga, tensões de saída incorretas e "encendido aleatorio o dependiente de la temperatura" (partida aleatória ou dependente da temperatura).
- Nenhuma medição, nenhuma peça citada, nenhum método. Desfecho: conserto implícito, não informado por unidade.
- Relevância: a única fonte encontrada que (a) vem de alguém que consertou várias destas unidades e (b) aponta partida aleatória ou dependente da temperatura como defeito típico desta fonte exata neste scanner exato. Não diz o que resolve. Pode valer a pena contatar a oficina (sugestão minha).

### D3. Anúncios que ligam a PPQ-1003-R4 a part numbers da HP
- https://ramautomations.com/products/mean-well-ppq-1003-r4-power-supply-pcb-q1277-60090 - "Mean Well PPQ-1003-R4 Power Supply PCB Q1277-60090", descrita como "PSU SV for Q1277A/Q6685A Rev A", USD 999, mostrada em estoque. Lido por um resumo automático da página obtida, não pela página bruta.
- https://www.snshipspare.svship.com/productDesc.php?pid=14042 - mesmo título e descrição, "New - Open Box", só sob cotação. Lido por um resumo da página.
- https://thebestpartinc.com/en-gb/product/ppq-1003-r4 - só o título: "PPQ-1003-R4 PPQ-1003A 100W Quad Output with PFC". NÃO VERIFICADO, não aberto. O sufixo "A" neste título conflita com a variante D; tratar como palpite do vendedor.
- https://www.lektronix.pl/equipment/mean-well-ppq-1003d/128781 - uma empresa de conserto industrial afirma que conserta a PPQ-1003D e oferece unidades de troca com 24 meses de garantia. VERIFICADO; nenhuma informação sobre defeitos.
- https://impactcomputers.com/power-supplies/hewlett-packard-hp-q1261-60001 - retornado por uma busca por "PPQ-1003"; a página não pôde ser obtida. NÃO VERIFICADO.
- DEDUÇÃO: o relatório 04 deixou em aberto se a fonte do scanner posterior Q1277-60090 (T1100 MFP / scanner 4500 / 820 MFP) é a mesma unidade. Dois vendedores etiquetam uma placa Mean Well PPQ-1003-R4 com Q1277-60090, o que sugere a mesma família de placa. "R4" é a marcação da PCB e não indica por si só a variante de saída (A/B/C/D); uma unidade Q1277-60090 precisa ser confirmada como 12 V / 24 V antes do uso.

### D4. Verificados e considerados irrelevantes
- https://www.circuitsonline.net/forum/view/message/2570627 - um tópico sobre o osciloscópio Metrix OX8627 (lido por resumo). Não é uma fonte Mean Well nem de scanner. Mencionado só porque uma busca o retornou.

---

## Tabela consolidada - todas as medições informadas

| Fonte | Unidade | Grandeza | Valor (RELATO) | Condição |
|---|---|---|---|---|
| A2 | nosso 815mfp | trilho de "5.3 V" | 5,5 V antes do ajuste, 5,3 V depois | nov. de 2024, medido pelo dono, ponto de medição não informado |
| A2 | nosso 815mfp | trilho de 3,3 V | 2,9 V | nov. de 2024; nenhuma correção postada depois |
| C1 | nosso 815mfp | todos os trilhos | "within specification" (sem valores) | escrito um dia antes de A2 |
| A3 | nosso 815mfp | todos os trilhos | "within specifications" depois do serviço profissional e do recapeamento (sem valores) | jan. de 2026 |
| A1 #8 | 815 nº 1 de Plotterguy | fonte | "checked out 100%" (sem valores) | verificação estática com os diagramas do manual |
| A1 #8 | idem | LEDs da placa | âmbar piscando na 04, verde fixo na 05, nenhum vermelho na 03 | depois de iniciar |
| A1 #11 | 815 nº 2 de Plotterguy | as duas placas de potência | "checked out good" (sem valores) | antes do truque do religamento |
| A1 #11 | idem | console | LED de alimentação de papel pisca verde a cada 3 s; ícone de "homem" vermelho | depois do aquecimento |
| B | PPQ-1003D (cc800ps) | todas as saídas | sobem a cerca de 2/3 do nominal, caem a 0, repetem | com ou sem carga, igual |
| B | idem | ritmo do ciclo | cerca de 70 por minuto, tique e LED sincronizados | depois do recapeamento das saídas |
| B | idem | ritmo do piscar | claramente mais lento depois da troca dos eletrolíticos de saída de 3,3/5 V | sem valor |
| D1 | PPQ-1003D (placa R4) | pino 7 do FAN4803 (VCC) | 14,6 V estável, muito ruidoso | funcionando, saídas baixas |
| D1 | idem | pino 6 do FAN4803 | sem tensão | funcionando e na partida |
| D1 | idem | frequência de chaveamento no transformador | 33 kHz | quem postou esperava 67/134 kHz |
| D1 | idem | saídas | baixas, estáveis, ruidosas (sem valores) | na sua carga: sem potência |
| D1 | idem | primário do transformador principal | 0,6 Ω; 36 espiras | fora do circuito |
| D1 | idem | resistores de carga de teste | 27 Ω (3,3 V), 51 Ω (5 V), 270 Ω (12 V), 2-3 W | lidos nas peças |
| D1 | idem | zeners de detecção de OVP | 3,6 V (trilho de 3,3 V), 5,4 V (trilho de 5 V) | retirados e testados |
| D1 | idem | regulador de partida | resistor de 15 k, zener de 13,6 V na base do 2SC4242 | lido na placa |
| D1 | idem | injeção de teste nos secundários | 4-5 V e 10-11 V, CC e 50 Hz | para testar os retificadores |
| A8 | ATX do PC de painel (4500 HD) | fonte | teste de oficina "OK", mas capacitores estufados encontrados; fonte nova resolveu | tipo de fonte diferente |
| A8 | ATX do PC de painel (T1100 MFP) | trilho de 5 V | em curto | tipo de fonte diferente |

## Tabela consolidada - todas as peças citadas

| Peça | Função conforme descrita (RELATO) | Fonte | Trocada? Resultado |
|---|---|---|---|
| FAN4803CP2 | controlador PFC + PWM | B, D1 | D1: trocado, sem mudança |
| FAN4803CP1 | variante vendida por um membro do fórum para outra fonte | D1 | não se aplica |
| HA17358A / "6358" | amplificador operacional duplo que aciona o optoacoplador de realimentação | B, D1 | não |
| PC123 / PC123S (dois) | optoacoplador de realimentação e optoacoplador de sobretensão | B, D1 | sugerido nos dois tópicos, nunca trocado |
| TL431 + 2SA1020 (PNP) | saída de 3,3 V derivada do enrolamento de 5 V | D1 | não |
| BT169D | tiristor no primário disparado pelo optoacoplador de OVP | D1 | não |
| Zeners de 3,6 V e 5,4 V | detecção de OVP nos trilhos de 3,3 V e 5 V | D1 | testados bons |
| 2SC4242 + zener de 13,6 V + 15 k | regulador de partida da alimentação do CI | D1 | testados bons |
| 2SK2850 | MOSFET de chaveamento principal | D1 | testado bom |
| 2SK1940 | MOSFET do PFC; o secundário do indutor do PFC L2 alimenta o CI | D1 | testado bom |
| SBL3040PT x 2 | retificadores Schottky, 3,3 V e 5 V | D1 | testados bons |
| BYQ28X200 | retificador, 12 V | D1 | testado bom |
| AN7924 | regulador da saída de 24 V, ligação flutuante | D1 | não |
| C1 (reserva de 400 V) | capacitor de reserva do primário, traz a marcação PPQ-1003-R4 | D1 | não |
| C11 | capacitor na alimentação do CI | D1 | considerado bom só pela capacitância |
| 2 x 1 µF/50 V, 4,7 µF/50 V, 470 µF/25 V | eletrolíticos pequenos em volta da alimentação do CI; apontados como principais suspeitos por danb1974 | D1 | não trocados (capacitância lida normal) |
| "Eletrolítico pequeno ao lado do CI do primário" | alimentação de partida do controlador | B (Mathias@Åland) | não informado como verificado |
| Eletrolíticos das saídas de 3,3 V e 5 V | filtro de saída | B | todos trocados: o defeito continuou, o ritmo do soluço caiu |
| Snubber: resistor + diodo, 10 nF em paralelo com o diodo | snubber do primário | D1 | testado bom |
| Resistores de carga de teste 27 / 51 / 270 Ω | resistores de descarga no 3,3 / 5 / 12 V | D1 | testados bons |
| Transformador principal | suspeita de espiras em curto | D1 | desenrolado, achado bom |
| Fusível | F1 | B | intacto |
| "Power board under the top cover" | placa do scanner (não está claro qual) | A1 #3 | trocada, sem mudança |
| Placa de interface Q1278-60015 | placa de E/S FireWire (chamada uma vez de "USB version", sem confirmação) | A1, A2, A3 | nossa unidade: trocada, sem mudança (A3) |
| Q1277-60004 | dada uma vez como a placa de interface FireWire | A2 | não |
| Q1261-60002 | dada como a placa principal | A3 | não |
| Q1277-60090 | número HP impresso em anúncios de uma placa PPQ-1003-R4 | D3 | não se aplica |
| Q1279-61001 | CD de software do scanner | C2 | não se aplica |
| Cartão inteligente | acredita-se que guarda a identidade do modelo | A2 | reencaixado, sem mudança |
| CI da TI na placa de interface | o dono pensou em trocá-lo | A2 | não informado |
| Kentek FATX250, FSP180-50PLA | fontes ATX do PC de painel | A8 | trocadas, resolveu |

## Hipóteses levantadas, e por quem

| Hipótese | Por | Perfil do autor | Testada no tópico? |
|---|---|---|---|
| A fonte destes scanners é fraca / notoriamente ruim; trocar primeiro quando for preciso religar | Kiran Otter (A1) | técnico de manutenção, teve um | não |
| A PCA principal não inicia | Kiran Otter (A1) | técnico | não |
| Falha do soquete FireWire / da placa de interface por esforço do cabo | Kiran Otter (A1-A4) | técnico, a própria unidade falhou assim | nossa unidade: placa trocada, sem mudança (A3) |
| O Código 10 é assunto de driver | Kiran Otter (A2); o caso de pgodfrey (A5/A6) apoia isso para um scanner sadio | técnico / dono | A5 resolvido pela escolha do driver; nossa unidade não resolvida |
| Erros de placa causados por conectar o conector CC com tudo ligado | Kiran Otter (A1) | técnico, palpite | não |
| Placa de interface/SUC com defeito porque é preciso religar | Plotterguy (A1) | dono, palpite | não |
| Eletrolítico pequeno que alimenta o CI do primário na partida | Mathias@Åland (B); danb1974 (D1) | consertadores amadores experientes | nunca testada em nenhum dos tópicos |
| Capacitores de saída no 5 V / 3,3 V | bizon (B); nostrom (D1) | amador; técnico de TV | B: trocados, não resolveu |
| Proteção (OCP/OVP) disparando, com defeito ou mascarando um defeito | RoPa (B); nostrom (D1) | amador experiente; técnico de TV | D1: peças de OVP testadas boas de forma estática |
| Curto no secundário com soluço por sobrecorrente | Danny, rikkitikkitavi (B) | membros experientes do fórum | diodos passaram no ohmímetro; não aprofundado |
| Realimentação aberta / optoacoplador ruim | Danny, RoPa (B); nostrom (D1) | como acima | nunca testada |
| O tempo do ciclo é igual ao soft-start do PFC; cai quando o PWM deveria começar | RoPa (B) | a partir da datasheet | não |
| Espiras em curto no transformador principal | Cat6 (D1) | consertador, palpite próprio | refutada: transformador bom |
| ESR alto com capacitância normal nos eletrolíticos pequenos | danb1974 (D1) | experiente | não testada (sem medidor de ESR, peças não trocadas) |
| Partida aleatória ou dependente da temperatura é defeito típico deste modelo | Electronica Pascual (D2) | oficina de conserto com várias unidades | só afirmação, sem causa informada |

## O que a leitura completa acrescenta à rodada 1 (DEDUÇÃO, salvo indicação)

1. A partida intermitente ou aleatória agora tem três menções escritas separadas para esta fonte nesta família de scanners: o segundo 815mfp de Plotterguy (A1), a lista de defeitos típicos da oficina espanhola (D2) e a nossa unidade (A3). Nenhuma cita a peça.
2. Duas tentativas em nível de componente numa PPQ-1003D terminaram sem solução (B, D1). Em ambas, os eletrolíticos pequenos da alimentação do controlador foram recomendados e não foram trocados. Portanto, não existe teste público dessa hipótese; a contagem de "sugeridos" da rodada 1 continua valendo, com zero confirmações.
3. D1 fornece identidades prováveis para peças que as nossas fotos não conseguiram resolver (optoacopladores PC123S, amplificador operacional tipo 358, TL431, BT169D, zeners de OVP de 3,6 V e 5,4 V). Elas vêm de uma única placa irmã e precisam ser confirmadas lendo a nossa.
4. A detecção de OVP do 5 V em D1 usa um zener de 5,4 V em série com o LED de um optoacoplador, num trilho que a Contex ajusta em 5,3 V e que a nossa unidade já mostrou em 5,5 V. O ponto de disparo depende da queda no LED e das peças em série e não foi medido por quem postou; a faixa da Mean Well (5,75-6,75 V, relatório 01) continua sendo a referência. Isso só reforça o conselho da rodada 1 de capturar os picos na partida.
5. VERIFICADO a partir de A3: o dono informou em jan. de 2026 que o sintoma do religamento persistiu depois de um recapeamento profissional da fonte. Não se sabe quais capacitores foram trocados, então os pequenos do primário podem ou não ter sido incluídos.
6. Em A1 #11, as cargas de 12 V ganharam vida quando o conector da SUC foi removido. Se a nossa unidade se comportar igual, anotar se o ventilador e a lâmpada partem ao desligar ou ao religar seria uma observação gratuita que separa "a fonte não sobe com a SUC conectada" de "a SUC não sai do reset".
7. A associação ao driver importa independentemente do hardware (A5/A6): um 815mfp sadio enumera como "Contex hp815mfp IEEE 1394 SBP2 Device" e ainda precisa que o driver de imagem da Contex seja escolhido à mão nos Windows mais novos.

---

## Não lidos / não encontrados

Não lidos:
- Anexos do copytechnet: 12 imagens em A1 (incluindo os dois diagramas de tensão de Kiran Otter), 2 imagens em A5, 3 em A8 e o PDF em A6. O download direto falhou (sem resposta através do proxy); o scraper devolve só os links das miniaturas.
- HP Community: as 4 fotos em C1; o tópico 5708909 (C3) inteiro - arquivado pela HP, sem captura na Wayback, obtenção no arquivo bloqueada.
- Anexos do elforum.info (oscilogramas, capturas do pino 7, o esquema parcial, datasheet, livreto): ausentes das páginas atuais.
- Imagens da Electronica Pascual (5): links mortos do Dropbox.
- Página Q1261-60001 da impactcomputers.com: falha ao obter. Anúncio da thebestpartinc.com: não aberto.
- Links dentro dos tópicos que não foram abertos nesta rodada: o PDF de especificação da Mean Well e o link da Mouser em B (dados de produto, cobertos no relatório 01); a página do kit de medidor de ESR em B; o download antigo do Contex WIDEsystem em A6; o link da LPS para a placa de interface e o link do ManualsLib para o Cougar 36 em A1 (o ManualsLib estava bloqueado na rodada 1 e não foi tentado de novo); o link da Wide Image Solutions em A2 (lido na rodada 1); o link do YouTube em A3; widescansystems.com.
- A busca interna do copytechnet não pôde ser usada; podem existir outros tópicos de Plotterguy ou Kiran Otter sobre estes scanners que a busca na web não encontrou.

Buscados e não encontrados (cerca de 20 buscas; palavras-chave em inglês, sueco, romeno, espanhol, português, polonês, alemão, russo e chinês):
- Nenhum outro tópico sobre "PPQ-1003", "PPQ-1003D", "PPQ-1003-R4", "PPQ-100" no Reddit, badcaps, EEVblog, elektroda, mikrocontroller.net, radiokot, monitor.net.ru, hobbielektronika, yoreparo ou sites chineses. As buscas em russo e chinês devolveram só lojas e análises sem relação.
- Nenhum tópico no fixyourownprinter, printertechs ou plottertechs sobre o scanner 815mfp / cc800ps / 4200.
- Nenhum tópico de fórum citando Q1278-60072, Q1261-60001 ou Q1278-60015 com descrição de defeito; só anúncios de peças.
- Nenhum tópico sobre scanners Contex Cougar / Chameleon / Chroma / Crystal / Magnum com defeito de fonte; só páginas de manual de serviço.
- Nenhum caso publicado, em qualquer idioma, em que um componente citado tenha resolvido uma partida intermitente de uma PPQ-1003D, e nenhum em que a troca da fonte inteira tenha sido informada como solução do sintoma do religamento.
- Nenhum esquema da PPQ-1003. Cat6 (D1) diz que desenhou um; não está online no tópico.
