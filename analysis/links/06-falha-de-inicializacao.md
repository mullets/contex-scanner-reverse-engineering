# 06 — O que o firmware faz quando a inicialização tem erro (5/dez/2026)

English version: [06-init-failure.en.md](06-init-failure.en.md)

Análise estática do firmware 6G_1094 (endereços "HEX" do mapa de arquivo; offset = HEX − 0x20000). Nada foi executado no scanner. Pergunta: um erro de câmera no boot impede o FireWire e causa o Código 10?

## Resumo

- **FATO:** o boot sempre chega à inicialização do FireWire, com ou sem erro de câmera. Todos os caminhos depois do teste das câmeras e da placa LM se juntam em HEX 0x4303B, que chama `sci initializing` (0x54BBC) sem condição.
- **FATO:** o resultado do autoteste do chip 1394 (0xB729C, erro 60-85) não é conferido. Depois dele, a tarefa `pfi` é criada (0xB1C24) e, na primeira execução, grava a Config ROM com o nome do scanner (0xBACDC → 0xBA98C → 0xB75CC). O nome no Gerenciador de Dispositivos prova que essa gravação aconteceu.
- **FATO, achado novo:** em HEX 0x430BF, se houver **qualquer erro ativo** e o modo de teste for normal (`[0x4BAAC]` < 2), o firmware:
  1. imprime "ini system failed to initialize" e a lista de erros (0x430F1, 0x21388);
  2. imprime as estatísticas "dst SoftPower system" (0x43E98);
  3. mascara o IR0 do PIC mestre (saída do Timer 0) em 0xF021;
  4. entra num **laço sem fim** (0x4312D–0x4317D) que liga e desliga o bit 10 da porta 0x260, com espera entre as trocas.
- **FATO:** o fim normal da inicialização (0x4317F) **nunca roda** nesse caso: verificação do papel (`pio paper not detected`, 0x34C78), ajuste inicial das câmeras (`pad init adjust`, 0x5AA2C), mensagem 9 para o supervisor `pss` e o resto.
- **FATO:** o comando de console `selftest noerr` grava 2 em `[0x4BAAC]` (0x4EEBE) e reinicia a frio (0x42478). Com o valor 2, o teste em 0x430D1 pula o laço e a inicialização termina mesmo com erro. `selftest life` = 3, `selftest on` = 1, `selftest off` = 0.

## O que isso significa para o Código 10 (DEDUÇÃO)

- Com um erro ativo no boot (câmera ou outro), o scanner fica **meio inicializado**: as tarefas do FireWire existem e respondem com o nome, mas o supervisor, o papel e a calibração nunca ficam prontos.
- O login e o INQUIRY não olham o estado de erro (relatório 03). Mas o driver do Windows pode mandar outros comandos depois do login. Se esses comandos dependem do que a inicialização normal deixaria pronto, eles falham ou ficam sem resposta, e o Windows pode marcar o Código 10.
- Então o erro de câmera **pode** causar o Código 10 de forma indireta: não por impedir o FireWire, mas porque a inicialização nunca termina. Ainda não está provado; falta ver quais comandos o driver manda e como o firmware responde nesse estado.

## Como testar sem gravar nada

1. Console no J12 (RS-232, 115200 8N1): ver se aparece "ini system failed to initialize" e qual erro vem na lista. Isso confirma o estado meio inicializado e diz qual é o erro.
2. Linux (`firewire-sbp2`): ver se loga e onde para.

## Teste que grava (só depois do backup duplo)

- `selftest noerr` no console grava o modo de teste e reinicia. Se com ele o Código 10 sumir, a causa é a inicialização incompleta. **Não está verificado** se esse valor fica gravado na SafeRam, então trate como escrita: faça antes o backup duplo da SafeRam e dos parâmetros, e depois volte com `selftest off`.

## Endereços

| HEX | O quê |
|---|---|
| 0x42F5F / 0x42F6C | teste das placas de câmera (0x60A6C) e recarga dos FPGAs |
| 0x42F74 / 0x42F8E | placa LM |
| 0x4303B → 0x43045 | convergência; `sci initializing` (0x54BBC) sem condição |
| 0x4306E | `esi = 2` |
| 0x430BF–0x430D3 | erro ativo (0x20F68) e `[0x4BAAC]` < 2 → caminho de falha |
| 0x43105 | máscara IR0 do PIC mestre (0xF021 \|= 1) |
| 0x4312D–0x4317D | laço sem fim no bit 10 da porta 0x260 |
| 0x4317F | fim normal (pio, pad, pss), pulado no caminho de falha |
| 0xB7015 | chamada do autoteste do chip 1394, sem conferir o resultado |
| 0xB1C24 | criação da tarefa `pfi` (0xB318C) |
| 0x4EEBE | `selftest noerr` → `[0x4BAAC]` = 2 |
