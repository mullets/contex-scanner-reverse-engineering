# 03 — "Code 10" em aparelhos FireWire SBP-2 no Windows XP/7/10

Tema: causas e correções do Código 10 ("o dispositivo não pode ser iniciado") em scanners e discos FireWire SBP-2. Foco: o que dá para testar no **iMac branco (chip TI, Windows XP SP3 pelo Boot Camp)** e no **PC com VIA VT6306**.
Data: noite de 5→6/dez/2026. Só leitura e pesquisa.

Rótulos: **FATO** = lido na fonte citada (link ou arquivo do repositório). **DEDUÇÃO** = conclusão minha. **NÃO VERIFICADO** = trecho de busca, relato sem confirmação ou conhecimento geral que não reli numa fonte.

---

## Resumo

1. O Código 10 só diz que um driver da pilha recusou a partida. No XP e no 7 o Windows não mostra o motivo; do Windows 8 em diante aparece o código interno (NTSTATUS).
2. "O iMac lista o scanner" **não** prova que o chip TI resolve: os PCs com Código 10 também leem o nome. O teste que decide é o **login SBP-2** (`ioreg` no macOS, ou o XP SP3 no iMac sem Código 10).
3. Para SBP-2 (tráfego assíncrono) não achei defeito documentado que separe VIA, TI, NEC ou Agere no Windows. As listas de chips ruins tratam de áudio e vídeo (isócrono). A placa do PC original da HP também é VIA VT6306.
4. KBs úteis: 894480 (XP, Código 10 com reset de barramento), 811048 e 904412 (XP, SBP-2), 885222/SidSpeed (só portas 1394b, não é o nosso caso), driver "Legacy" no 7/8/10. Filtros (UpperFilters/LowerFilters) se verificam com `devcon stack` antes de apagar qualquer coisa.
5. Ordem: identificar o chip de cada PC → `ioreg` no Mac → XP SP3 no iMac (versões dos .sys, nó com erro, `devcon stack`, um só pacote de driver) → só então mexer no PC VIA (legacy, chave de quadlet, Linux).

---

## Achados

### A. O que o Código 10 diz, e o que não diz

- **FATO.** A Microsoft define o Código 10 como falha de partida: o Gerenciador não conseguiu iniciar o aparelho, ou um dos drivers de que ele precisa não iniciou, ou o driver devolveu um erro que o Gerenciador não sabe descrever. A própria KB diz que pode ser uma mensagem bem genérica. Fonte: KB 943104, https://mskb.pkisolutions.com/kb/943104
- **FATO.** O código interno da falha ("Problem status", um NTSTATUS) só aparece do Windows 8 em diante, na aba Detalhes. XP e 7 mostram só o número 10. Fonte já no repositório: `research/psu/10-firewire-and-supply-noise.md` §3.1 (Microsoft Learn, CM_PROB_FAILED_START).
- **FATO.** Driver ausente é outro código (28). Fonte já no repositório: `research/equivalentes-erros/10-firewire-codigo10.md` §2.3.
- **DEDUÇÃO.** Como o Windows mostra o nome do scanner, a leitura da Config ROM funciona. O Código 10 está *depois* disso: login SBP-2, primeiros comandos SCSI, ou o driver de cima (Contex/HP ou `scsiscan`) recusando o aparelho.

### B. A pilha de drivers em cada Windows

- **FATO.** Até o Vista, o barramento 1394 do Windows é a dupla `1394bus.sys` + `ohci1394.sys`. Do Windows 7 em diante é um driver único, `1394ohci.sys`, que a Microsoft diz ser compatível com o antigo, mas com diferenças conhecidas. Fonte: Microsoft Learn, "The IEEE 1394 Driver Stack", https://learn.microsoft.com/en-us/previous-versions/windows/drivers/ieee/the-ieee-1394-driver-stack
- **FATO.** O driver novo do 7 lê a Config ROM com leituras em bloco e em velocidade maior. O valor `UseQuadletReadsForEnumeration=1` em `HKLM\SYSTEM\CurrentControlSet\Services\1394ohci\Parameters` volta ao modo antigo (leitura de 4 em 4 bytes). `EnableGapCountOptimization=0` desliga outra otimização nova. Fonte já no repositório: `research/psu/10` §3.2 (wiki TechNet "Windows 7 1394 Bus Driver").
- **FATO.** Para o Windows 8.1 a Microsoft publicou o `1394_ohci_legacydriver.msi` (KB 2970191). Fonte já no repositório: `research/equivalentes-erros/10` §2.4.
- **FATO.** A StarTech publica o passo a passo do mesmo MSI no **Windows 10**: rodar o MSI, clicar com o botão direito em `Legacy1394.inf` → Instalar, e no Gerenciador trocar o controlador por "1394 OHCI Compliant Host Controller (Legacy)". O MSI está no servidor de downloads da Microsoft. Fonte: https://www.startech.com/en-us/faq/firewire-cards-windows-legacy-driver-swap
- **FATO.** A Kodak Alaris manda usar o driver Legacy no Windows 7 para seus scanners FireWire, porque com o driver novo eles aparecem como "funcionando" mas não respondem. Fonte já no repositório: `research/psu/10` §3.2.
- **FATO.** Os textos que o Windows usa para casar o driver Contex são do tipo `SBP2\CONTEX__&SCANNER_00______&CMDSETID104D8` (INF `ctxwia.inf`). Fonte já no repositório: `research/equivalentes-erros/10` §2.3.
- **NÃO VERIFICADO.** Que o `sbp2port.sys` ainda vem no Windows 10. É o que se espera, mas não reli numa página da Microsoft.
- **DEDUÇÃO.** No XP a pilha provável do scanner é: `ohci1394` → `1394bus` → `sbp2port` (nó "… IEEE 1394 SBP2 Device") → nó filho na classe Dispositivos de imagem, com o driver do INF (Contex/HP ou `scsiscan`). Saber **qual dos dois nós** tem o ponto de exclamação diz se quem falhou foi o `sbp2port` (login) ou o driver de cima.

### C. KBs da Microsoft que importam (e as que não importam)

| KB | Windows | O que diz (resumo) | Vale para nós? |
|---|---|---|---|
| 894480 | XP SP1/SP2 | Código 10 ao reiniciar com aparelho 1394 ligado; ligado a reset do barramento durante a enumeração; corrigido no `sbp2port.sys` 5.1.2600.2650 | **Sim, no XP.** O scanner reseta o barramento sozinho a cada ~20 s sem comandos (análise de firmware). Fonte no repositório: `research/equivalentes-erros/10` §2.4 |
| 811048 | XP | SBP-2 não reconectado após reiniciar; corrigido no `1394bus.sys`, incluído no SP2 | Sim (já coberto pelo SP3). Mesma fonte |
| 904412 | XP SP2 | Aparelhos SBP-2 param de responder ou somem; hotfix | Talvez. Fonte no repositório: `research/psu/10` §3.4 (resumo de imprensa) |
| 319274 | 2000 | Código 10 ao ligar o aparelho com o PC já ligado (`ohci1394.sys`) | Só no PC original com Windows 2000. Mesma fonte do 894480 |
| 885222 | XP SP2 | Portas **1394b** caem para S100; cria o valor `SidSpeed` | **Não.** É só velocidade e só porta 1394b. Detalhes abaixo |
| 2970191 | 8.1 (e 10, pela StarTech) | Driver 1394 Legacy | Só no PC VIA se ele rodar 7/8/10 |
| 943104 | XP a 8 | Código 10 genérico; remover UpperFilters/LowerFilters da classe | Com cuidado. Ver seção D |

- **FATO (885222).** O XP SP2 muda portas 1394b para S100 ao atualizar. O problema só ocorre com aparelho ligado em porta 1394b. O pacote troca o `ohci1394.sys` (5.1.2600.2549) e cria o DWORD `SidSpeed` em `HKLM\SYSTEM\CurrentControlSet\Enum\PCI\<id do controlador>\<instância>\Device Parameters`: 0 = S100, 1 = S200, 2 = S400 (padrão), 3 = S400/S800. Valor acima de 3 vira S100. Fonte: https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/885/222.HTM
- **FATO.** A RME testou: com o pacote, aparelhos assíncronos não mudaram de velocidade com o `SidSpeed`; só os isócronos mudaram. Fonte: https://archiv.rme-audio.de/en/support/techinfo/firewire_xp.php
- **DEDUÇÃO.** O VT6306 e o FireWire 400 do iMac branco são 1394a. O scanner é só assíncrono e a ROM anuncia S100 (`docs/pt-BR/hp815mfp-achados.md`). Então `SidSpeed` e o "problema do S100 do SP2" **não** explicam o Código 10. Não mexer.
- **NÃO VERIFICADO (trecho de busca).** Uma página da SanDisk/WD (hoje fora do ar) dizia que o XP SP3 traz o `sbp2port.sys` 5.1.2600.5512 e o SP2 o 5.1.2600.2180. https://support-pt.sandisk.com/app/answers/detailweb/a_id/18626/related/1
- **RELATO.** Um usuário em 2008: depois do SP3, o PC não dava boot com o disco FireWire WD ligado; voltar ao `sbp2port.sys` 5.1.2600.2180 resolveu. Outro, com PCs iguais, não teve o problema. https://www.techtalkz.com/threads/post-sp3-blues-external-drives-stopped-working.485800/page-2
- **DEDUÇÃO.** Pelo número, o `sbp2port` do SP3 (…5512) é posterior à correção da KB 894480 (…2650). No iMac com XP SP3 essa falha já deveria estar corrigida. Trocar o `sbp2port` por versão antiga é último recurso e não deve ser o primeiro teste.

### D. Chaves de registro e filtros

- **FATO.** A KB 943104 diz que o Código 10 pode vir de valores `UpperFilters`/`LowerFilters` corrompidos na chave da classe, em `HKLM\SYSTEM\CurrentControlSet\Control\Class\{GUID}`. Manda fazer backup do registro antes. GUIDs da tabela da KB: **Image (câmeras e scanners) = {6BDD1FC6-810F-11D0-BEC7-08002BE2092F}**, **1394 (controlador) = {6BDD1FC1-810F-11D0-BEC7-08002BE2092F}**, **SCSIAdapter = {4D36E97B-E325-11CE-BFC1-08002BE10318}**. Fonte: https://mskb.pkisolutions.com/kb/943104
- **FATO.** O DevCon da Microsoft (KB 311272) roda no 2000/XP/2003. O comando `devcon stack` lista a pilha esperada do aparelho, **incluindo filtros de aparelho e de classe** e o serviço que controla. Também tem `status`, `hwids`, `driverfiles`, `drivernodes` (mostra por que um INF foi escolhido e não outro) e `findall` (aparelhos fantasmas). Fonte: https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/311/272.HTM
- **DEDUÇÃO.** Num XP de instalação limpa no iMac, é provável que não haja filtro nenhum nessas classes. Filtro estranho costuma vir de programas de gravação de CD ou de captura de vídeo. Então: primeiro **olhar** com `devcon stack`; só apagar um filtro que não seja da Microsoft nem da Contex/HP, e com backup.
- **FATO.** Já no repositório: `UseQuadletReadsForEnumeration` e `EnableGapCountOptimization` (só Windows 7 em diante, seção B).
- **DEDUÇÃO.** `UseQuadletReadsForEnumeration` mexe na leitura da ROM, que já funciona. Teste barato, chance baixa.

### E. Controladores: VIA, TI, NEC, Agere/LSI

| Chip | O que achei | Fonte |
|---|---|---|
| VIA VT6306 / VT6307 / VT6308 | Os três usam o **mesmo ID PCI 1106:3044**. O Windows não diferencia; só lendo o chip. VT6307 = link OHCI com PHY 1394a de **2 portas** embutido. A placa do PC original tem 3 portas e chip VT6306 (foto) | Linux `ohci.c` (comentário "VT6306/6307/6308"); datasheet VT6307 rev. 1.2, https://theretroweb.com/chip/documentation/vt6307-6409c4cdcfca4036123096.pdf ; `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §4 |
| VIA no Linux | Ajustes no driver Linux: relógio de ciclo não atômico, sem MSI, um defeito de despertar em recepção **isócrona** só no VT6306. E reinício do PC ao ler o relógio de ciclo quando há VT630x atrás de ponte ASMedia em PC AMD Ryzen | https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/ohci.c (tabela `ohci_quirks`, linhas ~290-394 e ~1150) |
| VIA, bug antigo | Linux: corrupção de dados SBP-2 numa placa VT6307 com EEPROM de configuração estranha; fechado sem correção | já no repositório, `research/equivalentes-erros/10` §2.7 |
| TI | No Linux só há ajustes para chips TI antigos ou 1394b (TSB12LV22/26, TSB82AA2, errata SLLZ059). Nada sobre SBP-2 | `ohci.c`, mesma tabela |
| NEC | Linux: só ajuste do relógio de ciclo. A Allen & Heath (áudio) diz para **evitar** NEC µPD72870-72873 (e 72874 com limitação) | `ohci.c`; https://support.allen-heath.com/hc/en-gb/articles/4405432629521-ZED-R16-FireWire-chipset-compatibility |
| Agere/LSI | Linux: só "sem MSI" no FW643 rev. 6. A Allen & Heath lista FW322, FW323 e FW643 como compatíveis | mesmas fontes |
| Contraponto | A mesma Allen & Heath lista **VT6306 (com limitação), VT6307 e VT6308 como compatíveis**. As listas de chips são para áudio isócrono | mesma fonte |
| IDs no Windows | Fabricante no ID PCI do controlador: **104C = TI**, **1106 = VIA**, **1033 = NEC**, **11C1 = Agere/LSI** | Linux `include/linux/pci_ids.h` |

- **DEDUÇÃO.** Não achei nenhum documento que diga "VIA dá Código 10 em SBP-2 no Windows e TI não". As diferenças documentadas entre chips são quase todas do tráfego isócrono (áudio, vídeo DV). O scanner usa só tráfego assíncrono (o link do TSB43AA82A nem tem isócrono; `research/equivalentes-erros/10` §2.5). Então trocar VIA por TI é um teste válido e barato, mas **não** é a explicação mais provável.
- **FATO (repositório).** O PC de painel original da HP, com Windows 2000, também dava Código 10 (post da HP Community, `research/psu/10` §5). E a placa FireWire desse PC é VIA VT6306 (foto, `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §4).
- **Contradição a resolver.** O `research/psu/10` §3.5 diz que o Código 10 aparece "também em dois computadores sem VIA". O registro de testes (linhas 10 e 17) só diz "3 PCs" e que o PC com Código 10 é VIA. **Não está anotado qual chip tem cada um dos 3 PCs.** Isso precisa ir para o registro antes de qualquer conclusão sobre VIA x TI.

### F. O que o iMac já mostrou, e o que falta

- **FATO (repositório).** No macOS, o Relatório do Sistema → FireWire mostra o scanner. O login SBP-2 ainda não foi verificado (`docs/pt-BR/hp815mfp-registro-de-testes.md`, linhas 15 e 17).
- **DEDUÇÃO.** Ver o nome no Mac equivale a ver o nome no Windows: a ROM é lida. Isso todos os PCs já fazem. O iMac só vira prova se: (a) o `ioreg` mostrar o scanner com um driver SBP-2 ligado e logado, ou (b) o XP no iMac ficar **sem** Código 10.
- **NÃO VERIFICADO.** Qual chip TI exato o iMac branco usa. Confirmar no XP: Gerenciador → Controladores de host de barramento IEEE 1394 → Propriedades → Detalhes → ID da instância (`PCI\VEN_104C&DEV_xxxx…` = TI). O próprio procedimento de achar o ID está na KB 885222.

### G. Janelas de tempo do firmware (ligação com o Windows)

- **FATO (repositório, análise estática).** Depois de um reset do barramento, se o computador não reconectar em 1 s, o scanner esquece o login. Sem comando por ~20 s, o scanner reinicia o chip e reseta o barramento de novo. Fonte: `analysis/links/03-firewire-imdb-sbp2.md` §4.2-4.3.
- **DEDUÇÃO.** Um driver que faz login e depois fica parado (sem aplicativo aberto) vai levar um reset a cada ~20 s. Se o Windows demorar mais de 1 s para reconectar, perde o login e pode marcar falha. Isso combina com o tipo de defeito da KB 894480. Por isso vale anotar **quando** o Código 10 aparece: logo no boot, depois de ~20 s, ou só ao abrir o WIDEsystem.

---

## Passos de diagnóstico, em ordem

Regras: uma variável por vez. Scanner e PC desligados entre testes (descarta o travamento de PHY da errata SLLZ012). Cabo ligado com tudo desligado. Anotar cada linha no registro de testes. Não gravar nada no scanner (sem calibração, sem firmware).

**Passo 0 — Matriz (5 min).** Para cada um dos 3 PCs já testados: sistema e Service Pack, chip FireWire (VEN_ do ID PCI e leitura do chip), placa IM usada, cabo, ordem de ligar, nó com erro. Resolver a contradição da seção E.

**Passo 1 — macOS no iMac (10 min).** Já está no kit (`docs/pt-BR/kit-xp-imac.md`, linha 0). Rodar `ioreg -l | grep -i -B2 -A12 sbp2` com o scanner ligado e pronto. Esperar 1 minuto e rodar de novo (para ver se cai a cada ~20 s). Apagar número de série antes de compartilhar.
- Se aparecer driver SBP-2 ligado e estável: forte indício de que o scanner faz login. Seguir para o Passo 2 esperando sucesso.
- Se aparecer e sumir em ciclos: aponta para o laço de 20 s / reconexão.
- Se só aparecer o nó, sem driver: inconclusivo (o macOS pode não ter driver para scanner).

**Passo 2 — XP SP3 no iMac: base (10 min).** `winver` (tem de ser SP3). Em `C:\WINDOWS\system32\drivers`, anotar a versão (Propriedades → Versão) de `sbp2port.sys`, `1394bus.sys` e `ohci1394.sys`. Confirmar no Gerenciador que o controlador é `VEN_104C` (TI). **Não** criar `SidSpeed`.

**Passo 3 — XP: um só pacote de driver (20 min).** Instalar só **um** pacote (o WIDEsystem do kit, ou o HP 3.0.1; nunca os dois). Ligar o scanner, esperar o painel estabilizar, conectar. Seguir o método manual do kit (Dispositivos de imagem → Contex A/S → HP Scanner (1394)).

**Passo 4 — XP: onde está o erro (10 min).** Se houver Código 10:
1. Qual nó tem o ponto amarelo: o "… IEEE 1394 SBP2 Device" (controladores SCSI/RAID, `sbp2port`) ou o nó em Dispositivos de imagem?
2. Detalhes → IDs de hardware: anotar o texto (`CONTEX__&SCANNER_00` ou `…hp815mfp…`).
3. Driver → Detalhes do driver: lista dos `.sys`.
4. Com o DevCon (KB 311272): `devcon status`, `devcon hwids`, `devcon stack` e `devcon driverfiles` no ID do scanner; `devcon findall` para ver cópias fantasmas.
5. Anotar o momento em que o erro aparece (boot, ~20 s depois, ao abrir o programa).

**Passo 5 — XP: filtros (10 min).** Ler a saída do `devcon stack`. Abrir `regedit` só para olhar as classes Image {6BDD1FC6-…}, 1394 {6BDD1FC1-…} e SCSIAdapter {4D36E97B-…}. Se houver `UpperFilters`/`LowerFilters` de outro programa: exportar a chave (backup), apagar só esse valor, reiniciar, testar. Nada a apagar se a lista estiver vazia ou só com nomes da Microsoft/Contex.

**Passo 6 — XP: ordem de ligar (15 min).** Testar duas ordens, cada uma duas vezes: (a) scanner pronto antes de ligar o iMac; (b) Windows já carregado, depois ligar o scanner (é o que o guia Contex manda). Abrir o WIDEsystem logo após a detecção (menos de 20 s) numa das rodadas.

**Passo 7 — Decisão.**
- **XP no iMac funciona:** o problema está no PC VIA ou no Windows dele. Ação: placa TI (ou Agere/LSI) no PC, ou adotar o iMac como estação. Voltar à seção "O que muda".
- **XP no iMac também dá Código 10, no mesmo nó e no mesmo momento:** o chip do computador não é a causa. Seguir para o Linux (Passo 9) e para o lado do scanner (interrupção da placa IMDB / J21, `analysis/links/03`).

**Passo 8 — PC com VIA (só depois do iMac).**
- Se for XP: repetir os Passos 2 a 6 no PC VIA. Comparar com o iMac linha a linha.
- Se for Windows 7/10: trocar o controlador para "1394 OHCI Compliant Host Controller (Legacy)" (StarTech/KB 2970191). Teste separado: `UseQuadletReadsForEnumeration=1` (só 7+, com backup). No Windows 8/10, ler o **Problem status** (NTSTATUS) do nó com erro: é a única forma de ver o motivo real. Lembrar que a Contex só fez driver de 32 bits para esta família (`research/equivalentes-erros/10` §2.1); num Windows 64 bits o objetivo é só ler o NTSTATUS, não digitalizar.
- Ler o chip da placa (VT6306/6307/6308). Os três têm o mesmo ID no Windows.

**Passo 9 — Linux no PC VIA ou num PC com TI (30 min).** Já descrito no repositório (`research/psu/10` §4 e `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §6): `dmesg -w` com `firewire_ohci debug`, procurar "logged in to LUN", "ORB reply timed out" ou resets a cada ~20 s. É o teste que separa o lado do scanner do lado do Windows sem depender de driver Contex.

---

## O que isso muda para a CAMP

1. **Antes de comprar placa TI:** fazer o Passo 1 (`ioreg`) e os Passos 2-6 no iMac. Custo zero. É o teste que diz se o chip importa.
2. **Corrigir o registro de testes:** anotar o chip FireWire de cada um dos 3 PCs. Hoje há contradição entre os documentos (seção E).
3. **Não perder tempo com `SidSpeed` nem com "S100 do SP2":** não se aplica a portas 1394a nem a aparelho assíncrono.
4. **Levar o DevCon** (KB 311272) no pendrive do XP. `devcon stack` responde à pergunta dos filtros sem editar o registro às cegas.
5. **Um pacote de driver só.** HP 3.0.1 e WIDEsystem juntos criam dois candidatos para o mesmo aparelho.
6. **Se o PC VIA for continuar em uso com Windows 7/10:** testar o driver Legacy antes de trocar a placa. Se for trocar, preferir placa com chip TI ou Agere/LSI (lojas no Brasil; conferir o chip na foto do anúncio). Evitar NEC e JMicron.
7. **Se o XP no iMac falhar igual:** parar de mexer no Windows e ir para o Linux e para a placa IMDB/J21 (interrupção do login), como já previsto no roteiro de bancada.

---

## Fontes

Novas nesta pesquisa:
- Microsoft KB 885222 (SidSpeed, XP SP2, 1394b): https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/885/222.HTM
- Microsoft KB 943104 (Código 10, UpperFilters/LowerFilters, GUIDs de classe): https://mskb.pkisolutions.com/kb/943104
- Microsoft KB 311272 (DevCon): https://ftp.zx.net.nz/pub/archive/ftp.microsoft.com/MISC/KB/en-us/311/272.HTM
- Microsoft Learn, pilha 1394: https://learn.microsoft.com/en-us/previous-versions/windows/drivers/ieee/the-ieee-1394-driver-stack
- StarTech, driver Legacy no Windows 10: https://www.startech.com/en-us/faq/firewire-cards-windows-legacy-driver-swap
- RME, SidSpeed na prática: https://archiv.rme-audio.de/en/support/techinfo/firewire_xp.php
- Linux `drivers/firewire/ohci.c` (tabela de ajustes por chip, obtido em 5/dez/2026): https://raw.githubusercontent.com/torvalds/linux/master/drivers/firewire/ohci.c
- Linux `include/linux/pci_ids.h` (IDs de fabricante): https://raw.githubusercontent.com/torvalds/linux/master/include/linux/pci_ids.h
- VIA VT6307 datasheet rev. 1.2 (2 portas): https://theretroweb.com/chip/documentation/vt6307-6409c4cdcfca4036123096.pdf
- Allen & Heath, compatibilidade de chips (áudio): https://support.allen-heath.com/hc/en-gb/articles/4405432629521-ZED-R16-FireWire-chipset-compatibility
- Relato XP SP3 e `sbp2port.sys`: https://www.techtalkz.com/threads/post-sp3-blues-external-drives-stopped-working.485800/page-2
- Trecho de busca (página fora do ar), versões do `sbp2port.sys`: https://support-pt.sandisk.com/app/answers/detailweb/a_id/18626/related/1

Do repositório (já tinham as KBs 894480, 811048, 904412, 319274, 2970191, o bug 8404 do Linux e a análise de firmware):
- `/home/claude/repo/research/equivalentes-erros/10-firewire-codigo10.md`
- `/home/claude/repo/research/psu/10-firewire-and-supply-noise.md`
- `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md`
- `/home/claude/repo/docs/pt-BR/kit-xp-imac.md`
- `/home/claude/repo/docs/pt-BR/hp815mfp-registro-de-testes.md`
- `/home/claude/repo/docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md`
- `/home/claude/repo/docs/pt-BR/hp815mfp-achados.md`


> **Correção (relatório 34, onda 2):** o macOS só faz o login SBP-2 quando um driver pede, e para scanner não há driver. Por isso o `ioreg` no iMac nunca vai mostrar login. O que vale olhar é se o nó do scanner some e volta a cada ~20 s (rodar `ioreg` três vezes, com 10 s entre elas): isso confirma o laço de reset do firmware.
