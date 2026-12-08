# 03 — Config ROM do 815mfp: CRCs, a rotina do firmware, a versão do executável e a conformidade dos campos

Estudo de mesa (7→8/dez/2026). Nada foi gravado no scanner, no PC ou em qualquer hardware. Rótulos: **[fato]** (log, endereço no firmware ou cálculo reproduzível), **[dedução]** (com a base indicada), **[não verificado]**.

Fontes: `logs/console/2026-12-07-1648-boot-IMDB-rafael-sci3.txt` (GUID omitido), log local completo do mesmo boot (boot nº 572, com o GUID; **não publicado**), firmware `6G_1094.bin` (só análise estática; HEX = endereço do mapa de arquivo, offset no arquivo = HEX − 0x20000), `analysis/links/03-firewire-imdb-sbp2.md`, `tools/firewire/CRC-LEIAME.md`, código do Linux (`drivers/firewire/core-device.c` e `sbp2.c`).

## Resumo

1. **[fato]** Com o GUID real (só localmente), o CRC-16 IEEE 1212 confere em todos os blocos, **exceto no bus-info**. Root 0F09, unit EB10, folhas FAD7 e B260 conferem; no bus-info o valor gravado é EBE1 e o calculado sobre crc_length = 0x20 quadlets é **848B**. O valor 848B que o projeto já tinha publicado está **confirmado**.
2. **[fato, 6G_1094]** A rotina de CRC em HEX `B753C` usa como contador de quadlets os **16 bits altos inteiros** do cabeçalho. No bus-info isso dá `0x0420` = 1056 quadlets, quando deveria usar só o byte crc_length (`0x20` = 32). O algoritmo, a ordem de bytes e o ponto de partida estão certos. O erro está **só no comprimento**: o laço passa do fim da ROM (33 quadlets na pilha) e lê mais 1024 quadlets (4 KB) de pilha.
3. **[fato]** O `6G_1094.bin` **não é** o Executable 1335 instalado. O carimbo é "1094 / Sep 23 2005 / 08:15:42", contra "1335 / Nov 05 2007 / 15:46:47" no boot. Mensagens do boot não existem no 6G_1094, e a sequência do `pfi` também mudou. O conteúdo da ROM e os textos `WRITE/READ CONFIG ROM` são idênticos. **[dedução]** A rotina da ROM foi herdada, e o 1335 mostra o mesmo defeito na prática. O mecanismo exato no 1335 continua sem prova.
4. **[fato]** Os outros campos estão dentro das normas, com três ressalvas menores: generation = 0, link_spd = S100 abaixo do PHY e max_rec = 2 (8 bytes). Não há outro erro de CRC, de ponteiro ou de comprimento.
5. **[dedução]** Dá para corrigir a ROM em tempo de execução sem gravar flash: são 6 a 8 `outw reg` no console. Isso está descrito na seção 5 e marcado **NÃO USAR sem aprovação**.

---

## 1. Reprodução dos CRCs (IEEE 1212, CRC-16 0x1021, inicial 0, quadlets em big-endian)

Método: o `tools/firewire/config_rom_crc.py` do repositório foi rodado sobre o log **local** completo (boot 572, snapshot READ). Houve também uma conferência independente com uma réplica em Python da rotina do firmware (HEX `B753C`, por nibble), que bateu com `binascii.crc_hqx` em 2000 vetores aleatórios. O GUID não foi impresso nem gravado.

| Bloco | Offset | Comprimento usado | Gravado | Resultado |
|---|---|---|---|---|
| Bus-info (cabeçalho) | 00h | crc_length = 0x20 (32 quadlets, 04h–80h) | EBE1 | **não confere** (calculado 848B) |
| Diretório raiz | 14h | 4 | 0F09 | confere |
| Diretório da unidade | 28h | 10 | EB10 | confere |
| Folha de texto (fabricante) | 54h | 4 | FAD7 | confere |
| Folha de texto (modelo) | 68h | 6 | B260 | confere |

- **[fato]** A ferramenta sai com código 1 (divergência) no log local e com código 2 (dados faltando) no log público, como esperado.
- **[fato]** Todos os snapshots com a ROM completa (WRITE e READ, em quatro arquivos) são **do mesmo boot (572)**. O GUID é o mesmo em todos e o cabeçalho é sempre 0420EBE1. **Ainda não se sabe se o EBE1 muda de um boot para outro** (ver o teste T2).
- **[fato]** Outras hipóteses para o EBE1 também **não** batem: CRC só sobre info_length (4 quadlets), CRC com bytes em little-endian e CRC sobre 0x420 quadlets completando com zeros ou com FFh. Os valores intermediários não são publicados porque dependem do GUID.

## 2. A rotina que monta a ROM, calcula os CRCs e grava no chip (6G_1094)

### 2.1 Cadeia de chamadas

| HEX | O que faz | Rótulo |
|---|---|---|
| `B318C` → `B3199` | início da tarefa `pfi`: chama o método +0Ch do driver `dfi` (= `BACDC`) | [fato] |
| `BACDC` → `BADE1` | energiza o chip e chama o método +14h (= `BA98C`, "set configuration"); vtable do dfi em `D432C`, ponteiros em `D4338`/`D4340` | [fato] |
| `BA98C` | monta a ROM numa variável **local na pilha** (`[ebp-84h]`…`[ebp-4]`, 33 quadlets = 84h bytes), calcula os 5 CRCs e chama o gravador | [fato] |
| `B753C` | rotina de CRC (um cabeçalho por chamada) | [fato] |
| `B75CC` | grava a ROM no TSB43AA82 pelas portas F8h/FCh | [fato] |
| `B1D3C` (método +08h do pfi, "auto bus reset") | depois de 7 esperas, chama de novo o +0Ch → `BACDC` → `BA98C`: **regrava a ROM** | [fato] |

### 2.2 Montagem (`BA98C`)

- **[fato]** `BA9BE–BAA03`: antes da ROM, grava o reg. 48h (porta 1090h) = 4000h e o reg. 4Ch (1098h/109Ch) = 0040h/0001h.
- **[fato]** `BAA04–BAAE7`: imediatos da ROM. O cabeçalho do bus-info é `0x04200000` em `[ebp-84h]` (`BAA17`). O cabeçalho do root é `0x00040000` (`BAA04`), o da unidade é `0x000AF090` (`BAA66`; o F090 é um valor antigo, que o CRC sobrescreve) e os das folhas são `0x00040000` e `0x00060000`.
- **[fato]** `BAAEA–BAB0D`: o Model_ID vem de `0x3AD28`. Os textos vêm de `0x3AEA8` (modo 1: 9 bytes de `[4865Eh]`; modo 2: 17 bytes de `[48667h]`), copiados com inversão de bytes dentro de cada quadlet (índice i → `(i & ~3) + 3 − (i & 3)`).
  - **[dedução, correção menor ao links/03 §3.1]** O 9º byte do fabricante cai no byte **mais alto** do cabeçalho da folha do modelo. Esse byte já vale 00, e o CRC da folha é calculado depois. O 17º byte do modelo cai em `[ebp+3]`, o byte **mais alto do EBP salvo**. Com RAM abaixo de 16 MB esse byte já vale 00. Nos dois casos o byte escrito é NUL, portanto não há efeito.
- **[fato]** `BAB15–BAB4A`: **ordem dos CRCs**: root (`[ebp-70h]`), unidade (`[ebp-5Ch]`), folha (`[ebp-30h]`), folha (`[ebp-1Ch]`) e **por último** o bus-info (`[ebp-84h]`). Portanto, quando o CRC do bus-info é calculado, os 32 quadlets seguintes já estão no valor final, e é exatamente com eles que se obtém 848B.
- **[fato]** `BAB4F–BAB5D`: `B75CC(84h, &rom)`, ou seja, 84h bytes = 33 quadlets.

### 2.3 A rotina de CRC (`B753C`): onde está o erro

```
B7545  mov ebx,[edi]          ; cabeçalho
B7547  mov eax,ebx
B7549  shr eax,10h            ; eax = 16 bits altos  <-- comprimento
B754C  cmp ax,1 / jb fim
B7555  and eax,0FFFFh         ; contador = 0x0420 no bus-info (deveria ser 0x20)
B7560  mov esi,[edi]          ; quadlet (dword nativo)
B7568  mov ecx,1Ch            ; nibbles do bit 28 ao 0 (MSB primeiro)
...    s = nib ^ (crc>>12 & 0Fh); crc = (crc<<4) ^ (s<<12) ^ (s<<5) ^ s
B759C  dec eax / jne B7560
B75A9  and ebx,0FFFF0000h / or ebx,crc / mov [edi],ebx   ; guarda nos 16 bits baixos
```

- **[fato] Algoritmo:** é o CRC-16 por nibble da IEEE 1212. A réplica bate com o CRC-ITU-T/`crc_hqx` em 2000 vetores.
- **[fato] Ordem de bytes:** a ROM fica na pilha como inteiros nativos (`0x31333934` = "1394"). Como a rotina consome os nibbles do bit 28 para baixo, isso equivale a processar os bytes em big-endian, que é o certo. A prova é que os quatro blocos que usam a mesma rotina conferem.
- **[fato] Faixa inicial:** começa no quadlet logo depois do cabeçalho (`add edi,4`), que é o certo.
- **[fato] Comprimento: ERRADO só no bus-info.** Em diretórios e folhas, os 16 bits altos são o comprimento (4, 0Ah, 4, 6). No bus-info o cabeçalho tem outro formato: `info_length(8) | crc_length(8) | crc(16)`. A rotina pega `0x0420` em vez do `crc_length` = `0x20`. O laço percorre **1056 quadlets = 4224 bytes**, de `[ebp-80h]` até `[ebp+1000h]` do quadro de `BA98C`: os 32 quadlets da ROM (04h–80h), seguidos de 1024 quadlets de pilha (EBP salvo, endereço de retorno, quadros de `BACDC` e `B318C` e, possivelmente, o que houver além do topo da pilha da tarefa).
- **[dedução]** A correção certa seria usar `(cabeçalho >> 16) & 0FFh` apenas para o bus-info, que é como o Linux faz em `fw_compute_block_crc` (já citado no `CRC-LEIAME.md`).
- **[dedução]** O EBE1 gravado é a continuação do CRC a partir do estado 848B sobre esses 4 KB de pilha. Não dá para reproduzi-lo sem o conteúdo da RAM. Se a pilha for igual em todo boot, o valor se repete; se não for, varia.

### 2.4 Gravação no chip (`B75CC`)

**[fato]** A sequência de E/S (palavra baixa primeiro, depois a alta) é esta:

1. reg. 8Ch: `1118h` ← 0084h, `111Ch` ← 0084h (tamanho da ROM).
2. reg. F8h: `11F0h` ← 8000h, `11F4h` ← 0000h; depois `11F0h` ← 8400h, `11F4h` ← 0000h.
3. 33× reg. FCh: `11F8h` ← quadlet & FFFFh, `11FCh` ← quadlet >> 16 (o ponteiro avança sozinho; a escrita é **sequencial a partir do quadlet 0**).
4. `11F0h` ← 8400h (volta o ponteiro); com trace ≥ 1, relê 33 quadlets por `11F8h/11FCh` e imprime "READ CONFIG ROM".
5. `11F0h` ← 4000h, `11F4h` ← 0000h (ROMValid). A partir daí o chip responde sozinho às leituras.

**[não verificado]** O significado exato dos bits 8000h e 0400h no F8h. O datasheet SGLS221 não pôde ser baixado nesta sessão (bloqueado pelo proxy). Os valores acima são os que o firmware escreve.

## 3. O 6G_1094 é o Executable 1335? **Não.**

| Item | Boot real (1335) | `6G_1094.bin` | Rótulo |
|---|---|---|---|
| Carimbo do executável | "Executable 1335, Nov 05 2007, 15:46:47" | `"08:15:42  Sep 23 2005  1094"` no fim do arquivo (offset 1AFFB0h); a mensagem do boot vem de `"\nExecutable %.4s, %.11s, %.8s"` | [fato] |
| "Generic scanner support OFF (Vendor select Primary)" | presente | **ausente** (nem "Generic", nem "Vendor select") | [fato] |
| Linha do modelo | `"%.8s%.16s (Generic name …) (LFS - CBIA) (USB id 37)"` | só `"\n%.8s%.16s (%s - %s)"` (HEX `DBCBB`); "USB id" ausente | [fato] |
| Comando "Show ssc status", "saved scsi mail" | aparecem no log | ausentes | [fato] |
| Ordem do pfi no boot | "1394 chip … found" → "**pfi1 re-initializing**" → "dfi1 set configuration" → ROM → "done" | a tarefa chama `BACDC` (set configuration + ROM) **sem** imprimir "re-initializing" antes; "re-initializing" (HEX `1F838`, referência `B1CA0`) só sai no tratador de bus reset | [fato] |
| Depois de cada bus reset | só "pfi1 bus reset" + "bus ID …" (nenhum "re-initializing") | `B328D` imprime "bus reset" e chama `B1C7C`, que imprime "re-initializing" sem condição | [fato] |
| Textos da ROM e do chip | "hfi chip ID: %08X %08X", "WRITE/READ CONFIG ROM %02X: %08X", "dfi1 set configuration", "IMDB board with IEEE1394 present", "AMP-RAM test not complete…", "Changed model due to switch setting." | todos presentes, com o mesmo formato | [fato] |
| Conteúdo da ROM | 33 quadlets do log | iguais ao modelo de `BA98C`, com os campos variáveis preenchidos (OUI 0008C3, modelo 25h, textos) | [fato] |

- **[fato]** Os dois são builds diferentes, com cerca de 2 anos e 241 números de build de distância.
- **[dedução forte]** O código que monta e grava a ROM é o mesmo, ou quase: ROM idêntica bit a bit nos campos fixos, mesmos textos de trace e o mesmo sintoma (CRC do bus-info inválido). Já a lógica do `pfi` (inicialização e bus reset) **foi alterada** no 1335.
- **[fato, log 1636–1718]** No 1335, com sci = 3 ativo na mesma sessão, houve 13 bus resets (cabo ligado e desligado) e **nenhuma** nova linha "WRITE CONFIG ROM" nem "auto bus reset". **[dedução]** No 1335 a ROM é gravada uma vez por boot, e o laço de "auto bus reset" a cada 20 s do 6G_1094 não apareceu nessa sessão.
- **[não verificado]** Que o 1335 use exatamente `len = 0x0420`. Para provar, seria preciso uma imagem do 1335: dump da flash, pacote de atualização "1335" ou leitura de memória pelo console, se existir comando para isso.

## 4. Conformidade campo a campo (IEEE 1212 / 1394-1995 / 1394a / SBP-2)

| Campo (offset) | Valor | Norma | Situação |
|---|---|---|---|
| bus_info_length (00h, bits 31–24) | 04h | 1394: 4 quadlets ("1394", opções, GUID hi, GUID lo) | OK [fato] |
| crc_length (00h, bits 23–16) | 20h = 32 | ≥ bus_info_length e dentro da ROM; aqui cobre 04h–80h, a ROM inteira de 33 quadlets | OK [fato] |
| rom_crc (00h, bits 15–0) | EBE1 | deve ser o CRC sobre crc_length quadlets = 848B | **ERRADO** [fato] |
| bus_name (04h) | 31333934 "1394" | obrigatório | OK |
| irmc/cmc/isc/bmc/pmc (08h) | 0/0/0/0/0 | nó só alvo, sem gerência de barramento | OK, coerente |
| cyc_clk_acc (08h, bits 23–16) | FFh | quando cmc = 0, FFh significa "não especificado" | OK [dedução] |
| max_rec (08h, bits 15–12) | 2 → 2^(2+1) = 8 bytes | permitido; o mínimo útil para o SBP-2 é a escrita de 8 bytes no ORB_POINTER do management agent | **baixo, mas legal** [dedução]. O Linux só guarda o valor (`device->max_rec`) |
| max_ROM (08h, bits 9–8) | 0 | 1394a: 0 = só leituras de quadlet na ROM | OK; o Linux lê a ROM por quadlet |
| generation (08h, bits 7–4) | 0 | 1394a: 0 = ROM que não muda ou nó 1394-1995 | legal; o Linux liga a quirk `IRM_IS_1394_1995_ONLY` [fato, `detect_quirks_by_bus_information_block`] |
| link_spd (08h, bits 2–0) | 0 = S100 | deveria indicar a capacidade do link (o TSB43AA82 é S400) | **subestimado**, inofensivo; o Linux faz uma sondagem de velocidade quando link_spd < PHY [fato] |
| node_vendor_ID (0Ch, bits 31–8) | 0008C3 | OUI da Contex; GUID nem todo zero nem todo um | OK [fato, conferido localmente] |
| Module_Vendor_ID (18h) | 03 0008C3 | igual ao OUI | OK |
| Folha de texto (1Ch) | 81 00000E → 54h | ponteiro certo | OK |
| Node_Capabilities (20h) | 0C 0083C0 | valor padrão exigido pela 1394 (spt, 64, fix, lst, drq) | OK |
| Unit_Directory (24h) | D1 000001 → 28h | ponteiro certo | OK |
| Unit_Spec_ID (2Ch) | 12 00609E | SBP-2: NCITS/T10 | OK; é o que o Linux compara [fato, `sbp2_id_table`] |
| Unit_SW_Version (30h) | 13 010483 | SBP-2 | OK [fato] |
| Command_Set_Spec_ID (34h) | 38 00609E | T10 | OK |
| Command_Set (38h) | 39 0104D8 | SCSI (SPC/T10) | OK |
| Management_Agent (3Ch) | 54 004000 → FFFF F001 0000 | CSR offset em quadlets | OK; o chip foi programado com o mesmo valor (reg. 48h = 4000h) [fato] |
| Unit_Characteristics (40h) | 3A 000A08 | mgt_ORB_timeout = 0Ah × 500 ms = 5 s; ORB_size = 8 quadlets (32 bytes) | OK; o Linux usa `(v >> 8 & 0xff) * 500` ms [fato] |
| chave 3Dh (44h) | 3D 000004 | Reconnect_Timeout (SBP-3); o Linux ignora a chave [fato: não está na lista de chaves do `sbp2.c`] | **[não verificado]** semântica exata; o firmware responde reconnect_hold = 0 no login (links/03 §4.2) |
| Logical_Unit_Number (48h) | 14 060000 | device_type 06h (scanner), LUN 0, ordered 0 | OK |
| Model_ID (4Ch) | 17 000025 | 25h = "USB id 37" do log | OK |
| Folha de texto (50h) | 81 000006 → 68h | ponteiro certo | OK |
| Folhas (54h, 68h) | tipo 0, conjunto 0, "Contex  " / "hp 815mfp       " | descritor textual mínimo em ASCII | OK |

Outros desvios (menores):
- **[fato]** Faltam Command_Set_Revision (3Bh) e Firmware_Revision (3Ch) no diretório da unidade. O Linux funciona sem eles (marca o valor como ausente). **[não verificado]** Se o `sbp2port` do Windows exige algum dos dois.
- **[fato]** Não há Node_Unique_Id (8Dh) no root. Era citado na 1394-1995 e não é exigido na 1394a. O Linux tira o GUID do bus-info.
- **[fato]** Nenhum ponteiro sai da ROM, nenhum bloco passa do fim e não há chave duplicada.

**Conclusão da seção [dedução]:** o **único** erro objetivo da ROM é o CRC do bus-info. O resto é legal; generation = 0, link_spd = S100 e max_rec = 2 são escolhas conservadoras.

## 5. Corrigir a ROM em tempo de execução, sem gravar flash (**NÃO USAR sem aprovação do Rafael e backup duplo**)

**[dedução, a partir de `B75CC` e de o 1335 aceitar `inw reg`]** O console tem `outw reg <porta> <valor>` (6G_1094, handler HEX `4B59C`, `out dx,ax` direto, sem confirmação). **[não verificado]** Que exista no 1335; só `inw reg` foi testado nele. A ROM fica na RAM interna do TSB43AA82, e não na flash. Corrigir o quadlet 0 não grava nada permanente: o próximo boot volta a EBE1.

Sequência teórica (**NÃO USAR**), com o cabo FireWire **desligado**:

```
outw reg 0x11F0 0x8000   ; F8h: mesma sequência de B7604
outw reg 0x11F4 0x0000
outw reg 0x11F0 0x8400   ; ponteiro no quadlet 0 (modo de escrita)
outw reg 0x11F4 0x0000
outw reg 0x11F8 0x848B   ; quadlet 0, palavra baixa = CRC correto
outw reg 0x11FC 0x0420   ; quadlet 0, palavra alta (fecha o quadlet)
outw reg 0x11F0 0x4000   ; ROMValid
outw reg 0x11F4 0x0000
```

Riscos e incertezas:
- **[não verificado]** Escrever só o quadlet 0 e já ligar o ROMValid pode preservar os quadlets 1–32 (é RAM, e o ponteiro só avança) ou não. Sem o datasheet não dá para garantir. A alternativa mais segura seria regravar os 33 quadlets (66 `outw`), mas isso exigiria digitar o GUID no console.
- **[dedução]** Enquanto o ROMValid estiver em 0, o chip não responde às leituras da ROM; por isso o cabo deve ficar desligado.
- **[dedução]** No 6G_1094, o "auto bus reset" (`B1D3C`) regrava a ROM errada a cada 20 s sem ORB de comando. No 1335 isso não foi visto (seção 3), mas, se acontecer, a correção se perde. Para conferir, deixar sci = 3 e observar se aparece um novo "WRITE CONFIG ROM".
- Conferência sem escrita: depois da correção, `inw reg 0x11F0` deve mostrar 4000h. No PC, religar o cabo, porque com generation = 0 o host não tem como saber que a ROM mudou.
- Uma escrita errada no reg. F8h ou nos registradores vizinhos (08h, 44h, 48h) derruba o FireWire até o próximo boot (`docs/pt-BR/firewire-teste-pelo-console.md` §6).

## 6. Testes propostos (nenhum executado)

| # | Teste | Escreve algo? | O que decide |
|---|---|---|---|
| **T1 (o mais decisivo e seguro)** | Ligar o scanner a um PC com **Linux** (`firewire-ohci` + `firewire-sbp2`) e ver `dmesg` / `/sys/bus/firewire` | Não (só no PC) | O Linux **não confere CRC nenhum** ao ler a ROM [fato, `read_config_rom`]. Se lá o sbp2 fizer login e INQUIRY, o caminho do scanner funciona e o CRC passa a ser o principal suspeito do Código 10 no Windows. Se o login falhar também no Linux, o CRC não é a causa (ou não é a única) |
| T2 | Mais um boot com sci = 3: comparar o cabeçalho 00h | Não (o trace já está em 3) | Se o EBE1 mudar de um boot para outro, confirma a leitura de pilha (len 0x420) também no 1335. Se não mudar, não refuta (a pilha pode ser igual em todo boot) |
| T3 | Correção em tempo de execução (seção 5) + nova tentativa no Windows | **Sim (registradores do chip, RAM)** | Comparação direta: o Código 10 some ou não com o CRC certo. Só com aprovação |
| T4 | Obter a imagem do 1335 (pacote de atualização ou dump) e desmontar `B753C` equivalente | Não | Fecha o ponto "6G_1094 = 1335?" para a rotina de CRC |

---

Arquivos tocados: só este. Nenhum GUID, nenhum binário do fabricante e nenhum valor intermediário que dependa do GUID foi publicado (848B já era público).
