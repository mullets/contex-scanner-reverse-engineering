# 04 — Roteiro: Linux live no iMac (e no MacBook Pro 2011) para ver o login SBP-2 do 815mfp

Data: 7→8/dez/2026 (noite). Roteiro para o Rafael executar. **Nada daqui foi executado.** Os comandos foram conferidos contra o código-fonte do kernel Linux v6.12 (o mesmo ramo do kernel 6.12.117 da ISO recomendada), contra o código do `linux-firewire-utils` e contra as páginas do Debian. Os testes do scanner (console J12) vêm do [guia pelo console](../../docs/pt-BR/firewire-teste-pelo-console.md).

Rótulos: **[fato, fonte]** = lido na fonte citada (código, página, log). **[dedução]** = conclusão minha, ainda não conferida em bancada.

Regras deste roteiro: só leitura no scanner; nenhum `outw`, nenhuma gravação de flash; nenhuma escrita FireWire no scanner a partir do Linux, além das que o próprio `firewire_sbp2` faz no login; **não publicar o GUID** (seção 9 tem o script que apaga o GUID dos arquivos).

---

## Resumo

1. **Distribuição: Debian 13.8 live (kernel 6.12.117), gravada em DVD, boot pelo Option no ícone de CD "Windows"** (modo BIOS do Boot Camp). A ISO live do Debian só traz carregador EFI de 64 bits (`bootx64.efi`) e `isolinux` (BIOS); não traz o de 32 bits. Num iMac de 2006 com EFI de 32 bits, por isso, só o DVD dá boot sem truque [fato, lista de arquivos da ISO; dedução para o iMac]. A ISO `standard` (1,9 GB, só texto) e a `xfce` (3,6 GB) cabem num DVD comum.
2. **O controlador do iMac (Agere/Lucent FW323, PCI `11c1:5811`) não tem quirk nenhuma no `firewire-ohci`**. Só o FW643 revisão 6 tem uma (sem MSI). Não há parâmetro a ajustar [fato, `ohci.c` v6.12, tabela `ohci_quirks`].
3. **O Linux não confere CRC nenhum da Config ROM.** Ele lê de 4 em 4 bytes e só segue os comprimentos e ponteiros [fato, `core-device.c`, `read_config_rom`]. Logo, o CRC errado do bus-info **não impede** o login no Linux. Achado novo: a cada bus reset o Linux relê os 6 primeiros quadlets e os compara com a cópia antiga, **inclusive o CRC do cabeçalho**. Se o scanner gravar um CRC diferente ao reiniciar o chip, o Linux trata o aparelho como "mudado" e o recria [fato, `reread_config_rom`/`fw_device_refresh`]. Isso vira uma hipótese nova, H5b (seção 6).
4. **O `firewire_sbp2` não tem modo de depuração.** Ele tem seis mensagens fixas, e o significado exato de cada uma está na seção 6. O detalhe vem do `firewire_ohci`: com `debug=3`, cada pacote assíncrono e cada self-ID vão para o `dmesg`, inclusive o **ack** que o scanner devolve à escrita do login. As outras saídas são os tracepoints `firewire:*`. O *dynamic debug* não ajuda: os drivers FireWire não têm nenhuma chamada `dev_dbg` [fato, grep em v6.12].
5. **O `linux-firewire-utils` (com `firewire-request`, `lsfirewire` e `lsfirewirephy`) só existe do Debian 13 em diante**, não no 12 [fato, packages.debian.org]. Ele **não vem na ISO live**; instala-se com `apt` ou leva-se o .deb num pendrive. O mesmo vale para `sg3-utils` e `lsscsi`.
6. **Sem tirar e pôr o cabo:** o `firewire_sbp2` fica bloqueado no boot (`modprobe.blacklist=`). Primeiro se vê a enumeração sem login, que é a fase (b) do guia do console. Depois `modprobe firewire_sbp2` dispara o login, que é a fase (c). Para repetir sem mexer no conector, usa-se `firewire-request /dev/fw0 reset` (bus reset pelo lado do iMac).

---

## 1. Escolha da distribuição e do método de boot

### 1.1 O iMac

- [fato, registro de testes linha 17; `hardware/inventario-placas.md`] O controlador FireWire do iMac é **Lucent/Agere ID 5811** (FW323, 1394a, OHCI). [dedução] Com Core 2 Duo T7400 e FW323 (só 1394a, sem porta FW800), o modelo é o **iMac5,1** (fim de 2006, 17"/20"). Conferir: se só existe uma porta FireWire 400, é o 5,1. O 24" (iMac6,1) teria FW800.
- [fato, mesom.de, citando Matt Gadient] iMac5,1, 5,2 e 6,1, MacBook 2,1, MacBook Pro 2,1/2,2 e Mac Pro 1,1 são os Macs de CPU 64 bits com **EFI de 32 bits**. Um sistema de 64 bits roda, mas o carregador de boot em EFI tem de ser de 32 bits.
- [fato, comentários em mattgadient.com] Donos de iMac5,1 e Mac Pro 2,1 relatam boot de DVD live segurando **Option**: o disco aparece como **"Windows"**, que é o modo BIOS de compatibilidade do Boot Camp. O mesmo site registra um caso de "tela cinza e depois pasta com interrogação" com uma ISO híbrida, e por isso ele oferece ISOs modificadas.

### 1.2 Por que Debian 13 live, e não Ubuntu

| Opção | Situação | Rótulo |
|---|---|---|
| **Debian 13.8 live `standard` ou `xfce` em DVD** | ISOs de 21/nov/2026: `standard` 1,9 GB, `xfce` 3,6 GB, cabem num DVD-R de 4,7 GB. Kernel `linux-image-6.12.117+deb13-amd64`. Traz `isolinux` (boot BIOS pelo DVD) e só `EFI/boot/bootx64.efi` (EFI 64 bits). Tem `python3`, `perl`, `pciutils`, `bsdextrautils`, `curl`. **Não tem** `linux-firewire-utils`, `sg3-utils`, `lsscsi` nem `xxd` | [fato, cdimage.debian.org: listagem, `.packages` e `.contents` da ISO standard] |
| `linux-firewire-utils` | Existe em trixie (13), forky e sid. **Não existe no bookworm (12)** | [fato, packages.debian.org] |
| Debian netinst (instalador, não live) por pendrive | Dá boot no EFI de 32 bits de um Mac mini 1,1 segurando Option. É instalador, não sistema live | [fato, ctrl-alt-rees.com, 2024] |
| Pendrive com carregador EFI de 32 bits feito à mão | Método do mesom.de: baixa um `bootia32.efi` de um repositório de terceiros no GitHub | [fato, mesom.de]. **Não recomendo**: é binário de terceiro, e a página tem vários relatos de falha |
| Ubuntu atual | Sem imagem "amd64+mac" há anos. As ISOs desktop atuais passam de 4,7 GB | [fato, ctrl-alt-rees sobre o fim das imagens +mac]; tamanho: [dedução de memória, conferir] |
| Ubuntu antigo (imagem +mac, ex.: 14.04) | Kernel 3.x, sem tracepoints FireWire, repositórios fora de suporte | [dedução] Possível, mas pior para diagnóstico |

**Decisão:** Debian 13.8 live, de preferência **`xfce`** se o iMac tiver 2 GB de RAM ou mais (dá para abrir vários terminais lado a lado). Com menos memória, a **`standard`**, em modo texto, trocando de console com Ctrl+Alt+F1…F6. [fato, página do cdimage] O Debian recomenda pelo menos 2 GiB para desktop em live.

[fato, `ohci.c` v6.12] Os módulos `firewire-core`, `firewire-ohci` e `firewire-sbp2` são do kernel padrão. Conferência no próprio iMac na seção 2.3.

### 1.3 Gravar o DVD

1. Baixar `debian-live-13.8.0-amd64-xfce.iso` (ou `-standard.iso`) e o `SHA256SUMS` de `https://cdimage.debian.org/debian-cd/current-live/amd64/iso-hybrid/`.
2. Conferir: `sha256sum -c --ignore-missing SHA256SUMS`.
3. Gravar em DVD-R, **em velocidade baixa** (o drive do iMac de 2006 é velho):
   - No MacBook Pro 2011 (tem gravador): `hdiutil burn debian-live-13.8.0-amd64-xfce.iso`.
   - No Ubuntu, se houver gravador: `growisofs -dvd-compat -speed=4 -Z /dev/sr0=debian-live-13.8.0-amd64-xfce.iso`.
4. Pendrive (FAT32) com: `tools/firewire/config_rom_crc.py` do repositório, e os .deb para o caso de o iMac ficar sem internet (seção 1.4).

### 1.4 Pacotes extras (instalar já no live, ou levar no pendrive)

Com cabo de rede no iMac (no live, nada se grava no disco):
```
sudo apt update
sudo apt install -y linux-firewire-utils sg3-utils lsscsi
```
Se o `apt update` não achar o repositório, criar `/etc/apt/sources.list` com uma linha só, `deb http://deb.debian.org/debian trixie main`, e repetir.

Sem rede: baixar no notebook Ubuntu, pelas páginas `https://packages.debian.org/trixie/<pacote>` (arquitetura amd64), os pacotes `linux-firewire-utils`, `sg3-utils`, `libsgutils2-1.48` (conferir o nome na página do `sg3-utils`) e `lsscsi`. No iMac: `sudo dpkg -i *.deb`.

---

## 2. Montagem e boot (ordem para não ligar cabo com nada energizado)

### 2.1 Ordem

1. **Tudo desligado** (scanner e iMac). Ligar o cabo FireWire scanner ↔ iMac (porta FW400 de 6 pinos). Ligar o console J12 ao notebook `campvision2` (adaptador FTDI RS-232, já montado).
   [fato, `03-code10-sbp2.md`, passos] A regra do projeto é ligar o cabo com tudo desligado.
2. No notebook: `picocom -b 111607 -g console-AAAAMMDD-HHMM-linux-imac.txt /dev/ttyUSB0`. Anotar a hora do relógio do notebook.
3. Ligar o scanner (com as tentativas no J18 que a PPQ exige) e esperar o fim do boot (para em NOT_READY por causa do `halt adjust on`; é esperado).
4. **Antes de ligar o iMac**, fazer no console a fase (a) da seção 7.1. Com o iMac desligado, o PHY dele fica sem energia e o scanner deve ver "1 nodes" [dedução].
5. Ligar o iMac **segurando Option** até aparecerem os ícones. Escolher o ícone de **CD/DVD "Windows"**. O ícone de disco "Windows" é o XP do Boot Camp; não é esse.
6. No menu do `isolinux` (tela "Live system"), selecionar a primeira linha e apertar **Tab** para editar a linha do kernel. Acrescentar no fim:
   ```
   modprobe.blacklist=firewire_sbp2 firewire_ohci.debug=3
   ```
   Enter.
   - `modprobe.blacklist=firewire_sbp2`: o udev não carrega o sbp2 sozinho quando o scanner aparece. Sem isso, o login acontece no boot, antes de o Rafael estar pronto.
   - `firewire_ohci.debug=3`: AT/AR (1) + self-IDs (2) [fato, `ohci.c` v6.12: `OHCI_PARAM_DEBUG_AT_AR 1`, `_SELFIDS 2`, `_IRQS 4`; no 6.12 o parâmetro aparece como "deprecated in v6.11", mas o código de log continua lá e imprime um aviso limitado].
   - Se a tela ficar preta depois do menu: reiniciar e acrescentar também `nomodeset`.
7. O live entra sozinho (usuário `user`, `sudo` sem senha). Abrir 3 terminais (no XFCE) ou usar Ctrl+Alt+F2/F3/F4 (na `standard`).

### 2.2 Se o DVD não der boot

| Sintoma | Tentar |
|---|---|
| Option não mostra o DVD | Trocar a mídia (DVD-R de outra marca, gravado a 4×); limpar a lente |
| Tela cinza → pasta com "?" | ISO híbrida não aceita pelo modo BIOS do iMac [fato, relato em mattgadient.com]. Tentar a outra ISO (`standard` ↔ `xfce`). Se falhar de novo: ir para o MacBook Pro 2011 (seção 8) |
| Menu aparece, kernel trava | `nomodeset`; depois tirar o `quiet` para ver onde para |
| Drive de DVD morto | MacBook Pro 2011 (seção 8). [dedução] Plano C: pendrive com o **instalador** netinst do Debian 13 (dá boot no EFI de 32 bits; o Debian traz o carregador ia32 assinado no pacote `grub-efi-ia32-signed`); no instalador, Alt+F2 abre um shell com `dmesg`. Não testado: se o instalador carrega `firewire-sbp2` |

### 2.3 Primeira conferência (antes de qualquer teste)

```
mkdir -p ~/fw && cd ~/fw
uname -r | tee kernel.txt                         # esperado: 6.12.117+deb13-amd64
cat /proc/cmdline | tee cmdline.txt               # tem de conter modprobe.blacklist=firewire_sbp2
lspci -nnk | grep -A3 -i 1394 | tee pci.txt       # esperado: [11c1:5811], "Kernel driver in use: firewire_ohci"
lsmod | grep firewire | tee lsmod-antes.txt       # firewire_ohci e firewire_core SIM; firewire_sbp2 NÃO
cat /sys/module/firewire_ohci/parameters/debug    # esperado: 3
modinfo firewire_sbp2 | grep -E '^(filename|parm)' | tee sbp2-modinfo.txt
```

- Se o `lsmod` já mostrar `firewire_sbp2`: o bloqueio não pegou. Rodar `sudo modprobe -r firewire_sbp2`; a remoção faz logout se houver login. Anotar.
- Se o `debug` não estiver em 3: `echo 3 | sudo tee /sys/module/firewire_ohci/parameters/debug`. O parâmetro é gravável com o módulo carregado [fato, `module_param_named(debug, …, 0644)`].
- [fato, `sbp2.c` v6.12] O `firewire_sbp2` tem só dois parâmetros: `exclusive_login` (padrão Y) e `workarounds` (padrão 0). **Não mexer em nenhum** neste teste.

### 2.4 Captura contínua (deixar rodando o tempo todo)

Terminal 1 (o registro principal):
```
sudo dmesg -T | tee ~/fw/dmesg-boot.txt > /dev/null      # tudo desde o boot
sudo dmesg -wT | tee ~/fw/dmesg-ao-vivo.txt              # daqui para a frente
```

Terminal 2 (opcional, só no kernel 6.12: tracepoints, a mesma informação em outro formato):
```
sudo sh -c 'echo 1 > /sys/kernel/tracing/events/firewire/enable; echo 1 > /sys/kernel/tracing/events/firewire_ohci/enable'
sudo cat /sys/kernel/tracing/trace_pipe | tee ~/fw/trace-firewire.txt
```
[fato, `include/trace/events/firewire.h` e `firewire_ohci.h` v6.12] Eventos disponíveis: `async_request_outbound_initiate/complete`, `async_response_inbound`, `async_request_inbound`, `async_response_outbound_*`, `async_phy_*`, `bus_reset_*`, `self_id_sequence`; no ohci, `irqs` e `self_id_complete`.

**Marcas de tempo** (para casar com o console): antes de cada passo, no Terminal 3:
```
echo "=== MARCA <passo> $(date +%T) ===" | sudo tee /dev/kmsg
```
No console J12, a marca é um comando seguro com saída fácil de achar (`show status`), digitado no mesmo minuto. O picocom não carimba hora; anotar a hora à mão.

---

## 3. Fase A: o nó, a Config ROM e o CRC (sem login)

### 3.1 Achar o scanner

```
ls /sys/bus/firewire/devices/
for d in /sys/bus/firewire/devices/fw[0-9]*; do
  case "$d" in *.*) continue;; esac
  echo "$(basename $d): is_local=$(cat $d/is_local) vendor=$(cat $d/vendor 2>/dev/null) vendor_name=$(cat $d/vendor_name 2>/dev/null) model_name=$(cat $d/model_name 2>/dev/null)"
done | tee ~/fw/nos.txt
cat /sys/bus/firewire/devices/fw1.0/{specifier_id,version,model,model_name,modalias} | tee ~/fw/unidade.txt
```

- Atributos existentes: no aparelho, `config_rom`, `guid`, `is_local`, `units`, `vendor`, `model`, `vendor_name`, `model_name` e outros; na unidade, `specifier_id`, `version`, `model`, `modalias`, `rom_index` [fato, `core-device.c` v6.12, `fw_device_attributes` e `config_rom_attributes`]. **Não copiar `guid` nem `units` para o repositório sem a limpeza da seção 9.**
- Esperado [fato, ROM do firmware, `35-config-rom-inf.md`]: `fw0` com `is_local=1` (o próprio iMac); `fw1` com `is_local=0`, `vendor=0x0008c3`, `vendor_name=Contex`; `fw1.0` com `specifier_id=0x00609e`, `version=0x010483`, `model=0x000025`, `model_name=hp 815mfp`. O Model_ID e a folha de texto do modelo ficam no **diretório da unidade**, não no raiz; por isso `model`/`model_name` só existem em `fw1.0` [fato, `show_immediate`/`init_fw_attribute_group`: o atributo só é criado se a chave existir naquele diretório]. No laço acima, `model_name` de `fw1` sai vazio: é normal. Se o scanner não for `fw1`, trocar `fw1` pelo nome certo em todos os comandos.
- No `dmesg-boot.txt`, procurar `created device fw1: GUID …, S400` [fato, `core-device.c`: "created device %s: GUID %08x%08x, S%d00"]. A velocidade é a que o Linux negociou com o PHY do scanner. O TSB43AA82 tem PHY S400, mas a ROM anuncia `link_spd = 0` (S100); com `link_spd` abaixo do PHY, o Linux testa a velocidade lendo a ROM e desce até uma leitura dar certo [fato, `read_config_rom`]. S100 ou S400: anotar.
- Se aparecer `giving up on node …: reading config rom failed: …`, a leitura da ROM falhou no Linux. É a primeira linha da tabela de decisão.

### 3.2 Ler a Config ROM inteira sem mostrar o GUID

O arquivo `config_rom` do sysfs tem os quadlets **na ordem da CPU**, que no x86 é little-endian. O kernel converte cada quadlet com `be32_to_cpus` e o sysfs faz `memcpy` da cópia [fato, `core-device.c`: `read_rom` e `config_rom_show`]. Por isso `od -tx4` mostra os valores certos, e `hexdump -C` mostraria os bytes invertidos.

```
od -An -tx4 -v -w4 /sys/bus/firewire/devices/fw1/config_rom \
 | awk '{printf "%02X: %s\n",(NR-1)*4,(NR==4||NR==5)?"[GUID omitido]":$1}' \
 | tee ~/fw/config-rom-sem-guid.txt
```

Comparar linha por linha com a tabela de `35-config-rom-inf.md` §1 (00h `0420xxxx`, 04h `31333934`, 08h `00ff2000`, 14h `00040f09`, 28h `000aeb10`, 3Ch `54004000`, 40h `3a000a08`, 48h `14060000`, 4Ch `17000025`…). Uma diferença em qualquer linha que não seja 00h, 0Ch ou 10h é achado novo.

### 3.3 Conferir o CRC do bus-info sem publicar o GUID

A ferramenta do repositório (`tools/firewire/config_rom_crc.py`) recusa caminhos em `/sys` e espera quadlets **em big-endian** [fato, `CRC-LEIAME.md` e código]. Então: copiar, converter e rodar.

```
cat /sys/bus/firewire/devices/fw1/config_rom > ~/fw/rom-le.bin
python3 -I -c "import sys,struct;d=open(sys.argv[1],'rb').read();sys.stdout.buffer.write(b''.join(struct.pack('>I',struct.unpack('<I',d[i:i+4])[0]) for i in range(0,len(d),4)))" ~/fw/rom-le.bin > ~/fw/rom-be.bin
python3 -I /media/user/PENDRIVE/config_rom_crc.py ~/fw/rom-be.bin --format binary | tee ~/fw/crc.json
```

(Trocar `/media/user/PENDRIVE` pelo ponto de montagem real do pendrive.)

- [fato, testado aqui com uma ROM sintética de GUID falso] A conversão e a ferramenta funcionam juntas. Os blocos raiz (0F09), unidade (EB10) e folhas (FAD7, B260) deram `ok`, e o bus-info deu `mismatch`.
- Esperado no scanner [fato, `03-config-rom-crc.md`]: bus-info `stored_crc` = EBE1 (ou outro valor, ver abaixo), `computed_crc` = 848B, `status: mismatch`; os outros quatro blocos `ok`.
- A saída JSON não tem o GUID [fato, `CRC-LEIAME.md`]. Os arquivos `rom-le.bin` e `rom-be.bin` **têm o GUID**: não vão para o repositório.

### 3.4 O CRC muda? (teste da H5b, só leitura)

[fato, `core-device.c`, `reread_config_rom`] Depois de cada bus reset, o Linux relê os quadlets 0 a 5 e compara com a cópia guardada. Se qualquer um mudar, inclusive os 16 bits do CRC do cabeçalho, ele desliga as unidades e lê a ROM de novo ("refreshed device fwN"). [fato, `03-config-rom-crc.md` §2.3] O CRC gravado pelo scanner sai de ~4 KB de pilha e pode variar de uma regravação da ROM para outra.

Ler o quadlet 0 **ao vivo**, direto do scanner (não do sysfs, que é cópia):
```
sudo firewire-request /dev/fw1 read 0xfffff0000400 4
```
Saída `result: 0420xxxx`. Repetir: (1) agora; (2) depois de um `auto bus reset` do scanner, se aparecer; (3) no próximo boot do scanner. Anotar só os 4 dígitos do CRC. Não há GUID no quadlet 0.

### 3.5 Bus resets sozinhos (teste da H3 sem login)

Com `debug=3`, cada bus reset aparece no `dmesg` como `firewire_ohci …: N selfIDs, generation G, local node ID ffcX`, seguido de uma linha por nó com velocidade, potência e estado das portas (`p` pai, `c` filho, `-` desligada, `.` inexistente) [fato, `log_selfids` v6.12].

Esperar **2 minutos** sem fazer nada e contar os self-IDs:
- Um a cada ~20 s → o scanner reseta o barramento sozinho sem login (H3, `analysis/links/03` §4.2). No console, conferir se aparece `pfi1 auto bus reset` no mesmo minuto.
- Nenhum → H3 não aparece nesta condição. O console de 7/dez também não mostrou o auto reset (`firewire-teste-pelo-console.md`, passo b4).

### 3.6 Extras de leitura (opcionais)

```
sudo lsfirewire -v | tee ~/fw/lsfirewire.txt          # usa só o sysfs; MOSTRA o GUID → limpar antes de publicar
sudo lsfirewirephy | tee ~/fw/lsfirewirephy.txt       # fabricante/modelo do PHY de cada nó
```
- [fato, man `lsfirewire`] Lê `/sys/bus/firewire/devices/*`; não manda nada ao barramento.
- [fato, `lsfirewirephy.c`] Manda um pacote PHY de **acesso remoto à página 1** (identificação do fabricante) e lê a resposta. É leitura de registrador do PHY, padrão 1394a. Esperado para o scanner: Texas Instruments (OUI 080028). Não mostra o estado das portas.

Neste ponto, fazer no console a fase (b) (seção 7.2).

---

## 4. Fase B: o login (o teste decisivo)

### 4.1 Disparar

Terminal 3:
```
echo "=== MARCA modprobe-sbp2 $(date +%T) ===" | sudo tee /dev/kmsg
sudo modprobe firewire_sbp2
```
No console J12: **não digitar nada nos 40 s seguintes**, só olhar (passo c1 da seção 7.3).

O que o driver faz [fato, `sbp2.c` v6.12]:
1. `sbp2_probe` lê da ROM o `mgt_ORB_timeout`: (0x0A08 >> 8) & 0xFF = 0x0A × 500 ms = **5 s**. O valor fica limitado entre 5 e 40 s; aqui fica em 5 s. O endereço do agente de gerenciamento vem da chave 54h: **FFFF F001 0000**. O driver liga o DMA físico para o nó do scanner (`fw_device_enable_phys_dma`), para o scanner poder ler o ORB na memória do iMac.
2. ~200 ms depois, `sbp2_login` monta o ORB de LOGIN, pedindo 2² = 4 s de reconexão e login exclusivo, e **escreve 8 bytes (o ponteiro do ORB) em FFFF F001 0000**, por escrita em bloco (`TCODE_WRITE_BLOCK_REQUEST`).
3. Espera até 5 s pelo **status** que o scanner deve escrever no endereço de status do iMac.
4. Se falhar: tenta de novo a cada ~200 ms, **até 6 tentativas** no total (`retries++ < 5`). Depois imprime `failed to login to LUN 0000`. Sem bus reset no meio, isso leva ~31 s.
5. Se der certo: imprime `logged in to LUN 0000 (N retries)`, escreve o BUSY_TIMEOUT do scanner (FFFF F000 0210) e faz AGENT_RESET. Em seguida o SCSI do Linux manda **INQUIRY** pelo agente de comando que o scanner devolveu (esperado FFFF F001 0040; `analysis/links/03` §4.3).

### 4.2 O que procurar no `dmesg` (com `debug=3`)

Formato das linhas de pacote [fato, `log_ar_at_event` v6.12]:
`firewire_ohci 0000:xx:xx.x: AT spd S tl TT, ffc1 -> ffc0, <evento>, BW req, fffff0010000 8,0`

- `AT` = pacote que o iMac **transmitiu**; `AR` = pacote que o iMac **recebeu**.
- `ffc1 -> ffc0`: do iMac (nó 1) para o scanner (nó 0), se o scanner continuar como nó 0, como em 7/dez.
- `<evento>` é o que o scanner respondeu no nível de link: `ack_complete`, `ack_pending`, `ack_busy_X/A/B`, `ack_data_error`, `ack_type_error`, `evt_missing_ack`, `evt_timeout`, `evt_flushed`… [fato, tabela `evts[]`].

Linhas a procurar, em ordem:
1. `AT … ffc1 -> ffc0, <ack>, BW req, fffff0010000 8,0`: **a escrita do LOGIN**. O `<ack>` dela é o dado mais importante do teste (tabela 6.2).
2. `AR … ffc0 -> ffc1, …, BW req, <endereço alto do iMac> 8,0` ou `… 20,0`: o **status do login** escrito pelo scanner. O endereço é o do FIFO de status que o Linux reservou, fora da faixa física.
3. Depois de um login aceito: `AT … QW req, fffff0000210` (BUSY_TIMEOUT), `AT … fffff0010044` (AGENT_RESET, agente + 04h) e `AT … BW req, fffff0010048 8,0` (ponteiro do ORB do INQUIRY, agente + 08h).

**O que o log do Linux não mostra** [fato, OHCI: pedidos físicos e leituras da ROM local são atendidos pelo hardware do controlador; dedução quanto ao que aparece]: a **busca do ORB** pelo scanner (leitura em bloco da memória do iMac) e a leitura do EUI-64 do iMac (FFFF F000 040C/0410) não passam pelo contexto AR, então **não aparecem** no `dmesg`. Essas duas etapas só se veem pelo console do scanner: `ifi MTERR` e `MAN TX ERROR` (seção 7.3).

### 4.3 Se o login der certo: só comandos de leitura

```
lsscsi -g | tee ~/fw/lsscsi.txt                 # esperado: tipo "scanner" e um /dev/sgN (não aparece /dev/sdX)
sudo sg_inq /dev/sgN | tee ~/fw/sg_inq.txt      # fabricante/produto/revisão
sudo sg_turs -v /dev/sgN | tee ~/fw/sg_turs.txt
sudo sg_requests -v /dev/sgN | tee ~/fw/sg_requests.txt   # sense pendente (o REQUEST SENSE lê e limpa o erro)
sudo sg_vpd -p 0 /dev/sgN | tee ~/fw/sg_vpd0.txt          # páginas VPD suportadas
```
[fato, `04-sem-windows.md`] O Linux só expõe scanner pelo `sg`. Os comandos acima são INQUIRY, TEST UNIT READY e REQUEST SENSE, que o firmware aceita até em erro (`analysis/links/03` §4.6). **Proibido**: `sg_raw` com qualquer coisa além do READ de estado já documentado, `sg_write_buffer`, `sg_senddiag`, SEND FDh/8Bh.

Depois, **deixar 2 minutos parado** e observar:
- `reconnected to LUN 0000 (N retries)` a cada ~20 s: o laço H3 existe, e o Linux reconecta dentro da janela de 1 s.
- `failed to reconnect` seguido de novo login: a janela de 1 s foi perdida.
- `refreshed device fw1` e `released target …`, seguidos de um login novo, depois de cada bus reset: a ROM **mudou** entre os resets (H5b, seção 3.4).

### 4.4 Repetir o login sem tocar no cabo

```
echo fw1.0 | sudo tee /sys/bus/firewire/drivers/firewire_sbp2/unbind
echo fw1.0 | sudo tee /sys/bus/firewire/drivers/firewire_sbp2/bind
```
[fato, `sbp2.c`: o driver se registra com o nome do módulo, `firewire_sbp2`, no barramento `firewire`] O `unbind` chama `sbp2_remove`, que faz logout. Alternativa: `sudo modprobe -r firewire_sbp2 && sudo modprobe firewire_sbp2`.

Bus reset sem mexer no conector (em vez de tirar e pôr o cabo):
```
sudo firewire-request /dev/fw0 reset          # fw0 = o nó local (is_local=1)
```
[fato, `firewire-request.c`: comandos `reset` e `long_reset`] Equivale a religar o cabo para o barramento, sem risco elétrico no conector.

---

## 5. Leituras manuais com `firewire-request` (se o login falhar)

Sintaxe [fato, `firewire-request.c`, `help()`]: `firewire-request <dev> read <addr> [<length>]`. Com comprimento 4 e endereço alinhado, faz **leitura de quadlet**; com qualquer outro comprimento, faz **leitura em bloco**. Sem comprimento, usa o tamanho do nome do registrador, ou 4. Um erro sai como texto: `address error`, `type error`, `error: busy`, `error: no ack`, `error: cancelled`, `error: bus reset`, `send error`, `data error`.

### 5.1 Seguro (o mesmo tipo de pacote que o kernel já mandou na enumeração)

Leituras de **quadlet** da Config ROM do scanner (`/dev/fw1` = o scanner):
```
for off in 400 404 408 414 418 41c 420 424 428 42c 430 434 438 43c 440 444 448 44c 450; do
  printf "%s: " $off; sudo firewire-request /dev/fw1 read 0xfffff0000$off 4
done | tee ~/fw/rom-ao-vivo.txt
```
- A lista pula de propósito **40C e 410 (o GUID)**.
- O que confirma: 43C = `54004000` (agente em F001 0000), 440 = `3a000a08` (5 s, ORB de 32 bytes), 408 = `00ff2000` (max_rec 2, max_ROM 0).
- [dedução] Uma resposta normal a todas as leituras prova que pedidos de leitura iMac → scanner e respostas scanner → iMac funcionam **na hora do teste**. Isso separa "o scanner não recebe nada" de "o scanner não recebe a escrita".

### 5.2 Permitido com cuidado (efeito no chip não documentado; só depois da fase B)

| Comando | Para quê | Risco | Depois, no console |
|---|---|---|---|
| `sudo firewire-request /dev/fw1 read 0xfffff0000400 8` | Leitura **em bloco** da ROM. A ROM declara max_ROM = 0 ("só de 4 em 4"). Testa se o chip responde a bloco, que é o modo do Windows 7+ | Baixo. [dedução] O chip pode responder com erro ou mandar o pedido para a ARF, e o firmware talvez não responda (o iMac veria `error: cancelled` depois de ~2 s, o tempo-limite de transação dividida do Linux) | `inw reg 0x1064` (ARFThere) e `inw reg 0x101c` |
| `sudo firewire-request /dev/fw1 read 0xfffff0000200 4` (CYCLE_TIME) | Testa se pedidos a registradores CSR **fora** da ROM são atendidos (hardware ou firmware) | Baixo. Mesmo comentário | Idem |

**Ler o "management agent CSR" (FFFF F001 0000): não recomendo.** No SBP-2 esse registrador existe para receber **escritas** (o ponteiro do ORB de LOGIN). [dedução] Uma leitura ali pode cair na ARF como "pedido inesperado" (bit RxUnexp do registrador 08h) e ficar parada, ou voltar como `type error`. Nos dois casos não diz se a **escrita** funciona, que é a pergunta do teste. O mesmo dado se obtém sem tocar no agente:
- o endereço está na ROM: a leitura de 43C acima;
- o estado do agente está no console: `inw reg 0x108c` (MAgtVld/MAgtBsy), `inw reg 0x1090` e `inw reg 0x1094` (endereço armado), `inw reg 0x10c4` (MTErr).

Se ainda assim o Rafael quiser: **uma única** leitura de quadlet `read 0xfffff0010000 4`, depois de todos os outros testes, seguida no console de `inw reg 0x1064`, `0x101c`, `0x1018` e `0x108c`. Anotar o resultado dos dois lados.

### 5.3 Não fazer

| Proibido | Por quê |
|---|---|
| Qualquer `firewire-request /dev/fw1 write …` ou lock (`compare_swap`, `mask_swap`, `add…`) | Escrever em F001 0000 é mandar um LOGIN cru. O ORB teria de estar na memória do iMac, liberado para DMA, e o `firewire-request` não tem como preparar isso. F001 0040–004C (AGENT_RESET, ORB_POINTER, DOORBELL) mexem no agente de comando. FFFF F000 000C (RESET_START) reinicia o nó. FFFF F000 0210 (BUSY_TIMEOUT) o próprio driver já escreve depois do login |
| `firewire-request /dev/fw1 read config_rom` (pelo nome, sem comprimento) | O nome `config_rom` vale 0x400 bytes [fato, tabela de nomes do `firewire-request.c`] → leitura em bloco de 1 KB numa ROM que diz "só quadlet" |
| `firewire-request … broadcast …` | Escrita para todos os nós |
| `firewire-phy-command` (qualquer subcomando) | Manda pacotes de configuração de PHY: gap count, forçar raiz, link-on, resume. Muda o barramento inteiro |
| `firewire_ohci remote_dma=1` | Abre a memória do iMac a qualquer nó [fato, "Enable unfiltered remote DMA"]. O login funciona sem isso |
| `firewire_sbp2 workarounds=…` | Não muda o login (só transferência e INQUIRY); confunde a comparação |
| `sg_raw`/`sg_write_buffer`/`sg_senddiag` | Podem gravar na flash ou entrar em modo de programação (`04-sem-windows.md`, "Comandos proibidos") |
| Ler os GUIDs em voz alta / colar a saída de `lsfirewire -v`, `guid`, `units` ou o `dmesg` cru | GUID (seção 9) |

---

## 6. O que cada mensagem significa (pelo código do Linux v6.12)

### 6.1 `firewire_sbp2` (mensagens fixas; não há outras)

| Mensagem | Quando o código imprime | Leitura |
|---|---|---|
| `logged in to LUN 0000 (N retries)` | Status de login recebido sem erro, resposta com o agente de comando | O scanner recebeu a escrita, buscou o ORB, leu o EUI-64 do iMac e escreveu o status. **O transporte FireWire funciona nos dois sentidos** |
| `ORB reply timed out, rcode 0x00` | A escrita do ponteiro foi aceita (`rcode` = COMPLETE), mas **nenhum status chegou em 5 s** | A escrita chegou ao chip do scanner, mas o login não terminou. Pode ser: o chip não buscou o ORB; a busca falhou; o firmware não tratou; ou o status do scanner não chegou. Separar pelo console (7.3) |
| `ORB reply timed out, rcode 0xffffffff` | Nem a escrita terminou em 5 s (`rcode` ainda −1) | Raro. Fila de transmissão do iMac travada. Repetir; se repetir, problema do lado do iMac |
| `management write failed, rcode 0x14` | `RCODE_NO_ACK`, vindo de `evt_missing_ack` [fato, `handle_at_packet`] | **O scanner não confirmou o pacote da escrita**: não recebeu, ou recebeu corrompido a ponto de não responder. Camada física/link do scanner (alimentação, PHY, terra, cabo) |
| `management write failed, rcode 0x12` | `RCODE_BUSY` (ack_busy_X/A/B) | O chip respondeu "ocupado". Bsy0 ligado ou fila cheia (SntRj). Estado do chip/firmware |
| `management write failed, rcode 0x05` | `RCODE_DATA_ERROR` (ack_data_error) | O chip recebeu o pacote com **CRC de dados errado**. Integridade de sinal: ruído, alimentação, cabo, PHY |
| `management write failed, rcode 0x06` / `0x07` | TYPE_ERROR (ack_type_error ou resposta) / ADDRESS_ERROR (resposta) | O chip recusou o tipo de pacote ou o endereço. Agente não armado no endereço anunciado. Conferir `inw reg 0x108c/0x1090/0x1094` |
| `management write failed, rcode 0x11` | `RCODE_CANCELLED`: ack_pending sem resposta em ~2 s (tempo-limite padrão de transação dividida, 2×8000 ciclos) | O chip disse "depois respondo" e não respondeu. Firmware/chip |
| `management write failed, rcode 0x10` / `0x13` | SEND_ERROR / GENERATION (bus reset no meio) | 0x13 com bus reset coincidente é normal; repetir. 0x10 = erro do controlador do iMac |
| `error status: R:S` | O scanner **escreveu o status** com resposta ≠ 0 ou estado SBP ≠ 0 | O scanner recebeu e **recusou**. R: 1 = falha de transporte, 2 = pedido ilegal, 3 = específico do fabricante. S (SBP-2): 1 tipo não suportado, 4 acesso negado, 5 LUN não suportada, 8 recursos indisponíveis, 9 função rejeitada, 10 login ID desconhecido, 255 erro não especificado (tabela de status do SBP-2, de memória; conferir na norma). Problema de estado/firmware, não de cabo |
| `failed to login to LUN 0000` | Depois da 6ª tentativa sem sucesso | Resume as linhas anteriores. A causa está nas linhas de cima |
| `reconnected to LUN 0000 (N retries)` | Depois de um bus reset, RECONNECT aceito | Normal. Se vier a cada ~20 s: laço H3 |
| `failed to reconnect` | RECONNECT recusado/sem resposta na mesma geração | Janela de 1 s do scanner perdida (`34-sbp2-login-params.md`); o driver volta a fazer LOGIN |
| `status write for unknown ORB` | Chegou status que não corresponde a nenhum ORB pendente | Status atrasado (chegou depois dos 5 s) ou com endereço de ORB errado. **Importante:** mostra que o caminho scanner → iMac funciona, mas lento ou errado |
| `non-ORB related status write, not handled` | Status com origem 2 ou 3 (não solicitado) | Scanner mandou aviso por conta própria; anotar |

Fontes: `sbp2.c` v6.12, linhas ~405–455 (`sbp2_status_write`), ~460–490 (`complete_transaction`), ~560–640 (`sbp2_send_management_orb`), ~790–960 (`sbp2_login`, `sbp2_reconnect`), ~1040–1085 (timeout); constantes RCODE em `include/uapi/linux/firewire-constants.h`; mapeamento ack → rcode em `ohci.c` (`handle_at_packet`) e `core-transaction.c` (`transmit_complete_callback`).

### 6.2 `firewire_ohci` com `debug=3` (o ack da escrita do login)

| Evento na linha `AT … BW req, fffff0010000 8,0` | Significado | Bloco suspeito |
|---|---|---|
| `ack_complete` | O link do scanner recebeu e aceitou | Escrita OK. Seguir para o status (linha AR) e o console |
| `ack_pending` | Aceitou; vai mandar resposta de escrita separada (`AR … W resp`) | OK se a `W resp` vier com rcode 0 |
| `ack_busy_X/A/B` (várias vezes) | Recusou temporariamente | Bsy0, ARF/MRF cheia |
| `ack_data_error` | Recebeu com erro de CRC nos dados | **Sinal/alimentação** |
| `ack_type_error` | Não aceita esse tipo de pacote nesse endereço | Configuração do agente |
| `evt_missing_ack` | Nenhum ack voltou | **Recepção do scanner** (PHY/link), ou ack perdido no caminho de volta |
| `evt_timeout` / `evt_flushed` | Controlador desistiu / descartou por bus reset | Repetir; correlacionar com self-IDs |

Self-IDs (debug 2): anotar a velocidade do nó do scanner (`S100`/`S400`), a potência e as portas. [dedução] Se aparecer o scanner como raiz com 2 nós, comparar com o bit Root do console (b3).

---

## 7. O que digitar no console J12 (antes, durante, depois)

Regras do guia do console, §0: comando começando com letra, minúsculas, nunca Enter em linha vazia, nada de `outw`/`out`/`wp`/`set …`/`tr <arg>`/`test im`/`reconnect` sem aprovação. Ler só os endereços listados. O `sci = 3` já basta: o FireWire só testa o nível até 2, e as linhas de login saem até com sci = 0 [fato, `08-trace-maximo-login.md`, resumo 1–2]. **Não mudar o trace.**

### 7.1 Antes de ligar o iMac (cabo ligado, iMac desligado) — fase (a)

`show scsi status` · `inw reg 0x1004` · `inw reg 0x1000` · `inw reg 0x17fc` · `inw reg 0x1014` · `inw reg 0x1010` · `inw reg 0x108c` · `inw reg 0x1088` · `inw reg 0x1090` · `inw reg 0x1094` · `inw reg 0x1024` · `inw reg 0x1020` · `inw reg 0x102c` (duas vezes, 10 s entre elas) · `inw reg 0x104c` · `inw reg 0x1048` · `inw reg 0x1008` · `inw reg 0x10c4` · `inw reg 0x10c0` · `inw reg 0x1064` · `inw reg 0x1074` · `inw reg 0x1054` · `inw reg 0x11f0` · `inw reg 0x1040`.
Valores esperados: tabela do guia, §7(a). Se o iMac desligado ainda contar como nó ("of 2 nodes"), anotar; isso não invalida o teste.

### 7.2 Depois do boot do Linux, com o `firewire_sbp2` bloqueado — fase (b)

- Na tela: `pfi1 bus reset` … `of 2 nodes, error code 0h` quando o iMac liga o PHY (pode haver vários durante o boot do Linux).
- Digitar: `inw reg 0x104c` · `inw reg 0x1048` · `inw reg 0x1008` · `inw reg 0x10c4` · `inw reg 0x10c0` · `inw reg 0x101c` · `inw reg 0x1018` · `show scsi status`.
- Esperar 2 minutos olhando (casar com a seção 3.5): `pfi1 auto bus reset`?
- Fazer as leituras da seção 3/5.1 **no Linux** e, logo depois, repetir `inw reg 0x10c4` (ARErr `0002h`, ARRtry `0200h`?) e `inw reg 0x101c` (HdrErr `0010h`?). As leituras da ROM pelo Linux são atendidas pela autoresposta do chip.

### 7.3 Login (`modprobe firewire_sbp2`) — fase (c)

1. **0–40 s depois do `modprobe`: não digitar.** Só olhar: `pfi1 SBP LOGIN`, ` - node ID…`, `pfi1 ML_PFI_AGENT_WRITTEN`, `pfi1 MAN TX ERROR`, `ifi MTERR`, `pfi1 transaction error`, `pfi1 unsupported function`, `pfi1 reconnect time-out`, `dfi1 read empty MRF`.
2. Logo depois (sem bus reset no meio: os bits presos se apagam a cada interrupção atendida), na ordem: `inw reg 0x1018` · `inw reg 0x1064` · `inw reg 0x101c` · `inw reg 0x10c4` · `inw reg 0x10c0` · `inw reg 0x1074` · `inw reg 0x108c` · `inw reg 0x1098` · `inw reg 0x10a0` · `inw reg 0x1034` · `inw reg 0x1088` · `inw reg 0x10bc` · `show scsi status`.
3. Se houve login: `show scsi status` deve mostrar o "Login node ID" diferente de 3Fh. Depois do `sg_requests`, `show errors`.
4. No fim: `show scsi status` e `show errors`. Fechar o picocom (Ctrl+A Ctrl+X) só depois de copiar o `dmesg`.

Interpretação de cada bit: guia do console, §7(c), tabela "Leitura dos resultados".

---

## 8. Caminho alternativo: MacBook Pro 2011 com Linux live

- **Controlador:** LSI/Agere **FW643 "TrueFire" PCIe 1394b, `[11c1:5901]` revisão 08** [fato, wiki.debian.org/InstallingDebianOn/Apple/MacBookPro/8-1 e fóruns do Arch com `lspci` de MacBookPro8,1]. A única quirk do Linux para o FW643 é "sem MSI" na **revisão 6** [fato, `ohci.c`]. Na 08, nada a ajustar. É uma **segunda pilha de controlador** (FW643 × FW323), útil para separar "lado do iMac" de "lado do scanner".
- **Boot:** EFI de 64 bits; o pendrive dá boot normalmente. Gravar `debian-live-13.8.0-amd64-xfce.iso` com `sudo dd if=… of=/dev/sdX bs=4M status=progress conv=fsync` no Ubuntu (conferir `/dev/sdX` com `lsblk` antes e depois de espetar). Ligar segurando **Option**, escolher **"EFI Boot"**. No GRUB, tecla **e** para editar a linha `linux` e acrescentar os mesmos `modprobe.blacklist=firewire_sbp2 firewire_ohci.debug=3`; F10 para iniciar. [dedução] Nos de 15"/17" (Radeon), se a tela travar, acrescentar `nomodeset`.
- **Cabo:** a porta é FW800 de 9 pinos (1394b "bilíngue"); o scanner tem 6 pinos (1394a). Usar **um cabo 9 → 6 pinos** direto, sem adaptador empilhado em cabo. O adaptador 9 → 4 pinos não serve: o conector do scanner é de 6. [dedução] A porta bilíngue fala 1394a com o scanner (S400 no máximo); o Linux testa a velocidade lendo a ROM quando há PHY 1394b no caminho [fato, `read_config_rom`: `device->max_speed == SCODE_BETA` → sonda].
- **Ordem:** igual à do iMac (cabo com tudo desligado, scanner primeiro, depois o MBP).
- **Comandos:** os mesmos das seções 2.3 a 7. Em `lspci -nnk`, esperar `[11c1:5901] (rev 08)`.
- **Ganho:** se o iMac e o MBP falharem **do mesmo jeito** (mesmo rcode, mesmo ack, mesmo console), o controlador do computador está descartado.
- No macOS do MBP, o teste equivalente é o `tools/firewire/sbp2_leitura.c` (exige Snow Leopard + Xcode 3.2; não compilado). O Linux é mais direto.

---

## 9. Arquivos e limpeza do GUID

Salvar tudo em `~/fw/` e copiar ao fim para o pendrive ou por `scp` para o `campvision2`. **Antes de qualquer cópia para o repositório**, rodar no iMac (os valores não aparecem na tela):
```
cd ~/fw
G1=$(cat /sys/bus/firewire/devices/fw1/guid); G0=$(cat /sys/bus/firewire/devices/fw0/guid)
for G in "$G1" "$G0"; do
  H=${G:2:8}; L=${G:10:8}
  sed -i -e "s/${H}${L}/[GUID omitido]/Ig" -e "s/${H}/[GUID-alto omitido]/Ig" -e "s/${L}/[GUID-baixo omitido]/Ig" *.txt
done
grep -il "0008c3" *.txt     # conferir à mão o que sobrou (0008c3 sozinho é o OUI da TI, público)
```
- O que tem GUID: `created device …: GUID …` no `dmesg`; com `debug=3`, as respostas `QR resp = xxxxxxxx` às leituras de 40C e 410; `lsfirewire -v`; `guid`; `units`; os `.bin`. O `sed` acima trata os textos; os `.bin` **não** vão para o repositório.
- Os arquivos do console seguem a regra do guia (`show scsi status` mostra o GUID).

Lista mínima para o repositório: `kernel.txt`, `cmdline.txt`, `pci.txt`, `lsmod-antes.txt`, `nos.txt`, `unidade.txt`, `config-rom-sem-guid.txt`, `crc.json`, `rom-ao-vivo.txt`, `dmesg-boot.txt`, `dmesg-ao-vivo.txt`, `lsscsi.txt` e `sg_*.txt` (se houver), e o log do picocom, todos limpos.

---

## 10. Tabela de decisão

Colunas: o que o Linux mostra · o que o console mostra → conclusão sobre o **scanner**, sobre o **Windows**, sobre o **CRC** e sobre a **fonte** (PPQ-1003D) → próximo passo. Tudo **[dedução]** a partir das seções 4–7, do guia do console e de `analysis/links/03` §4.7 (H1–H5).

| # | Linux | Console J12 | Scanner | Windows | CRC | Fonte | Próximo passo |
|---|---|---|---|---|---|---|---|
| 1 | Sem `created device fw1`; `giving up on node … reading config rom failed` | `2 nodes, error code 0h` | Enumeração quebrada nesta montagem (o Windows lia a ROM) | Inocente | Irrelevante | Possível (3,3 V da IMDB) | Repetir com outra porta do chip (porta 1 ↔ 2), outro cabo; M1–M6 do estudo do chip |
| 2 | Nó criado, ROM igual à tabela, bus-info `mismatch` e o resto `ok` | — | ROM coerente; defeito do CRC **confirmado no Linux** | — | Confirmado, e o Linux **ignora** | — | Seguir para o login |
| 3 | Escrita do LOGIN com `evt_missing_ack`; `management write failed, rcode 0x14` ×6 | Nenhuma linha `pfi1 SBP`; 0x1018 sem ARFRxd/AgntWr; 0x101c sem HdrErr | **Recepção do scanner falha** para essa escrita (PHY/link/alimentação), embora leituras curtas passem | Inocente: o mesmo defeito explica o Código 10 | Não é a causa (o Linux não confere CRC) | **Suspeita forte** | Medir ripple/3,3 V na IMDB durante o login; comparação A–B–A com outra fonte; outra IMDB |
| 4 | `ack_data_error`, `rcode 0x05` | HdrErr (`0010h` em 0x101c) às vezes | Pacotes chegam corrompidos | Inocente | Não | **Suspeita forte** (ruído) | Idem 3, e cabo curto |
| 5 | `ack_busy_*`, `rcode 0x12` | 0x1014 com Bsy0 (`0800h`) ou SntRj (`0080h` em 0x101c) | Chip "ocupado": estado do link/firmware | Inocente | Não | Fraca | Ver por que Bsy0/fila cheia; `show scsi status` |
| 6 | `ack_type_error`/`rcode 0x06/0x07` | 0x108c sem MAgtVld, ou 0x1090/0x1094 ≠ 4000h/0000h | Agente não armado no endereço da ROM | Inocente | Não | Fraca | Firmware/configuração do chip (`analysis/links/03` §1.2) |
| 7a | `ack_complete` + `ORB reply timed out, rcode 0x00` ×6 | **Nenhuma** linha pfi; ARFRxd=0, MOREnd=0 | Escrita aceita pelo link, mas o agente não buscou o ORB e o firmware não viu (H1 interrupção, ou agente em hardware parado) | Inocente | Não | Possível | `inw reg 0x10c4/0x1074/0x108c`; J21 (linhas de interrupção) |
| 7b | Idem | `ifi MTERR` ou MTErr (`0010h` em 0x10c4) | O chip tentou **ler o ORB no iMac** e falhou: transmissão do scanner, ou DMA físico do iMac | Provavelmente inocente | Não | Possível (transmissão sob carga) | Repetir no MBP (outro controlador): se igual, lado do scanner |
| 7c | Idem | `pfi1 SBP LOGIN` + `MAN TX ERROR` | Login recebido; falhou a leitura do EUI-64 do iMac ou a escrita do status | Inocente | Não | Possível | Idem 7b |
| 7d | Idem, e depois `status write for unknown ORB` | `pfi1 SBP LOGIN` sem erro | Scanner respondeu, mas tarde demais (> 5 s) ou com endereço errado | — | Não | Fraca | Medir o atraso no `dmesg -T`; firmware ocupado (NOT_READY?) |
| 8 | `error status: R:S` | `pfi1 SBP LOGIN` | Scanner **recusou** o login conscientemente | Inocente no transporte | Não | Não | Ler R:S; `analysis/links/03` §4.3 item 10 |
| 9 | `logged in` + `sg_inq` OK + `sg_requests` com **sense key 4** | `Login node ID` ≠ 3Fh | FireWire bom; scanner travado em erro de hardware (ERROR 32 de costura das câmeras) | **H4**: o driver do Windows provavelmente desiste nos primeiros comandos | Não é a causa no Linux; no Windows não se sabe | Não | Resolver o erro 32 (câmera A) e repetir no Windows |
| 10 | `logged in`, TUR OK, sense limpo | Login aceito | **Scanner bom no FireWire** | **O problema é do Windows/driver** (ID/INF, `sbp2port`, reconexão) | **Candidato no Windows** (H5) | Não | XP no iMac: Visualizador de Eventos `sbp2port`; teste de correção da ROM (`03-config-rom-crc.md` §5, só com aprovação) |
| 11 | `logged in` e `reconnected to LUN` a cada ~20 s | `pfi1 auto bus reset` a cada ~20 s | Laço H3 confirmado; o Linux aguenta | Pode perder a janela de 1 s (KB 894480) | — | Não | No Windows, abrir o programa < 20 s depois de o scanner aparecer |
| 12 | `refreshed device fw1` / `released target` + novo login a cada reset; quadlet 0 (`read 0xfffff0000400 4`) muda | Reinício do chip (ROM regravada) | **H5b**: o CRC do cabeçalho muda a cada regravação, e os hosts veem um "aparelho novo" | **Explicação candidata** para o Código 10 cíclico | **Agravado**: além de errado, varia | Não | Registrar os valores; comparar com o T2 de `03-config-rom-crc.md` |
| 13 | `failed to reconnect` repetido | Login com reconexão perdida | Janela de 1 s apertada demais | Windows (mais lento) sofre mais | Não | Não | Documentar tempos |
| 14 | iMac e MBP com o **mesmo** resultado de falha | Igual | Lado do scanner | Inocente | — | — | Seguir pelas linhas 3–8 |
| 15 | iMac falha e MBP loga (ou o contrário) | — | Scanner OK | — | — | — | Problema de compatibilidade com aquele controlador; anotar chip e revisão |
| 16 | Resultado muda trocando **só a fonte** (PPQ ↔ outra, A–B–A) | — | — | — | — | **Confirmada** | Reparo/substituição da PPQ-1003D (`solucao-barata-fonte.md`) |

Leitura geral:
- **Linux falha (3–8)** → o Código 10 nasce no scanner ou no caminho físico, e o CRC não é a causa: o Linux nem o confere.
- **Linux funciona (9–11)** → o Código 10 nasce no estado do scanner (9) ou no Windows (10–11). Só nesses casos o CRC volta a ser suspeito.

---

## 11. Limites

- Nada foi executado. Os formatos de linha vêm do código do kernel 6.12. Números de PCI (`0000:xx:xx.x`) e de nó podem diferir na bancada.
- Não confirmei, numa fonte, o boot desta ISO 13.8 específica num iMac5,1. Os relatos são de outras distribuições e versões, e um deles é de falha com ISO híbrida. Daí o plano B (MBP) e o plano C (instalador netinst).
- Os significados dos códigos de status SBP-2 (R:S) foram escritos de memória da norma SBP-2; conferir na norma antes de concluir algo com eles.
- A afirmação de que a busca do ORB e a leitura do EUI-64 não aparecem no log AR vem do funcionamento do OHCI (pedidos físicos e ROM local atendidos em hardware). Não foi conferida neste FW323.
- `firewire_ohci debug` está marcado como obsoleto desde o 6.11; num kernel futuro pode sumir. Os tracepoints substituem.
- O `lsfirewirephy` lê só a página de identificação do PHY, não o estado das portas.

## Fontes

Kernel Linux (código-fonte, tag v6.12, lido em 7/dez/2026):
- `drivers/firewire/sbp2.c`: https://github.com/torvalds/linux/blob/v6.12/drivers/firewire/sbp2.c
- `drivers/firewire/ohci.c` (quirks, `debug`, `log_ar_at_event`, `log_selfids`, `handle_at_packet`): https://github.com/torvalds/linux/blob/v6.12/drivers/firewire/ohci.c
- `drivers/firewire/core-device.c` (`read_config_rom`, `reread_config_rom`, `config_rom_show`, atributos sysfs): https://github.com/torvalds/linux/blob/v6.12/drivers/firewire/core-device.c
- `drivers/firewire/core-transaction.c` (`transmit_complete_callback`) e `core-card.c` (`DEFAULT_SPLIT_TIMEOUT`): https://github.com/torvalds/linux/tree/v6.12/drivers/firewire
- `include/uapi/linux/firewire-constants.h` (RCODE/ACK): https://github.com/torvalds/linux/blob/v6.12/include/uapi/linux/firewire-constants.h
- `include/trace/events/firewire.h` e `firewire_ohci.h`: https://github.com/torvalds/linux/tree/v6.12/include/trace/events
- Comparação com v6.1 (Debian 12): mesmo `debug`, com o bit 8 de bus resets, sem tracepoints.

Ferramentas:
- `linux-firewire-utils` (`firewire-request.c`, `lsfirewirephy.c`): https://github.com/cladisch/linux-firewire-utils
- Pacote Debian (trixie, forky, sid; ausente do bookworm): https://packages.debian.org/linux-firewire-utils
- Manual do `lsfirewire`: https://manpages.ubuntu.com/manpages/noble/man8/lsfirewire.8.html

Boot e hardware:
- Debian live 13.8.0 (listagem, tamanhos, `.packages` e `.contents` da ISO standard): https://cdimage.debian.org/debian-cd/current-live/amd64/iso-hybrid/
- ctrl-alt-rees, Macs de 2006 com EFI de 32 bits (Debian netinst por USB com Option; fim das imagens amd64+mac): https://ctrl-alt-rees.com/2024-08-13-operating-system-options-for-32-bit-efi-mac-macmini-11-21-macbook-imac-64-bit-usb-install.html
- Matt Gadient, Linux em Macs de EFI de 32 bits (comentários: DVD aparece como "Windows" no iMac5,1; caso de tela cinza): https://mattgadient.com/linux-dvd-images-and-how-to-for-32-bit-efi-macs-late-2006-models/
- mesom.de, pendrive com EFI de 32 bits (lista de modelos; método não recomendado aqui): https://mesom.de/efi32boot/index.html
- Debian Wiki, MacBookPro8,1 (`lspci` com FW643 `[11c1:5901]` rev 08): https://wiki.debian.org/InstallingDebianOn/Apple/MacBookPro/8-1

Repositório (lidos):
- `docs/pt-BR/estado-atual.md`, `docs/pt-BR/firewire-ti-estudo-chip.md` §5, `docs/pt-BR/firewire-teste-pelo-console.md` §0–§7, `docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md` etapa D
- `analysis/links/03-firewire-imdb-sbp2.md` §3, §4.7, §6.2
- `research/noite-2026-12-06/03-code10-sbp2.md`, `04-sem-windows.md`, `29-pi-firewire.md`, `34-sbp2-login-params.md`, `35-config-rom-inf.md`
- `research/firewire-2026-12-08/03-config-rom-crc.md`, `08-trace-maximo-login.md`
- `tools/firewire/config_rom_crc.py` e `CRC-LEIAME.md`; `hardware/inventario-placas.md`; `docs/pt-BR/hp815mfp-registro-de-testes.md` linha 17
