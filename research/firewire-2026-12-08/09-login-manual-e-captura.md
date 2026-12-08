# 09 — Login SBP-2 "à mão", o que o macOS já faz sozinho, captura barata e tabela de respostas

Data: 8/dez/2026 (madrugada). Só leitura e pesquisa; nada foi feito no hardware.
Escopo: HP Designjet 815mfp (Contex GB67M), placa IMDB com TI TSB43AA82. Sintoma: o Windows enumera e dá Código 10 (sbp2port, C0000185); com sci=3 o console J12 não mostra nenhuma linha de login ([estado atual](../../docs/pt-BR/estado-atual.md), §2).
Não repito o [relatório 33](../noite-2026-12-06/33-nosy-sniffer.md) (nosy, tabela "o que procurar") nem o [34](../noite-2026-12-06/34-sbp2-login-params.md) (parâmetros das três pilhas). Uso a numeração de passos do firmware de [analysis/links/03](../../analysis/links/03-firewire-imdb-sbp2.md), §4.3.

Rótulos: **[fato, fonte]** = lido no código ou documento citado; **[dedução]** = conclusão minha; **[não verificado]** = sem fonte direta.

Script novo: [`tools/firewire/sbp2_login_manual.py`](../../tools/firewire/sbp2_login_manual.py) (Python 3, só biblioteca padrão, só leitura por padrão).

---

## Resumo

1. **Correção importante (macOS).** O relatório 34 e o registro de testes de 7/dez dizem que o macOS não tenta o login porque não há driver da HP. O código aberto da Apple mostra o contrário. O driver `IOFireWireSerialBusProtocolTransport` casa com qualquer LUN SBP-2 que tenha Command_Set 0x0104D8 e Command_Set_Spec_ID 0x609E, sem olhar o tipo de dispositivo. O scanner anuncia exatamente esses valores. Então o Mac **faz login sozinho** (até 8 tentativas), manda TEST UNIT READY e INQUIRY e cria um nó SCSI com tipo 6. [fato, código Apple; dedução para o 10.6/10.13, ver §2]
2. Por isso o teste mais barato e mais decisivo agora é: **MacBook Pro 2011 no macOS + console J12 gravando com sci=3 + `ioreg`**. Não precisa compilar nem dar boot em Linux. Se aparecer `IOSCSIPeripheralDeviceNub` com "Peripheral Device Type" = 6 embaixo do scanner, o login e o INQUIRY funcionaram por FireWire, e o Código 10 é problema do lado Windows. Se o transporte aparecer **sem** esse filho, o login falhou também no Mac (§2.2).
3. No Linux dá para fazer o login "à mão" pelo `/dev/fw*` (firewire-cdev). A vantagem sobre o `firewire-sbp2` é ver se o scanner **buscou o ORB**: o driver do kernel põe o ORB em memória de DMA, invisível ao software; o script põe numa faixa alocada pelo `FW_CDEV_IOC_ALLOCATE`, e cada leitura do scanner chega ao programa (§1).
4. O script tem um passo intermediário: **QUERY LOGINS** (função 1). O firmware não lê o EUI-64 do PC nessa função. Se QUERY LOGINS responde e LOGIN não, a falha está na etapa GET_EUI64 (§1.3).
5. Captura do barramento de verdade (nosy/PCILynx, FireBug, analisador comercial) continua inviável no Brasil a curto prazo. As alternativas boas e de graça são: console J12 (lado do scanner) + `firewire_ohci debug=1` ou tracepoints (lado do PC) + o próprio script, que registra cada pacote que o scanner manda para a faixa dele. Um terceiro nó OHCI **não** enxerga pacotes assíncronos entre outros dois nós (§3).
6. A tabela da §4 diz o que cada resultado significa: sem ack, ack_busy, data error, ORB buscado sem status, status 8, login OK.

---

## 1. Login SBP-2 "à mão" a partir do Linux

### 1.1 O que o login exige, em pacotes

O que o Linux faz, lido em `drivers/firewire/sbp2.c` [fato, https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c]:

- O ORB de gerenciamento tem 32 bytes: password (8), endereço da resposta (8), misc (4), length (4), endereço da status FIFO (8). Em misc: notify = bit 31, exclusive = bit 28, reconnect = bits 20-23, função = bits 16-19, LUN = bits 0-15 (`struct sbp2_management_orb`, macros `MANAGEMENT_ORB_*`, linhas ~265-288).
- Para enviar o ORB, o driver faz uma **escrita em bloco de 8 bytes** (`TCODE_WRITE_BLOCK_REQUEST`) no management agent, com o endereço do ORB (`sbp2_send_orb`, linha ~489).
- A status FIFO é uma faixa de 0x100 bytes registrada com `fw_core_add_address_handler` na região "high memory" (linhas ~972-977). Uma escrita de status que não seja escrita em bloco, ou que tenha menos de 8 bytes, recebe `RCODE_TYPE_ERROR` (`sbp2_status_write`, linha ~415).
- Mensagens do driver: "management write failed, rcode 0x%02x" quando a escrita no agente falha, "ORB reply timed out, rcode 0x%02x" quando nenhum status chega no prazo, "error status: %d:%d" quando chega status com erro (linhas ~610-628).

Do lado do scanner [fato, analysis/links/03 §4.3]: o chip busca o ORB sozinho (MAgtVld). Depois o firmware lê o EUI-64 do PC (duas leituras de quadlet em FFFF F000 040C e 0410), escreve a resposta de login (12 bytes: 0x000C0000, 0x0000FFFF, 0xF0010040) e escreve o status (8 bytes; primeiro byte 0x41).

### 1.2 Como fazer isso pelo `/dev/fw*`

A interface firewire-cdev do kernel tem tudo o que é preciso [fato, `include/uapi/linux/firewire-cdev.h`, https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/firewire-cdev.h]:

| ioctl / evento | Para quê |
|---|---|
| `FW_CDEV_IOC_GET_INFO` | Primeira chamada; devolve a Config ROM em cache, a geração do barramento e os node IDs; liga a entrega de eventos de bus reset |
| `FW_CDEV_IOC_ALLOCATE` | Reserva uma faixa no espaço de 48 bits **do PC**. Com ABI ≥ 4, o kernel acha um lugar livre entre `offset` e `region_end`. Toda leitura/escrita do scanner nessa faixa vira um evento `FW_CDEV_EVENT_REQUEST2` |
| `FW_CDEV_IOC_SEND_RESPONSE` | Resposta obrigatória a cada `REQUEST2`, com o mesmo `handle`, inclusive para escrita em broadcast |
| `FW_CDEV_IOC_SEND_REQUEST` | Envia uma leitura ou escrita ao scanner; o resultado chega como `FW_CDEV_EVENT_RESPONSE` com `rcode` |

- [fato, `drivers/firewire/core-transaction.c`, https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/core-transaction.c] A região "high memory" vai de `FW_MAX_PHYSICAL_RANGE` (normalmente 4 GiB) a 0xFFFF_E000_0000. Abaixo disso o OHCI responde por DMA físico, sem passar pelo software.
- [fato, mesmo arquivo, `transmit_complete_callback`] Os acks viram rcode assim: ack_complete → 0x00; ack_busy_X/A/B → **0x12 (busy)**; ack_data_error → 0x05; ack_type_error → 0x06. Os códigos próprios do Linux são 0x10 send error, 0x11 cancelled/timeout, 0x13 generation (houve bus reset) e **0x14 no ack** (`include/uapi/linux/firewire-constants.h`; nomes em `fw_rcode_string`).
- [fato, `drivers/firewire/ohci.c`] O OHCI converte `evt_missing_ack` em `RCODE_NO_ACK` e `evt_timeout` em `RCODE_CANCELLED`.
- [fato, `linux-firewire-utils`, `src/firewire-request.c`, https://github.com/cladisch/linux-firewire-utils] O `firewire-request` faz read, write, lock, broadcast, reset e FCP. Ele só aloca endereço para a resposta FCP. **Não serve** para o login, porque não responde à leitura do ORB. Serve para leituras soltas (`firewire-request /dev/fw1 read 0xfffff0000400`). A página do GitHub não abriu por tempo de permissão; li o código bruto pelo raw.githubusercontent.com.
- [fato, `drivers/firewire/core-device.c`] O sysfs tem `is_local`, `units`, `vendor_name` e `model_name` por nó. É assim que o script acha o scanner sem imprimir o GUID.
- [dedução] Não existe biblioteca Python pronta para isso. O script usa `ctypes` + `fcntl.ioctl` direto. O `ctypes` segue o alinhamento nativo; por isso os tamanhos batem com o kernel tanto em i386 quanto em x86_64. Conferido aqui: `FW_CDEV_IOC_GET_INFO` sai 0xC0282300 em x86_64, o valor conhecido do kernel.

### 1.3 O script `tools/firewire/sbp2_login_manual.py`

| Modo | O que manda pelo cabo | Risco |
|---|---|---|
| sem opção | 3 leituras de quadlet na Config ROM do scanner (0x400, 0x404, 0x408), as mesmas que todo PC faz ao enumerar | Nenhum (só leitura) |
| `--sem-barramento` | Nada. Só sysfs e a ROM em cache do kernel | Nenhum |
| `--query-logins --confirmo` | 1 escrita de 8 bytes no management agent + respostas às leituras do scanner | Estado volátil; não cria login |
| `--login --confirmo` | LOGIN e, se der certo, LOGOUT | Estado volátil (o mesmo que o Windows tenta) |
| `--login --inquiry --confirmo` | + 1 ORB de comando INQUIRY (36 bytes, só leitura) | Idem |

Detalhes que importam:

- **Memória emulada.** O script aloca 4 KiB: ORB em +0x000, resposta em +0x100, status FIFO em +0x200, ORB de comando em +0x300, dados em +0x400. Toda leitura do scanner é respondida com o conteúdo dessa memória, e toda escrita é guardada e mostrada com horário em milissegundos, para casar com o log do picocom.
- **`--ponteiro-node local|zero`.** O antigo driver `ieee1394/sbp2` (até o 2.6.36) punha o node ID do PC nos 16 bits altos dos ponteiros (`ORB_SET_NODE_ID`) [fato, https://raw.githubusercontent.com/torvalds/linux/v2.6.36/drivers/ieee1394/sbp2.c]. O `firewire-sbp2` atual põe zero (`orb_pointer.high = 0`) [fato, sbp2.c]. Os dois funcionam com aparelhos comuns, então o alvo costuma usar o source_ID do pacote. [dedução] Se o firmware do scanner usar o campo ao pé da letra, só um dos dois modos funciona. Rodar os dois custa um minuto.
- **QUERY LOGINS antes de LOGIN.** O firmware despacha a função 1 (QUERY_LOGINS) [fato, links/03 §4.3 passo 4] e só faz GET_EUI64 em LOGIN e RECONNECT [fato, passo 2]. Os bytes seguintes da resposta do query podem trazer o EUI-64 de um iniciador; o script não os imprime.
- **Bus reset durante o teste** é registrado com a geração nova. O "MAN TX ERROR" do firmware chama a reinicialização completa e um bus reset [fato, links/03 §4.3 passo 3]. Então um bus reset logo depois da busca do ORB é informação, não ruído.
- **O que o script não vê.** As duas leituras do EUI-64 (FFFF F000 040C/0410): o OHCI responde sozinho às leituras de quadlet da Config ROM do próprio PC. Elas aparecem no console J12 como "SBP LOGIN … EUI64" [fato, registro de testes, 16h57].
- `--autoteste` confere a parte offline (montagem dos ORBs, leitura da ROM de exemplo, decodificação do status 0x41…). Rodou aqui sem erro. **Não foi rodado contra o scanner** (não há FireWire no ambiente).

### 1.4 Receita de bancada (iMac com Linux live; não executar sem decisão do Rafael)

1. Console J12 gravando: `picocom -g console-AAAAMMDD-HHMM.txt …` (sci=3 já está ligado na flash).
2. iMac em Linux (DVD/pendrive Ubuntu, modo BIOS/CSM). Num terminal: `sudo dmesg -wT | tee dmesg.txt`.
3. `sudo modprobe -r firewire_sbp2` (o script se recusa a escrever se o módulo estiver carregado).
4. Opcional, para ver os acks no dmesg: `echo 1 | sudo tee /sys/module/firewire_ohci/parameters/debug` (§3.2).
5. `sudo python3 sbp2_login_manual.py --log fw.txt` (só leitura: confere a ROM e as 3 leituras).
6. `sudo python3 sbp2_login_manual.py --query-logins --confirmo --log fw.txt`
7. `sudo python3 sbp2_login_manual.py --login --confirmo --log fw.txt`; se der erro de status ou silêncio, repetir com `--ponteiro-node zero`.
8. Se o login der certo: `--login --inquiry --confirmo`.
9. Antes de publicar os logs, conferir que nenhum GUID ficou visível (o script mascara a ROM; o `dmesg` e o console não).

---

## 2. macOS no MacBook Pro 2011

### 2.1 O que o código da Apple diz

- [fato, `Info-IOFireWireSBP2.plist`, código aberto IOFireWireSBP2, https://github.com/apple-oss-distributions/IOFireWireSBP2] O `IOFireWireSBP2Target` casa com qualquer `IOFireWireUnit` que tenha **Unit_Spec_ID 24734 (0x609E) e Unit_SW_Version 66691 (0x010483)**. O scanner anuncia 0x609E e 0x010483 (links/03 §3). O target cria um `IOFireWireSBP2LUN` e copia para ele "Command_Set_Spec_ID", "Command_Set", "Device_Type" etc. (`IOFireWireSBP2Target.cpp`, linhas ~694-714).
- [fato, `Info-IOFireWireSerialBusProtocolTransport.plist`, https://github.com/apple-oss-distributions/IOFireWireSerialBusProtocolTransport] O transporte SCSI-sobre-SBP-2 da Apple casa com `IOFireWireSBP2LUN` que tenha **Command_Set 66776 (0x0104D8) e Command_Set_Spec_ID 24734 (0x609E)**. Não há chave de tipo de dispositivo. O scanner anuncia exatamente esses dois valores.
- [fato, `IOFireWireSerialBusProtocolTransport.cpp`] No `start()` o transporte abre a LUN (`provider->open(this)`) e chama `ConnectToDevice` → `login()`. Se falhar, tenta de novo até `kMaxLoginRetryCount` = 8 vezes. Só chama `registerService()` se o login der certo. Mesmo com falha, o `start()` devolve sucesso, e o transporte fica no IORegistry segurando a LUN aberta.
- [fato, mesmo arquivo] Os logs do transporte (`ERROR_LOG`, `DLOG`) só existem em compilação de depuração (nível ≥ 2). [dedução] Isso explica o `kernel.log` limpo do iMac em 7/dez: o Mac pode ter tentado o login sem escrever nada no log.
- [fato, `IOSCSIPeripheralDeviceNub.cpp`, https://github.com/apple-oss-distributions/IOSCSIArchitectureModelFamily] Depois do `registerService()`, o nó SCSI manda TEST UNIT READY e até 8 INQUIRY e publica as propriedades do INQUIRY ("Peripheral Device Type", "Vendor Identification", "Product Identification").
- [fato, `SBP2DiskLogger.cpp`, no mesmo projeto do transporte] A Apple publica uma ferramenta de linha de comando que liga um sysctl `debug.FirewireSBPTransport` e imprime os pontos de rastreio do transporte: "FireWire Login Request … count = N", "FireWire Login Completion … details, sbpStatus" e "FireWire Login Lost". [não verificado] Compila com cabeçalhos privados (o comentário do arquivo manda usar `-DPRIVATE` e PrivateHeaders); não sei se o sysctl existe no 10.6 ou no 10.13 do MacBook.
- [dedução] Consequência: o scanner não é um aparelho "sem driver" no Mac. A pilha completa é IOFireWireDevice → IOFireWireUnit → IOFireWireSBP2Target → IOFireWireSBP2LUN → IOFireWireSerialBusProtocolTransport → (se o login e o INQUIRY funcionarem) IOSCSIPeripheralDeviceNub tipo 6. A frase "no macOS, sem login é o esperado" do relatório 34 (Resumo, item 2) deve ser corrigida, e também a dedução da linha 62 do registro de testes.
- [dedução] Também explica um detalhe: o `sbp2_leitura.c` (já no repositório) vai receber erro no `open` da LUN se o transporte da Apple já a tiver aberto. O LEIAME dele já prevê esse caso ("outro driver segura a LUN").

### 2.2 O que olhar (sem instalar nada)

Com o scanner ligado ao FireWire 800 do MacBook (cabo 9↔6 pinos), esperar 2 minutos (as 8 tentativas de login, com 5 s de timeout cada, levam até ~1 min) e rodar no Terminal:

```
ioreg -p IOService -w0 -t | grep -i -E "firewire|sbp2|scsi" > ioreg-arvore.txt
ioreg -p IOService -w0 -l -r -c IOFireWireSBP2LUN > ioreg-lun.txt
ioreg -p IOService -w0 -l -r -c IOSCSIPeripheralDeviceNub > ioreg-scsi.txt
```

**Atenção ao GUID:** o nome dos objetos FireWire no `ioreg` traz o GUID depois do `@` (ex.: `IOFireWireDevice@…`), e as propriedades trazem "GUID". Apagar antes de pôr no repositório.

| O que aparece embaixo do "hp 815mfp" | Leitura |
|---|---|
| Nem `IOFireWireSBP2Target` | O Mac não casou a unidade (ROM lida diferente do esperado). Improvável: a ROM bate com o plist |
| Target e LUN, **sem** `IOFireWireSerialBusProtocolTransport` | Transporte não carregou (versão do macOS sem ele, ou outro driver pegou a LUN) |
| Transporte presente, **sem** `IOSCSIPeripheralDeviceNub` | **Login falhou no Mac** (8 tentativas), ou o INQUIRY falhou. Mesmo sintoma do Windows, agora com outra pilha e outro controlador: aponta para o scanner |
| `IOSCSIPeripheralDeviceNub` com "Peripheral Device Type" = 6, vendor/produto do scanner | **Login e INQUIRY funcionaram por FireWire.** O hardware FireWire do scanner está bom; o Código 10 nasce no Windows (sbp2port, driver, controlador ou temporização) |

Junto, o console J12 com sci=3 deve mostrar (ou não) "pfi1 SBP LOGIN" e o EUI-64 do MacBook. Essa é a primeira vez que um host faria login com o console gravando.

- [não verificado] O que o Informações do Sistema → FireWire mostra para uma LUN SBP-2 que não é disco. Ele mostra fabricante, modelo, velocidade e a unidade (Unit Spec ID / SW Version) que o Rafael já viu. Não achei documentação dizendo se mostra algo da LUN ou do login. O `ioreg` é a fonte confiável.
- [fato, sessão WWDC 2005 n.º 504, transcrição em https://nonstrict.eu/wwdcindex/wwdc2005/504/] O FireWire SDK da Apple trazia: **FireBug** (analisador, exige placa PCILynx), **FireStarter** (topologia, qualquer Mac), **PHYTool** (lê/edita registradores de PHY, inclusive remotos, e força bus reset), **FireWire Memory View** (lê memória de outro nó), Firecracker (visualizador de Config ROM), Busy Bus (gerador de tráfego), Plug-O-Matic, FireWire kprintf e FireLog. Não achei nenhuma ferramenta chamada exatamente "FireWire Logger"; [dedução] o nome deve ser confusão com FireLog (registro do kernel de um Mac lido por outro Mac) ou com FireBug.
- [dedução] Nenhuma dessas ferramentas "tenta o login e mostra o erro". Quem tenta o login é o próprio transporte da Apple, sozinho. O exemplo SBP2SampleProject do SDK (SBP2SampleDriver) faz login por um plug-in em espaço de usuário (Apple, "Using the FireWire Device Interface Libraries", https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/WorkingWFireWireDI/FWDevInterfaces/FWChapter.html), como o `sbp2_leitura.c`. Para usar esse caminho seria preciso tirar o transporte da Apple da frente (`kextunload` do IOFireWireSerialBusProtocolTransport). [não verificado] Se o macOS do MacBook deixa descarregar esse kext.
- [não verificado] O SDK 26 ainda se baixa com conta de desenvolvedor gratuita (More Downloads). Não conferi o link.

---

## 3. Capturar o tráfego 1394 barato

### 3.1 Analisador de verdade

- [fato, relatório 33 e `drivers/firewire/Kconfig`] O nosy só funciona com placa TI PCILynx (TSB12LV21, ID PCI 104C:8000): IOI-1394TT, Unibrain Fireboard 400 Lynx, FireWire 2 Go (CardBus) ou a FireWire do Power Mac G3 azul e branco / G4 PCI. A mesma placa servia ao FireBug da Apple no Mac.
- [fato, busca de 8/dez] Nova busca por "TSB12LV21"/"PCILynx" no Mercado Livre não trouxe nenhuma placa; só páginas de categoria e fichas da Octopart do chip. Também não achei um G3 azul e branco anunciado no Brasil na busca rápida.
- [dedução] Continua inviável a curto prazo. Analisadores comerciais (CATC/LeCroy FireInspector, cerca de US$ 16 mil em 2005, relatório 33) estão fora de cogitação.

### 3.2 O que dá de graça, hoje

| Método | O que vê | O que não vê | Onde |
|---|---|---|---|
| **Console J12 com sci=3** | bus reset, self-ID com "error code", "SBP LOGIN", EUI-64 lido, "MAN TX ERROR", "auto bus reset", comandos SCSI | acks no fio | Scanner ([firewire-teste-pelo-console](../../docs/pt-BR/firewire-teste-pelo-console.md)) |
| **Este script** | ack/rcode da escrita no agente; cada leitura e escrita do scanner na faixa do script (busca do ORB, resposta, status); bus resets | leituras do EUI-64 (o OHCI responde sozinho) | Linux com FireWire |
| **`firewire_ohci debug=1`** | Cada pacote AT/AR do PC no `dmesg`, com o evento/ack ("AT … ack_complete", "ack_busy_X", "evt_missing_ack") | pacotes que o OHCI trata no hardware (DMA físico, leitura de quadlet da ROM) | Linux, kernel até 6.16 |
| **Tracepoints `firewire`** (`trace-cmd record -e firewire -e firewire_ohci`) | Pedidos e respostas assíncronos, self-ID, bus reset, com horário | idem | Linux 6.10 ou mais novo (relatório 33) |
| **Bus Hound grátis** | Operações 1394 e SCSI no Windows 10/11 | o interior do sbp2port [não verificado] | Windows (relatório 33) |
| **Terceiro nó** | Bus resets, self-IDs, pacotes de PHY (Linux: `FW_CDEV_IOC_RECEIVE_PHY_PACKETS`; Mac: FireStarter/PHYTool) | **pacotes assíncronos entre outros dois nós** | Qualquer OHCI |

- [fato, `drivers/firewire/ohci.c` v6.12, `log_ar_at_event`] O parâmetro `debug` do `firewire_ohci` tem os níveis 1 (eventos AT/AR), 2 (self-IDs) e 4 (IRQs). A descrição diz "deprecated in v6.11 kernel or later". Conferi que ele existe no v5.15 (Ubuntu 22.04), no v6.12 e no v6.16, e que **não está** no `master` de dezembro de 2026. O Ubuntu 22.04/24.04 em DVD live tem.
- [fato, mesmo arquivo] O formato da linha é "A%c spd %x tl %02x, %04x -> %04x, %s, %s, %012llx": direção (AT = saiu do PC, AR = chegou), velocidade, tlabel, origem → destino, evento (ack), tipo de pacote e endereço.
- [fato, relatório 33] Um OHCI comum descarta no hardware os pacotes assíncronos endereçados a outro nó. [dedução] Por isso um terceiro nó (MacBook ou PC de painel) só serve para registrar **quando** há bus reset e quem o iniciou: por exemplo, para medir o laço de ~20 s do firmware enquanto o Windows XP tenta o login. Ele muda o barramento (contagem de nós, gap count, raiz), então toda conclusão tirada com ele precisa ser repetida sem ele.

### 3.3 Viável no Brasil, em ordem

1. **MacBook + `ioreg` + console J12** (custo zero, §2.2).
2. **iMac com Linux live + script + `debug=1` + console J12** (custo zero, §1.4).
3. Windows 10 + driver 1394 Legacy + Bus Hound grátis no PC VIA (relatório 33).
4. Placa PCILynx ou G3 azul e branco só se aparecer emprestado. Não procurar ativamente.

---

## 4. Tabela: resposta observada → o que significa

As colunas "Linux" usam as mensagens do `firewire-sbp2` (sbp2.c) e do script; "console" é o J12 com sci=3. "Passo" = passo do firmware em links/03 §4.3.

| # | O que se vê | Linux (`firewire-sbp2` / script) | Console J12 | Significado para o problema |
|---|---|---|---|---|
| 1 | Leituras da Config ROM falham no modo só leitura | rcode 0x12/0x14 nas 3 leituras | — | Recepção assíncrona instável já em pacotes curtos. Contradiz os 3 PCs que leram a ROM. Olhar cabo, alimentação (+3,3V_A1) e TPBIAS antes de tudo |
| 2 | **Sem ack** na escrita do ponteiro | "management write failed, rcode 0x14" / script: "no ack" | nada | O chip não confirmou um bloco de 8 bytes, mas confirma leituras de quadlet. [dedução] Recepção de **pacote em bloco** falhando (CRC do cabeçalho/dados, PHY) ou o link fora do ar nesse instante. Se repetir, reforça a hipótese de sinal/alimentação do Rafael. Ler já no console `inw reg 0x101c` (HdrErr) |
| 3 | **ack_busy** (rcode 0x12) | "management write failed, rcode 0x12" | nada | O chip está respondendo "ocupado": Bsy0 ligado (reg. 08h), MAgtBsy (reg. 44h) ou FIFO cheia (SntRj). Em 7/dez Bsy0=0 e MAgtBsy=0; se der busy agora, ler `inw reg 0x1014` e `0x108c` na hora. Aponta para o firmware deixando o chip suspenso (ex.: durante reinicialização em laço) |
| 4 | ack_data_error (0x05) | rcode 0x05 | talvez HdrErr | CRC dos dados errado no receptor do scanner: sinal ruim. Hipótese de alimentação/ruído ganha força |
| 5 | type error (0x06) ou address error (0x07) | rcode 0x06/0x07 | nada | O chip não reconhece FFFF F001 0000 como agente (reg. 48h ≠ 0x4000?) ou recusa escrita em bloco ali. Seria defeito de configuração: comparar com `inw reg 0x1090`/`0x1094` |
| 6 | ack_pending e nenhuma resposta (0x11) | rcode 0x11 | nada | O chip aceitou como transação dividida e nunca respondeu: link travado. Raro em escrita de agente |
| 7 | Bus reset no meio (0x13) | rcode 0x13; script: "BUS RESET durante o teste" | "pfi1 bus reset" ou "auto bus reset" | Barramento instável ou o laço de 20 s do firmware. Repetir logo depois de um bus reset. Se sempre houver reset entre a escrita e o status: ver "MAN TX ERROR" (linha 10) |
| 8 | Escrita aceita (0x00), **ORB não buscado** | script: "escrita aceita, mas o scanner NÃO buscou o ORB" (o `firewire-sbp2` só diria "ORB reply timed out, rcode 0x00") | nada; talvez "ifi MTERR" | O pedido chegou ao chip, mas o agente não buscou o ORB ou a leitura dele não chegou ao PC: MAgtVld desligado ou falha de transmissão do scanner para o PC. Repetir com `--ponteiro-node zero`/`local`; se um funcionar e o outro não, o firmware usa o node_ID do ponteiro ao pé da letra |
| 9 | ORB buscado, **console calado**, sem resposta nem status | script: "buscou o ORB, mas não escreveu status" | nenhuma linha "SBP LOGIN" | O chip trabalhou sozinho, mas o firmware não tratou o pedido. Causas lidas no firmware: interrupção MOREnd não chegou, ou o último self-ID terminou com erro (`[0x60900]=1`, ORB descartado em silêncio, links/03 §4.1). Ver o "error code" da última linha "bus ID … of N nodes". **É o divisor mais útil** |
| 10 | ORB buscado, console mostra "SBP LOGIN", depois "MAN TX ERROR" e bus reset | status não chega; script registra bus reset | "SBP LOGIN", "MAN TX ERROR" | O firmware recebeu, mas falhou ao ler o EUI-64 do PC ou ao escrever a resposta (passos 2-3). Comparar com QUERY LOGINS (linha 11) |
| 11 | QUERY LOGINS responde; LOGIN não | `--query-logins` com status 0; `--login` como linha 9 ou 10 | — | Tudo funciona menos a etapa GET_EUI64. Olhar a transmissão do scanner (pedido de leitura) e a resposta do PC |
| 12 | Status com **sbp_status 8** (recursos indisponíveis) | "error status: 0:8" | "SBP LOGIN" | Outro iniciador já está logado (o Mac ou o Windows ainda no barramento, ou login velho). O firmware só aceita quem tem o mesmo EUI-64 (passo 5). Tirar o outro host, desligar e ligar o scanner, repetir |
| 13 | sbp_status 4 (acesso negado) | "error status: 0:4" | — | No firmware, só RECONNECT sem login gera 4 (passo 9). Num LOGIN seria inesperado: anotar o ORB enviado |
| 14 | sbp_status 1 (tipo não suportado), 5 (LUN) ou 0xFF; resp=1/2 | "error status: r:s" | "unsupported function" | ORB mal formado (função, LUN ou formato). Erro do script ou do host, não do scanner |
| 15 | **Status 0, resposta de 12 bytes 000C0000 0000FFFF F0010040** | "logged in to LUN 0000" / script: login_ID=0, agente FFFF F001 0040 | "SBP LOGIN" + EUI-64 do PC | **O FireWire do scanner funciona de ponta a ponta.** Se o Windows continuar com Código 10, a causa está no Windows: sbp2port, driver Contex/HP, controlador ou temporização (laço de 20 s, reconnect de 1 s, relatório 34) |
| 16 | Login OK, INQUIRY sem busca ou CHECK CONDITION | script: INQUIRY sem status, ou chave 4 | comandos SCSI no console | Login bom, agente de comando ruim (linha 8 aplicada ao agente de comando) ou erro de hardware ativo (H4). Pelo firmware o INQUIRY nunca dá CHECK CONDITION por erro de hardware (links/03 §4.5); se der, anotar ASC/ASCQ |
| 17 | Login OK e, ~20 s depois, bus reset iniciado pelo scanner | "reconnected" ou "failed to reconnect" | "auto bus reset" | Comportamento esperado do firmware sem comandos (links/03 §4.2), não é defeito. Mostra só que a janela de reconnect é de 1 s |
| 18 | Mac: transporte sem `IOSCSIPeripheralDeviceNub` | — | sem "SBP LOGIN" (ou com, e depois erro) | Login falhou também com outra pilha e outro controlador: o problema está no scanner (IMDB, alimentação ou firmware), não no Windows |
| 19 | Mac: `IOSCSIPeripheralDeviceNub` tipo 6 | — | "SBP LOGIN" + INQUIRY | Igual à linha 15, sem Linux |

---

## 5. O que isso muda para a CAMP

1. **Primeiro teste (custo zero, 10 minutos):** MacBook no macOS, cabo FireWire 800↔400, console J12 gravando, esperar 2 min e rodar os três `ioreg` da §2.2. É o teste que separa "scanner não aceita login" de "Windows não completa o login" sem compilar nada.
2. **Corrigir no repositório** (pela sessão principal): o item 2 do resumo do relatório 34 e a dedução da linha 62 do registro de testes. O macOS tenta o login sozinho, por causa do transporte da Apple que casa com Command_Set 0x0104D8.
3. **Segundo teste:** iMac com Linux live e o script, na ordem só leitura → QUERY LOGINS → LOGIN (`local` e `zero`) → INQUIRY, com `debug=1` e o console gravando. Ler pela tabela da §4.
4. Não gastar com analisador nem caçar PCILynx.

---

## Fontes

- Linux `drivers/firewire/sbp2.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/sbp2.c
- Linux `include/uapi/linux/firewire-cdev.h`: https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/firewire-cdev.h
- Linux `include/uapi/linux/firewire-constants.h`: https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/firewire-constants.h
- Linux `drivers/firewire/core-transaction.c` e `core-cdev.c`: https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/core-transaction.c ; https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/core-cdev.c
- Linux `drivers/firewire/core-device.c` (sysfs `is_local`, `units`): https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/core-device.c
- Linux `drivers/firewire/ohci.c` (master, v6.12, v6.16, v5.15; parâmetro `debug`): https://raw.githubusercontent.com/torvalds/linux/v6.12/drivers/firewire/ohci.c
- Linux antigo `drivers/ieee1394/sbp2.c` e `sbp2.h` (v2.6.36; códigos de status SBP-2, `ORB_SET_NODE_ID`): https://raw.githubusercontent.com/torvalds/linux/v2.6.36/drivers/ieee1394/sbp2.h
- linux-firewire-utils (`firewire-request.c`): https://raw.githubusercontent.com/cladisch/linux-firewire-utils/master/src/firewire-request.c (a página https://github.com/cladisch/linux-firewire-utils não abriu por tempo de permissão)
- Apple IOFireWireSBP2 (código aberto): https://github.com/apple-oss-distributions/IOFireWireSBP2
- Apple IOFireWireSerialBusProtocolTransport (plist, transporte, SBP2DiskLogger): https://github.com/apple-oss-distributions/IOFireWireSerialBusProtocolTransport
- Apple IOSCSIArchitectureModelFamily (`IOSCSIPeripheralDeviceNub.cpp`): https://github.com/apple-oss-distributions/IOSCSIArchitectureModelFamily
- Apple, "Using the FireWire Device Interface Libraries" (SBP2SampleProject): https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/WorkingWFireWireDI/FWDevInterfaces/FWChapter.html
- Apple, "Introduction to FireWire Device Interface Guide": https://developer.apple.com/library/archive/documentation/DeviceDrivers/Conceptual/WorkingWFireWireDI/FWDevIntro/FWDevintro.html
- WWDC 2005, sessão 504 (ferramentas do FireWire SDK): https://nonstrict.eu/wwdcindex/wwdc2005/504/
- Lista darwin-kernel, "Firewire debugging" (FireWireKDP no SDK 25), nov/2007: https://lists.apple.com/archives/Darwin-kernel/2007/Nov/msg00056.html
- Repositório: `analysis/links/03-firewire-imdb-sbp2.md`, `docs/pt-BR/estado-atual.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `docs/pt-BR/firewire-teste-pelo-console.md`, `research/noite-2026-12-06/33-nosy-sniffer.md`, `34-sbp2-login-params.md`, `tools/firewire/sbp2_leitura.c` e `LEIAME.md`
