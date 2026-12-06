# 36 — Ferramentas da Microsoft para ver por que o 1394 dá Código 10

Tema: que registros e ferramentas do próprio Windows mostram o motivo do Código 10 do scanner, e um roteiro para colher evidência no PC com VIA e no XP do iMac.
Não repito o que já está no relatório 03 (KBs, DevCon `stack`, filtros, driver Legacy) nem no `research/psu/10` §3.1–3.3 (Problem status no Windows 8+, trace WPP do `1394ohci` no Windows 7). Aqui entra o que é novo e o roteiro.
Data: madrugada de 6/dez/2026. Só leitura e pesquisa.

Rótulos: **FATO** = lido na fonte citada. **DEDUÇÃO** = conclusão minha. **NÃO VERIFICADO** = trecho de busca, conhecimento geral ou suposição.

---

## Resumo

1. XP e 7 escondem o motivo do Código 10. Há três jeitos de ver mais: logs em arquivo (setupapi e WIA), `devcon` e, no Windows 10, `pnputil` e o Visualizador de Eventos.
2. Achado mais útil: no Windows 10 o evento **Kernel-PnP 411** grava o "Problem Status" (NTSTATUS) de cada partida que falha, e o `pnputil /enum-devices /problem` lista o nó com erro sem abrir o Gerenciador.
3. No XP, a única forma de ver o NTSTATUS é o depurador de kernel (`!devnode`). Funciona em tese no mesmo PC (modo local), mas é trabalhoso; fica como último recurso.
4. O setupapi não explica o Código 10 (ele registra a instalação, não a partida). Serve para provar **qual INF e qual driver** foram escolhidos para cada nó. O log do WIA só ajuda se o nó de imagem chegar a iniciar.
5. Driver Verifier: não recomendo. Pode travar o PC e não mostra por que um aparelho recusa a partida.

---

## Achados

### A. Logs de instalação (setupapi)

- **FATO.** No 2000/XP/2003 o log fica em `%systemroot%\setupapi.log`, texto simples. Para zerar, renomear ou apagar o arquivo. Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/setupapi-logging--windows-server-2003--windows-xp--and-windows-2000-
- **FATO.** O nível de detalhe é o DWORD `LogLevel` em `HKLM\Software\Microsoft\Windows\CurrentVersion\Setup`. `0x0000FFFF` = máximo detalhe. Valores com `0x8000....` mandam a saída também para o depurador. Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/setting-setupapi-logging-levels
- **FATO.** A KB 906485 (XP) manda pôr `0000FFFF` em `LogLevel` e avisa que o arquivo chega a uns 4 MB; depois voltar para 0. Fonte: https://ftp.zx.net.nz/pub/mirror/ftp.microsoft.com/MISC/KB/en-us/906/485.HTM
- **NÃO VERIFICADO (conhecimento geral, citado em blog forense).** Do Vista em diante o arquivo se chama `setupapi.dev.log` e fica em `%windir%\inf\`. Fonte do nome: https://www.hecfblog.com/2013/08/daily-blog-66-understanding-artifacts.html
- **DEDUÇÃO.** O Código 10 acontece depois da instalação, quando o driver tenta iniciar. O setupapi não registra o motivo da recusa. O que ele mostra, e que hoje não temos anotado: o texto exato do ID de hardware que o Windows viu, a lista de INFs candidatos com nota ("rank"), o INF vencedor e os arquivos copiados. Isso responde "o nó do scanner pegou o `sbp2port`, o `scsiscan` ou o driver da Contex/HP?" e se dois pacotes (HP 3.0.1 e WIDEsystem) disputaram o mesmo aparelho.

### B. Log do WIA (serviço de scanner do Windows)

- **FATO.** No XP o serviço WIA grava erros em `Wiadebug.log`, na pasta do Windows. O nível vem do DWORD `DebugFlags` em `HKLM\System\CurrentControlSet\Control\StillImage\Debug\Wiaservc.dll`: 1 = erros, 2 = avisos, 4 = rastreio; 7 = tudo. Depois `net stop stisvc` e `net start stisvc`. A KB avisa que log alto deixa o PC lento. Fonte: KB 307001, https://ftp.zx.net.nz/pub/Patches/ftp.microsoft.com/MISC/KB/en-us/307/001.HTM
- **NÃO VERIFICADO (trechos de busca).** No Windows 7/10 o arquivo equivalente é `C:\Windows\debug\WIA\wiatrace.log`. Fontes: https://www.justanswer.com/computer/4z8h7-remove-c-windows-debug-wia-wiatrace-log.html ; https://learn.microsoft.com/en-us/answers/questions/2657329/how-do-i-fix-multiple-errors-in-my-wiatrace-log
- **DEDUÇÃO.** O WIA fica acima do nó com Código 10. Se o nó não inicia, o WIA quase não terá o que dizer. Vale ligar só para o caso de o erro estar no driver de imagem da Contex/HP (nó em "Dispositivos de imagem"), e não no `sbp2port`.

### C. Ver o NTSTATUS sem Windows 8+ : depurador de kernel

- **FATO.** O comando `!devnode` do WinDbg mostra os nós da árvore de dispositivos. `!devnode 0 1` mostra a árvore toda; o bit 0x20 filtra só os nós com problema. Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/debuggercmds/-devnode
- **FATO (exemplo real).** Num Windows moderno, o `!devnode` de um nó com Código 10 mostrou `Problem = CM_PROB_FAILED_START` e `Problem Status = 0xc0000010`, além do histórico de estados. Fonte: https://community.osr.com/t/the-child-pdo-device-can-not-start-code-10/54542
- **NÃO VERIFICADO (trecho de busca).** Num tópico sobre XP SP3, um `!devnode` mostrava o campo "Failure Status". Não consegui abrir a página. https://msfn.org/board/topic/171814-posready-2009-updates-ported-to-windows-xp-sp3-enu/page/153/
- **FATO.** A depuração "local" roda o depurador no próprio PC, sem segundo computador. Dá para ler memória e estado de dispositivo, mas não parar o sistema. Comando: `windbg -kl` ou `kd -kl`. Mensagens de driver (DbgPrint) se veem com `!dbgprint`. Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/performing-local-kernel-debugging
- **FATO.** Do Windows 8 em diante é preciso `bcdedit /debug on` e reiniciar (e às vezes suspender Secure Boot/BitLocker). Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/setting-up-local-kernel-debugging-of-a-single-computer-manually
- **FATO.** O LiveKd atual (v5.65) só suporta Windows 11 e Server 2016 em diante. Fonte: https://learn.microsoft.com/en-us/sysinternals/downloads/livekd
- **NÃO VERIFICADO.** Que o modo local funcione no XP sem `/debug` no `boot.ini`; qual versão antiga das Debugging Tools ainda roda no XP; se os símbolos do XP ainda são servidos pela Microsoft. Sem símbolos, o `!devnode` pode não funcionar.
- **DEDUÇÃO.** No XP do iMac isso é possível, mas caro em tempo. Só vale se o XP também der Código 10 e o resto não explicar. Não usar depuração por cabo FireWire: ocuparia o mesmo controlador do scanner.

### D. Windows 10: `pnputil` e Visualizador de Eventos

- **FATO.** `pnputil /enum-devices` existe desde o Windows 10 versão 1903. Opções úteis: `/problem` (só nós com problema, ou um código específico, ex. `/problem 10`), `/relations` (pai e filhos), `/class`, `/instanceid`. `/drivers` (drivers candidatos e instalado) desde a 2004. `/deviceids`, `/services` e `/stack` (pilha efetiva) só no Windows 11 21H2. Fonte: https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax
- **NÃO VERIFICADO (vários trechos de busca, Windows 10).** O log "Microsoft-Windows-Kernel-PnP/Configuration" grava o evento **411** "Device … had a problem starting", com nome do INF, serviço, filtros de cima e de baixo, "Problem" e "Problem Status". Fontes: https://www.windowsphoneinfo.com/threads/event-411-kernel-pnp.1236204/ ; https://learn.microsoft.com/en-nz/answers/questions/cd7ca859-3ea8-437b-9782-a6f228385507/event-411-kernel-pnp-error?forum=windows-all&referrer=answers
- **NÃO VERIFICADO.** Se esse log já existe no Windows 7.
- **DEDUÇÃO.** Num Windows 10 (até 64 bits) com placa FireWire, mesmo **sem** driver Contex, o nó SBP-2 tenta iniciar com o driver da Microsoft. Se o login falhar, o 411 e o "Problem status" trazem o NTSTATUS de graça. O nó de imagem, sem driver, deve ficar com Código 28 (driver ausente), o que é esperado e não importa. Depende de o `sbp2port.sys` ainda vir no Windows 10 (o relatório 03 deixou isso em aberto).
- **NÃO VERIFICADO (conhecimento geral; conferir na tabela da Microsoft, https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-erref/596a1078-e883-4972-9bbc-49e60bebca55).** Leitura provável dos códigos: `0xC00000B5` = tempo esgotado (aponta para login sem resposta, lado do scanner ou janela de tempo); `0xC0000185` = erro de E/S do aparelho; `0xC0000010` = pedido inválido para o aparelho (aponta para lógica do driver ou comando recusado); `0xC000009D` = aparelho desconectado (aponta para reset de barramento no meio, como o laço de ~20 s do firmware).

### E. Trace do controlador (Windows 7) e pilha antiga (XP)

- **FATO (já no repositório).** O `1394ohci.sys` do Windows 7 tem trace WPP, com script e arquivo `.tmf` de um post da Microsoft; precisa do `tracelog`/`tracefmt` do WDK 7. O `sbp2port` não é coberto. A pilha antiga do XP só tem mensagens de depuração. Fonte: `research/psu/10-firewire-and-supply-noise.md` §3.3 (https://techcommunity.microsoft.com/blog/microsoftusbblog/how-to-generate-and-view-a-1394-debug-log/270699)
- **NÃO VERIFICADO.** Se o anexo do post ainda baixa; se o trace mostra transações assíncronas (o que permitiria ver a escrita do LOGIN ORB e a resposta de status do scanner) ou só resets e self-ID.
- **NÃO VERIFICADO.** Se os drivers 1394 do XP "free" (não "checked") emitem alguma mensagem visível no DebugView. Provavelmente não.
- **DEDUÇÃO.** Para ver o protocolo em si, o Linux (`firewire_ohci debug`, relatório 03 Passo 9) é bem mais simples que qualquer trace do Windows. O trace do Windows só vale se o PC VIA for ficar no Windows 7 e o Linux não for possível.

### F. Driver Verifier

- **NÃO VERIFICADO (conhecimento geral).** O `verifier.exe` existe do 2000 em diante e força checagens em drivers escolhidos; um driver com defeito costuma gerar tela azul.
- **DEDUÇÃO.** Ele procura bugs de memória e de regras do kernel dentro de um driver. Um aparelho que recusa a partida devolve um erro "limpo", que o Verifier não explica. Risco de tela azul em loop no boot. Só faria sentido se o PC travasse ao ligar o scanner (há relato disso com `sbp2port` no copytechnet, `research/psu/10` §5). Não usar como primeiro passo; se usar, só no `sbp2port.sys` e com ponto de restauração.

---

## Roteiro para colher evidência

Regras: uma variável por vez; scanner e PC desligados entre rodadas; anotar hora exata de cada passo (o firmware reseta o barramento a cada ~20 s sem comando, `analysis/links/03` §4); apagar número de série dos logs antes de compartilhar.

### XP SP3 no iMac (encaixa nos Passos 2–4 do relatório 03)

1. **Antes de instalar driver:** `regedit` → `HKLM\Software\Microsoft\Windows\CurrentVersion\Setup` → `LogLevel` = `0000FFFF`. Renomear `C:\WINDOWS\setupapi.log` para `setupapi-antes.log`. (KB 906485)
2. **WIA:** criar `HKLM\System\CurrentControlSet\Control\StillImage\Debug\Wiaservc.dll`, DWORD `DebugFlags` = 7; `net stop stisvc` e `net start stisvc`. (KB 307001)
3. Instalar **um** pacote de driver, ligar o scanner, esperar o painel estabilizar, conectar o cabo. Anotar a hora.
4. Se houver Código 10:
   - `devcon findall *` > `devcon-todos.txt`; `devcon status "SBP2\*"` e `devcon stack "SBP2\*"`; `devcon drivernodes "SBP2\*"` (mostra por que cada INF foi escolhido).
   - Copiar `C:\WINDOWS\setupapi.log` e `C:\WINDOWS\Wiadebug.log`.
   - Visualizador de Eventos → Sistema: exportar os eventos dos últimos minutos.
   - Anotar qual nó tem o ponto amarelo (nó SBP-2 em controladores SCSI ou nó em Dispositivos de imagem).
5. **No setupapi.log, procurar:** a linha com o ID de hardware do scanner, os INFs candidatos e o escolhido, e se aparece mais de um pacote (HP e Contex) para o mesmo ID.
6. Desfazer: `LogLevel` = 0, `DebugFlags` = 0.
7. Só se o XP der Código 10 e nada acima explicar: tentar depuração local com `!devnode 0 21` (nós com problema, com filhos) e anotar "Problem" e "Failure/Problem Status".

### PC com VIA

- **Se for Windows 7:** mesmo roteiro do XP, mas o log é `C:\Windows\inf\setupapi.dev.log` e o WIA é `C:\Windows\debug\WIA\wiatrace.log`. Abrir o Visualizador de Eventos → Logs de Aplicativos e Serviços → Microsoft → Windows → Kernel-PnP (se existir no 7) e procurar 411. Opcional: trace do `1394ohci` (seção E).
- **Se der para bootar Windows 10 nesse PC (pendrive ou outro disco, mesmo 64 bits):** sem instalar nada da Contex, ligar o scanner e rodar, como administrador:
  - `pnputil /enum-devices /problem /relations`
  - `pnputil /enum-devices /class SCSIAdapter /drivers` (ver se o nó SBP-2 pegou `sbp2port`)
  - Visualizador de Eventos → Kernel-PnP → Configuração → evento 411: copiar "Problem Status".
  - Gerenciador → nó com erro → Detalhes → "Problem status".
  - Repetir depois de trocar o controlador para o driver Legacy (relatório 03).
- **Comparar** o NTSTATUS com o driver novo e com o Legacy. Mesmo código nos dois = o problema não é a pilha nova do Windows.

---

## O que isso muda para a CAMP

1. **Teste mais barato e mais informativo deste tema:** um Windows 10 qualquer com placa FireWire (pode ser o PC VIA bootando outro disco). Sem driver Contex, ler o evento 411 e o "Problem status" do nó SBP-2. Custo zero, uns 20 minutos. Um `0xC00000B5` (tempo esgotado) reforça a hipótese do lado do scanner; um `0xC0000010` aponta para driver/comando.
2. **No XP do iMac, ligar setupapi e WIA no máximo antes de instalar o driver.** Ganha-se, sem esforço, a prova de qual INF foi usado e se houve conflito HP x Contex. Levar no pendrive: DevCon (KB 311272) e um arquivo `.reg` pronto com `LogLevel` e `DebugFlags` (e outro para desfazer).
3. **Não gastar tempo com Driver Verifier nem com depurador de kernel na primeira rodada.** Ficam para depois, só se o XP também falhar.
4. **Guardar os logs** (setupapi, WIA, `devcon`, eventos) junto do registro de testes, com a hora de cada passo. Assim dá para cruzar com o ciclo de ~20 s do firmware.
5. Se o Windows não mostrar nada útil, o Linux (relatório 03, Passo 9) continua sendo o melhor microscópio do login SBP-2.

---

## Fontes

Novas nesta pesquisa:
- Microsoft Learn, SetupAPI no 2000/XP/2003: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/setupapi-logging--windows-server-2003--windows-xp--and-windows-2000-
- Microsoft Learn, níveis de log do SetupAPI: https://learn.microsoft.com/en-us/windows-hardware/drivers/install/setting-setupapi-logging-levels
- KB 906485, log detalhado no XP: https://ftp.zx.net.nz/pub/mirror/ftp.microsoft.com/MISC/KB/en-us/906/485.HTM
- KB 307001, log do WIA no XP: https://ftp.zx.net.nz/pub/Patches/ftp.microsoft.com/MISC/KB/en-us/307/001.HTM
- Microsoft Learn, `!devnode`: https://learn.microsoft.com/en-us/windows-hardware/drivers/debuggercmds/-devnode
- Microsoft Learn, depuração local de kernel: https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/performing-local-kernel-debugging e https://learn.microsoft.com/en-us/windows-hardware/drivers/debugger/setting-up-local-kernel-debugging-of-a-single-computer-manually
- Sysinternals LiveKd (requisitos atuais): https://learn.microsoft.com/en-us/sysinternals/downloads/livekd
- Microsoft Learn, sintaxe do PnPUtil: https://learn.microsoft.com/en-us/windows-hardware/drivers/devtest/pnputil-command-syntax
- OSR, exemplo de `!devnode` com Código 10 e Problem Status: https://community.osr.com/t/the-child-pdo-device-can-not-start-code-10/54542
- Trechos de busca, evento Kernel-PnP 411: https://www.windowsphoneinfo.com/threads/event-411-kernel-pnp.1236204/ ; https://learn.microsoft.com/en-nz/answers/questions/cd7ca859-3ea8-437b-9782-a6f228385507/event-411-kernel-pnp-error?forum=windows-all&referrer=answers
- Trechos de busca, `wiatrace.log`: https://www.justanswer.com/computer/4z8h7-remove-c-windows-debug-wia-wiatrace-log.html ; https://learn.microsoft.com/en-us/answers/questions/2657329/how-do-i-fix-multiple-errors-in-my-wiatrace-log
- Trecho de busca, `!devnode` no XP SP3 (página não abriu): https://msfn.org/board/topic/171814-posready-2009-updates-ported-to-windows-xp-sp3-enu/page/153/
- Blog forense, nomes setupapi.log / setupapi.dev.log: https://www.hecfblog.com/2013/08/daily-blog-66-understanding-artifacts.html

Do repositório e relatórios anteriores:
- `/home/claude/agents/noite/03-code10-sbp2.md` (DevCon, filtros, driver Legacy, roteiro do iMac)
- `/home/claude/agents/noite/27-via-vt6306.md`
- `/home/claude/repo/research/psu/10-firewire-and-supply-noise.md` §3.1–3.3 e §5
- `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md` §4 (ciclo de ~20 s)
- `/home/claude/repo/docs/pt-BR/kit-xp-imac.md`
