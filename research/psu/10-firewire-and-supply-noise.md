# 10 - Problemas no FireWire (IEEE 1394a) versus ruído da fonte: evidências a favor e contra

> **Revisão de 7/dez/2026:** este levantamento é histórico. Foi encontrado um manual completo TI do TSB43AA82/82I (abril/2004), em espelho, e a errata oficial SLLZ012. A frase abaixo sobre inexistência de documentação completa foi superada; limites de PHYs irmãos não devem substituir os da peça exata. Ver [fontes](../firewire/2026-12-07-fontes-ti.md) e [plano atual](../../docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md). Enumeração/login não certificam todo o scanner; alimentação separada da IMDB fica adiada até mapear retroalimentação. Não usar a antiga seção de testes como procedimento vigente.

English version: [10-firewire-and-supply-noise.en.md](10-firewire-and-supply-noise.en.md)

## Resumo (pt-BR)

- A hipótese "ruído ou tensão baixa da fonte atrapalha o FireWire" **não fica provada nem refutada** pela literatura. Ela é plausível em princípio, mas o sintoma observado (o Windows lê o nome do aparelho e depois dá Código 10) não é o sintoma típico de PHY/relógio/alimentação ruim descrito pela TI.
- Documentos da TI exigem relógio de 24,576 MHz dentro de ±100 ppm, alimentação do PLL filtrada (ferrite + capacitores) e reset de pelo menos 2 ms após a alimentação estabilizar. Falha de relógio aparece como CRC errado em pacotes **longos**; pacotes curtos (leitura da config ROM) podem passar.
- Como a config ROM é lida corretamente em 3 PCs, o PHY, o TPBIAS, o cabo e a porta estão funcionando, pelo menos para pacotes curtos. Porta queimada por hot-plug ("late Vg") normalmente não enumera nada.
- Código 10 significa só que um driver da pilha recusou o IRP de partida. O motivo real precisa ser lido: "Problem status" (Windows 8+), trace do 1394ohci (Windows 7) ou, melhor, o dmesg do Linux com `firewire_ohci debug=3`.
- Há relato independente de um 815mfp **sadio** que só funcionava no PC original com Windows 2000 e travava com sbp2port em XP/Vista/7. Ou seja, driver/pilha do Windows é uma causa concorrente forte.
- A datasheet pública do TSB43AA82A (SLLA205) tem só 7 páginas, sem tabela elétrica. Os limites numéricos abaixo vêm de PHYs 1394a irmãos da TI e estão marcados como tal.
- Teste decisivo: alimentar o scanner (ou só a placa FireWire, 3,3 V) com fonte limpa e repetir a captura no Linux. Se o login SBP-2 continuar falhando igual, a hipótese da fonte perde força; se passar, ganha.
- No fim há duas listas: observações que apoiariam e que refutariam a hipótese.

## Rótulos

- **VERIFICADO** - lido na página/documento obtido (por uma ferramenta de busca que devolve o conteúdo da página; as figuras dos PDFs não foram vistas).
- **RELATO** - caso contado em post de fórum/usuário, lido na página obtida.
- **NÃO VERIFICADO** - não confirmado em documento primário obtido; inclui deduções minhas, marcadas como "dedução".

## Método e limites

22 buscas distintas na web, cerca de 35 páginas obtidas. Limites que importam:

1. O único documento público da TI para o TSB43AA82A é uma datasheet resumida de 7 páginas (SLLA205, maio de 2006), com características e dados de encapsulamento. Não tem tabela de condições de operação recomendadas, nem especificação do cristal, nem temporização de reset. A página da TI orienta o leitor a solicitar a versão completa. Por isso, todos os limites numéricos específicos do TSB43AA82(A) são **NÃO VERIFICADOS**. Usei como substitutos o PHY 1394a irmão TSB41AB1 (SLLS423I) e notas de aplicação da TI.
2. As páginas do manual de diagnóstico da Contex no manualslib estavam bloqueadas. O tópico do Nikon Coolscan no sevenforums e o tópico da Apple sobre "no valid selfIDs" não puderam ser obtidos. Estão listados só como resultados de busca.
3. Nenhum documento encontrado descreve a placa de interface da Contex/HP em si.

---

## 1. O chip e os requisitos de projeto da TI

### 1.1 Datasheet resumida do TSB43AA82A

Fonte: TI, "TSB43AA82A (iSphynx II) 1394 Integrated PHY and Link-Layer Controller for SBP-2 Products and DPP Products", SLLA205, maio de 2006 - https://www.ti.com/lit/gpn/tsb43aa82a (mesmo texto espelhado em https://static.datasheets.com/doc/9775427-texas-instruments-tsb43aa82pge-ds.pdf e https://html.alldatasheet.com/html-pdf/617093/TI1/TSB43AA82A/57/1/TSB43AA82A.html)

- VERIFICADO: alimentação única de 3,3 V, com circuito interno de 1,8 V e regulador interno; PHY 1394a-2000 integrado de duas portas, 400 Mbps.
- VERIFICADO: a lista de características inclui resposta automática à leitura da config ROM, busca automática de ORB de gerenciamento, busca automática de ORB de comando e de tabela de páginas, envio automático de bloco de status e um protocolo de nova tentativa única (ack_busy_X).
- VERIFICADO: a versão resumida não diz que o login em si é concluído sem o microcontrolador. Isso concorda com o achado de firmware do projeto (a config ROM é respondida pelo chip, o login precisa da CPU), mas a datasheet nem confirma nem contradiz o detalhe da interrupção.
- NÃO VERIFICADO: faixa de alimentação, especificação do cristal, TPBIAS, limiar do CPS e temporização de reset desta peça exata (não estão no documento público).

### 1.2 Valores substitutos de um PHY 1394a da TI da mesma geração

Fonte: datasheet do TI TSB41AB1, SLLS423I (junho de 2000, rev. março de 2005) - https://www.ti.com/lit/gpn/TSB41AB1

- VERIFICADO: VDD 3,0 / 3,3 / 3,6 V (mín./típ./máx.) para um nó que fornece alimentação pelo cabo; mínimo de 2,7 V para um nó que não fornece.
- VERIFICADO: cristal fundamental de ressonância paralela de 24,576 MHz; erro total dentro de ±100 ppm; cristal de ±30 ppm recomendado; o SYSCLK (49,152 MHz) pode ser medido para conferir a precisão.
- VERIFICADO: TPBIAS de 1,665 a 2,015 V na corrente nominal (1,86 V nominal), estabilizado por 1 uF.
- VERIFICADO: limiar do CPS de 4,7 a 7,5 V, medido através de 400 kOhm; se não for usado, o CPS vai ao terra por 1 kOhm. Um CPS baixo só liga um bit de status / interrupção.
- VERIFICADO: o RESET precisa ficar baixo por pelo menos 2 ms depois que o VDD atinge o mínimo; o capacitor de reset é dimensionado pelo tempo de subida do VDD (Cmin = 0.0077 x T + 0.085 uF, T em ms).
- VERIFICADO: o PLLVDD pede 0,1 uF // 0,001 uF perto do pino, mais 10 uF de reserva; a datasheet diz que o PLLVDD é mantido separado dentro do chip "to provide noise isolation".
- NÃO VERIFICADO (dedução): o PHY embutido do TSB43AA82A muito provavelmente tem limites da mesma classe (3,0-3,6 V, ±100 ppm, reset de 2 ms). Medir em vez de supor.

### 1.3 Precisão do cristal e o efeito de um relógio marginal

Fonte: nota de aplicação TI SLLA051, "Selection and Specification of Crystals for Texas Instruments IEEE 1394 Physical Layers" (B. Henehan, 2000) - https://www.ti.com/lit/pdf/slla051

- VERIFICADO: o relógio de cada nó precisa estar dentro de ±100 ppm. Quando dois nós vizinhos diferem em mais de 200 ppm, o final de pacotes longos pode se perder e o CRC falha.
- VERIFICADO: a carga do cristal deve ser de 10-15 pF e nunca acima de 20 pF; ESR de 30 Ohm ou menos (nunca acima de 50 Ohm); ruído no laço do cristal pode chegar ao PLL, por isso o laço deve ser compacto.
- NÃO VERIFICADO (dedução): essa assinatura de falha depende do comprimento. Leituras de quadlet ou de blocos curtos da config ROM podem dar certo enquanto pacotes mais longos falham. Um ORB de login SBP-2 tem 32 bytes e a resposta de login 16 bytes, ainda curtos. Então um erro de relógio grande o bastante para quebrar o login, mas não a leitura da ROM, é possível, mas não é o padrão esperado; ele apareceria com mais naturalidade depois, na transferência dos dados da imagem.
- NÃO VERIFICADO: nenhum documento da TI encontrado afirma que uma alimentação de PLL ruidosa produz resets de barramento ou queda de velocidade. A SLLA117 só diz para verificar o jitter antes de mudar o filtro (abaixo).

### 1.4 Filtragem da alimentação, desacoplamento, layout

Fonte: nota de aplicação TI SLLA117, "IEEE 1394 EMI Board Design and Layout Guidelines", rev. 1.1.3, julho de 2002 - https://www.ti.com/lit/pdf/slla117

- VERIFICADO: o PLLVDD recebe uma ferrite mais 10 uF, 1 uF, 0,01 uF e 0,001 uF perto do pino; os pinos DVDD se ligam a um único ponto de baixa impedância com uma rede semelhante; jitter e EMI devem ser verificados antes de mudar isso.
- VERIFICADO: o PHY deve ficar longe de fontes chaveadas; os terras analógico, digital e do PLL se juntam ao plano de terra sólido da placa.
- VERIFICADO: capacitor de /RESET de 0,33 uF recomendado (robustez contra ESD); TPBIAS de 1 uF colocado no ponto médio da terminação, com trilhas largas.
- VERIFICADO: sem isolação galvânica, as carcaças dos conectores vão a uma cinta de terra do chassi; a alimentação do cabo V+ recebe uma ferrite e 0,01 uF para o chassi.

Fonte: esquema de referência TI SLLA090A (jan. de 2001) - https://www.ti.com/lit/pdf/slla090

- VERIFICADO: o pino de terra do cabo liga direto ao terra do PHY, porque todos os PHYs de um barramento precisam do mesmo potencial de terra para a sinalização em modo comum (velocidade/arbitragem).
- VERIFICADO: a malha do cabo vai ao chassi através de 1 MOhm // capacitores, para impedir corrente na malha quando os terras dos chassis diferem.
- VERIFICADO: com conector de 6 pinos, o CPS precisa ser ligado através de 400 kOhm; só portas de 4 pinos ou classe de potência 000 podem aterrá-lo.

Fonte: 1394 Trade Association, "FireWire Design Guide", FWDG 1.0TA, 2 de março de 2010 - https://e2echina.ti.com/cfs-file/__key/communityserver-discussions-components-files/59/Firewire-designguide.pdf

- VERIFICADO: o reset do link TI precisa ficar baixo por pelo menos 2 ms, com tempo de subida abaixo de 4,3 ms, e deve vir de um sinal de power-good em vez de uma rede RC (item 4.22).
- VERIFICADO: PHYs da TI precisam de 1,0 uF no TPBIAS (item 3.2).
- VERIFICADO: disparos repetidos de um limitador de corrente da alimentação do cabo podem produzir resets de barramento e um bit de status de alimentação do cabo que fica alternando (item 5.2).
- VERIFICADO: ESD pode causar falhas leves (corrupção de dados, funcionamento errático, latch-up) ou dano latente (seção 9.4.2).

**Relação com a hipótese.** A placa de interface recebe 3,3 V direto da fonte do scanner. Então (dedução, NÃO VERIFICADO) não há regulador local para rejeitar o ripple; a rede de ferrite/capacitores da placa é o único filtro, e seus eletrolíticos têm a mesma idade da fonte. Uma subida de 3,3 V lenta ou não monotônica contra um reset RC é um risco de projeto documentado (FWDG item 4.22). Estas são razões para a hipótese ser crível o suficiente para ser testada, não evidência de que ela é a causa.

---

## 2. Hot-plug / sobrecarga elétrica e um PHY parcialmente danificado

Fonte: nota de aplicação TI SLEA072A, "Electrical Overstress Damage of TI 1394 PHY Devices", junho de 2008, rev. julho de 2008 - https://www.ti.com/lit/pdf/slea072

- VERIFICADO: um evento "late Vg" é quando a alimentação do cabo e um par de dados fazem contato antes do terra do cabo, e o par de dados conduz a corrente de retorno. Os pinos do PHY suportam cerca de -0,5 V a VDD+0,5 V; a alimentação do cabo é de 8-30 V.
- VERIFICADO: o resultado típico é uma porta morta com TPA aberto ou em curto (TPB em cerca de um caso em quatro, às vezes TPBIAS); as outras portas do mesmo PHY normalmente continuam funcionando.
- VERIFICADO: nós alimentados pelo barramento correm mais risco; nós com alimentação própria tipicamente não são danificados; portas de 4 pinos não sofrem isso; conectores de 6 pinos são o tipo suscetível.
- VERIFICADO: a proteção é retorno pela malha ao terra, grampos tipo BAV99 mais zener nos TPx, ferrite no Vp.

Fonte: tópico TI E2E "tsb41a damage on self powered node" - https://e2e.ti.com/support/interface-group/interface/f/interface-forum/383133/tsb41a-damage-on-self-powered-node

- RELATO: várias placas TSB41AB2 com alimentação própria perderam uma porta em campo; a causa nunca foi confirmada; suspeitou-se de cabos ruins ou invertidos.

Fonte: J. Wiebe (WiebeTech), artigo técnico de 2003, republicado em https://forums.tomshardware.com/threads/here-is-how-firewire-ports-fail.62802/

- RELATO: falhas de porta normalmente são falhas do PHY por cabos invertidos/ruins ou transientes da alimentação; o sintoma é que nenhum aparelho monta naquela porta, enquanto a porta ainda pode fornecer alimentação.

**Relação com este caso (dedução, NÃO VERIFICADO).** Uma porta danificada por late Vg normalmente não enumera. Aqui o nome do aparelho é lido em três PCs com duas placas, então os dois PHYs do scanner e todas as portas dos computadores passam o tráfego da config ROM. Dano catastrófico na porta é, portanto, improvável. Dano latente sutil por ESD em duas placas separadas, dando o mesmo sintoma idêntico, também é improvável. A segunda porta do PHY de duas portas, se estiver montada, é uma verificação cruzada gratuita.

Potencial de terra: a SLLA090A (acima) mostra que o FireWire não tem isolação galvânica por padrão. Um scanner ligado à rede elétrica e um PC ligado à rede elétrica compartilham o terra pelo cabo. Nenhum documento obtido quantifica ruído de laço de terra como causa de login falho. NÃO VERIFICADO em nenhum dos sentidos; um notebook na bateria é o teste barato.

---

## 3. Lado do Windows

### 3.1 O que o Código 10 realmente diz

Fonte: Microsoft Learn, "Code 10 - CM_PROB_FAILED_START" - https://learn.microsoft.com/en-us/windows-hardware/drivers/install/cm-prob-failed-start

- VERIFICADO: o Código 10 é gerado quando algum driver da pilha do dispositivo falha no IRP_MN_START_DEVICE. O texto pode ser substituído por um FailReasonString fornecido pelo driver na chave de hardware; o código de falha real está em DEVPKEY_Device_ProblemStatus.

Fonte: Microsoft Learn, "Retrieving the Status and Problem Code for a Device Instance" - https://learn.microsoft.com/en-us/windows-hardware/drivers/install/retrieving-the-status-and-problem-code-for-a-device-instance

- VERIFICADO: o NTSTATUS "Problem status" só existe no Windows 8 e posteriores (Gerenciador de Dispositivos > aba Detalhes > lista Propriedade; ou `!devnode` num depurador de kernel). Windows 2000/XP/7 mostram só o número do problema.
- Consequência prática: testar uma vez numa máquina com Windows 8/8.1/10 e placa 1394 fornece o NTSTATUS (por exemplo, um timeout versus um status de dispositivo inválido), que o Windows 7 esconde.
- NÃO VERIFICADO: qual NTSTATUS o sbp2port devolve para um login falho versus um INQUIRY falho; nenhuma página da Microsoft encontrada documenta isso. Que o sbp2port faz o login SBP-2 durante a partida é conhecimento geral, não lido numa página da Microsoft obtida.

### 3.2 Novo driver de barramento do Windows 7 versus Legacy

Fonte: wiki do Microsoft TechNet, "Windows 7 1394 Bus Driver" (2009) - https://learn.microsoft.com/en-us/archive/technet-wiki/2118.windows-7-1394-bus-driver ; Microsoft Learn, "The IEEE 1394 Driver Stack" - https://learn.microsoft.com/en-us/windows-hardware/drivers/ieee/the-ieee-1394-driver-stack

- VERIFICADO: o 1394ohci.sys (KMDF, driver único) substituiu 1394bus.sys + ohci1394.sys.
- VERIFICADO: o novo driver busca a config ROM com leituras de bloco em velocidade maior, em vez de leituras de quadlet em S100; o valor de registro UseQuadletReadsForEnumeration=1 em `HKLM\SYSTEM\CurrentControlSet\Services\1394ohci\Parameters` restaura as leituras de quadlet.
- VERIFICADO: a otimização do gap count fica ativa quando todos os outros nós são 1394a; EnableGapCountOptimization=0 a desliga. Todas as requisições agora são concluídas de forma assíncrona, o que pode quebrar drivers clientes antigos.

Fonte: blog da Microsoft (C. Green), "Windows 7 1394 Firewire devices not working?" - https://learn.microsoft.com/en-us/archive/blogs/chris.green/windows-7-1394-firewire-devices-not-working

- VERIFICADO: procedimento para escolher "1394 OHCI Compliant Host Controller (Legacy)" em Atualizar Driver > Permitir que eu escolha.
- RELATO: resultados variados nos comentários; alguns discos antigos voltaram, outros não.

Fonte: Kodak Alaris, "Required Firewire (IEEE 1394) Card Driver changes" para os scanners i600/i700/i1800 - https://kodakalaris.com/es/document/8706

- VERIFICADO: um fabricante de scanners documenta que, com o driver padrão do Windows 7, seus scanners FireWire param de se comunicar com TWAIN/ISIS enquanto continuam listados como funcionando, e prescreve o driver Legacy para cada placa.

### 3.3 Rastreamento (tracing)

Fonte: blog USB da Microsoft, "How to generate and view a 1394 debug log" - https://techcommunity.microsoft.com/blog/microsoftusbblog/how-to-generate-and-view-a-1394-debug-log/270699

- VERIFICADO: o 1394ohci.sys tem tracing WPP; o post fornece um script (`1394ohcitrace start|stop|view`) mais um arquivo .tmf e precisa do tracelog/tracefmt do WDK do Windows 7. A pilha legada só tem mensagens de depuração (KB 259855, KB 314743 citados). O sbp2port não é coberto.
- NÃO VERIFICADO: se o anexo ainda pode ser baixado.

### 3.4 Problemas de Windows mais antigos que produzem sintomas parecidos

- VERIFICADO: KB 904412 (XP SP2) - dispositivos SBP-2 param de responder ou somem do Gerenciador de Dispositivos; hotfix. Fonte: https://mcpmag.com/Articles/2005/10/07/Windows-XP-SP2-Hotfix-Posted-for-SBP2-Problem.aspx (resumo da KB pela imprensa especializada).
- VERIFICADO: XP SP2/SP3 rebaixam por engano nós S400/S800 para S100; o hotfix KB 885222 trata do S400. Fonte: https://www.teledynevisionsolutions.com/support/support-center/troubleshooting/iis/performance-of-1394-devices-may-decrease-after-installing-windows-vista-or-windows-xp-sp2-or-sp3/ . É um problema de velocidade, não uma falha de partida.
- VERIFICADO: KB 2173749 (Windows 7) - o download de firmware para um dispositivo 1394 expira em 60 s. Fonte: https://support.microsoft.com/kb/2173749 . Não é relevante para falha de partida.

### 3.5 VIA VT6306

- VERIFICADO: a documentação do kernel Linux registra um defeito específico do VT6306 (captura de DV), corrigido no kernel 3.10. Fonte: https://ieee1394.docs.kernel.org/en/latest/migration.html
- VERIFICADO: uma comparação de um fabricante de câmeras lista o VT6306 com 4 contextos de DMA e FIFOs de 2K e relata boa experiência com TI e Agere/LSI; não cita nenhum defeito da VIA. Fonte: https://flir.com/support-center/iis/machine-vision/knowledge-base/differences-to-consider-when-selecting-an-ieee-1394-firewire-host-adapter-card
- NÃO VERIFICADO: qualquer problema documentado do VT6306 com login SBP-2. Como o mesmo Código 10 aparece também em dois computadores sem VIA, a placa VIA não é explicação suficiente (dedução).

---

## 4. Diagnóstico no Linux e no macOS

Fonte: Linux `drivers/firewire/sbp2.c` - https://android.googlesource.com/kernel/common/+/3ec022196c4e/drivers/firewire/sbp2.c

- VERIFICADO: mensagens e significado:
  - "management write failed, rcode ..." - a escrita do ponteiro de ORB no agente de gerenciamento recebeu uma resposta ruim do barramento (nível de transporte/ack).
  - "ORB reply timed out, rcode ..." - a escrita foi aceita, mas o alvo nunca mandou um bloco de status. Para este scanner (dedução), é a assinatura de "o chip confirmou, a CPU nunca atendeu o login", ou seja, o caminho de interrupção/firmware.
  - "error status: r:s" - o alvo respondeu e recusou (códigos de resposta/status SBP-2).
  - "failed to login to LUN ..." após 5 tentativas; "logged in to LUN ..." em caso de sucesso.
- VERIFICADO: o timeout do login vem da entrada unit-characteristics da config ROM, limitado a 5-40 s; os outros ORBs de gerenciamento usam 2 s. Os bits de `workarounds` incluem 0x2 (INQUIRY de 36 bytes) e 0x10 (atrasar o INQUIRY 12 s após o login).
- Relevância (dedução): o temporizador de cerca de 20 s do firmware ("sem comando, resetar o barramento") apareceria no Linux como resets de barramento periódicos a cada cerca de 20 s, com tentativas de reconexão/login entre eles.

Fonte: patch na LKML "firewire: debug AT, AR, and selfID-complete events" - https://lkml.iu.edu/hypermail/linux/kernel/0803.1/0741.html

- VERIFICADO: o parâmetro `debug` do `firewire_ohci` (1 = self-IDs, 2 = pacotes AT/AR; ajustável no carregamento ou em `/sys/module/firewire_ohci/parameters/debug`) registra cada pacote assíncrono com velocidade e código de ack/evento (ack_complete, evt_timeout ...) e decodifica os self-IDs (estado da porta, velocidade, gap count, classe de potência) após cada reset.
- NÃO VERIFICADO: kernels recentes estão migrando isso para tracepoints (resultado de busca https://lkml.iu.edu/hypermail/linux/kernel/2409.0/02614.html, não obtido).

Fonte: Red Hat Bugzilla 492718 - https://bugzilla.redhat.com/show_bug.cgi?id=492718

- VERIFICADO: "giving up on config rom for node id ..." significa que a ROM não pôde ser lida ou interpretada. O mantenedor listou um dispositivo com alimentação insuficiente e o firmware da ponte como causas candidatas; nunca foi resolvido. É o único lugar encontrado em que um desenvolvedor do kernel aponta a alimentação do dispositivo como suspeita de uma falha de FireWire, e o sintoma ali é uma leitura de ROM falha, que este scanner não apresenta.

macOS: NÃO VERIFICADO. A busca encontrou tópicos da Apple Community sobre "no valid selfIDs" e tempestades de resets de barramento (https://discussions.apple.com/thread/1872178), mas a página não pôde ser obtida. Informações do Sistema > FireWire e `ioreg -p IOFireWire -l` listam nós e diretórios de unidade (conhecimento geral, não obtido).

O que a captura no Linux separa:

| Observação no dmesg (debug=3) | Aponta para |
|---|---|
| Erros de self-ID, resets em intervalos curtos irregulares, erros evt_timeout/ack nas leituras da ROM, velocidade variando | camada física: cabo, PHY, relógio, alimentação |
| Self-IDs limpos, leitura da ROM com ack_complete, escrita do login com ack_complete/pending, depois "ORB reply timed out"; resets regulares a cada ~20 s | CPU/firmware/interrupção do alvo não atendendo o login |
| "error status" no login | firmware do alvo recusa o login (estado, já logado etc.) |
| "logged in", depois o INQUIRY falha | camada de comandos SCSI; expectativas do driver do computador |
| "logged in" e dados do INQUIRY devolvidos | o scanner está sadio; o Código 10 do Windows é problema do driver do computador |

---

## 5. Relatos de campo sobre scanners FireWire

- RELATO: um post da HP Community de 19 de nov. de 2024 descreve um 815mfp / Scanner 4200 que enumera pelo nome e mostra Código 10 no **PC de painel original da HP com Windows 2000**, depois de uma troca de cabo, com as saídas da fonte medidas dentro da especificação; sem respostas. Parece ser esta mesma unidade. Fonte: https://h30434.www3.hp.com/t5/DesignJet-Large-Format-Printers-Digital-Press/Problem-with-DesignJet-815MFD-Scanner-4200-Device-Recognized/m-p/9241764 . Relevância: a falha é anterior aos testes com Windows 7 e ocorre com o conjunto de drivers correspondente, o que enfraquece "pilha 1394 errada" como causa única para esta unidade.
- RELATO: um post do copytechnet (sem data) sobre outro 815mfp: o scanner funciona no seu PC original com Windows 2000; em XP/Vista/7 o autor diz que o sbp2port.sys travava o sistema, o pacote Contex WIDEsystem não tinha driver funcional, e funcionou uma vez num disco antigo com Vista. Sem solução. Fonte: https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/99935-hp-815mfp . Relevância: um scanner sadio deste modelo ainda dá trabalho fora do seu PC original, então problemas de driver do computador são uma causa concorrente real.
- VERIFICADO: os scanners FireWire Kodak i600/i700/i1800 precisam do driver 1394 Legacy no Windows 7 (seção 3.2).
- NÃO VERIFICADO: Nikon Coolscan no Windows 7 x64 (https://www.sevenforums.com/threads/getting-your-nikon-coolscan-to-work-on-w7-x64.44994/ - falha ao obter); capítulos de diagnóstico do Contex HD5450 / GX67D (https://www.manualslib.com/manual/698694/Contex-Hd5450.html?page=58 - bloqueado).
- Não encontrado: nenhum relato de scanner FireWire Contex, Colortrac, Vidar ou Imacon cujo Código 10 tenha sido curado com a troca da fonte.

---

## 6. Avaliação (hipótese deixada em aberto)

Fatos que qualquer explicação precisa acomodar: mesmo sintoma em 3 PCs, 2 placas de interface, 2 cabos, incluindo o PC original com Windows 2000; a leitura da config ROM dá certo; a placa de interface é alimentada com 3,3 V direto da fonte do scanner.

Causas candidatas, nenhuma provada:

1. Ligada à fonte (a hipótese do dono): 3,3 V baixo ou ruidoso, subida/reset ruins, afetando a placa ou a CPU do scanner que precisa atender a interrupção do login. Combina com "comum às duas placas". Não exige que a camada física do FireWire seja perturbada: uma falha de fonte poderia igualmente parar o tratamento do login do lado da CPU.
2. Estado do controlador/firmware do scanner: interrupção do login não chegando à CPU ou não tratada por ela (conector, placa principal, firmware esperando outro subsistema). Combina com tudo, independentemente da fonte.
3. Driver do computador: combina com o relato do copytechnet, mas é enfraquecida pela falha no PC original.
4. Dano na camada física ou cabo: enfraquecida pela enumeração bem-sucedida em todas as combinações.

### Observações que APOIARIAM a hipótese de ruído da fonte

- 3,3 V no conector da placa de interface, sob carga, abaixo de 3,0 V, ou ripple/picos de centenas de mV no osciloscópio (limite de 20 MHz e banda completa), principalmente se correlacionados com a atividade da lâmpada ou do motor.
- Subida dos 3,3 V lenta ou não monotônica, com o reset do chip liberado antes de o trilho estabilizar (reset baixo por menos de 2 ms após o trilho válido).
- Frequência do SYSCLK/cristal fora de ±100 ppm de 49,152 / 24,576 MHz, ou jitter visível que melhora com uma fonte limpa.
- Linux com `debug=3` mostrando sintomas de camada física: erros de self-ID, resets de barramento irregulares (não o temporizador regular de ~20 s do firmware), evt_timeout ou acks ausentes em leituras curtas, velocidade negociada mudando.
- TPBIAS fora de 1,665-2,015 V ou ruidoso enquanto conectado.
- A falha some, sem mais nenhuma mudança, quando a placa de interface (ou o scanner inteiro) roda com uma fonte de bancada/ATX limpa; e volta quando a fonte antiga é recolocada (A-B-A).
- A falha é intermitente ou depende de temperatura/aquecimento; partidas bem-sucedidas ocasionais.
- Acrescentar desacoplamento local (eletrolítico/cerâmico) na entrada de 3,3 V da placa muda o comportamento.

### Observações que a REFUTARIAM (ou enfraqueceriam muito)

- Falha idêntica com o scanner, ou pelo menos a placa de interface, alimentado por uma fonte sabidamente limpa, com os trilhos verificados no osciloscópio na placa.
- Trilhos dentro de 3,0-3,6 V com ripple baixo, temporização de reset limpa e relógio dentro da tolerância, e mesmo assim o login falha.
- Trace do Linux com self-IDs limpos, velocidade estável, todas as transações curtas com ack_complete e uma falha determinística sempre no mesmo passo (por exemplo, "ORB reply timed out" em cada login, resets regulares a cada ~20 s). Falha determinística e específica de um passo indica caminho de lógica/firmware/interrupção, não ruído.
- "error status" no login no Linux (o alvo responde de forma coerente e recusa): o link está bom.
- O Linux faz o login e recebe os dados do INQUIRY: o scanner está sadio e o Código 10 é assunto de driver do Windows.
- Mesmo resultado num notebook na bateria (descarta contribuição de laço de terra da rede elétrica, não o ripple da fonte).
- "Problem status" do Windows 8+ dando um NTSTATUS que não é de timeout, como um código de requisição não suportada/inválida, apontando para a lógica do driver.

### Ordem sugerida de testes baratos

1. Sistema Linux live, `modprobe firewire_ohci debug=3`, conectar, capturar o dmesg por 2 minutos. Só isso já encaixa o caso numa linha da tabela da seção 4.
2. Medir com osciloscópio o trilho de 3,3 V e o reset na placa de interface durante a energização e durante a tentativa de login; medir o SYSCLK se estiver acessível.
3. Teste A-B-A com uma fonte de 3,3 V limpa para a placa de interface (terra comum), depois com uma fonte limpa para o scanner inteiro.
4. No Windows: driver 1394 Legacy, UseQuadletReadsForEnumeration=1, e uma execução no Windows 8+ para ler o "Problem status".

## Fontes consultadas (todas citadas acima)

TI: SLLA205, SLLS423I, SLLA051, SLLA117, SLLA090A, SLEA072A, tópicos E2E 383133 e 731845 (no segundo, a TI afirma que não há errata de reset de barramento no TSB81BA3E; não relevante para este chip). 1394 TA: FWDG 1.0TA. Microsoft: página do Código 10, página de problem status, pilha de drivers 1394, wiki TechNet 2118, blog de C. Green, blog USB sobre log de depuração 1394, KB 2173749. Linux: sbp2.c, patch de depuração na LKML, notas de migração do kernel, bug Red Hat 492718. Campo: HP Community 9241764, copytechnet 99935, documento Kodak Alaris 8706, republicação do artigo da WiebeTech, nota da FLIR sobre adaptadores, nota da Teledyne sobre XP SP2, nota da MCPmag sobre KB 904412.
