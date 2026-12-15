# Roteiro — (A) pilha de fábrica no XP do iMac e (B) recovery do PC de painel (15/dez/2026)

Regras: backup duplo antes de gravar; nada de firmware; scanner sempre ligado **depois** do PC; console J12 gravando (sci=3) em todos os testes; nenhuma rede/internet no PC de painel.

## A. XP do iMac com a pilha de fábrica (ctxhp.inf + CtxScsi.dll + scsiscan.sys do Win2000)
Kit no Mac mini: `Downloads/Kiran Otter - software 815mfp/kit-fabrica-xp/` (tirado da imagem HP 24.1; conferir SHA256.txt). Levar ao XP por pendrive.
| Arquivo | SHA-256 (início) | Origem |
|---|---|---|
| ctxhp.inf | f96922928d2c | C:\WINDOWS\INF da imagem 24.1 |
| CtxScsi.dll | 8fe294fd85a9 | Build 56424 (fev/2014) |
| scsiscan.sys | 014a8801a6ff | 5.00.2195.1 (Win2000), igual ao do WIDEsystem 3.9.1 |

### A1. Backup (2 cópias: pendrive + Mac)
1. Criar ponto de restauração: Iniciar → Programas → Acessórios → Ferramentas do sistema → Restauração do sistema.
2. Copiar: `C:\WINDOWS\system32\drivers\scsiscan.sys`, `C:\WINDOWS\system32\dllcache\scsiscan.sys`, `C:\WINDOWS\setupapi.log`, e os `C:\WINDOWS\inf\oem*.inf` que tenham "Contex" (Iniciar → Pesquisar, texto "CmdSetId104d8").
3. Exportar no regedit: `HKLM\SYSTEM\CurrentControlSet\Enum\SBP2` e `...\Control\Class\{6BDD1FC6-810F-11D0-BEC7-08002BE2092F}`.
4. Anotar a versão do scsiscan.sys atual (botão direito → Propriedades → Versão).

### A2. Instalar
1. Cabo FireWire **desligado**. Gerenciador de dispositivos → Exibir → Mostrar ocultos → em "Dispositivos de imagem" e no item SBP2 do scanner: **Desinstalar**.
2. Copiar `CtxScsi.dll` para `C:\WINDOWS\system32\`.
3. Trocar o scsiscan.sys: primeiro em `C:\WINDOWS\system32\dllcache\`, depois em `C:\WINDOWS\system32\drivers\`. Se a Proteção de Arquivos do Windows avisar e pedir o CD, clicar **Cancelar** e confirmar **Sim** (manter os arquivos).
4. Reiniciar o XP. Conferir que o `drivers\scsiscan.sys` está com a versão 5.00.2195.1.
5. Console do scanner gravando. **Ligar o PC, esperar o Windows carregar, ligar o cabo/scanner.**
6. Quando o assistente pedir driver: "Instalar de um local específico" → "Não pesquisar" → "Com disco" → pasta do kit → escolher **"hp 815 mfp (1394)"**. Se o Windows já ligou outro driver, fazer pelo Gerenciador: Atualizar driver → mesmo caminho.

### A3. Anotar
- Gerenciador: código (10 ou OK), aba Driver → Detalhes (lista de arquivos).
- Console: alguma linha `pfi1 SBP LOGIN` / `MANAGEMENT_REQ`?
- Visualizador de eventos (Sistema): erros de sbp2port/scsiscan e os bytes de dados.
- Final do `C:\WINDOWS\setupapi.log`.
- Se ficar OK: abrir o WIDEsystem; **primeira coisa = SCANdump (2 cópias)**, antes de qualquer scan.

### A4. Desfazer
Devolver o scsiscan.sys do backup (dllcache e drivers), apagar o CtxScsi.dll copiado, desinstalar o dispositivo, reiniciar e reinstalar o ctxwia.inf 4.4.4 pelo "Com disco". Ou usar o ponto de restauração.

## B. Recovery do PC de painel (Advantech PPC-153T) com HP80_CD1/CD2
Os CDs são imagem **Norton Ghost** (dez/2007, Windows 2000) com disquete de boot. A imagem contém o firmware **6G_1335.fir** (mesma versão Executable 1335 que o scanner já roda) e o 6G_0621.fir. **Não aceitar nenhuma atualização de firmware que o software oferecer.**
Atenção: o painel hoje já é um Win2000 SP4 "System Version 8.0" restaurado com estes CDs e, em 9/dez, também não fez login. O recovery dá um ponto de partida limpo; sozinho, não deve curar o Code 10.

### B1. Backup duplo do disco atual (obrigatório; o Ghost pode apagar o disco inteiro)
1. Desligar, tirar o disco IDE de 2,5" do painel. Adaptador USB → IDE 2,5" (44 pinos), comprado no Brasil.
2. No Mac: `diskutil list` (achar o disco, ex. /dev/disk6) → `sudo dd if=/dev/rdisk6 of=~/Downloads/painel-hdd.img bs=1m` → `shasum -a 256 painel-hdd.img`.
3. Segunda cópia no QNAP, conferir o mesmo hash. Só então seguir.
4. Recolocar o disco no painel.

### B2. Gravar os CDs
- ISOs no Mac mini: `Downloads/Kiran Otter - software 815mfp/HP80 recuperacao 815mfp/`. CD1 tem 735.238.144 bytes: usar **CD-R de 80 min/700 MB**.
- Mac com gravador: Finder → botão direito na ISO → "Gravar Imagem de Disco" (ou `hdiutil burn HP80_CD1.iso`). Sem gravador: gravar num PC Windows (ImgBurn) ou usar gravador USB.
- Conferir os CDs gravados (o Finder monta; tamanho igual).

### B3. Restaurar
1. Cabo FireWire **desligado** do painel; sem rede.
2. BIOS (Del na partida): CD-ROM primeiro na ordem de boot. Se pedir senha de BIOS, parar e anotar (HP c00046654).
3. Dar partida com o CD1. Seguir as telas do Ghost; trocar pelo CD2 quando pedir. Não interromper.
4. Ao terminar, tirar o CD e reiniciar. Anotar tudo o que aparecer (versões, mensagens).

### B4. Primeiro uso
1. Sem scanner: anotar "System Version", versão do software (WIDEsystem/JETimage), driver Contex no Gerenciador.
2. Procurar no software qualquer opção de atualização automática de firmware e deixá-la desligada.
3. Console gravando; ligar o painel, esperar o Windows; depois ligar o scanner e o cabo.
4. Anotar como em A3 (código, login no console, eventos).
