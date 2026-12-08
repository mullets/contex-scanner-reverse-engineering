# 02 — Windows 2000/XP: como a pilha 1394 + sbp2port enumera e faz login no 815mfp, e onde nasce o C0000185 / Código 10

Estudo de mesa (7→8/dez/2026). Nada foi feito em hardware, e-mail ou fórum. Rótulos: **[fato, fonte]** (lido na fonte citada), **[dedução]** (com a base indicada), **[não verificado]**. O GUID não aparece aqui. Nenhum arquivo do fabricante é publicado.

Complementa (sem repetir): `research/noite-2026-12-06/03-code10-sbp2.md` (KBs, DevCon, filtros), `34-sbp2-login-params.md` (parâmetros Linux/Apple), `35-config-rom-inf.md` (IDs × INF), `36-windows-tracing.md` (setupapi, WIA, `!devnode`), e os irmãos desta pasta `01-firmware-login.md`, `03-config-rom-crc.md` e `08-trace-maximo-login.md`.

**Correção de contexto:** max_rec = 2 no bus-info vale **2^(2+1) = 8 bytes** de payload máximo para escritas em bloco endereçadas ao scanner, e **não** 512 bytes. [fato, guia PC 98 da Microsoft: "max_rec … Defines the maximum payload size of a block-write transaction addressed to the node … equal to 2^(max_rec+1)", https://techshelps.github.io/MSDN/PC98/HTML/08fire98_4.htm; o Linux extrai o campo como `rom[2] >> 12 & 0xf`, `drivers/firewire/core-device.c` v6.12, linha 733]

---

## Resumo

1. **[dedução forte]** No XP, o Código 10 está no **nó filho SBP-2** ("… IEEE 1394 SBP2 Device", IDs `SBP2\…`). Esse filho só existe porque o `sbp2port` já **iniciou** sobre o PDO 1394 da unidade e leu a Config ROM sem recusá-la. Quem dá o Código 10 é o START do filho, e é nele que o `sbp2port` faz o LOGIN.
2. **[dedução forte]** O CRC errado do bus-info **não está impedindo a enumeração** no Windows. Se o `1394bus` recusasse a ROM, não haveria PDO 1394, `sbp2port`, nó `SBP2\` nem nome do modelo. Não existe documento da Microsoft que diga que o `1394bus` confere esse CRC (procurado; nada achado). O Linux antigo apenas **avisava** de CRC errado, "porque há muitas implementações erradas", e cita até o CRC com bytes invertidos da própria Microsoft. Isso não elimina 100% o CRC (ver §3.3, comparação de cache), mas o torna um suspeito fraco para o Código 10.
3. **[fato, log]** O scanner não registra nenhum login (`Login node ID: 3Fh`, 0 erros MT/CT, nenhuma linha `SBP`). Então o C0000185 sai **antes** de o ORB de login ser buscado pelo chip. Há três lugares possíveis: (a) a escrita de 8 bytes no management agent não recebe ack/resposta válida (camada física/link); (b) a pilha do host recusa ou não envia a escrita (por exemplo, por causa de max_rec/velocidade/geração); (c) o `sbp2port` falha numa etapa local antes do login.
4. **[fato]** Unit_Characteristics 0x000A08 dá mgt_ORB_timeout = 10 × 500 ms = **5 s** e ORB_size = **8 quadlets (32 bytes)**. Os dois são normais. max_rec = 2 (8 bytes) é o **mínimo** que o SBP-2 precisa: o host só escreve 4 ou 8 bytes no alvo. Não há folga. Uma pilha que mande mais de 8 bytes, ou que calcule o limite com erro de um bit (2^max_rec = 4), não conseguiria escrever o ORB_POINTER.
5. **[fato, KB 314743]** O XP tem **trace de depuração** dos três drivers: `sbp2port!sbp2debuglevel` (1–4), `1394bus!busdebuglevel` (1–5) e `ohci1394!ohcidebuglevel` (1–6). Só funciona com os **módulos da versão checked**. É o único jeito de o próprio Windows dizer se mandou a escrita do login e com que status ela voltou.
6. **Teste mais decisivo do lado Windows:** XP SP3 com `sbp2port.sys`, `1394bus.sys` e `ohci1394.sys` **checked** da mesma versão, níveis no máximo, captura de DbgPrint, e o console J12 com sci=3 gravando **na mesma tentativa** de Ativar. A linha do `Sbp2Login` com o status do pedido de escrita separa (a), (b) e (c). Alternativa mais barata e equivalente, fora do Windows: a escrita única de 8 bytes pelo Linux (`01-firmware-login.md`).

---

## 1. Como o Windows 2000/XP enumera um aparelho SBP-2

### 1.1 Pilha

| Camada | Driver (XP) | O que faz | Rótulo |
|---|---|---|---|
| Controlador | `ohci1394.sys` (miniport) | DMA OHCI, envio e recepção de pacotes, resposta física a leituras | [fato, MS Learn "The IEEE 1394 Driver Stack": "Before Windows 7, the bus driver was a combination of a port driver (1394bus.sys) and a primary miniport driver … (ohci1394.sys)", https://learn.microsoft.com/en-sg/WINDOWS-HARDWARE/DRIVERS/ieee/the-ieee-1394-driver-stack] |
| Barramento | `1394bus.sys` | Depois de cada bus reset, lê a Config ROM de cada nó (no XP: leituras de quadlet a S100) e cria um PDO por diretório de unidade, com IDs `1394\Vendor&Model` e `1394\UnitSpecId&UnitSwVersion` | [fato, TechNet "Windows 7 1394 Bus Driver": o driver legado "uses asynchronous quadlet reads at S100 speed", https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver; IDs: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices] |
| Unidade SBP-2 | `sbp2port.sys` (via `sbp2.inf`, ID compatível `1394\609E&10483`) | É o driver do PDO 1394. Cria os PDOs filhos, um por LUN, e devolve os IDs `SBP2\Vendor&Model&CmdSetIdn`, `SBP2\Gen`, `Gen`, `SBP2\n&d`. Para os filhos, é a "porta" SCSI | [fato, MS Learn: "The SBP-2 port driver returns these four identifiers…"; casamento com `1394\609E&10483`: repositório, `35-config-rom-inf.md` §4] |
| Função | Driver de imagem da Contex (`scsiscan.sys` + INF da Contex) | Fica sobre o filho `SBP2\…` e manda SRBs/CDBs | [fato, registro de testes 7/dez linha 154: "driver Contex A/S 3.0.4.2127 (não assinado; usa scsiscan.sys)"] |

- **[fato, MS Learn, "Device Object Example for an IEEE 1394 Controller"]** "The IEEE 1394 storage port driver translates SRBs from the CD-ROM class driver into SBP2 commands … The interface this driver presents … is identical to that presented by the SCSI port/miniport driver." https://learn.microsoft.com/en-us/windows-hardware/drivers/storage/device-object-example-for-an-ieee-1394-controller
- **[fato, OSR 2003, trace checked de um XP]** Nomes de funções que aparecem no trace: `Sbp2Get1394ConfigInfo` ("Error 80000011 while trying to get configuration info"), `Sbp2Login` ("login status received"), `Sbp2PnpDeviceControl`, `Sbp2ScsiRequests`. https://community.osr.com/t/1394-sbp2-question-need-help-interpreting-debug-trace-from-1394-sbp2-drivers/16760
- **[fato]** A Microsoft **não** publicou o código do `sbp2port`. As amostras 1394 do WDK são só `1394vdev.sys` e `1394diag.sys`. https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/1394-samples-and-diagnostic-tools. **[não verificado]** Não existe amostra `sbp2port` no WDK/DDK. A afirmação acima se baseia nessa página e nas buscas desta noite; o fluxo da §1.2 é reconstruído, não lido em código.

### 1.2 Sequência provável no XP (o que acontece em cada momento)

| Passo | Quem | Tráfego no cabo | Evidência no nosso caso |
|---|---|---|---|
| 1. Bus reset, self-ID, gap count | `ohci1394`/`1394bus` | Pacotes de PHY; o host costuma provocar um 2º reset (otimização de gap/raiz) | [fato, console] "bus reset … of 2 nodes" seguido de outro "bus reset … of 2 nodes" a cada ligação do cabo |
| 2. Leitura da Config ROM | `1394bus` | Leituras de quadlet em FFFF F000 0400+; o TSB43AA82 responde **sozinho**, sem a CPU | [fato] o Windows mostra nome e IDs. [fato, links/03 §3] a ROM é servida pelo chip depois de ROMValid |
| 3. PDO 1394 + instalação do `sbp2port` | PnP | nenhum | [dedução] automático (`sbp2.inf`) |
| 4. START do PDO 1394 → `sbp2port` lê a configuração (`Sbp2Get1394ConfigInfo`) e cria os filhos | `sbp2port` → `1394bus` | provavelmente nenhum (dados do cache do bus) [não verificado] | [fato] o nó filho aparece como "IEEE 1394 SBP2 Device" (Código 1 sem driver no Win2000, registro linha 154) |
| 5. Instalação do driver de função no filho | setupapi | nenhum | Código 28/1 antes; depois do INF da Contex, START |
| 6. **START do filho → LOGIN** | `sbp2port` | Aloca endereços no host (resposta de login, FIFO de status). Escreve **8 bytes** (ponteiro do ORB) em **FFFF F001 0000**. O alvo **busca** o ORB (leitura de bloco de 32 bytes no host), **lê** o EUI-64 do host (FFFF F000 040C/0410) e **escreve** a resposta (12 bytes) e o status (8 bytes) no host | [fato, links/03 §4.3] lado do scanner. [fato, log] **nada disso aconteceu**: sem AgntWr/MOREnd, login node 3Fh |
| 7. Depois do login: INQUIRY etc. | `scsiscan`/Contex | ORB_POINTER, doorbell | não chegou |

**[dedução]** O Código 10 = falha do IRP_MN_START_DEVICE do filho (CM_PROB_FAILED_START), já documentado no repositório (`03-code10-sbp2.md` §A). O evento `sbp2port` com C0000185 no momento do "Ativar" (registro, 16h57) cai no passo 6. Com o scanner "sem login nenhum" (sci=3, `show scsi status`), a falha fica **entre** o `sbp2port` decidir fazer login e o chip receber uma escrita válida no agente.

## 2. De onde pode vir STATUS_IO_DEVICE_ERROR (0xC0000185)

### 2.1 Como ler o evento (para tirar mais do que "C0000185")

- **[fato, MS Learn, IO_ERROR_LOG_PACKET]** Os campos estão nesta ordem: `MajorFunctionCode, RetryCount (UCHAR); DumpDataSize, NumberOfStrings, StringOffset, EventCategory (USHORT); ErrorCode (NTSTATUS); UniqueErrorValue (ULONG); FinalStatus (NTSTATUS); SequenceNumber; IoControlCode; DeviceOffset; DumpData[]`. "UniqueErrorValue: A driver-specific value that indicates where the error was detected in the driver." "FinalStatus: Specifies the NTSTATUS value to be returned for the operation." https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_io_error_log_packet
- **[dedução, pelo alinhamento natural da estrutura]** Na aba "Dados" do Visualizador de Eventos (modo **Palavras**), o offset 0x0C é o ErrorCode. Seus 16 bits baixos são o **número do evento** (9 = tempo esgotado, 11 = erro de controlador, 15 = não pronto, na família dos drivers de porta; descrições: KB 154690, https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/154/690.HTM). O offset 0x10 é o **UniqueErrorValue**, que diz **em que ponto do sbp2port** a falha foi detectada. O offset 0x14 é o FinalStatus (provavelmente o C0000185). Depois de 0x28 vem o DumpData, que o driver pode encher com o status do pedido 1394 que falhou.
- **Ação:** fotografar ou exportar o evento inteiro (ID, descrição e **todas** as palavras de dados) de pelo menos 3 tentativas. Se o UniqueErrorValue e o DumpData mudarem conforme a condição (cabo, porta, fonte), isso já separa os ramos internos do driver, mesmo sem código-fonte.

### 2.2 Árvore de pontos de falha (todos **[hipótese]**, base indicada)

| # | Onde | Mecanismo | Compatível com "chip sem AgntWr, sem login"? | Como separar |
|---|---|---|---|---|
| W1 | Escrita do login no cabo | Pacote corrompido ou ack perdido (PHY, alimentação, terra). O host recebe ack ausente/erro, e o `ohci1394` completa o pedido com erro → `sbp2port` → C0000185 | **Sim**: o chip descarta pacote com CRC ruim, sem AgntWr | Trace checked (status do pedido de escrita) ou escrita única pelo Linux (ack/rcode). HdrErr no reg. 0Ch do chip lido **logo após** a tentativa |
| W2 | Escrita chega, mas é recusada pelo link | ack_busy (Bsy0) ou tipo/endereço inválido | Em parte: Bsy0 = 0 no instantâneo das 17h02 [fato] | O trace mostraria ack_busy/rcode |
| W3 | **O host não envia a escrita** | A pilha calcula o payload máximo do nó a partir de max_rec = 2 / max_ROM = 0 / link_spd = 0 e recusa ou divide o bloco de 8 bytes; ou geração trocada por bus reset no meio | **Sim**: nada sai no cabo | Trace checked (o pedido sai com STATUS_INVALID_PARAMETER/INVALID_GENERATION antes do cabo?). Linux/Mac logando (pilhas sem essa lógica). **[não verificado]** que o `1394bus` aplique max_rec a pedidos de clientes |
| W4 | Etapa local do `sbp2port` antes do login | Falha ao alocar endereços, ao ler a configuração (como o `Sbp2Get1394ConfigInfo` "Error 80000011" do relato OSR) ou ao interpretar uma chave (faltam 3Bh/3Ch/8Dh) | Sim | Trace checked; UniqueErrorValue do evento |
| W5 | Login enviado e sem resposta em 5 s (mgt_ORB_timeout) | O alvo não buscou o ORB | Sim (mesmo sintoma do W1) | Esperado: evento de **tempo esgotado** (STATUS_IO_TIMEOUT, C00000B5), não C0000185. **[dedução]** O C0000185 sugere um erro **devolvido** pela pilha, não um prazo esgotado. Fraco: a tradução interna é desconhecida |
| W6 | CRC do bus-info | O `1394bus`/`sbp2port` marca a ROM como inválida e recusa o login | Sim, em tese | Ver §3. Teste do CRC corrigido em RAM (`03-config-rom-crc.md` §5, só com aprovação) |

**[dedução]** O W5 puro (o host manda, o alvo ignora) é pouco provável para um chip cujo agente de gerenciamento é **hardware** (MAgtVld = 1, MAgtBsy = 0). Uma escrita válida em FFFF F001 0000 dispara a busca do ORB sem a CPU. Restam W1/W2 (cabo → chip) e W3/W4 (host não manda). **Só o trace do host ou um analisador separa os dois grupos.**

## 3. CRC errado no bus-info: o Windows ignora, rejeita ou só o 1394bus vê?

### 3.1 O que se sabe

- **[fato, `03-config-rom-crc.md`]** Gravado EBE1, correto 848B sobre crc_length = 0x20. Os outros CRCs conferem. Todos os snapshots são do **mesmo boot** (572).
- **[fato]** Nenhuma página da Microsoft sobre o barramento 1394 (pilha legada ou 1394ohci, cache, leitura da ROM) fala em conferir CRC. O critério de reutilização do cache documentado para o Windows 7 é: "node_vendor_id, chip_id-hi, and chip_id-lo … match", e depois "generation". https://learn.microsoft.com/en-us/previous-versions/windows/drivers/ieee/retrieving-the-contents-of-a-ieee-1394-node-s-configuration-rom
- **[fato, Linux v2.6.36 `drivers/ieee1394/csr1212.c`, linhas 1054–1071]** A pilha antiga do Linux conferia o CRC e **só avisava**: "Apparently there are many different wrong implementations of the CRC algorithm. We don't fail, we just warn". Ela aceitava também o `csr1212_msft_crc16`, com o comentário "Microsoft computes the CRC with the bytes in reverse order" (linha 118). https://raw.githubusercontent.com/torvalds/linux/v2.6.36/drivers/ieee1394/csr1212.c
- **[fato, LKML 2008]** Uma webcam com "IEEE 1394 device has ROM CRC error" no Linux "works under Windows". https://lkml.iu.edu/hypermail/linux/kernel/0805.0/0126.html
- **[fato, `03-config-rom-crc.md` T1]** O firewire-core atual do Linux não confere CRC.

### 3.2 Conclusão

- **[dedução forte]** O `1394bus` do XP não rejeita o nó por CRC: o PDO, o `sbp2port`, os filhos `SBP2\…` e o texto "Contex / hp 815mfp" existem. Uma rejeição precisaria estar **dentro do `sbp2port`**, só no START do filho. Isso seria um comportamento estranho, porque o `sbp2port` recebe a configuração já interpretada do barramento [não verificado].
- **[dedução]** O argumento histórico também pesa: o mesmo defeito (rotina herdada do 6G_1094 de 2005, `03-config-rom-crc.md` §3) estaria em todo 815mfp/4200 com esse firmware, inclusive nos que funcionaram com o PC de painel HP em Windows 2000. Limite: não se sabe se **este** Executable 1335 já funcionou nesta unidade (o PMB formato 3→2 sugere troca de firmware).

### 3.3 O único caminho plausível para o CRC atrapalhar (hipótese nova, testável)

- **[fato, 6G_1094]** O CRC é calculado sobre 4 KB de **pilha** e é recalculado a cada vez que o chip é reinicializado (BACDC → BA98C, inclusive no "auto bus reset" e no "MAN TX ERROR", links/03 §4.2–4.3).
- **[dedução]** Se a pilha tiver outro conteúdo na reinicialização seguinte, o quadlet 0 da ROM **muda sem o GUID mudar**. Uma pilha de host que compara o bus-info inteiro para decidir "mesmo aparelho ou ROM nova" veria uma **ROM trocada** depois do reset. O Linux faz isso: `compare_configuration_rom` usa `memcmp` dos 6 primeiros quadlets (`core-device.c` v6.12, linhas 992–1001). O efeito seria tratar como remoção e chegada de um aparelho novo, o que no Windows pode virar "removido/parado" no meio do START. Compare com o relato OSR: "Device removed/stopped … aborting".
- **Contra:** o log de 7/dez não mostra nenhuma reinicialização do chip depois do boot (sem "auto bus reset", sem "re-initializing" após os bus resets). Nesse cenário a ROM não muda durante a sessão.
- **Teste barato (só leitura):** com sci=3 já gravado, anotar o `WRITE CONFIG ROM 00:` de **cada** boot e de cada reinicialização. Se o EBE1 variar, o caminho acima fica vivo. Se for sempre EBE1, o CRC fica reduzido a uma divergência estática, que nenhum host documentado rejeita.

## 4. Unit_Characteristics, ORB_size, max_rec e as chaves ausentes

| Campo | Valor | Leitura | Efeito de um valor inadequado | Nosso caso |
|---|---|---|---|---|
| Unit_Characteristics (3Ah), bits 15–8 | 0x0A | mgt_ORB_timeout em unidades de 500 ms = **5 s** [fato, Linux `sbp2.c` linha 1048: `(value >> 8 & 0xff) * 500`] | Valor muito baixo (0 ou 1): o host desiste antes de o alvo responder. Por isso o Linux força o intervalo 5–40 s (linhas 1071–1083). Valor muito alto: espera longa antes do erro | Normal. Com 5 s, um login sem resposta daria **tempo esgotado** depois de ~5 s após o "Ativar". Anotar o tempo até o Código 10 aparecer: instantâneo = erro devolvido (W1–W4); ~5 s ou múltiplos = tempo esgotado (W5) [dedução] |
| Unit_Characteristics, bits 7–0 | 0x08 | ORB_size em quadlets = **32 bytes** [fato, `34-sbp2-login-params.md` A] | Pequeno demais para o CDB: o host não monta o ORB de comando e falha logo depois do login | Normal (CDB de 12 bytes cabe) |
| Unit_Characteristics, bits 23–16 | 0x00 | reservado no SBP-2 | — | ok |
| max_rec (bus-info 08h, bits 15–12) | 2 | **8 bytes** por escrita em bloco endereçada ao scanner [fato, PC 98] | Menor que 8 (1 → 4 bytes) impediria escrever o ORB_POINTER de 8 bytes, e o login não sairia. Uma pilha que calcule o limite como 2^max_rec (4) cairia no mesmo caso. Não afeta leituras de quadlet nem os dados de imagem, que o **alvo** inicia, com tamanho limitado pelo max_payload do ORB, que o Linux tira do host (`sbp2.c` linhas 1176–1177) | Mínimo legal, sem folga. Suspeito só no ramo W3 [hipótese] |
| max_ROM (bits 9–8) | 0 | só leitura de quadlet | Irrelevante no XP (já lê de 4 em 4) | ok |
| link_spd (bits 2–0) | 0 | link S100 | Um host que respeite isso manda a S100. Nenhum problema esperado com o TSB43AA82 | conservador |
| generation | 0 | ROM "sem semântica de geração" | Com 0, o Win7+ não reutiliza cache por geração, só relê. No XP, desconhecido | ok |
| 3Bh Command_Set_Revision, 3Ch Firmware_Revision, 8Dh Node_Unique_Id | ausentes | [fato, `03-config-rom-crc.md`] | O Linux usa 3Ch só para tabela de contornos (`sbp2.c` linhas 1042, 1102). **[não verificado]** se o `sbp2port` lê 3Bh/3Ch no START do filho | [dedução] não bloqueiam a criação do filho; o efeito no login é desconhecido. O trace checked mostraria |
| 3Dh | 4 | prazo de reconexão do firmware | Nem Linux nem Apple leem [fato, `34`] | irrelevante para o 1º login |

## 5. Como coletar evidência no XP

Em ordem de custo. Nada disso escreve no scanner.

1. **Evento completo** (§2.1). Visualizador de Eventos → Sistema → origem `sbp2port` (e `1394bus`/`ohci1394`, se houver). Anotar ID, descrição, palavras de dados e **hora com segundos**. Repetir 3×. Medir com cronômetro o tempo de "Ativar" até o ponto amarelo.
2. **Qual nó tem o erro e seus IDs** (`devcon status/hwids/stack "SBP2\*"` e `"1394\*"`; KB 311272, já no repositório). Confirmar que o PDO 1394 (`sbp2port`) está **sem** erro e que o erro é do filho.
3. **Console J12 gravando ao mesmo tempo** (sci=3 já está ligado). Logo depois do erro, ler de novo `inw reg 0x101c/0x1018` à procura de **HdrErr (0010h em 0x101c)**, SntRj, ARFRxd, TxExpr (tabela em `docs/pt-BR/firewire-teste-pelo-console.md`). [dedução] Como o firmware só limpa o que reconhece, um HdrErr pendente logo após o "Ativar" indicaria pacote corrompido chegando (W1).
4. **setupapi/WIA** (`36-windows-tracing.md`). Prova o INF e os `.sys`, não o login.
5. **Módulos checked da pilha 1394.** [fato, KB 314743] "It requires a checked build system or checked build 1394 modules." Variáveis: `ed ohci1394!ohcidebuglevel 6`; "SBP2PORT.SYS | sbp2debuglevel | 1-4"; "1394BUS.SYS | busdebuglevel | 1-5". https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/314/743.HTM
   - Obter os três `.sys` checked **da mesma versão do SP3** (5.1.2600.5512), de fonte legítima (mídia MSDN do "Windows XP SP3 Checked Build"). Não publicar os binários.
   - Captura: (a) WinDbg por cabo serial nulo, a partir de outro PC (o iMac não tem serial; o PC de painel talvez tenha, mas roda Win2000). Ou (b) **DebugView** (Sysinternals), capturando DbgPrint do kernel no próprio XP, mais `kd -kl` (depuração local) só para mudar as variáveis. [não verificado] se o XP SP3 permite `ed` em depuração local sem `/debug` no boot.ini; se não permitir, usar o nível padrão do checked.
   - **Risco:** num checked, um ASSERT sem depurador ligado pode dar tela azul. Fazer com ponto de restauração e backup dos `.sys` free. Não usar a depuração por cabo 1394, que ocuparia o mesmo controlador.
   - O que procurar: as linhas de `Sbp2Login` com o NTSTATUS do pedido de escrita no management agent; `Sbp2Get1394ConfigInfo`; do `1394bus`/`ohci1394`, o ack/rcode da escrita em FFFF F001 0000 (ou a ausência dela).
6. **WPP:** só existe para o `1394ohci.sys` do Windows 7 e não cobre o `sbp2port` [fato, Microsoft USB/1394 blog: "1394OHCI.SYS will emit various debug messages"; o legado "uses debug prints", https://techcommunity.microsoft.com/blog/microsoftusbblog/how-to-generate-and-view-a-1394-debug-log/270699]. Não serve para o XP.
7. **Ferramentas de transação no Windows** (opcional): as amostras `1394vdev`/`1394diag` do WDK (até o WDK do Vista/Server 2008; o Windows 7 trocou por uma amostra híbrida WDF, https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/ieee-1394-sample) permitem mandar pedidos assíncronos (`REQUEST_ASYNC_WRITE`) e ver o NTSTATUS de **uma** transação. [não verificado] o aplicativo de teste que acompanhava e o esforço de compilação. Mesma cautela do teste Linux: uma escrita no management agent faz o chip buscar um ORB no endereço indicado.

## 6. Ordem de testes no Windows

Uma variável por vez. Cabo trocado só com tudo desligado. Console J12 gravando em todos.

| # | Teste | Custo | O que decide |
|---|---|---|---|
| 1 | Evento `sbp2port` completo × 3 + tempo até o erro + `devcon` | 15 min | Erro devolvido (instantâneo) contra tempo esgotado (~5 s). UniqueErrorValue constante ou variável |
| 2 | Logo após cada erro: `inw reg 0x101c/0x1018/0x108c` | 5 min | HdrErr/ARFRxd/TxExpr pendentes → pacotes chegam corrompidos ou chegam fora do agente |
| 3 | `WRITE CONFIG ROM 00:` em 2–3 boots | 0 (já sai com sci=3) | Se o CRC varia (§3.3) |
| 4 | Mesmo teste com o scanner **antes** do ajuste (logo depois do "pss INITIALIZING", se a janela permitir) | 10 min | Só confirma que o estado do papel/erro 32 não muda o login (o firmware não consulta, links/03 §4.3) |
| 5 | **Módulos checked + trace + console** | 2–4 h (obter binários) | Decisivo do lado Windows: mostra se a escrita saiu e com que status |
| 6 | Só com aprovação: CRC corrigido em RAM (`03-config-rom-crc.md` §5) e nova tentativa | 30 min | Prova direta do papel do CRC (W6) |
| 7 | Win2000 do PC de painel com o mesmo roteiro (1–3) | 30 min | Mesma falha em outra pilha legada |

**[dedução]** Se o teste 5 for caro demais, a escrita única de 8 bytes pelo Linux no iMac (`01-firmware-login.md`, variante direta) responde a mesma pergunta central (W1/W2 contra W3/W4) com menos esforço. Se no Linux a escrita receber ack_complete/pending e o chip registrar AgntWr, o defeito está na pilha Windows (W3/W4/W6). Se o ack não vier, ou vier ack_data_error, está no caminho cabo → PHY → link (W1), e o Windows só está relatando isso como C0000185.

## Fontes

- Microsoft: pilha 1394 (https://learn.microsoft.com/en-sg/WINDOWS-HARDWARE/DRIVERS/ieee/the-ieee-1394-driver-stack); bus driver do Windows 7 e leitura legada a S100 (https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver); leitura e cache da ROM (https://learn.microsoft.com/en-us/previous-versions/windows/drivers/ieee/retrieving-the-contents-of-a-ieee-1394-node-s-configuration-rom); IDs 1394/SBP2 (https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices); porta de armazenamento 1394 (https://learn.microsoft.com/en-us/windows-hardware/drivers/storage/device-object-example-for-an-ieee-1394-controller); amostras 1394 (https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/1394-samples-and-diagnostic-tools, https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/ieee-1394-sample); IO_ERROR_LOG_PACKET (https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_io_error_log_packet); KB 314743, depuração detalhada e variáveis dos drivers 1394 (https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/314/743.HTM); KB 154690, eventos 9/11/15 (https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/154/690.HTM); guia PC 98, Config ROM e max_rec (https://techshelps.github.io/MSDN/PC98/HTML/08fire98_4.htm); blog USB/1394, trace do 1394ohci (https://techcommunity.microsoft.com/blog/microsoftusbblog/how-to-generate-and-view-a-1394-debug-log/270699).
- Linux: `drivers/firewire/core-device.c` e `sbp2.c` v6.12; `drivers/ieee1394/csr1212.c` v2.6.36 (raw.githubusercontent.com/torvalds/linux).
- Fóruns: OSR 2003, trace checked do sbp2port (https://community.osr.com/t/1394-sbp2-question-need-help-interpreting-debug-trace-from-1394-sbp2-drivers/16760); LKML 2008, ROM CRC error que funciona no Windows (https://lkml.iu.edu/hypermail/linux/kernel/0805.0/0126.html).
- Repositório: `docs/pt-BR/hp815mfp-registro-de-testes.md` (7/dez), `logs/console/2026-12-07-1636-1718-console-mudar-trace-arquivo-picocom.txt`, `analysis/links/03-firewire-imdb-sbp2.md`, `research/noite-2026-12-06/{03,34,35,36}`, `research/firewire-2026-12-08/{01,03}`.
- Não foram acessadas (bloqueio de permissão nesta sessão): elixir.bootlin.com (substituída pelo raw do GitHub) e mskb.pkisolutions.com/kb/244780 (exemplo de leitura dos dados do evento).
