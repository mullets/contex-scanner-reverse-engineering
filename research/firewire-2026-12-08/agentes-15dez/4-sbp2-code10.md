# Agente 4: SBP-2 com Code 10 e CRC do Config ROM (HP 815mfp / Contex)

Data: 15/12/2026. Pesquisa feita só com leitura na web: nada foi baixado nem executado no aparelho.

Contexto recebido: no XP o aparelho aparece como `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8`, mas dá Code 10 e nunca faz login SBP-2. O CRC lido no ROM é EBE1 e o calculado é 848B. Também falha com controladora VIA e com a Lucent/Agere de um iMac.

> Antes de fazer qualquer teste sugerido na seção 5, confira no registro do repositório (github.com/mullets/contex-scanner-reverse-engineering) e no Trello se ele já foi feito.

---

## 1. Como cada sistema trata um Config ROM com CRC inválido

### FATOS

**Linux, pilha antiga `ieee1394` (até 2.6.36): avisa e segue.**
- Em `csr1212_check_crc()` aparece o comentário: *"Apparently there are many different wrong implementations of the CRC algorithm. We don't fail, we just warn... approximately once per GUID."* Quando o CRC não confere, o código só imprime `ieee1394: config ROM CRC error` em nível KERN_DEBUG. A função aceita o CRC padrão IEEE 1212 **e também** uma variante chamada `csr1212_msft_crc16`, com o comentário *"Microsoft computes the CRC with the bytes in reverse order."*
  https://elixir.bootlin.com/linux/v2.6.30/source/drivers/ieee1394/csr1212.c
- O mesmo arquivo traz outro comentário: *"IEEE 1212 recommends that crc_len be equal to bus_info_len, but that is not always the case"*. Ou seja, o CRC do bus info block cobre `crc_length` quadlets, e esse número pode ser diferente de `info_length`.
- O patch de Stefan Richter, mantenedor do FireWire no Linux, descreve o problema como *"a special and usually harmless firmware flaw"*:
  https://lkml.iu.edu/hypermail/linux/kernel/0805.0/0860.html
- Na mesma discussão, Richter escreveu: *"we don't reject those devices, we only warn about them"*. O aviso, segundo ele, é *"a starting point for further diagnosis in case that more than this goes wrong"*:
  https://lkml.iu.edu/hypermail/linux/kernel/0805.0/0128.html
- Há um caso real: a webcam OrangeMicro iBot gerava "ROM CRC error" no Linux, e o usuário relatou que *"the webcam works okay under Windows"*:
  https://lkml.iu.edu/hypermail/linux/kernel/0805.0/0126.html

**Linux, pilha atual `firewire-core`: não verifica CRC nenhum.**
- `read_config_rom()` em `drivers/firewire/core-device.c` lê o ROM um quadlet por vez e trata só um caso especial: o primeiro quadlet igual a 0 quer dizer que o aparelho ainda está "booting", e aí o código tenta de novo. A única outra ocorrência de "crc" no arquivo compara o bus info block e o `root_length/root_crc` (`memcmp` de 6 quadlets), e isso serve só para reconhecer o mesmo aparelho depois de um bus reset. Não é validação.
  https://github.com/torvalds/linux/blob/master/drivers/firewire/core-device.c
- `drivers/firewire/sbp2.c` (`sbp2_scan_unit_dir`) lê do unit directory estas chaves: 0x54 (Management_Agent, CSR_DEPENDENT_INFO|CSR_OFFSET), 0x3A (Unit_Characteristics, com o mgt_orb_timeout em unidades de 500 ms), 0x14 (Logical_Unit_Number), 0xD4 (LUN directory), 0x3C (firmware_revision) e 0x17 (model). Quando o login falha, o driver registra uma mensagem específica para cada caso: `ORB reply timed out, rcode 0x..`, `management write failed, rcode 0x..`, `error status: R:S` e, depois de 5 tentativas, `failed to login to LUN xxxx`.
  https://github.com/torvalds/linux/blob/master/drivers/firewire/sbp2.c

**macOS (IOFireWireFamily, código aberto da Apple): não valida o CRC de aparelhos remotos.**
- Nos arquivos `IOFireWireDevice.cpp`, `IOFireWireROMCache.cpp`, `IOConfigDirectory.cpp` e `IORemoteConfigDirectory.cpp` não há nenhuma ocorrência de "crc". Em `IOFireWireController.cpp`, `FWComputeCRC16` só é usado para *gerar* o CRC do ROM local do próprio Mac ("Now hack in correct CRC and length").
  https://github.com/apple-oss-distributions/IOFireWireFamily

**Windows (1394bus.sys/sbp2port.sys): não achei documentação pública da Microsoft sobre validação de CRC.**
- A wiki do driver 1394 do Windows 7 diz que *"Processing the contents of a node's configuration ROM for device discovery has not changed for Windows 7"*. Também descreve o driver legado (o do XP) lendo o ROM com *"asynchronous quadlet reads at S100"*. O texto não fala de CRC.
  https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver
- Segundo a documentação, o 1394bus monta os IDs `1394\VendorName&ModelName` *a partir do Config ROM*. Já o sbp2port monta `SBP2\VendorName&ModelName&CmdSetIdn` (e `SBP2\Gen`, `SBP2\n&d`), usando o Command_Set e o Logical_Unit_Number do unit directory.
  https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices

### DEDUÇÕES
1. **No Windows, o CRC quase certamente não é o que bloqueia.** O hardware ID `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` só existe se o 1394bus leu o root directory e os leaves de texto, e se o sbp2port leu o unit directory (Command_Set = 0x0104D8, que é o SCSI) e criou o PDO. Um ROM rejeitado por CRC não chegaria a gerar esse ID. O Code 10 ("não pode iniciar") quer dizer que o *IRP_MN_START_DEVICE* do sbp2port falhou, e essa é a etapa do **login** no Management Agent e da INQUIRY.
2. Linux (as duas pilhas) e macOS aceitam CRC errado. Se o scanner falha também no iMac (Agere), a causa comum mais provável está no **transporte/login SBP-2**: Management_Agent_Offset, resposta ao ORB de login, link/PHY do próprio scanner (placa IMDB), alimentação ou ruído. Não está no CRC.
3. **O 848B pode estar errado do nosso lado.** Antes de culpar o firmware, vale recalcular o CRC: (a) sobre exatamente `crc_length` quadlets, que podem ser mais que `info_length`; (b) com a variante "Microsoft" (cada quadlet em little-endian) do `csr1212.c`; (c) começando no quadlet seguinte ao do cabeçalho; (d) também para o root directory e o unit directory, cada um com o próprio CRC. Se EBE1 bater com alguma dessas variantes, a hipótese de "CRC errado" cai.
4. No fórum da HP há um relato de uma ONG de São Paulo (pelo jeito o mesmo aparelho) com Code 10 no Windows 2000. Segundo o relato, num MacBook Pro 2011 o scanner "foi reconhecido". Isso reforça que a enumeração e o ROM funcionam e que a falha vem depois.

---

## 2. Causas conhecidas de Code 10 em SBP-2 no XP e as correções

### FATOS
| KB / item | O que diz | URL |
|---|---|---|
| KB894480 | Code 10 em aparelhos 1394 no XP SP1/SP2 depois de reiniciar, durante a re-enumeração por bus reset. Hotfix: sbp2port.sys 5.1.2600.2650 (abr/2005). | https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/894/480.HTM |
| KB904412 | Depois do XP SP2, aparelhos SBP-2 param de responder ou não aparecem no Gerenciador de Dispositivos. Saiu hotfix. | https://mcpmag.com/Articles/2005/10/07/Windows-XP-SP2-Hotfix-Posted-for-SBP2-Problem.aspx |
| KB811048 | Aparelhos SBP-2 ficam desconectados depois de reiniciar (XP). Corrigido no SP2. | https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/811/048.HTM |
| KB885222 | O SP2 derruba portas 1394b para S100 e o desempenho cai. É problema de velocidade, não de Code 10. | https://ftpmirror.infania.net/sites/ftp.compaq.com/pub/softpaq/sp32001-32500/sp32387.htm |
| KB955408 | Hotfix equivalente para o SP3. Segundo a PixeLINK, *"SP2 and SP3 incorrectly force S800 and S400 nodes to S100"*. | https://support.pixelink.com/support/solutions/articles/3000034905-performance-of-1394-devices-may-decrease-after-installing-windows-xp-sp2-or-sp3 |
| KB329256 | Um gap count inconsistente pode impedir a enumeração de aparelhos 1394. | https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/329/256.HTM |
| KB221823 | "Support Non-Compliant Devices" (opção do controlador no Gerenciador de Dispositivos). **Só para Windows 98.** | https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/221/823.HTM |
| KB303382 | O sbp2port do Windows 2000 não suporta Unsolicited Status Register. | https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/303/382.HTM |
| Win7 (não vale para o XP) | Valores de registro em `1394ohci\Parameters`: UseQuadletReadsForEnumeration, DisableGenerationCountCompare, EnableGapCountOptimization. | https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver |

- Num trace do sbp2port em build *checked* (OSR, 2003) aparecem as mensagens `Sbp2Login: login status received` e `Sbp2StartDevice: DeviceType in ConfigRom 6, In Inquiry 6`. Isso mostra que o sbp2port compara o device_type do LUN no ROM com o tipo retornado pela INQUIRY.
  https://community.osr.com/t/1394-sbp2-question-need-help-interpreting-debug-trace-from-1394-sbp2-drivers/16760
- Outro desenvolvedor só conseguiu carregar a pilha de imagem (scsiscan.sys sobre sbp2port) depois de pôr device type 0x1F no aparelho:
  https://community.osr.com/t/sbp2port-sys-sbp2-device-the-final-straw/17078
- Não encontrei fonte confiável para chaves "SidSpeed" ou "MaxTransferSize" do sbp2port no XP. A SidSpeed citada no pedido **não foi confirmada**. A única documentação de registro SBP-2 que achei é a do Windows CE, que não se aplica aqui.
- No fórum CopyTechNet, para o 815MFD com Code 10, um técnico sugeriu conferir o *smart card* atrás da faixa frontal (que segundo ele define o modelo) e a folga mecânica do conector FireWire. Também citou uma placa de comunicação USB, Q1278-60015, como alternativa à FireWire Q1277-60004.
  https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/1588840-issue-connect-with-hp-designjet-815mfd-scanner-scanner-4200?p=1589099
  https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764

### DEDUÇÕES
- Os KBs de XP SP1/SP2 (894480, 904412, 811048) tratam de sbp2port antigo. No XP SP3 essas correções já vêm embutidas. Se o PC de teste está no SP3, eles provavelmente não resolvem nada.
- "Permitir que o computador desligue o dispositivo" e controladora TI × VIA mexem com estabilidade e energia. Como a falha se repete em VIA, Agere e (pelo relato) em outros PCs, o problema não parece estar na controladora do host.
- Confirmação útil: ver se o device_type no LUN do ROM (os bits do Logical_Unit_Number, que viram o `d` do ID `SBP2\n&d`) bate com o tipo que a INQUIRY devolveria (scanner = 0x06). O trace do OSR mostra que o sbp2port faz essa comparação.

---

## 3. Ferramentas para ler e analisar o ROM e o login

### FATOS
- **Linux (`linux-firewire-utils`)**: `lsfirewire`, `lsfirewirephy`, `firewire-request` (leituras e escritas assíncronas, com chamada de exemplo `firewire-request /dev/fw1 read <addr>`) e `config-rom-pretty-printer` (crpp), que lê o ROM pela entrada padrão e anota a saída. Para ler o ROM bruto: `/sys/bus/firewire/devices/fw*/config_rom`.
  https://ieee1394.wiki.kernel.org/index.php/Utilities
  https://manpages.debian.org/unstable/linux-firewire-utils/config-rom-pretty-printer.8.en.html
- **gscanbus** (mostra a topologia e faz transações) e **firecontrol** (*"reports the exact acknowledge and response codes"*), na mesma página da wiki.
- **nosy / nosy-dump**: farejador de pacotes 1394 incluído no kernel Linux (`tools/firewire`). Exige placa com TI PCILynx.
  https://lkml.iu.edu/1007.2/02197.html
- **DumpRom (Dr. Dobb's, 1999)**: decodificador de Config ROM em WDM que lê via REQUEST_ASYNC_READ, um quadlet por vez, e mostra os CRCs.
  https://jacobfilipp.com/DrDobbs/articles/DDJ/1999/9912/9912e/9912e.htm
- **Unibrain FireAPI SDK**: pilha 1394 alternativa para Windows.
  https://www.unibrain.com/products/fireapi-1394a1394b-sdk/

### DEDUÇÕES
- A ferramenta mais barata e com mais informação é um **Linux live** (de preferência com controladora TI): o `dmesg` com firewire-sbp2 mostra *exatamente* em que ponto o login falha (timeout, rcode da escrita no Management Agent ou status SBP), coisa que o Code 10 do Windows esconde. Com `firewire-request` dá para ler à mão o Management_Agent CSR e os directories.
- Um analisador de barramento de verdade (FireSpy, Ellisys etc.) é caro. O nosy só serve com uma placa PCILynx antiga.

---

## 4. Firmware com CRC errado que funcionava num sistema e não em outro

### FATOS
- iBot (OrangeMicro): CRC errado no Linux, funcionava no Windows (link acima).
- O código do Linux admite que existem *"many different wrong implementations of the CRC algorithm"* e aceita a variante "Microsoft" com bytes invertidos (`csr1212.c`).

### DEDUÇÕES
- Não achei nenhum caso documentado em que um SO **rejeite** um aparelho só por CRC. Linux e macOS comprovadamente não rejeitam, e no Windows o ID SBP2 já foi gerado. Por isso a hipótese "CRC → Code 10" é fraca.

---

## 5. Próximos passos sugeridos (só leitura e diagnóstico; conferir antes no registro do repositório o que já foi testado)
1. Recalcular o CRC nas variantes da seção 1, dedução 3, para cada bloco (bus info, root, unit, leaves).
2. Linux live + `dmesg` com firewire-sbp2: anotar a mensagem exata da falha de login.
3. Ler o unit directory e conferir se 0x54 (Management_Agent), 0x3A (Unit_Characteristics), 0x14 (LUN, com o device_type), 0x38 (Command_Set_Spec_ID = 0x00609E) e 0x39 (Command_Set = 0x0104D8) estão presentes e coerentes. Depois, com `firewire-request`, ler o endereço do Management Agent e ver se ele responde (ack/rcode).
4. Conferir o smart card e o conector físico da placa IMDB, como sugerido no CopyTechNet.
