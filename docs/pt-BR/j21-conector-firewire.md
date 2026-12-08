# Conector J21 (placa principal ↔ placa FireWire IMDB): o que já está provado e o que testar

Criado em 7/dez/2026, 21h40, a pedido do Rafael. Junta analysis/links/01 e 03, research/noite-2026-12-06/39-j21-captura.md e os testes de hoje.

## Relato novo (Vagner, via Rafael, 7/dez)
[relato] O scanner do Vagner ligava e comunicava normalmente. Ficou um tempo sem uso. Quando foi religado, o painel deu o mesmo problema do nosso.
[fato, Rafael, 21h38] O problema do Vagner depois de parado era o **scanner não dar a partida** (igual ao nosso), não o Código 10.
[a confirmar com o Vagner] Quanto tempo ficou parado e em que lugar (umidade). Depois de conseguir ligar, o FireWire dele voltou a comunicar?
[dedução] Uma falha de **partida** que aparece depois de um tempo parado aponta primeiro para a **fonte**: capacitores eletrolíticos do circuito de partida e da alimentação auxiliar perdem capacidade ou passam a vazar corrente. Isso combina com a fonte "notoriously bad" do Kiran e com o "replugar o J18" (research/equivalentes-erros/07 e 08). A oxidação de contatos (J18, J21) fica como segunda causa.
[fato, Rafael, 21h40] Quando o scanner do Vagner conseguia ligar, o FireWire comunicava com o painel: ele usava o scanner.
[dedução] No scanner do Vagner, a falha de partida e o FireWire funcionando conviviam. Então uma fonte com problema de **partida** não basta, sozinha, para causar o Código 10. Ainda pode haver ruído ou queda que só a nossa fonte tem: isso só o osciloscópio mostra.
[dedução, importante] O conjunto do Vagner (placa principal SUCF01 com FPGA 0026, IMDB, PC do painel, firmware dele) é uma **referência que funcionou com FireWire**. Dados dele que ajudam: a versão do firmware no boot (Executable / build), a versão do WIDEsystem e do Windows do painel, e as chaves DIP.
[dedução] Este relato reforça a fonte como causa da **partida**. Ele não mostra, sozinho, que a fonte causa o **Código 10**: para isso, falta saber se o FireWire do Vagner funcionava depois que o scanner ligava.

## O que passa pelo J21
[fato, links/01 e 03] Pelo J21 passam: o barramento de E/S da CPU (CS0#, 0x1000–0x17FF, 16 bits, D0–D15, endereços baixos, RD#/WR#), as interrupções INT4 (IRQ 8, slot 1) e INT1, o DMA (DRQ0/DACK0#), o reset e, pelo diagrama do manual (Fig. 3-13), uma linha "DMA1" com relógio de 49,152 MHz do lado 1394.
[fato, mapa 06] Do lado da placa principal, o barramento passa por IC36 (CPLD "SUC.006-1") e pelos buffers IC15/IC16/IC45 (LCX16245) e IC40 (LCX16374) antes do J21.
[dedução] A IMDB encaixa direto no J21, sem cabo, e fica presa por 3 parafusos.

## O que os testes de hoje já provam sobre o J21
| Linha / função | Prova | Situação |
|---|---|---|
| D0–D15, endereços, CS0#, RD#/WR# | boot "TSB43AA82 found" sem erro 60-85 (walking 1 nos registradores) e `inw reg` coerentes | **funcionam** [fato] |
| Interrupção INT4 | o console imprime "pfi1 bus reset ... of 2 nodes" ao ligar o PC (registro, linhas 76 e 153) | **funciona** [fato] |
| Reset do chip (bit no CPLD) | chip reinicia e responde no boot | **funciona** [fato] |
| DMA (DRQ0/DACK0#), INT1, relógio "DMA1"/49,152 MHz, interface de dados volumosos | nenhum teste de hoje passa por elas | **não provadas** |

[dedução, a mais útil desta análise] As leituras de registrador não exercitam as linhas de DMA, a INT1 nem o caminho de dados volumosos. Se uma dessas estiver oxidada ou aberta (no J21, na IMDB ou na "trilha morta" da sua placa), o chip seria detectado, o barramento se veria e a Config ROM seria lida, e mesmo assim algo depois falharia. **Ressalva:** o login SBP-2 em si é pequeno e, pelos estudos (links/03 §4), passa pelos registradores, não pelo DMA. Então isto explica melhor uma falha **depois** do login do que a falta de login. Não está provado.
[fato] O sintoma acontece com as **duas** IMDBs na **sua** placa principal. [dedução] Isso aponta mais para o lado da placa principal do J21 (pinos, buffers, IC36, trilha) ou para algo comum às duas (fonte, PC, firmware) do que para uma IMDB específica.

## Roteiro (do mais barato e sem risco ao mais trabalhoso)
Tudo desligado e com a fonte fora da tomada, salvo onde está escrito.
1. **Inspeção com lupa e foto**: os dois lados do J21 na sua placa e o conector das duas IMDBs. Procurar zinabre (verde/branco), pino torto ou afundado, solda rachada nos pinos do J21 e resíduo entre pinos. Mandar as fotos.
2. **Limpeza**: álcool isopropílico 99% e escova macia nos dois lados. Deixar secar. Encaixar e desencaixar a IMDB 3 a 5 vezes para raspar a oxidação. Parafusar a IMDB nos 3 pontos (aterramento).
3. **Repetir o teste do Código 10** depois da limpeza, com o console gravando e as leituras do guia `firewire-teste-pelo-console.md` logo depois do "Ativar".
4. **Continuidade das linhas não provadas**: com a IMDB fora, do pino da CPU (DRQ0 = 117, DACK0# = 128, INT1 = 82; pinos em links/01) até o J21, passando pelos buffers. Precisa primeiro da pinagem do J21 (tabela a fazer: fotografar o J21 de frente, contar os pinos e achar o pino 1).
5. **Trocar as placas principais**: a sua IMDB na SUCF01 do Vagner, depois que o problema de FPGA 40-76 dela estiver resolvido (ou só para ver o FireWire, sem câmeras). Se o Código 10 sumir, a culpa fica no lado da sua placa principal.
6. **Captura de 2 canais** (pesquisa 39): XINT do chip e INT4 da CPU durante o "Ativar". Só depois dos passos 1–5.

## Não fazer
- Nada de lixa ou borracha abrasiva nos contatos dourados.
- Nada de encaixar ou tirar a IMDB com o scanner ligado (hot-swap só no **cabo** FireWire).
- Nada de pontear pinos do J21 sem a pinagem.

## Fotos que faltam
- J21 de frente e de lado, na sua placa (com e sem a IMDB).
- O conector das duas IMDBs (a sua e a do Vagner), de perto.
- Verso da placa principal na região do J21.
