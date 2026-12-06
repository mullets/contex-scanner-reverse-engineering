# 13 - Manuais de serviço e documentos técnicos: onde estão e o que dizem sobre os dois defeitos

Data: 05→06/dez/2026. Só leitura. Nenhum arquivo do fabricante foi baixado para o repositório nem republicado. Os textos foram lidos na própria página (Scribd, ManualsLib, texto OCR do archive.org) e resumidos.

Rótulos: **FATO** = lido na fonte indicada. **DEDUÇÃO** = conclusão minha. **NÃO VERIFICADO** = não consegui confirmar.

## Resumo

1. Os dois manuais que importam já estão em uso no repositório: o manual de serviço HP (cc800ps/815mfp/4200) e o manual técnico Contex FSG/TSM/001 da família Tx. Achei **cópias públicas novas** de ambos, incluindo o FSG inteiro no ManualsLib, com número de página. Assim dá para citar link público no lugar do arquivo local.
2. Novo para a **partida**: um boletim oficial Contex (FSF/TSB/002, família anterior) diz que a solda do conector de saída da fonte trinca por causa de terminal crimpado frouxo. Isso dá tensão instável. Combina com "só liga reencaixando o J18".
3. Novo para o **Hawk-Eye**: ele usa outra fonte ("SMPS Type 2", sem saída de 3,3 V). Se o mesmo sintoma aparece com fonte diferente, a causa comum pode estar no conector/chicote ou na placa, e não só na PPQ-1003D (dedução).
4. Para o **Código 10**, os manuais não trazem nada além do que o repositório já tem: trocar cabo, depois a placa de interface, rodar o SCANtest 6 teste 7. Não existe documento que trate de FireWire com chip VIA. Os achados novos aqui são as chaves DIP de boot forçado e de autoteste no leitor de smart card, e o roteiro oficial HP para o Windows XP.
5. Nenhum manual traz esquema elétrico, pinagem do J18 nem "modo de serviço" escondido além do SCANtest 6, do modo boot e da chave de autoteste de fábrica.

---

## Achados

### A. Onde estão os documentos

| Documento | Onde (link público) | Já estava no repositório? | Observação |
|---|---|---|---|
| Manual de serviço HP "designjet scanner series" (cc800ps / 815mfp / 4200), 162 p. | Scribd 518970983: https://www.scribd.com/document/518970983/cc800-815-4200-series | Sim (relatório 09) | Tem texto pesquisável na página. É a cópia mais útil. |
| O mesmo manual HP, outra cópia, 138 p. | Scribd 758500706: https://www.scribd.com/document/758500706/Hp-Designjet-815mfp-Cc800ps-4200-Service-Manual | **Não** | Quase sem camada de texto: só o índice aparece. Serve de reserva. |
| Manual técnico Contex FSG/TSM/001 (2.4), com o FSG/MTM/001 de 11/05/2006 (Cougar/Chameleon, Tx 36, Tx 40, Sx, XL), 258 p. | ManualsLib 1216078: https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html ; outra entrada: https://www.manualslib.com/manual/3840253/Contex-Chameleon-Tx-36.html ; Scribd 252620203: https://www.scribd.com/document/252620203/FSG-TSM-001-2-4 | Scribd sim; **ManualsLib não**. O texto local `/home/claude/agents/placa/man.txt` é este mesmo manual. | ManualsLib mostra página a página. Fonte p.31-33, SUC p.47, autoteste p.150, códigos p.151-152, dicas p.156, chave de ID p.58, SCANtest p.175-176. |
| Manual de serviço HP T1100mfp / 4500mfp / 4500 Scanner / 820mfp (4ª ed., maio/2007) | archive.org: https://archive.org/details/manualzilla-id-6032719 | **Não** | Família irmã mais nova. Mesmo fluxograma do 815mfp. O texto OCR pode ser lido no navegador. |
| Manual técnico Contex FSF/TSM/001 (1.5c), família anterior (Chroma/Magnum/Panorama/Crystal 40), com boletins FSF/TSB/001-003 | archive.org: https://archive.org/details/manualzilla-id-7248958 | **Não** | Traz o boletim da solda trincada no conector da fonte (seção B). |
| Guia técnico Contex FSH/TSG/001 (HA68A/HB68A/**HC68A** = Hawk-Eye G36), 107 p. | Scribd 272729363: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm | Sim, mas só para o erro 30 | As seções de fonte e de partida não tinham sido lidas (seção B). |
| Guia rápido HP 815mfp / 4200 | HP: https://h10032.www1.hp.com/ctg/Manual/bpp03938.pdf ; cópia OCR: https://archive.org/details/manualzilla-id-7031804 | PDF HP sim; archive.org não | Parte de "nenhum scanner encontrado" e o temporizador de energia do WIDEsystem. |
| Montagem e manutenção de rotina do 4200 | HP: https://h10032.www1.hp.com/ctg/Manual/bpp03946.pdf | **Não** | Não li além do título. Não trata dos defeitos (dedução pelo título). |
| HP "General Scanner Troubleshooting" | https://support.hp.com/us-en/document/c00123715 | **Não** | Trata só de sujeira, horas da lâmpada e teste de ruído. Não ajuda nos dois defeitos. |
| HP, software do scanner para Windows XP (descrição, instalação, suporte) | https://support.hp.com/us-en/document/c00700915 ; https://support.hp.com/us-en/document/c00700927 ; https://support.hp.com/us-en/document/c00700957 | **Não** | Roteiro oficial de instalação no XP (seção C). |
| HP "Scanner not Found" (software 3.0.1) e c00014045 | https://support.hp.com/ee-en/document/c00264132 ; https://support.hp.com/us-en/document/c00014045 | Sim | Nada novo. |
| FAQ Vidar/Contex do painel (Continuous Self-Test, modo boot) | https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf | Sim (relatórios 04 e 09) | Nada novo. |
| Vendedores do manual HP (emanuals, smpcshop, 2manuals, LPS a US$ 19,99) | ex.: https://www.lpscomputer.com/pages/designjet-service-manuals | — | **Não comprar.** Há cópias grátis, e a regra é só comprar no Brasil. |
| "Designjet-Scanner-4200-Service-Manual.pdf" no edplace.com | https://www.edplace.com/userfiles/image/files/Designjet-Scanner-4200-Service-Manual.pdf | — | Parece isca de spam: o trecho da busca mistura textos sem sentido. **Não abrir.** (NÃO VERIFICADO) |
| ManualsLib Contex HD5450, modo boot de firmware | https://www.manualslib.com/manual/698694/Contex-Hd5450.html?page=57 | Sim (página 58) | Outra família. |
| Área restrita da Contex (guias de serviço, boletins) | https://contex.com/support/service-information | Sim | Precisa de senha. Não tentei entrar. |

Não achei no archive.org nem no ManualsLib nenhum manual HP específico do 815mfp além dos já listados. A busca no archive.org devolveu também um item "Contex®" (manualzilla 6399421), mas é um produto odontológico, sem relação.

### B. Defeito 1: partida (só liga reencaixando o J18)

**B1. O que os manuais mandam fazer quando o scanner não liga**
- FATO (FSG/MTM/001, 7.4, ManualsLib p.156): conferir a ligação da fonte, conferir se todos os conectores estão bem encaixados, medir a fonte e medir as tensões nas placas LME, CBE/CBF, IMB/IMD e SUC. É só isso. https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=156
- FATO (manual HP, problema 19, Scribd 518970983): scanner "morto" (sem ventilador, sem LED) → verificar e, se preciso, trocar 1) a fonte e 2) a "Driver Board". Se trava com todos os LEDs acesos → apagar o parameter block, atualizar o firmware e depois trocar a placa principal. O manual HP 4500 (archive.org 6032719) repete o mesmo fluxo.
- FATO, detalhe novo: o manual HP usa "Driver Board" para duas placas. Em "Adjusting the Driver Board" (P2, LED3, LED4) é a LME (placa da lâmpada e do motor). No teste 7 e onde diz que os valores de stitching ficam na flash da "Driver Board", é a SUC: o manual Contex diz que o teste 7 testa SUC e CBE/CBF e que os parâmetros ficam na flash da SUC. (Scribd 518970983; FSG 3.7.3, 3.7.8, 10.1.7)
- DEDUÇÃO: no problema 19, "Driver Board" provavelmente é a LME, porque ventilador e lâmpada dependem dela. Mas o texto é ambíguo. O relatório 09 assumiu LME sem marcar essa dúvida.

**B2. Boletim Contex: solda trincada no conector de saída da fonte (novo)**
- FATO (FSF/TSB/002, 22/09/2003, dentro do FSF/TSM/001, archive.org 7248958): em algumas fontes, a solda do conector de saída P2 trinca. A causa provável é um terminal crimpado com pouca pressão de contato. O pino esquenta, a solda trinca e, em casos extremos, o conector escurece. O efeito é tensão instável, com erros ou diferença de cor entre câmeras. A Contex mandou refazer **todas** as soldas do conector (o início da trinca é difícil de ver a olho nu) e trocar o cabo por um com terminais melhores. Citação curta: "solder joints of the output connector P2 ... tend to crack". https://archive.org/details/manualzilla-id-7248958
- FATO (FSF/TSB/003, 07/06/2005, mesmo documento): a Contex pôs um ventilador na fonte dessa família porque calor e umidade, por longo tempo, às vezes causavam falha.
- FATO: essa família (Chroma/Magnum/Panorama, modelos sem "Tx") tem outra fonte: saídas +5,3, +12, −12 e +24 V, conector P2, ajuste VR1. Não é a PPQ-1003D. (mesmo documento, seção 2.3 e o boletim)
- DEDUÇÃO: o mecanismo vale para qualquer conector de força com terminal de estanho. É a explicação mais simples para "reencaixar o J18 faz ligar": cada reencaixe raspa o óxido por um tempo. O repositório já levantou essa hipótese (research/psu/07, linha 5 da tabela). O que muda é que agora há um **boletim do próprio fabricante** com esse defeito numa família irmã.
- DEDUÇÃO: se a ATX "liga sempre" usando outro plugue no lado da fonte, o defeito pode estar no plugue e nas soldas **do lado da PPQ** (CN2/CN3), não no J18. Se usou o mesmo plugue no J18, o lado da placa fica menos provável. O registro de testes não diz qual plugue a ATX usou.

**B3. Hawk-Eye G36 (HC68A): fonte diferente, mesmo sintoma (novo)**
- FATO (FSH/TSG/001, 2.4): o HC68A usa a "SMPS Type 2", com saídas +5,3 V, +12,5 V e +24 V num borne TB2, ajuste VR1 e nenhum fusível trocável. Não tem saída de 3,3 V. Os HA68A/HB68A usam a "SMPS Type 1". https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- FATO (FSH/TSG/001, 2.5-2.6): no HC68A o +3,3 V é gerado na placa LMF e chega às outras placas pela SUx. O +5,3 V e o +12 V vêm da fonte, também passando pela SUx. Pontos de teste da LMF: TP8 +3,3 V, TP9 +5,3 V, TP10 +12 V, TP18 +24 V, TP16 +5,0 V, TP15 +12,0 V.
- FATO (FSH/TSG/001, 5.4): para "não liga", o guia manda as mesmas quatro verificações do FSG.
- DEDUÇÃO: se o Hawk-Eye também só liga reconectando um conector, com uma fonte de outro modelo e sem o regulador de 3,3 V da PPQ, então a causa comum dos dois scanners **não pode ser** um defeito exclusivo da PPQ-1003D. Sobram candidatos comuns: terminais e soldas de conector, o circuito de reset ou partida da placa controladora, ou o ambiente (rede elétrica, umidade, temperatura). Isso não contradiz o teste com a ATX no 815mfp: os dois mecanismos podem existir juntos.
- NÃO VERIFICADO: qual conector o Rafael reencaixa no Hawk-Eye, e se a fonte Type 2 é Mean Well.

**B4. Autoteste e sequência de partida (para ler o painel)**
- FATO (FSG 7.1-7.2, ManualsLib p.150-151): na partida o scanner (1) confere a chave de ID e o smart card (erro 8), (2) faz o autoteste das placas SUC, IMB/IMD e CBE/CBF (erros 40, 50, 60), com todos os LEDs acesos, (3) posiciona o papel, (4) aquece por cerca de 3 minutos (Forward + Reverse juntos pula o aquecimento), (5) corrige o perfil de luz (erro 30) e (6) faz o stitching (erro 32). Durante boot e autoteste: Power amarelo, Diagnostic vermelho, Wait amarelo, Ready amarelo.
- FATO (FSG 7.3.1): Diagnostic piscando + Ready 1x = SUC; 2x = CBE/CBF; 3x = chave de ID inválida; 4x = IMB/IMD; 5x = smart card inválido. Diagnostic + Wait 1x a 4x = falha na correção da câmera A a D. Os três piscando juntos = modo boot.
- FATO (FSG 3.7.7): os três LEDs da placa SUC são só para depuração. O manual diz que o padrão deles não serve para diagnóstico.
- DEDUÇÃO: nada disso é novo para o repositório (roteiro de bancada, research/psu/04). Serve para confirmar a pergunta já aberta: o pisca 2x da sessão 1 é Ready (placa de câmera) ou Wait (câmera B)?

### C. Defeito 2: FireWire com Código 10

**C1. O que os manuais mandam fazer**
- FATO (manual HP, "No scanner found", Scribd 518970983; o manual HP 4500 repete): o scanner liga normalmente? Os cabos USB/FireWire estão bem ligados? Já rodou o disco de recuperação? Se sim: 1) trocar o cabo de interface, 2) trocar a placa de interface. Erro 60-xxx → trocar a placa de interface.
- FATO (FSG 7.4): erros 60-29 a 60-34 e 60-82 a 60-85 = placa IMB/IMD. Rodar o SCANtest 6 teste 7, medir as tensões da placa e trocá-la. (página impressa 154; no ManualsLib deve ser a p.158, pela diferença de 4 páginas vista nas outras seções, NÃO VERIFICADO)
- FATO (FSG 3.9.1 e 3.9.3): pontos de teste da IMD: R34 em cima +5,3 V; +5V_D1 +5,2 V; +3.3V_D1 +3,3 V ±0,1 V; D2 catodo +5,0 V (alimentação do terminador SCSI). Teste funcional: ligar o PC em cada porta, uma de cada vez, e abrir o SCANtest 6 ou o WIDEimage. O diagrama de blocos da IMD mostra controlador IEEE 1394, controlador SCSI e oscilador de 49,152 MHz.
- DEDUÇÃO: o repositório já tem tudo isso (research/psu/04, design/psu-v2/09). Os manuais não citam marcas de controlador no PC. A dica "evitar VIA" vem só de relatos, não de documento HP ou Contex.

**C2. Modo boot forçado e chave de autoteste de fábrica (novo no repositório)**
- FATO (FSG 3.2 e 3.11.4): o firmware vai para a flash da SUC por IEEE 1394, USB ou SCSI, com o programa CtxPrgm. Se o scanner não entra sozinho em modo boot, dá para forçar: desligar, pôr a **SW7** da chave DIP do leitor de smart card em ON e ligar. Depois da gravação, desligar, voltar a SW7 para OFF e ligar. A **SW8** é "reservada para teste de fábrica" e precisa ficar em OFF. As chaves só são lidas na partida. (ManualsLib p.30; a tabela da DIP fica nas páginas impressas 60-61, provavelmente p.64-65 no ManualsLib)
- FATO (FSH/TSG/001, 2.13.4): o Hawk-Eye tem a mesma regra: SW7 = boot forçado, SW8 = autoteste de fábrica, que deve ficar em OFF.
- FATO (FSG 3.7.5): as chaves SW1 e SW2 da SUC dizem ao programa de gravação se o firmware combina com o hardware. Vêm de fábrica e não devem ser mudadas.
- FATO (manual HP 4500, archive.org 6032719): todos os LEDs piscando ao ligar = a última atualização de firmware falhou. O manual avisa que isso é diferente do modo boot especial, em que os LEDs também piscam. A gravação exige ligação direta por FireWire ou USB e "Rescan bus".
- DEDUÇÃO: o registro de testes (sessão 1, linha 10) diz que o Código 10 aparece **também em modo boot**. O código de boot é pequeno e separado do firmware principal. Então o Código 10 não depende do estado de erro nem dos parâmetros do firmware principal. Isso aponta para a placa IMDB, o cabo ou a pilha do Windows com o chip VIA. Bate com o que o iMac (chip TI) mostrou.
- Cuidado: **não** mexer na SW8. A SW7 só serve para gravar firmware, e gravar firmware está fora do plano até o backup duplo.

**C3. Roteiro oficial HP para Windows XP (novo no repositório)**
- FATO (HP c00700927): HP publicou um CD "HP Designjet Scanner Software – Windows XP based" para o 815mfp/4200. Ordem: desligar scanner e impressora do PC; instalar o XP com SP2; instalar o CD; reiniciar; desligar o PC; só então ligar scanner e impressora; ligar o PC; no "Novo hardware encontrado", recusar a busca online, escolher instalação automática e aceitar o aviso de driver.
- FATO (HP c00700957): a HP não dava suporte ao XP. Em serviço, a HP reinstalava o software oficial em Windows 2000.
- DEDUÇÃO: a regra "instalar o software antes de ligar o scanner" é a mesma do guia Contex já citado no repositório. O kit XP do iMac (docs/pt-BR/kit-xp-imac.md) já segue esse espírito. Não achei link público para o CD XP da HP. NÃO VERIFICADO se ainda existe para baixar.

**C4. Guia do usuário HP**
- FATO (bpp03938 / archive.org 7031804): "No scanner was found" → conferir se o scanner está ligado e o cabo FireWire nas duas pontas, depois "Rescan".
- FATO (mesmo guia): o WIDEsystem tem uma aba "Timer" que liga e desliga o scanner sozinho por dia da semana. Ligado à mão, o scanner entra em standby depois de 3 horas. Pelo FSG 7.2, modo de baixo consumo = LED Power vermelho.
- DEDUÇÃO (baixa prioridade): um temporizador antigo gravado no PC original pode deixar o scanner em standby. Não explica o "reencaixar o J18", mas custa nada conferir o LED Power e a aba Timer.

### D. Comparação com o que já existe em /home/claude/repo/research

| Tema | Já estava | O que este relatório acrescenta |
|---|---|---|
| Manual de serviço HP | Lido no Scribd 518970983 (relatório 09) | Segunda cópia (758500706); a ambiguidade de "Driver Board" (LME ou SUC) |
| Manual Contex FSG | Arquivo local man.txt + Scribd 252620203 | **Link público no ManualsLib, com páginas**, que pode ser citado sem publicar o arquivo |
| Manual HP da família 4500/820/T1100 | Não | Localizado no archive.org; mesmo fluxo; nota "todos os LEDs piscando = firmware falhou" |
| Solda e terminais do conector de força | Hipótese técnica (research/psu/07) | **Boletim oficial Contex FSF/TSB/002**, de família irmã |
| Hawk-Eye | Só a identidade HC68A e o erro 30 | Fonte "Type 2" sem 3,3 V; 3,3 V vem da LMF; consequência para o diagnóstico comum |
| Chaves de serviço | Chave de ID do painel; comandos do console J12 | SW7 (boot forçado) e SW8 (autoteste de fábrica) no leitor de smart card; SW1/SW2 da SUC |
| Windows | Kit XP, KBs da Microsoft, c00264132 | Documentos oficiais HP do software XP (c00700915/927/957) |
| Códigos de erro e LEDs | Completo (research/psu/04, roteiro) | Nada de novo |
| Esquemas e pinagem do J18 | Não existem em fonte pública | Continuam sem existir em fonte pública |

---

## O que isso muda para a CAMP

1. **Citar o ManualsLib** (https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html, com o número da página) nos documentos públicos, no Trello e no Hackaday, em vez de citar o `man.txt` local. Ninguém precisa redistribuir o arquivo.
2. **Na bancada de 7/dez, incluir o teste do conector** do boletim FSF/TSB/002. Com a fonte fora do scanner, examinar com lupa as soldas do conector de saída da PPQ (CN2/CN3) e as do J18, e procurar escurecimento nos terminais. Medir a queda em milivolts em cada pino com carga (método já descrito em research/psu/07, linha F). Anotar qual plugue a ATX usou.
3. **Refazer as soldas do conector de saída da PPQ** e trocar os terminais crimpados do chicote (peças JST VH / Mini-Fit compradas no Brasil). Isso já está planejado no design/psu-v2. Agora há um documento do fabricante que justifica a ação, e ela é barata.
4. **Hawk-Eye**: anotar qual conector precisa ser reencaixado e fotografar a etiqueta da fonte "Type 2". Se for o conector de força da placa controladora, isso reforça uma causa comum (conector ou reset da placa), que não é exclusiva da PPQ.
5. **Não** mexer na SW8 do leitor de smart card nem nas SW1/SW2 da SUC. A SW7 (boot forçado) fica guardada para quando houver backup duplo e for preciso regravar firmware.
6. **Não comprar** o manual HP de vendedores no exterior: há cópias grátis no Scribd e no archive.org. Não abrir o PDF do edplace.com.
7. Para o Código 10, os manuais não trazem caminho novo. Seguir o plano atual: testar no iMac (chip TI) e no Linux.

---

## Fontes

Manuais e guias (lidos na página, sem baixar):
- Manual de serviço HP cc800ps/815mfp/4200, Scribd: https://www.scribd.com/document/518970983/cc800-815-4200-series
- Mesmo manual, outra cópia, Scribd: https://www.scribd.com/document/758500706/Hp-Designjet-815mfp-Cc800ps-4200-Service-Manual
- Contex FSG/TSM/001 (2.4), ManualsLib: https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html (dicas p.156: https://www.manualslib.com/manual/1216078/Contex-Cougar-36.html?page=156)
- Contex FSG/TSM/001, outra entrada no ManualsLib: https://www.manualslib.com/manual/3840253/Contex-Chameleon-Tx-36.html
- Contex FSG/TSM/001, Scribd: https://www.scribd.com/document/252620203/FSG-TSM-001-2-4
- Texto local do mesmo manual (arquivo do fabricante, não publicar): `/home/claude/agents/placa/man.txt`, seções 3.2, 3.3, 3.4, 3.7, 3.9, 3.11.4, 7.1-7.4, 10.1
- Manual de serviço HP T1100mfp/4500/820mfp (2007), archive.org: https://archive.org/details/manualzilla-id-6032719
- Contex FSF/TSM/001 (1.5c) com FSF/TSB/002 e 003, archive.org: https://archive.org/details/manualzilla-id-7248958
- Contex FSH/TSG/001 (HA68A/HB68A/HC68A), Scribd: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- Guia rápido HP 815mfp/4200: https://h10032.www1.hp.com/ctg/Manual/bpp03938.pdf e cópia OCR https://archive.org/details/manualzilla-id-7031804
- HP montagem e manutenção de rotina (4200): https://h10032.www1.hp.com/ctg/Manual/bpp03946.pdf

Documentos HP de suporte:
- General Scanner Troubleshooting: https://support.hp.com/us-en/document/c00123715
- Software Windows XP, descrição: https://support.hp.com/us-en/document/c00700915
- Software Windows XP, instalação: https://support.hp.com/us-en/document/c00700927
- Software Windows XP, suporte: https://support.hp.com/us-en/document/c00700957
- Scanner not Found (3.0.1): https://support.hp.com/ee-en/document/c00264132
- Mensagens de erro: https://support.hp.com/us-en/document/c00014045
- Manuseio de mídia (sem relação com os defeitos): https://support.hp.com/us-en/document/bpp03634

Outros:
- FAQ Vidar do painel: https://web.archive.org/web/20070306044454id_/http://support.vidar.com/FAQ/FAQ_oppanel.pdf
- Página Contex do Hawk-Eye: https://contex.com/support/hawkeye/
- Venda do manual HP (só para registro; não comprar): https://www.lpscomputer.com/pages/designjet-service-manuals
- Busca no archive.org (coleção de manuais): https://archive.org/advancedsearch.php

Buscas que não renderam: "FSG/MTM/001" e "6799D129" fora do ManualsLib e do Scribd; o archive.org não tem manual de serviço HP do 815mfp além do guia do usuário; a página TWI da computercareonline (bpp90182) deu 404.
