# Perguntas em aberto (815mfp)

> **Atualização 24/dez/2026 — leia antes.** Este documento é de 6–7/dez, da fase de busca do defeito. Desde então: o **Código 10** foi resolvido (o scanner não responde a S400; XP forçado a S100: [como resolvemos](firewire-codigo-10-como-resolvemos.md)); a **câmera sem sinal** era o chicote da lâmpada desconectado (15/dez 19h02); a **partida** funciona com fonte ATX (a PPQ-1003D saiu); o **100-50195** sumiu com o Erase Parameter Blocks; e o scanner **digitaliza pelo JETimage** desde 18/dez. Situação de hoje: [estado atual](estado-atual.md). O texto abaixo fica como histórico; não refaça testes daqui sem conferir o [registro de testes](hp815mfp-registro-de-testes.md).

Atualizado em 7/dez/2026. Fonte atual: [resumo de bancada](hp815mfp-resumo-2026-12-07.md). Próximo roteiro: [alimentação e FireWire](hp815mfp-firewire-alimentacao-2026-12-07.md).

## Questões ativas

1. Qual mecanismo produz a partida difícil: PPQ, contato/retorno, rampa, reset ou outro trilho? Não há oscilogramas suficientes.
2. Uma alimentação conferida sob carga resolve o login FireWire em comparação A–B–A? Os testes anteriores com ATX tiveram trilhos fora da faixa.
3. A falha da interface é reversível, dano anterior ou causa independente? Qual a marcação/revisão exata do TSB43AA82 em cada placa?
4. Como a IMDB alimenta o núcleo local de 1,8 V e o PLL? Como estão /EN, XRESETL e XRESETP? Qual a origem do reset da CPU principal?
5. O host transmite a escrita de login, qual endereço usa e qual resposta recebe? Os snapshots do scanner não comprovam ausência de tentativa.
6. O CRC alegado é reproduzível com a ROM completa lida pelo host? Qual o efeito real nos sistemas? Como o firmware instalado se relaciona com o binário analisado?
7. Qual a causa do stitching na câmera A? Posição é hipótese; referência branca e calibração também precisam ser conferidas.
8. Corrente real por trilho, queda nos contatos e comportamento na partida/desligamento.
9. Limpeza e recuperação do conector oxidado da IMDB emprestada; resultado em comparação controlada.
10. Mapa físico definitivo dos conectores/câmeras, elemento entre 5V_CAM e +5, placa branca correta e identificação de fabricação de cada unidade.
11. Compatibilidade com peças do Hawk-Eye G36 (HC68A): não demonstrada.

## Questões já respondidas ou substituídas

- J12 é o console: ligação RS-232 funcionando a 111607 baud, com logs públicos de 7/dez.
- Firmware observado: Executable 1335; FPGA 0021 na SUCF00 própria e 0026 na SUCF01 emprestada. Não confundir identificação de versão com identidade binária completa.
- Câmeras identificadas como CBIA; a placa própria carrega ambas. O 40-76 na emprestada não demonstra que as duas câmeras estejam queimadas.
- RESET do Intel 386EX: pino 110 segundo o relatório 82; rastreamento físico e gerador continuam pendentes.
- Usar o erro textual atual do console; a antiga dúvida de contagem dos LEDs não substitui o diagnóstico por log.
