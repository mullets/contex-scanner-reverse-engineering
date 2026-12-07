# HP 815mfp — alimentação e controlador FireWire: revisão de 7/dez/2026

**Status: pesquisa documental e plano de testes. Nenhum teste de bancada novo foi executado nesta revisão.** Os resultados físicos continuam sendo os do [registro de testes](hp815mfp-registro-de-testes.md). A hipótese do Rafael — a fonte prejudica ou danificou a FireWire — tem prioridade experimental, sem ser tratada como diagnóstico fechado.

Fontes primárias e limites de aplicabilidade: [documentação consultada](../../research/firewire/2026-12-07-fontes-ti.md). English summary at the end.

## 1. O que sabemos e o que falta separar

| Observação existente | Interpretação que os dados permitem |
|---|---|
| A PPQ-1003D apresenta dificuldade de partida; ATX iniciou em teste anterior | Problema de alimentação/partida merece investigação. A troca também altera rampa, contatos e sequência; não identifica sozinha o componente defeituoso. |
| ATX apresentou trilhos abaixo da faixa do manual do scanner | Não foi uma referência comprovadamente correta para absolver a alimentação no Código 10. |
| IMDB detectada, identificação FireWire legível e self-ID com dois nós | Existe comunicação parcial. Isso não certifica todos os caminhos do controlador nem a estabilidade da fonte. |
| Oscilação de 3,17–3,30 V no multímetro, antes da fixação ao chassi | Há um desvio registrado da faixa do scanner. Não é medição de ripple de alta frequência. |
| Depois da fixação, foram relatados 3,20–3,35 V | A faixa registrada ainda cobre 150 mV. Sem método, duração e oscilograma comparáveis, não demonstra redução da variação ou ausência de ruído. |
| Nenhum login aceito aparece no estado e no trace consultados | Não demonstra que o computador nunca transmitiu uma tentativa. Falta observação do lado do host. |

Três cenários diferentes: **falha reversível por alimentação**, **dano permanente anterior** e **falha independente na lógica/firmware/host**. Uma fonte limpa que não resolva enfraquece o primeiro cenário; não exclui o segundo.

## 2. Documentação do chip que muda os próximos testes

O manual completo TI **TSB43AA82/82I, abril/2004**, foi consultado em espelho, inclusive tabelas e figuras. Não confundir com o resumo SLLA205 do **82A**, nem assumir compatibilidade total com o **82A-EP** usado na análise anterior. Conferir marcação e encapsulamento nas duas IMDBs antes de usar pinagem.

Resumo factual do manual [T1], com páginas do PDF:

| Item | Especificação / localização |
|---|---|
| VCC | 3,0–3,6 V; §14.2, p.141 |
| VDD máximo absoluto | 4 V; §14.1, p.141; não é tensão de operação |
| XRESETP | reset de partida mínimo 2 ms; §14.2, p.142 |
| TPBIAS | 1,665–2,015 V na condição especificada; §14.3.1, p.142 |
| Núcleo | 1,8 V em PWTST; regulador controlado por /EN; §1.4.5–6, p.17 |
| 1,8 V externo | iniciar após 3,3 V atingir 2,5 V; na descida cair primeiro; §12.6, p.135–136 |
| Retorno de power-down | sequência própria, fig.12-6 e tabela12-1, p.134–135 |

A faixa do chip não substitui a faixa mais estreita do scanner (3,3 V ±0,1 V, segundo o manual já citado no projeto). **APEX_SUP da placa principal não é uma medição do núcleo do controlador FireWire.** Falta localizar o desacoplamento do PWTST e determinar como a IMDB usa /EN. Não aplicar alimentação externa ao PWTST.

A nota de referência TI [T2, §3.1 e apêndice A] também trata de alimentação, reset e suporte do chip. Para nossa placa, propomos mapear, desligada, entrada de 3,3 V → contato/conector → filtro → desacoplamento digital/analógico/PLL. O esquema de referência não é o esquema da Contex.

## 3. Errata e falhas elétricas: critérios para reconhecer

**FATO documental [T3]:** SLLZ012 inclui TSB43AA82 e TSB43AA82A e descreve um travamento raro do PHY quando o par é desconectado/desligado durante transmissão. A assinatura envolve reset de barramento sem conclusão de self-ID; a recuperação exige reset completo do PHY. A [identificação da placa emprestada](../../hardware/ids-placas-vagner.md) já registra revisão 3h pelo console. Conferir a placa própria e a correspondência entre revisões e correções da errata; o número 3h, sozinho, não prova aplicabilidade.

**DEDUÇÃO para este caso:** self-ID válido com dois nós enfraquece essa errata como explicação daquele instante. Ela não prova que a PPQ provoca o travamento nem que houve dano. Comparar logs após desligamento completo com logs de uma sessão que degradou; não provocar hot-plug para tentar reproduzi-la. Não fornecer pulso manual em reset nem copiar o workaround de registrador antes de validar revisão, pinagem e implementação da placa.

**FATO documental [T4]:** a TI descreve dano por conexão de alimentação/dados do cabo antes do retorno de terra, o evento late-Vg. **Proposta:** verificar carcaça, Vg e retorno de sinal separadamente, sem presumir que todos devam ser curto direto. Comparar as duas portas físicas e o conector oxidado com tudo desligado; mudar a porta apenas com equipamentos desligados. Não atribuir esse mecanismo à fonte interna sem evidência do caminho elétrico.

## 4. O conector J5 vazio seria um console próprio?

**Pergunta do Rafael, 7/dez.** Foi inspecionada a [foto existente do J5](../../hardware/photos/2026-12-05_imdb01-J5-IC3-vazios.jpg). Ela mostra uma posição longa de conector com dezenas de ilhas/furos desencontrados, junto do cristal X2. Não se parece com o J12 de três pinos da placa principal.

**DEDUÇÃO anterior mantida:** o formato, junto da posição IC3 vazia e da existência da placa irmã IMDA com SCSI, favorece a hipótese de **conector SCSI opcional não montado**. Não é pinagem confirmada e não demonstra que instalar apenas um conector habilite SCSI. A foto aproximada do J5 não basta para mapear todas as trilhas.

O manual [T1, §1.4.2/1.4.4, p.15–16] descreve barramento de microcontrolador e sinais de teste de fabricação; não documenta UART de console própria do TSB43AA82. **Isso não exclui conector de teste na placa**, nem UART de outro componente. Para provar um segundo console, é preciso encontrar o componente que fornece TX/RX; para provar JTAG, identificar dispositivo e sinais, não só contar pinos.

Próximo teste proposto, tudo desligado: fotografar as duas faces e identificar a serigrafia exata; numerar ilhas pela referência de pino 1, marcar GND por continuidade e rastrear os demais sinais para IC3/CI montado. Se as trilhas terminarem principalmente nos pads do IC3 ausente, favorece interface opcional. Se forem para outro componente presente, identificar primeiro o datasheet dele. **Não conectar RS-232, USB-TTL nem JTAG ao J5 por tentativa.** Se o conector visto pelo Rafael for outro J, esta conclusão não se aplica automaticamente.

## 5. Ordem de bancada proposta

### Etapa A — preservar a configuração e mapear os pontos

1. Fotografar e identificar SUCF00/SUCF01, IMDB própria/emprestada, versões, painel original, DIPs, cabos e aterramento. Não mudar essas variáveis durante a comparação de fontes.
2. Preservar backups existentes. Antes de outra troca de placa/firmware, registrar risco de o boot regravar PMB por formato ou chave do painel. Texto de `show pmb`/`show saferam` é útil, mas não equivale a dump binário completo de calibração.
3. Desligado e sem FireWire/USB: inspecionar J18, J21, alimentação da IMDB, oxidação, soldas e desacoplamento. Comparar resistência para GND nas duas placas; não interpretar uma resistência isolada como condenação do chip.
4. Localizar pontos acessíveis das redes de 3,3 V, PWTST, /EN, XRESETL e XRESETP por continuidade. Preferir pads/capacitores a pernas do CI. Não reutilizar numeração de outra variante/encapsulamento.

### Etapa B — medir onde a alimentação chega

No secundário, registrar na fonte, no J18 e no +3,3V_A1 da IMDB: tensão DC, mínimo/máximo observado, partida normal/falha e condição de carga. Medir queda no percurso positivo **e** no retorno. Queda localizada aponta para contato, fio, solda ou filtro; saída da fonte ruim também aponta para a PPQ. Registrar instrumento e referência de terra.

Capturar partidas de 3,3 V e 5V_CAM e, depois de mapeados, PWTST e resets. Procurar patamares, recuos e liberação de reset durante uma alimentação ainda instável. O DSO152 tem **um canal, 200 kHz e 2,5 MS/s** [I1]. Capturas separadas não medem simultaneamente a sequência relativa. Para isso, usar instrumento com dois canais ou mais; não transformar telas de partidas diferentes em uma temporização exata.

O DSO152 é útil para rampa e quedas lentas. Não certifica ausência de picos rápidos, jitter ou ripple de banda larga. O ESP32 também não substitui essa medição. Não sondar o cristal para tentar medir 24,576 MHz com o DSO152. Para clock, usar equipamento apropriado, considerando a carga da ponta [T5]; para ripple, registrar banda efetiva, acoplamento, atenuação e terra curto. A ausência de defeito visível num instrumento limitado deve constar como **teste inconclusivo para eventos rápidos**.

Não sondar pares diferenciais TPA/TPB com a garra de terra de uma ponta comum. Conferir referências de terra e alimentação USB do instrumento antes de combinar osciloscópio, console e computador FireWire.

### Etapa C — comparação A–B–A

Somente após verificar a montagem de alimentação alternativa com carga de teste e proteção adequada:

| Condição | Fonte | Restante do conjunto |
|---|---|---|
| A1 | PPQ original | Mesmas placas, firmware, cabos, host, porta, painel e fixação |
| B | Referência conferida sob carga | Mesmo conjunto |
| A2 | PPQ original | Mesmo conjunto |

Fazer inicialmente cinco partidas por condição como triagem, anotando cada resultado; ampliar se houver intermitência. Esse número não é critério estatístico de confiabilidade. Desligar completamente e confirmar queda dos trilhos, considerando alimentação possível pelo cabo, antes de cada mudança. Não retirar J18 energizado.

**Não alimentar somente a IMDB com duas fontes simplesmente ligadas em paralelo.** Faltam mapeamento de retornos, eventual alimentação pelo FireWire e caminhos pelos sinais do J21. Injeção local fica adiada até demonstrar isolamento do trilho e ausência de retroalimentação. Preferir uma referência para o conjunto, dentro das faixas e capacidade necessárias.

A fonte de módulos DC-DC continua **proposta não validada**. TVS e fusível não garantem, por si, proteção de lógica contra falha contínua do conversor; ver [correção do plano](solucao-barata-fonte.md#proteção). Não usar o scanner como primeira carga de ensaio.

### Etapa D — observar o host e o scanner na mesma tentativa

No Linux com controlador FireWire, salvar versão do kernel, dispositivos e mensagens antes/depois da tentativa. Não instalar driver de disco sobre o scanner nem montar dispositivo algum. Exemplo de captura inicial:

```sh
uname -a > fw-kernel.txt
lspci -nnk > fw-pci.txt
modinfo firewire_ohci > fw-ohci-module.txt
sudo modprobe firewire_sbp2
sudo dmesg -wT | tee fw-live.txt
```

Interromper a captura com Ctrl+C depois do ensaio e guardar o console J12 correspondente. Não limpar `dmesg`: preservar contexto anterior. Se o módulo expuser o parâmetro `debug`, conferir `modinfo`/`/sys/module/firewire_ohci/parameters/debug` antes de usá-lo; o código v6.12 [L2] já o marca como obsoleto desde v6.11. Não assumir esse parâmetro em qualquer kernel, nem descarregar o controlador de um sistema com outros dispositivos ativos. Tracepoints, quando necessários, devem ser escolhidos entre os eventos disponíveis naquele kernel.

| Resultado no host | Interpretação proposta, não diagnóstico automático |
|---|---|
| Falha da escrita de gerenciamento | Investigar endereço, resposta do transporte, cabo, alimentação e controlador |
| Timeout de resposta do ORB | Correlacionar com rcode e trace; não prova sozinho IRQ morta ou firmware parado |
| Resposta SBP-2 de erro | O alvo respondeu; interpretar o status antes de trocar peças |
| Login e INQUIRY bem-sucedidos | Transporte básico funciona naquela condição; não certifica câmeras, scan ou toda a eletrônica |
| Reset irregular correlacionado com queda de trilho | Reforça alimentação/camada física |
| Reset aproximadamente periódico | Comparar com temporizador previsto no firmware; periodicidade sozinha não identifica a causa |

Os caminhos de erro vêm do código Linux v6.12 [L1]. `ack_pending` sozinho não é conclusão de sucesso: ainda é preciso verificar a resposta da transação. Um login ausente no console não substitui captura no host.

## 6. Registradores: observação sem consumir FIFOs

Somente após conferir a identificação do chip e o mapa de E/S já documentado em [analysis/links/03](../../analysis/links/03-firewire-imdb-sbp2.md#11-regra-de-endereçamento). A lista abaixo **não foi acrescentada à lista branca do console**. Endereços são do chip; usar o mapa do firmware para as duas palavras de 16 bits, sem escrever.

| Offset CFR [T1, §3.4] | Snapshot proposto |
|---|---|
| 00h | Version/Revision |
| 08h | Control |
| 0Ch / 10h | Interrupt / mask |
| 24h | Bus reset / self-ID |
| 38h | MRF status |
| 44h / 48h | ORB control / Management Agent |
| 60h / 64h–6Ch | Transaction control / status |

**Limites da inferência:** o firmware atende e limpa interrupções. Um bit AgntWr zerado num snapshot tardio não prova que nunca houve escrita. As duas metades são lidas em instantes diferentes; um registrador dinâmico pode mudar entre leituras. Não escrever para limpar flags. Não ler portas de **dados** das FIFOs (80h/84h/88h), nem FCh para “inspecionar”: essas leituras podem consumir dados ou avançar o acesso. A leitura de status não é a mesma operação.

**Conferência de unidades:** o firmware registra Management Agent = `0x00004000` em 48h; esse campo é em **quadlets**, conforme [T1, §3.4.18]. O endereço correspondente é `FFFF F000 0000h + 4 × 4000h = FFFF F001 0000h`, e não `FFFF F000 4000h`. Comparar também com a entrada `54004000` da Config ROM. Não fazer escritas manuais nesse endereço: a pilha SBP-2 deve realizar a tentativa.

## 7. CRC e critérios de conclusão

**Verificação offline executada em 7/dez:** a [ferramenta de CRC](../../tools/firewire/CRC-LEIAME.md) recalculou os quatro blocos completos do log público: raiz 0F09, unidade EB10, folhas FAD7/B260, todos conferem. O cabeçalho foi marcado como incompleto, sem fabricar os campos GUID omitidos. Sete testes automatizados passaram, incluindo corrupção e separação de snapshots. Isso valida essa análise de arquivo; não é teste físico nem diagnóstico do Código 10.

Preservar o dump binário da Config ROM visto pelo **host** e calcular o CRC em ferramenta offline, incluindo todos os quadlets cobertos pelo comprimento. Os logs públicos omitem 0Ch/10h (GUID); por isso não permitem reproduzir integralmente o CRC do cabeçalho alegado. É possível verificar blocos cujos dados estejam completos. Não completar GUID omitido com zeros e apresentar como CRC real.

A análise estática anterior usa o pacote `6G_1094`, enquanto os logs identificam Executable `1335`. Falta demonstrar a relação/identidade do binário analisado com a imagem instalada antes de atribuir à rotina instalada todos os detalhes inferidos.

Comparar a ROM com outra unidade funcional na mesma versão e, se necessário, outra versão documentada. Não corrigir/regravar firmware por causa da hipótese do CRC antes de backup e teste que demonstre sua relevância.

| Evidência nova | Conclusão permitida |
|---|---|
| B funciona, A1/A2 falham, demais variáveis controladas | Evidência forte de falha reversível associada à alimentação original |
| B falha com trilhos e reset conferidos | Enfraquece falha reversível; dano prévio e outras causas continuam abertos |
| Fonte correta no J18, alimentação ruim só junto ao chip | Priorizar percurso, filtro, desacoplamento ou carga local |
| Login funciona, erro de stitching permanece | Tratar comunicação e óptica/calibração em frentes separadas |

Preencher a [matriz de bancada](../../research/firewire/matriz-bancada.csv). Campos vazios significam **não medido**, nunca zero. Nenhuma linha já foi preenchida como resultado desta revisão.

## English summary

This is a documentary review and an unexecuted bench plan. Prioritize a controlled original/reference/original PSU comparison, with the same boards and firmware. Existing ATX tests did not establish a clean, in-spec reference. Distinguish reversible supply trouble from prior permanent damage. Check local power paths and reset, not just the PSU output. Enumeration and an absent console login are limited observations. The documented scope cannot exclude fast noise. Use host-side SBP-2 diagnostics alongside serial logs, preserve calibration before board/firmware changes, and do not inject a second supply into the interface without mapping backfeed paths. Source links and applicability limits are in the companion source list.
