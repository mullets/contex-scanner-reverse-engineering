# Console do J12 (HP 815mfp / Contex GB67M, placa SUCF01)

Ferramentas para escutar e, com cuidado, conversar com o console de serviço do scanner pelo conector J12.

| Arquivo | O que é |
|---|---|
| `j12_console.py` | Programa de console: log com data e hora, destaques, lista branca de comandos |
| `comandos_seguros.txt` | Lista branca: só comandos que apenas leem, cada um com a fonte |
| `teste_simulado.py` | Teste sem hardware (portas virtuais no Linux/macOS) |
| `esp32_j12_bridge/esp32_j12_bridge.ino` | Ponte USB ↔ RS-232 com ESP32 **e módulo MAX3232** |

O passo a passo de bancada está em [`research/j12-console/03-procedimento-de-bancada.md`](../../research/j12-console/03-procedimento-de-bancada.md).

## Avisos de segurança (leia antes)

1. **Nunca ligue nível lógico direto no J12.** Adaptador USB-TTL de 3,3/5 V, ESP32 e Arduino ficam fora. O J12 mediu 0 V / 0 V / −5,6 V com a placa ligada (MEDIDO). Use uma porta RS-232 de verdade (adaptador USB-RS232 com DB9) ou um módulo MAX3232 no meio.
2. **J12 confirmado em 7/dez/2026:** RS-232, 111607 baud, 8N1. Ligação registrada: pino 3 TX do scanner → DB9 pino 2; pino 1 GND → DB9 pino 5; pino 2 RX do scanner → DB9 pino 3. Confirmar orientação física antes de conectar; ver [resumo da sessão](../../docs/pt-BR/hp815mfp-resumo-2026-12-07.md).
3. **Primeiro só escutar.** O modo padrão do programa não envia nada. Na primeira vez, nem ligue o fio de TX do adaptador.
4. **O boot também pode gravar:** houve restauração automática do PMB por formato em 7/dez; o painel incorreto ou desconectado é outro risco. Texto de parâmetros não substitui backup completo. **Nada que grave antes do backup duplo.** Escrita, apagamento, calibração, número de série, modo de teste, reinício e movimento são PROIBIDOS até existir o backup duplo (`backups/README.md`). O programa recusa esses comandos; com `--permitir-escrita` ele ainda exige redigitar o comando e a frase `BACKUP DUPLO FEITO`.
5. **O log mostra o número de série** (`who are you`, `show sn`). Guarde os logs em `backups/` (fora do git) e não publique sem apagar o número.

## Instalação

Precisa de Python 3.7 ou mais novo.

```
pip install pyserial
```

No Windows, se `pip` não for achado: `py -m pip install pyserial`.

Teste sem hardware (Linux ou macOS):

```
python3 teste_simulado.py
```

No Windows o teste roda só a parte de lógica. Para portas virtuais no Windows seria preciso um par como o com0com.

## Uso

Listar as portas:

```
python3 j12_console.py --listar-portas
```

Só escuta (padrão), para capturar o boot. Abra antes de ligar o scanner:

```
python3 j12_console.py COM5                         (Windows)
python3 j12_console.py /dev/ttyUSB0                 (Linux)
python3 j12_console.py /dev/cu.usbserial-XXXX       (macOS: use /dev/cu.*, não /dev/tty.*)
```

Anotar dados da sessão no começo do log:

```
python3 j12_console.py COM5 --fonte "original PPQ-1003D" --obs "cabo FireWire desligado"
```

Durante a escuta, digite um texto e Enter para gravar uma anotação com horário, por exemplo `liguei`, `L3 piscando 2x`, `L4 vermelho fixo`. Nada disso vai para o scanner. `Ctrl+C` encerra.

Taxa real da placa. O divisor do firmware é 7, o que dá cerca de **111 607 baud**, 3,1 % abaixo de 115200 (FATO aritmético, relatório 05 seção 3.2). Se o texto vier embaralhado a 115200, use:

```
python3 j12_console.py COM5 --baud 111607
```

Adaptadores com chip FTDI aceitam taxas fora do padrão. Pela nota da FTDI, o divisor é 3 000 000 / taxa, em passos de 1/8 ([AN232B-05](https://ftdichip.com/Documents/AppNotes/AN232B-05_BaudRates.pdf)). Para 111 607 isso dá 26,875, ou seja 111 628 baud, a 0,02 % (DEDUÇÃO, conta). Outros chips (CH340, PL2303) podem recusar. Se recusarem, o programa avisa e você volta a 115200.

Modo interativo (só depois de capturar o boot):

```
python3 j12_console.py COM5 --baud 111607 --interativo
```

Comandos locais no modo interativo (não vão ao scanner):

| Comando | Efeito |
|---|---|
| `:lista` | mostra a lista branca |
| `:nota TEXTO` | grava uma anotação no log |
| `:ajuda` | ajuda |
| `:sair` | encerra |

Qualquer outra linha é comando do scanner e passa pela lista branca. Só sai o texto exato da lista, com CR no fim. Argumentos extras são recusados.

Outras opções: `--pasta-log PASTA` (padrão `logs_j12`), `--duracao N` (escuta por N segundos e sai), `--lista ARQUIVO`, `--sem-cor`.

## O que o programa grava

Cada sessão cria dois arquivos na pasta de logs, com data no nome:

- `j12_AAAA-MM-DD_HHMMSS.log`: texto, uma linha por linha recebida, com data, hora e milissegundos. Tipos: `RX` (do scanner), `TX` (enviado), `NOTA` (sua anotação), `INFO`, `AVISO`.
- `j12_AAAA-MM-DD_HHMMSS.bin`: os bytes crus, exatamente como chegaram. Serve para reanalisar se a taxa estiver errada.

Linhas importantes ganham `!! [rótulo]` no log e cor na tela:

| Rótulo | Procura |
|---|---|
| ERROR | `ERROR` |
| INIT FALHOU | `ini system failed to initialize` |
| CBs found / CBs missing | placas de câmera achadas / faltando |
| 1394 chip | `1394 chip` (chip FireWire achado) |
| sci init | `sci initializing` |
| pfi1 bus reset | `pfi1 bus reset` |
| REBOOT, DESPEJO CPU, IM board NOT | extras: reinício, despejo de registradores, placa de interface ausente |

No fim sai um resumo com a contagem de cada destaque.

## Por que a lista branca é tão curta

Critério: só entra o comando cujo tratador foi lido e só imprime. Na dúvida, fica de fora. A fonte de cada item está no próprio `comandos_seguros.txt`. Ficaram de fora, por exemplo, os que leem portas de hardware (`show jam`, `pcd status`), os que mexem em tabelas de RAM (`cam param`, `adjmethod`) e os de endereço livre (`in reg`, `mr`).

Achados do firmware usados nas travas (FATO, leitura do código, 05/dez/2026):

- O leitor de linha (HEX 0x21638) fecha a linha com CR (0x0D) e ecoa cada caractere.
- Uma linha só vira comando se começar com letra. Um **dígito** no começo abre um menu oculto de testes ("Run test: "), com itens como Motor UP/DOWN, load FPGAs, FRAM e CALIBRATE ATAC GUIDE (tabela VA 0x4CE314). `+` ou Enter rodam o teste escolhido. Por isso o programa recusa linhas vazias e linhas que não começam com letra.
- O byte 0xBD recebido dispara um despejo de registradores ("Current CS:EIP:", HEX 0x20517). O programa só envia ASCII imprimível.
- O despachante (HEX 0x4F80C) casa pelo prefixo: `erase profiles xyz` roda `erase profiles`. A trava de comandos proibidos usa a mesma regra.
- `hello` não é easter egg: imprime "Hello! My vocabulary is:" e a lista de comandos (HEX 0x4F6DC). Isso corrige `analysis/pt-BR-raw/console.md`.

## Ponte com ESP32

Se não houver adaptador USB-RS232, use `esp32_j12_bridge.ino` com um **módulo MAX3232 alimentado em 3,3 V**. A ligação está nos comentários do arquivo. Pontos principais:

- O MAX3232 funciona de 3 V a 5,5 V e a saída lógica do receptor não passa de VCC + 0,3 V ([datasheet TI](https://www.ti.com/lit/ds/symlink/max3232.pdf)). Em 3,3 V, ela é segura para o ESP32. Em 5 V, não.
- O UART2 roda a 111607; o lado USB, a 115200. No PC: `python3 j12_console.py <porta do ESP32>`.
- Uma chave entre GPIO33 e GND libera o envio para o scanner. Chave aberta = só escuta, na própria ponte.
- O esboço foi conferido só quanto à sintaxe C++ (com cabeçalhos falsos). **Não foi compilado** com o núcleo ESP32 nem testado em placa.

## Limites

- O programa não sabe qual pino do J12 é qual. Isso se mede (veja o procedimento).
- "Só leitura" quer dizer: o tratador do comando não escreve em memória nem em porta. As funções chamadas mais fundo não foram todas rastreadas.
- Em 7/dez o console aceitou comandos com o scanner em erro/NOT_READY. Isso foi observado naquela configuração; não garante resposta em qualquer falha de inicialização.

---

## English summary

`j12_console.py` is a cross-platform pyserial console for the HP 815mfp / Contex GB67M service port on J12. It logs every received line with a timestamp (plus a raw `.bin`), highlights key boot lines, and defaults to listen-only. Interactive mode sends only exact commands from a read-only whitelist (`comandos_seguros.txt`, each sourced); anything else is refused unless `--permitir-escrita` is given and the command is retyped (known write/erase/calibrate commands also need "BACKUP DUPLO FEITO"). Use `--baud 111607` with FTDI adapters (the board's real rate). Never connect logic-level pins to J12 (−5.6 V there): use real RS-232 or a MAX3232 module at 3.3 V; `esp32_j12_bridge.ino` is an untested sketch for that.
