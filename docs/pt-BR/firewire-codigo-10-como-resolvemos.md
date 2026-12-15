# Como resolvemos o Código 10 do FireWire no HP Designjet 815mfp (Contex)

**Resultado (15/dez/2026, 15h19):** o Windows XP do iMac passou a comunicar com o scanner pela FireWire, depois de meses de "Este dispositivo não pode ser iniciado (Código 10)". Este texto conta como chegamos lá, separando o que é **fato** (medido, lido no código ou no log) do que é **dedução**. Os detalhes, com hora, estão no [registro de testes](hp815mfp-registro-de-testes.md).

## Resumo em uma frase

O scanner **não responde a pacotes em S400** (400 Mbit/s), embora a PHY dele se anuncie como S400; o Windows XP fala com ele a S400, e o ajuste `SidSpeed` da Microsoft, que deveria baixar a velocidade, **só vale para aparelhos FireWire 800 (1394b)**. Alterando 4 bytes do `ohci1394.sys` para o `SidSpeed` valer para todos os aparelhos, o XP passa a S100 e o scanner funciona.

## O caminho

### 1. O sintoma (dez/2024 a dez/2026)
- **Fato:** o scanner aparece no Gerenciador de dispositivos com o nome certo ("hp 815 mfp"), mas com Código 10, em vários PCs, placas FireWire (VIA, Agere, TI), cabos e Windows (2000, XP, 7). O evento do `sbp2port` traz sempre **0x438 / C0000185**.
- **Fato:** o nome aparece porque a enumeração lê a Config ROM do scanner, e essa leitura o Windows faz a **S100** (documentação da Microsoft sobre o barramento antigo).

### 2. O que o Windows faz por dentro (engenharia reversa do `sbp2port.sys`)
- **Fato:** o 0x438 é o único ponto de erro da partida do LUN. O C0000185 só nasce quando o INQUIRY que o Windows manda logo depois do login **não tem resposta** ([15-sbp2port-0x438.md](../../research/firewire-2026-12-08/15-sbp2port-0x438.md)).
- **Fato:** pelo console serial do scanner (J12) e pelos registradores do chip TSB43AA82, **nada do Windows chegava ao chip**: nem no agente de login, nem em outro endereço, nem corrompido.
- **Fato:** nas mesmas condições, o firmware EFI do iMac fazia o login completo.

### 3. O Linux mostrou o que o Windows escondia
Num pendrive com Debian live, com o driver FireWire em modo de depuração:
- **Fato:** a PHY do scanner anuncia **S400** (self-ID).
- **Fato:** ao ler a ROM, o Linux testa a velocidade de cima para baixo: **a leitura a S400 falhou 3 de 3 vezes** (`evt_missing_ack`) e ele fixou o scanner em **S200**.
- **Fato:** a S200, o Linux fez o **login SBP-2 completo**, com INQUIRY, REQUEST SENSE e TEST UNIT READY respondidos — a primeira vez num sistema operacional.
- **Dedução forte:** o problema é de **velocidade**: o scanner não responde a S400, e o Windows fala com ele a S400.

### 4. Por que o `SidSpeed` não resolvia (engenharia reversa do `ohci1394.sys` do XP SP3)
- **Fato:** a Microsoft criou o valor `SidSpeed` (KB885222) para baixar a velocidade do FireWire. Já tínhamos posto `SidSpeed=0` (S100), sem efeito.
- **Fato (desmontagem das versões 5.1.2600.5512 e 5706):** o driver lê o `SidSpeed`, mas, ao processar os self-IDs, **só troca a velocidade dos nós que se anunciam como 1394b** (código 11b). O scanner se anuncia como S400 (10b), então o valor era ignorado para ele ([17-sidspeed-ohci1394-xp.md](../../research/firewire-2026-12-08/17-sidspeed-ohci1394-xp.md)).

### 5. A correção
- Trocar 2 bytes (`75 0E` → `90 90`, um desvio condicional) faz o `SidSpeed` valer para **todos** os nós; outros 2 bytes corrigem o checksum do arquivo.
- **Fato:** aplicado no iMac às 15h16 (com o XP desligado, pelo Linux, com cópia dupla do original). Às 15h19 o XP **comunicou com o scanner**; em seguida o SCANdump leu a memória do scanner.
- Script público que aplica a correção sem distribuir arquivo da Microsoft: [tools/xp-ohci1394-s100](../../tools/xp-ohci1394-s100/).

## O que não era a causa (descartado com teste)
- Versão do `scsiscan.sys` e do INF da Contex/HP (instalado o driver de fábrica `ctxhp.inf`: mesmo erro).
- Cabo e porta do scanner; melhorias 1394a do controlador; gap count; tempo desde o bus reset.
- O bit D8 instável da IMDB emprestada (as respostas "Bontdx" em vez de "Contex"): com o INQUIRY correto, o XP continuava com Código 10.
- DMA físico do controlador do iMac.

## O que continua em aberto
- **Por que o scanner não responde a S400** (camada física da placa FireWire IMDB, alimentação de 3,3 V, ou característica do projeto). A ROM do scanner declara link a S100, o que sugere que a própria Contex usava S100.
- **Windows 2000:** o `ohci1394.sys` do 2000 não tem `SidSpeed`; a correção precisa de outra abordagem.
- **Windows 7:** o driver novo (`1394ohci.sys`) não tem nenhum ajuste de velocidade (documentação da Microsoft). O Windows 7 traz também o driver antigo ("1394 OHCI Compliant Host Controller (Legacy)"), que provavelmente tem o mesmo código do XP — a confirmar com o arquivo.
- No mesmo scanner, outros defeitos seguem: erro de stitching (pouca luz chegando às câmeras) e a fonte PPQ-1003D (vai ser substituída).

## Agradecimentos
pgodfrey (Copytechnet), pelos CDs de recuperação HP80; Vagner, pelas placas emprestadas; Graham e todos que responderam nos fóruns.
