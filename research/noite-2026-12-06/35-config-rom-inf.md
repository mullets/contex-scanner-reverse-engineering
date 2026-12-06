# 35 — Config ROM real do scanner x IDs que os INF esperam

Madrugada de 6/dez/2026. Análise estática do firmware 6G_1094 (nada gravado nem executado) e pesquisa curta. Não repete os relatórios 03, 14, 27 e `analysis/links/03`: usa o que eles acharam e acrescenta a tabela de modelos e a montagem dos IDs.

## Resumo

1. O firmware anuncia **"Contex"** como fabricante e **"hp 815mfp"** como modelo. O ID esperado no Windows é `SBP2\Contex__&hp_815mfp_______&CmdSetId104d8`. Ele casa **exatamente** com o INF da Contex de 2002 ("hp 815 mfp (1394)"). **Não** casa com o `SBP2\HP______&SCANNER_________` do `ctxwia.inf` de 2013.
2. Por isso o Windows não instala sozinho com o WIDEsystem 4.x: nenhuma linha do INF bate. É preciso escolher o modelo à mão, com o aviso de "não recomendado".
3. ID que não casa dá **Código 28** (sem driver), não Código 10. O Código 10 só aparece depois que algum driver foi ligado ao nó e a partida falhou. A partida do nó SBP-2 inclui o login. Então o ID **não** é a causa provável do Código 10.
4. A camada de baixo (`sbp2port`) o Windows instala sozinho: a ROM tem Unit_Spec_ID 0x609E e versão 0x010483, que casam com `1394\609E&10483` do `sbp2.inf` da própria Microsoft.
5. Achado novo: a ROM declara **max_rec = 2** (o scanner aceita escritas de no máximo 8 bytes) e **max_ROM = 0** (só leitura de 4 em 4 bytes). Isso basta para SBP-2, mas é um ponto a cruzar com o tema 34.

---

## Achados

### 1. A Config ROM montada, quadlet por quadlet

Base: `analysis/links/03-firewire-imdb-sbp2.md` §3 (imediatos em HEX BAA04–BAADD), conferido nesta noite com a desmontagem de HEX BA9F0–BAB2E. Textos e Model_ID vêm da tabela de modelos (seção 2). CRCs dos diretórios e folhas calculados com o algoritmo do firmware (HEX B753C, transcrito em `agents/firewire/rom.py`).

| Offset | Valor | Significado | Rótulo |
|---|---|---|---|
| 0x00 | 0420 xxxx | cabeçalho do bus info; CRC calculado errado (sobre 0x420 quadlets) | FATO (`03` §3.1) |
| 0x04 | 3133 3934 | "1394" | FATO |
| 0x08 | 00FF 2000 | bus options: cyc_clk_acc 0xFF, **max_rec 2**, **max_ROM 0**, link_spd 0 (S100) | FATO o valor; DEDUÇÃO a leitura dos campos (leiaute IEEE 1394a, de memória, não relido numa fonte) |
| 0x0C–0x10 | 0008 C3nn / nnnn nnnn | EUI-64 (vendor 0x0008C3 + ID do chip) | FATO; não publicar o valor real |
| 0x14 | 0004 0F09 | diretório raiz, 4 entradas | FATO o tamanho; CRC calculado |
| 0x18–0x24 | 030008C3, 8100000E, 0C0083C0, D1000001 | Vendor_ID, ponteiro para a folha do fabricante (0x54), Node_Capabilities, ponteiro para o diretório de unidade (0x28) | FATO |
| 0x28 | 000A EB10 | diretório de unidade, 10 entradas | FATO o tamanho; CRC calculado com Model_ID 0x25 |
| 0x2C | 1200 609E | Unit_Spec_ID = 0x00609E (padrão SBP-2) | FATO |
| 0x30 | 1301 0483 | Unit_SW_Version = 0x010483 (SBP-2) | FATO |
| 0x34 | 3800 609E | Command_Set_Spec_ID = 0x00609E | FATO |
| 0x38 | 3901 04D8 | Command_Set = 0x0104D8 (comandos SCSI) | FATO |
| 0x3C | 5400 4000 | Management_Agent em FFFF F001 0000 | FATO |
| 0x40 | 3A00 0A08 | Unit_Characteristics: mgt_ORB_timeout 0x0A, ORB_size 8 quadlets | FATO o valor; DEDUÇÃO os campos (5 s de prazo de login) — ver tema 34 |
| 0x44 | 3D00 0004 | chave 0x3D (prazo de reconexão) = 4 | FATO |
| 0x48 | 1406 0000 | LUN 0, tipo de aparelho 6 (scanner) | FATO |
| 0x4C | 1700 0025 | Model_ID = 0x0025 | FATO que vem de `[0x4865C]` (HEX 3AD28); DEDUÇÃO que vale 0x25 (seção 2) |
| 0x50 | 8100 0006 | ponteiro para a folha do modelo (0x68) | FATO |
| 0x54 | 0004 FAD7 + 0, 0, 436F6E74, 65782020 | folha de texto: **"Contex  "** | FATO o texto (seção 2); CRC calculado |
| 0x68 | 0006 B260 + 0, 0, 68702038, 31356D66, 70202020, 20202020 | folha de texto: **"hp 815mfp       "** | FATO o texto; CRC calculado |

- **FATO** (HEX 3AEA8): a cópia do texto troca a ordem dos bytes de cada quadlet corretamente (destino `(i & ~3) + 3 − (i & 3)`). O texto sai legível no barramento.
- **FATO** (todos os PCs mostram o nome; `02-widesystem.md`, relato do pgodfrey: nó "Contex hp815mfp IEEE 1394 SBP2 Device"): a ROM é lida e o texto aplicado é o do 815mfp.

### 2. De onde vêm "Contex" e "hp 815mfp"

- **FATO** (tabela de modelos, HEX CAE4A–CC4CA, 72 registros de 64 bytes, lida com `fw/tools/models.py`): **todos** os registros têm fabricante "Contex  ". Os registros 20 e 21 têm modelo "hp 815mfp       " (câmeras CBEA e CBIA). Outros nomes HP na mesma tabela: "hp cc800ps", "hp scanner 4200", "HP 4500 Scanner". Nenhum registro tem fabricante "HP" nem modelo "Scanner".
- **FATO** (HEX BAAB3–BAADD): o padrão gravado antes da tabela é "Contex  " / "Scanner 00      ". Só fica assim se a cópia da tabela não acontecer.
- **FATO** (HEX 3DD18 lê um ponteiro em `[0x48654]`; HEX 3AD28 lê `[0x4865C]`; texto em `[0x4865E]` e `[0x48667]`): o registro escolhido é copiado para 0x48654. **DEDUÇÃO**: os bytes 8–9 do registro (0x0025 no 815mfp) viram o Model_ID. Não achei a rotina que copia.
- **DEDUÇÃO**: o texto do ID é um **diagnóstico grátis**. "hp_815mfp" = firmware casou o modelo (chave de ID e smart card ok). "SCANNER_00" = tabela não aplicada. "SCANNER_BOOT" = modo download (`research/equivalentes-erros/08-asia.md`).

### 3. Como o Windows monta os IDs

- **FATO** (Microsoft, "Identifiers for 1394 devices", https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices): no barramento 1394 o ID é `1394\VendorName&ModelName`, com `1394\UnitSpecId&UnitSwVersion` como compatível. O nó SBP-2 recebe `SBP2\VendorName&ModelName&CmdSetIdn`, `SBP2\Gen`, `Gen` e `SBP2\n&d` (n e d em decimal). A página diz que a informação vem da Config ROM, mas **não** diz como trata espaços nem tamanho.
- **DEDUÇÃO** (pelos IDs reais dos INF da Contex: `CONTEX__` com 8 caracteres, `SCANNER_00______` e `HP_815MFP_______` com 16): o Windows usa os 8 + 16 caracteres das folhas de texto e troca espaço por "_".
- **DEDUÇÃO**: IDs esperados para esta unidade:
  - barramento: `1394\Contex&hp_815mfp` (forma exata dos espaços NÃO VERIFICADA) e `1394\609E&10483`;
  - nó SBP-2: `SBP2\Contex__&hp_815mfp_______&CmdSetId104d8`, `SBP2\Gen…`, `Gen…` e `SBP2\66776&6` (0x0104D8 = 66776; tipo 6).
- **NÃO VERIFICADO**: o nome "Gen" do tipo 6. O repositório diz `GenScanner` (`research/equivalentes-erros/10` §3); a página da Microsoft, como lida hoje, só cita que tipos fora da tabela viram `GenSbp2Device`.
- **NÃO VERIFICADO**: comparação de IDs sem diferenciar maiúsculas (conhecimento geral sobre o Windows). Os INF usam "HP_815MFP" e a ROM "hp 815mfp"; se a comparação diferenciasse, nem o INF de 2002 casaria.

### 4. O que cada INF espera, e o que casa

| INF / entrada | ID esperado | Casa com a ROM? | Fonte |
|---|---|---|---|
| `sbp2.inf` (Microsoft, já no Windows) | `1394\609E&10483` → `sbp2port` | **Sim** (compatível) | FATO: trecho de `sbp2.inf` em http://servicios.fpune.edu.py:8080/docs/funcspecs/2.jsp?sort=-3&file=C%3A%5CWindows%5Cinf%5Csbp2.inf |
| INF Contex de 2002, "hp 815 mfp (1394)" | `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8` | **Sim**, exato | FATO o ID (`research/equivalentes-erros/08-asia.md`, driveridentifier); DEDUÇÃO o casamento |
| `ctxwia.inf` 4.4.0.49877 (2013), "HP Scanner (1394)" | `SBP2\HP______&SCANNER_________&CMDSETID104D8` | **Não** | FATO o ID (`02-widesystem.md`, DriverMax/Treexy) |
| `ctxwia.inf`, "1394 Scanner" | `SBP2\CONTEX__&SCANNER_00______&…` | Só se a tabela de modelos não for aplicada | FATO o ID (`10-firewire-codigo10.md`) |
| `ctxwia.inf`, "Scanner in Boot Mode" | `…SCANNER_BOOT____…` e `SBP2\&&CMDSETID104D8` | Só em modo download | idem |
| INF do software HP 3.0.1 | desconhecido | NÃO VERIFICADO | não achado em nenhuma rodada |

- **DEDUÇÃO**: "HP______&SCANNER" é de outra família (provável firmware que já se anuncia como "HP"). O firmware 6G não tem esse texto em lugar nenhum da tabela.
- **DEDUÇÃO**: isso explica o relato do pgodfrey (escolher à mão "Contex A/S → HP Scanner (1394)" com o WIDEsystem 3.9.1) e o passo manual do `kit-xp-imac.md`. Escolha manual funciona: o Windows não confere o ID de novo na partida.

### 5. O ID pode causar Código 10?

- **FATO** (`03-code10-sbp2.md` §A): sem driver é Código 28; Código 10 é falha de partida de um driver já ligado.
- **DEDUÇÃO**: sequência provável no XP:
  1. `1394bus` lê a ROM → nó com nome (funciona em todos os PCs);
  2. `sbp2.inf` liga o `sbp2port` sozinho → nó filho SBP-2 criado;
  3. sem INF do fabricante, o filho fica em "Outros dispositivos" (Código 28);
  4. com um INF escolhido (casado ou forçado), o Windows dá a partida. A partida do filho é quando o `sbp2port` faz o LOGIN e os primeiros comandos. Se isso falha → **Código 10**.
- **DEDUÇÃO**: logo, a falta de casamento só explica "não instala sozinho". O Código 10 aponta para o login ou para os primeiros comandos (hipóteses H1–H4 de `analysis/links/03` §6), não para o texto do ID.
- **Exceção possível (IDEIA, fraca)**: se o pacote escolhido à mão instala um serviço que espera outro modelo e recusa o aparelho, também daria Código 10. Teste barato: ver em "Detalhes do driver" se a lista é só `scsiscan.sys` / `sbp2port.sys` (driver genérico) ou se há um `.sys` da Contex.
- **FATO** (ROM, seção 1): max_rec 2 = o scanner aceita escrita em bloco de até 8 bytes. As escritas que o PC faz num alvo SBP-2 (ponteiro de ORB, agente de gerenciamento) têm 8 bytes. **DEDUÇÃO**: cabe, mas sem folga. Se alguma pilha mandar escrita maior, o chip responderia com erro e o login cairia. Cruzar com o tema 34.
- **DEDUÇÃO**: max_ROM 0 diz "só leitura de 4 em 4 bytes". O driver do Windows 7+ lê a ROM em blocos (relatório 03 §B). Como o nome aparece, a leitura funcionou; a chave `UseQuadletReadsForEnumeration=1` segue sendo um teste barato só no 7+.
- **NÃO VERIFICADO**: se o `1394bus` rejeita o CRC errado do bus info em alguma etapa posterior. Os nomes aparecem, então ao menos a leitura não é barrada.

---

## O que isso muda para a CAMP

1. **Antes de instalar qualquer driver**, no XP: Gerenciador → nó do scanner → Detalhes → **IDs de hardware**. Esperado: `SBP2\CONTEX__&HP_815MFP_______&CMDSETID104D8`. Se aparecer `SCANNER_00` ou `SCANNER_BOOT`, o problema está no scanner (modelo/smart card ou modo download), não no PC.
2. **Anotar em qual estado o nó está sem driver.** Código 28 = normal (falta INF). Se já der **Código 10 sem nenhum pacote Contex/HP instalado**, a falha está no `sbp2port` (login) e nenhum INF vai resolver.
3. **Preferir o INF que casa sozinho.** Procurar, nos pacotes antigos (WIDEsystem 3.x, HP 3.0.1, CDs de recuperação do painel — tema 31), o INF com `HP_815MFP`. Busca rápida: abrir os .inf e procurar "815". Com ele o Windows instala sem escolha manual, e some uma variável.
4. **Depois de instalar**, Detalhes do driver: anotar os `.sys`. Só genéricos da Microsoft = o Código 10 vem do login/comandos. `.sys` da Contex = testar o outro pacote.
5. **Não gastar tempo tentando "acertar o ID"** para curar o Código 10. Nada indica que o texto cause a falha de partida.
6. **Levar para o tema 34**: max_rec 2 (8 bytes), max_ROM 0, mgt_ORB_timeout 0x0A, chave 0x3D = 4 e resposta de login de 12 bytes.
7. No Linux (relatório 03, passo 9): `xxd /sys/bus/firewire/devices/fw1/config_rom` e comparar com a tabela da seção 1. Os CRCs calculados aqui (raiz 0F09, unidade EB10, folhas FAD7 e B260) devem bater. O do bus info não deve bater (defeito conhecido). Isso confirma a ROM sem precisar de Windows.

## Fontes

- Firmware (arquivo do fabricante, não publicar): `/home/claude/fw/out/6G_1094.bin`. Endereços: BA9F0–BAB2E (montagem da ROM), 3AEA8 (cópia do texto), 3AD28 (Model_ID), 3DD18 (registro do modelo), CAE4A–CC4CA (tabela de modelos). Ferramentas: `/home/claude/repo/tools/links/fwq.py`, `/home/claude/fw/tools/models.py`; script de CRC desta noite em `/tmp/s35/rom35.py`.
- `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md` §3, §4, §6.
- `/home/claude/repo/research/equivalentes-erros/10-firewire-codigo10.md` e `08-asia.md` (IDs dos INF da Contex).
- `/home/claude/agents/noite/02-widesystem.md` (ctxwia.inf 2013, relato do pgodfrey), `03-code10-sbp2.md`, `14-firmware-inicializacao.md`, `27-via-vt6306.md`.
- Microsoft, Identifiers for 1394 devices: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/identifiers-for-1394-devices
- Trecho do `sbp2.inf` com `1394\609E&10483`: http://servicios.fpune.edu.py:8080/docs/funcspecs/2.jsp?sort=-3&file=C%3A%5CWindows%5Cinf%5Csbp2.inf
