# 33 — Farejar o barramento FireWire durante o Código 10

Tema: ver os pacotes reais entre o PC e o scanner (nosy/PCILynx, analisadores, captura com dois computadores) e saber o que procurar na captura.
Não repito os relatórios 03, 27 e 36 nem `analysis/links/03-firewire-imdb-sbp2.md`; uso as hipóteses H1–H5 desse último.
Data: madrugada de 6/dez/2026. Só leitura e pesquisa.

Rótulos: **FATO** = lido na fonte citada. **DEDUÇÃO** = conclusão minha. **IDEIA** = caminho sem prova, com o primeiro teste barato. **NÃO VERIFICADO** = não conferido.

---

## Resumo

1. O farejador "de verdade" (nosy) exige placa com chip TI PCILynx, hoje rara. Não achei à venda no Brasil. Prioridade baixa.
2. Dá para ter quase a mesma informação de graça, ouvindo **as duas pontas**: o console do scanner (lado do alvo) + um registro no computador (lado do PC).
3. No PC: Linux atual tem *tracepoints* de FireWire (pacotes assíncronos, bus reset, self-ID). No Windows: o Bus Hound (grátis no Windows 10/11) registra operações 1394 e comandos SCSI.
4. Achado útil: o chip do scanner busca o ORB de LOGIN **sozinho**; só depois o firmware age (lê o EUI-64 do PC). Ver a busca **sem** as leituras do EUI-64 aponta direto para H1/H2 (interrupção ou erro de self-ID).
5. A tabela "o que procurar" (seção D) vale para qualquer método: nosy, Linux, Bus Hound ou console.

---

## Achados

### A. Nosy e placas PCILynx

- **FATO.** O nosy é um driver do Linux que usa uma placa TI PCILynx (TSB12LV21/A/B) como "analisador de barramento de baixo custo". O PCILynx não é OHCI. Placas conhecidas: IOI-1394TT (PCI), Unibrain Fireboard 400 PCI Lynx-2, Newer Technology FireWire 2 Go (CardBus) e a FireWire da placa-mãe do Power Mac G3 azul e branco e do G4 com vídeo PCI. Fonte: `drivers/firewire/Kconfig` do Linux, https://github.com/torvalds/linux/blob/master/drivers/firewire/Kconfig
- **FATO.** O driver só reconhece o ID PCI 104C:8000 (PCILynx) e põe o chip em "snoop mode". Fonte: `drivers/firewire/nosy.c`, https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/nosy.c
- **FATO.** O programa `nosy-dump` (em `tools/firewire/` do kernel, compila com `libpopt`) tem as opções `-v` (detalhado), `-x` (hexa), `--view=transaction`, `-o arquivo` (gravar) e `-i arquivo` (reler depois). Decodifica cabeçalhos, códigos ack/rcode, self-ID e pacote de configuração de PHY. Só decodifica o protocolo FCP (áudio/vídeo); **SBP-2 tem de ser lido à mão**. Fonte: `tools/firewire/nosy-dump.c`, https://raw.githubusercontent.com/torvalds/linux/master/tools/firewire/nosy-dump.c
- **FATO.** Placas OHCI comuns descartam no hardware pacotes assíncronos endereçados a outro nó; PCILynx consegue ver o tráfego entre dois outros nós. A montagem é: PC com Windows + aparelho + um terceiro PC Linux com PCILynx no mesmo barramento. Na época (2011) a IOI ainda vendia a IOI-1394TT por cerca de US$ 100. Fonte: J. Woithe, "Playing with fire", LCA 2011, http://www.atrad.com.au/~jwoithe/lca2011/lca2011_firewire_analysis_talk.pdf
- **FATO.** A Apple distribuía grátis o FireBug, analisador que roda em Mac com PCILynx (G3 azul e branco, primeiro G4, Mac com placa PCI ou CardBus PCILynx). Analisador de bancada citado na mesma conversa: CATC FireInspector, cerca de US$ 16 mil (2005). Fonte: lista linux1394-devel, "Bus analyzers", abril/2005, https://sourceforge.net/p/linux1394/mailman/linux1394-devel/thread/716FB80B-85CD-4346-A3CC-F9743178EBE8@mac.com/
- **FATO.** A página da IOI-1394TT (PCILynx-2 TSB12LV21B, 3 portas) ainda existe no site do fabricante. Fonte: https://ioi.com.tw/spec/cat_106/1060006.htm
- **NÃO VERIFICADO.** Se a IOI ainda vende a placa. Não achei placa PCILynx anunciada no Brasil. Há anúncios de Power Mac G3 usados no Mercado Livre (https://lista.mercadolivre.com.br/apple-power-mac-g3-usado), mas não conferi se algum é o azul e branco, nem se ele roda o FireBug ou um Linux PowerPC atual com o nosy.
- **DEDUÇÃO.** Pelas regras (compras só no Brasil), o nosy só vale se um G3 azul e branco aparecer barato ou emprestado. Não é caminho para segunda-feira.
- **DEDUÇÃO.** Um terceiro nó muda o barramento: muda o número de nós no self-ID ("of N nodes" no console), o gap count e talvez quem é raiz. Isso pode mascarar ou criar falha. Toda captura com terceiro nó deve ser repetida sem ele.

### B. Captura de graça: o lado do PC

**Linux (PC VIA ou outro).**
- **FATO.** O kernel atual tem tracepoints do subsistema `firewire`: pedidos e respostas assíncronos que saem e chegam (`async_request_outbound_*`, `async_response_inbound`, `async_request_inbound`, `async_response_outbound_*`), pacotes de PHY, bus reset (`bus_reset_initiate/handle`) e `self_id_sequence`; o `firewire_ohci` tem `self_id_complete` e `irqs`. Fonte: `include/trace/events/firewire.h` e `firewire_ohci.h`, https://raw.githubusercontent.com/torvalds/linux/master/include/trace/events/firewire.h ; série de patches de abril/2024, https://lists.openwall.net/linux-kernel/2024/04/29/1490
- **NÃO VERIFICADO.** Em qual versão exata cada tracepoint entrou (série de 2024; usar kernel 6.11 ou mais novo por segurança).
- **FATO.** No `firewire-sbp2`, o ORB e o buffer da resposta de login ficam em memória mapeada por DMA; a FIFO de status é um tratador de endereço em software. Fonte: `drivers/firewire/sbp2.c` (linhas ~565-600 e ~973), https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- **DEDUÇÃO.** Por isso os tracepoints mostram a escrita do PC no management agent e a escrita de status do scanner, mas **não** mostram o scanner lendo o ORB, nem o scanner lendo o EUI-64 do PC, nem a escrita da resposta de login: isso o controlador OHCI responde sozinho, sem passar pelo software. Essas três coisas aparecem no console do scanner (seção C).
- Comando típico (conhecimento geral, NÃO VERIFICADO neste PC): `sudo trace-cmd record -e firewire -e firewire_ohci` antes de ligar o cabo, depois `trace-cmd report`. Junto: `dmesg -w`.

**Windows.**
- **FATO.** O Bus Hound é um "analisador de barramento por software": captura no próprio PC, por driver, operações 1394 de leitura/escrita/lock, transferências isócronas e bus resets, e decodifica comandos SCSI e dados de sense. Captura também a partida do sistema. Fonte (página antiga da Perisoft, espelho): https://www.sao.ru/hq/sts/othe/bushou/details.htm
- **FATO.** A versão grátis atual (8.0) limita a quantidade de dados capturados, sem registro nem prazo. Roda no Windows 10 e 11; versões antigas do Windows só para quem comprou a versão completa. Fonte: https://perisoft.net/bushound/
- **NÃO VERIFICADO.** Se o Bus Hound mostra o LOGIN SBP-2 em si (que é feito dentro do `sbp2port.sys`) ou só os comandos SCSI acima dele.
- **FATO.** Em 2005, na lista linux1394, indicaram o IrpTracker da OSR para ver o que um driver Windows pede ao driver de barramento 1394. Fonte: mesma thread da lista linux1394-devel.
- **IDEIA (custo zero).** No PC VIA, um Windows 10 64 bits já basta para ver o **login**, mesmo sem driver de scanner: o `sbp2port` é da Microsoft e faz o login antes de procurar o driver de cima. Sem driver, o esperado é Código 28 no nó de imagem, não Código 10. Montagem: driver 1394 Legacy (relatório 03) + Bus Hound grátis + "Problem status" do Windows 10. Primeiro teste: ligar o scanner e ver se o nó "SBP2 Device" fica sem erro. Se o nó SBP-2 der Código 10 até no Windows 10, o problema não é o driver Contex/HP.

### C. O lado do scanner: o console já é meio farejador

- **FATO (repositório).** O console imprime "pfi1 bus reset", "bus ID…, node ID… of N nodes, error code…", "pfi1 SBP LOGIN" com o EUI-64 do PC, "MAN TX ERROR", "auto bus reset" (a cada ~20 s sem comando), "reconnect time-out" e os comandos SCSI recebidos. Algumas linhas só com nível de depuração ≥ 1 ou 2. Fonte: `analysis/links/03-firewire-imdb-sbp2.md` §6.1.
- **DEDUÇÃO.** Console gravado (com horário) + registro do PC (Linux ou Bus Hound) = captura dos dois lados. Cobre quase tudo o que o nosy daria, menos os códigos ack de cada pacote.
- **NÃO VERIFICADO.** O comando que ajusta o nível de depuração no console (o `analysis/links/03` diz que está em `console.md`; não encontrei nesta leitura).

### D. O que procurar na captura

Valores do scanner tirados da análise do firmware (`analysis/links/03` §3 e §4.3, FATO). Endereços dos registradores de agente são do padrão SBP-2 (conhecimento geral, NÃO VERIFICADO numa fonte nesta noite).

| # | O que deve aparecer | Se não aparecer ou vier errado (DEDUÇÃO) |
|---|---|---|
| 1 | Bus reset e self-ID: N nós, mesmo gap count em todos, scanner com "link active" | Self-ID com erro → o firmware descarta o login (H2). Console mostra "error code" ≠ 0 |
| 2 | Pacote de configuração de PHY do PC (ajuste de gap count/raiz) | Só anotar. Mudança logo antes da falha merece atenção (KB 329256, relatório 27) |
| 3 | PC lê a Config ROM do scanner (FFFF F000 0400…): 0x0420…, "1394" (0x31333934), vendor 0x0008C3, Unit_Spec 0x609E, Command_Set 0x0104D8, management agent em 0x4000 quadlets | Já funciona em todos os PCs. Conferir o CRC do cabeçalho (defeito H5): se o PC reler a ROM várias vezes, suspeitar |
| 4 | PC escreve 8 bytes (endereço do ORB) no management agent do scanner, FFFF F001 0000 | Não aparece → o PC nem tenta o login. Problema no Windows antes do SBP-2 |
| 5 | Scanner lê o ORB de LOGIN da memória do PC (leitura em bloco). O chip faz isso sozinho | Não aparece → chip parado (Bsy0, ack_busy) ou não inicializado |
| 6 | Scanner lê o EUI-64 do PC: duas leituras de quadlet em FFFF F000 040C e 0410 | Item 5 sim e item 6 não → a CPU do scanner não reagiu: **H1 (interrupção) ou H2**. É o divisor mais útil da captura |
| 7 | Scanner escreve a resposta de login (12 bytes: 0x000C0000, 0x0000FFFF, 0xF0010040) | Falta com o item 6 presente → o PC não respondeu ou recusou (olhar ack/rcode). "MAN TX ERROR" no console |
| 8 | Scanner escreve 8 bytes de status na FIFO do PC; o 1º quadlet começa com 0x41, status 0 | Status 8 = recursos indisponíveis (outro PC já logado); 4 = acesso negado num RECONNECT |
| 9 | PC escreve no agente de comando (base FFFF F001 0040; ORB_POINTER em +8, DOORBELL em +0x10) e o scanner lê ORBs com INQUIRY (0x12), TEST UNIT READY (0x00)… | Login ok e nada depois → o Windows parou acima do SBP-2. Em ~20 s virá "auto bus reset" (H3) |
| 10 | Respostas: INQUIRY e TEST UNIT READY bons; READ/WRITE BUFFER, SEND DIAGNOSTIC com CHECK CONDITION chave 4 se houver erro de hardware ativo | Código 10 logo após um CHECK CONDITION → sustenta H4 |
| 11 | Bus reset a cada ~20 s iniciado pelo scanner (bit "initiator" no self-ID dele) | Confirma H3. Ver se o PC manda RECONNECT em menos de 1 s |
| 12 | Códigos ack nas escritas do scanner para o PC | `ack_type_error` numa escrita em bloco para o PC VIA reforçaria a hipótese do max_rec/EEPROM do relatório 27. `ack_busy` repetido do scanner aponta para Bsy0 ligado |

- **DEDUÇÃO.** Os itens 5, 7 e 12 só se veem com nosy (ou parcialmente no console). Os itens 4, 8, 9, 10 e 11 se veem com Linux ou Bus Hound. O item 6 se vê no console ("SBP LOGIN … EUI64").

---

## O que isso muda para a CAMP

1. **Não comprar analisador nem caçar placa PCILynx agora.** Custo e risco altos, ganho pequeno sobre o método das duas pontas.
2. **Toda sessão de teste FireWire deve gravar o console do scanner** (programa de terminal com registro em arquivo e horário), com o nível de depuração mais alto que for seguro. Achar o comando do nível em `console.md` antes de segunda.
3. **No teste Linux (já previsto no relatório 03, Passo 9),** gravar também os tracepoints `firewire` com `trace-cmd`, além do `dmesg`. Kernel 6.11 ou mais novo (pendrive de distribuição atual).
4. **Teste novo de custo zero no PC VIA:** Windows 10 + driver 1394 Legacy + Bus Hound grátis, só para ver se o nó SBP-2 faz login sem o driver do scanner (seção B, IDEIA).
5. **Ler a captura pela tabela D.** O divisor principal é o item 6: ORB buscado mas EUI-64 não lido = olhar a interrupção da IMDB/J21 (H1) e o "error code" do self-ID (H2), não o Windows.
6. **Se um Power Mac G3 azul e branco aparecer barato ou emprestado** (hackerspace, colecionador), vale testar o FireBug ou o nosy. Fora isso, esquecer.

---

## Fontes

- Linux `drivers/firewire/Kconfig` (nosy, placas PCILynx): https://github.com/torvalds/linux/blob/master/drivers/firewire/Kconfig
- Linux `drivers/firewire/nosy.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/nosy.c
- Linux `tools/firewire/nosy-dump.c`: https://raw.githubusercontent.com/torvalds/linux/master/tools/firewire/nosy-dump.c
- Linux `include/trace/events/firewire.h` e `firewire_ohci.h`: https://raw.githubusercontent.com/torvalds/linux/master/include/trace/events/firewire.h
- Patches de tracepoints (abril/2024): https://lists.openwall.net/linux-kernel/2024/04/29/1490
- Linux `drivers/firewire/sbp2.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- J. Woithe, "Playing with fire", LCA 2011: http://www.atrad.com.au/~jwoithe/lca2011/lca2011_firewire_analysis_talk.pdf
- linux1394-devel, "Bus analyzers" (FireBug, IrpTracker, FireInspector), 2005: https://sourceforge.net/p/linux1394/mailman/linux1394-devel/thread/716FB80B-85CD-4346-A3CC-F9743178EBE8@mac.com/
- IOI-1394TT (PCILynx-2): https://ioi.com.tw/spec/cat_106/1060006.htm
- Bus Hound, página atual: https://perisoft.net/bushound/
- Bus Hound, detalhes (página antiga, espelho): https://www.sao.ru/hq/sts/othe/bushou/details.htm
- Mercado Livre, Power Mac G3 usado (busca, não conferida): https://lista.mercadolivre.com.br/apple-power-mac-g3-usado
- Repositório: `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md`, `/home/claude/repo/docs/pt-BR/hp815mfp-achados.md`
- Relatórios desta pasta: 03, 27, 36
