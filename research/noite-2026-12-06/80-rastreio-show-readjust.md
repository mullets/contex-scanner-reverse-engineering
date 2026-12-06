# 80 - Rastreio completo de `show readjust`, `show lm` e `pcd status` (firmware 6G_1094)

Trabalho de 6/dez/2026. Só análise estática do arquivo local `/home/claude/fw/out/6G_1094.bin` (não publicar), com `tools/links/fwq.py`, `vt.py`, `ex_callers.py` e um rastreador recursivo descartável em `/tmp/t80/` (fora do repositório). Nada foi escrito no repositório. A lista branca NÃO foi editada.
Endereços "HEX" = offset no arquivo + 0x20000 (mesma convenção do relatório 56).

## Resumo

1. `show readjust`: **pode entrar na lista branca.** Rastreado até o fim: só lê memória e imprime. Nenhuma escrita, nenhuma porta fora do console, nenhuma chamada indireta.
2. `pcd status`: **pode entrar, com uma ressalva fraca.** Só lê memória e as portas 0x2F0/0x230/0x220. O próprio módulo de varredura lê essas portas em vários lugares, o que sugere leitura sem efeito.
3. `show lm`: **fica fora.** Escreve em portas de hardware (0x250 bits 7..5 = corrente do motor de passo; 0x8080 bit 11; linhas de dado e relógio do enlace da placa LM) e faz uma troca de 12 bits com a placa LM. Provavelmente inofensivo com o motor parado, mas não é "só leitura".
4. Base comum aceita em toda a lista branca (não conta como "mudar estado"): a saída do console (printf HEX 0x20F38 → anel de saída na RAM 0x23318 e ponteiros 0x33438..0x33440, portas do console 0xF8F8/0xF8FD).

---

## Achados

### Confirmação dos tratadores (FATO)

Tabela de comandos: o nome vem antes do ponteiro.

| Comando | Entrada na tabela (HEX) | Tratador (HEX) |
|---|---|---|
| `show readjust` | 0xCD4B0 | 0x4B32C |
| `pcd status` | 0xCDC90 | 0x4E2AC |
| `show lm` | 0xCDE1C | 0x4EBDC |

Os três começam com o mesmo laço de saída que os outros comandos (escreve um texto fixo nas portas do console 0xF8F8/0xF8FD). Isso é só saída pela serial do console. **FATO.**

### 1. `show readjust` (HEX 0x4B32C) - árvore completa

| Função (HEX) | O que faz | Escrita? | Rótulo |
|---|---|---|---|
| 0x4B32C | Imprime um de quatro títulos ("Readjust with median / average / external DAC's / UNKNOWN") conforme o método, depois chama 0xA699C | Só portas do console | FATO |
| 0x79EBC | `mov al,[0x5DCCC]; ret` (lê o método de reajuste) | Não | FATO |
| 0xA699C | 183 instruções. Laço sobre o número de câmeras `[0x49120]`; lê as tabelas 0x574E4.., 0x5982C.., 0x598F4.., 0x59AB8..; chama só printf (0x20F38) | Nenhuma escrita fora da pilha; sem `out`; sem chamada indireta | FATO |

- **FATO:** o rastreador não achou escrita em memória global, porta de E/S, flash/SafeRam, câmera ou serial de placa em nenhum ramo. Também não há escrita via `ebp` (que 0xA699C usa como registrador comum).
- **NÃO VERIFICADO:** comportamento no aparelho. Se não houver câmeras contadas, imprime só o título (DEDUÇÃO).
- **Veredito: pode entrar na lista branca.**

### 2. `pcd status` (HEX 0x4E2AC) - árvore completa

| Função (HEX) | O que faz | Escrita? | Rótulo |
|---|---|---|---|
| 0x4E2AC | Chama 0x7570C; lê as portas 0x2F0, 0x230, 0x2F0, 0x220 (`in` em 0x4E2F6, 0x4E2FF, 0x4E315, 0x4E31D) e a palavra de RAM `[0x4CC84]`; imprime "Buffer0=%d / Buffer1=%d" | Não (só `in`) | FATO |
| 0x7570C | 192 instruções. Lê ~30 variáveis do módulo de varredura (0x53810.., 0x54100.., 0x5DCA0.., 0x5ED00..) e imprime "Scan process mode: %02Xh (%s)", "Buffer status:" etc. | Nenhuma escrita global; sem `out`; sem chamada indireta | FATO |
| 0x769DC, 0x769EC, 0x76A2C, 0x76A3C, 0x76A4C, 0x76B9C | Cada uma é `mov eax,[0x572xx]; ret` (leitura simples) | Não | FATO |

- **FATO:** as mesmas portas 0x220/0x230/0x2F0 são lidas pelo módulo de varredura em operação normal (HEX 0x76B27..0x76DE8) e por 0x66353..0x67DB6. 0x2F0 também é lida na inicialização (0x373F1).
- **DEDUÇÃO:** como o firmware lê esses contadores várias vezes durante a varredura, a leitura não deve zerar nada. Mas a lógica da CPLD não é visível no firmware: **NÃO VERIFICADO** que a leitura não tenha efeito.
- **Ressalva pequena (FATO):** em 0x7577C o texto do modo é pego de uma tabela de 13 nomes na pilha usando `[0x54188]` sem checar limite. Se o valor passar de 12, sai lixo no "%s". Só leitura; DEDUÇÃO: o valor sempre está entre 0 e 12.
- **Veredito: pode entrar na lista branca**, com a nota "lê portas de contador 0x220/0x230/0x2F0; leitura também feita pelo próprio módulo de varredura". Rodar com o scanner parado.

### 3. `show lm` (HEX 0x4EBDC) - árvore completa

Cadeia: 0x4EBDC → 0x44588(argumento 0) → 0x44508 (porteiro) → chamada indireta `call [edx]` em 0x445D6 = método +0 do objeto LM → 0x5D5AC → 0x5299C (troca serial de 12 bits).

**Chamada indireta resolvida (FATO):** o ponteiro do objeto fica em `[0x4CC8C]`, criado por `initLmBoard` (HEX 0x44348). Letra 'G' do bloco de parâmetros → vtable HEX 0xCC584; 'F' → vtable HEX 0xCC57C. Nas duas o método +0 é **HEX 0x5D5AC**.

| Função (HEX) | O que faz | Escrita / E/S | Rótulo |
|---|---|---|---|
| 0x44508 | Porteiro: só segue se `[0x486C7]` bit 1 (placa LM presente), objeto existe, motor parado (`[0x4F8BC]`=0) e o modo do scanner `[0x482C0]` não está em {2,3,4,5,9,10,13,14,15,16} e `[0x47A60]`≠4 | Não | FATO |
| 0x44588 | Imprime textos de trace; chama o método +0. Se o objeto for nulo, zera as variáveis de saída (na pilha de quem chamou) | Só pilha do chamador | FATO |
| 0x5D5AC | Recusa se a comunicação estiver desligada (`[obj+0x1C]`) ou o motor andando. Marca "ocupado" (`[obj+0x20]`=1, volta a 0 no fim). **Escreve porta 0x250: `or al,0xE0`** (0x5D625). **Escreve porta 0x8080: liga bit 11** (0x5D633), troca 12 bits, **desliga bit 11** (0x5D655) | **SIM: portas de hardware** | FATO |
| 0x5299C + 0x52A7C, 0x52AAC, 0x52AFC, 0x52B4C, 0x52B9C, 0x52BEC | Enlace de 3 fios bit a bit: dado de saída 0x2C0 bit 5, relógio 0x8080 bit 12, leitura 0x280 bit 12. Manda 12 bits **zero** e lê 12 bits. Termina com relógio e dado em 0 | **SIM: portas 0x2C0 e 0x8080** (`out` em 0x52AD1/0x52AF2, 0x52B1F/0x52B3E, 0x52B70/0x52B90, 0x52BBE/0x52BDC) | FATO |
| 0x3DD58 | Lê a letra do tipo da placa LM no bloco de parâmetros | Não | FATO |

Fatos que reduzem o risco:
- **FATO:** 0x5299C tem um só chamador (0x5D643), sempre com dados de saída zero. O firmware nunca usa esse enlace para mandar comando à placa LM. O controle de ventilador é pela porta 0x250 bits 4..3, não pelo enlace.
- **FATO:** a mesma consulta roda na partida (0x42F8E), no teste 40 (0x5FB3D) e em 0x570AE (rotina não identificada, perto do texto "Lifetest").
- **FATO:** a partida do motor (0x59A84) marca `[0x4F8BC]`=1 e espera a flag "ocupado" da placa LM (0x444D8) por até 100 voltas. E 0x5D5AC marca "ocupado" antes de olhar o motor. Há trava mútua com o motor.
- **FATO (relatório `analysis/links/02-fpga-registers-peripherals.en.md`, seção 2.2):** 0x250 bits 7..5 = código de corrente do motor de passo; 0xE0 também é escrito na parada do motor (HEX 0x5998A, 0x59E51).
- **DEDUÇÃO:** com o motor parado, os bits 7..5 já devem estar em 111, então o `or 0xE0` não muda nada. Exceção possível: logo depois da inicialização do motor (0x59B71 zera esses bits) e antes da primeira parada.
- **NÃO VERIFICADO:** se a leitura do "Status" zera algum alarme travado dentro da placa LM. A lógica da placa LM não está no firmware.

- **Veredito: fica fora da lista branca.** Motivo: escreve em portas de hardware ligadas ao motor de passo e faz troca serial com outra placa. Para a CAMP o ganho é pequeno: a mesma linha "LM board ..." pode sair na partida (o 0x5D5AC imprime "LM%C board: Version=..., Revision=..., Status=..." quando o nível de trace é ≥ 2) e fica no anel de `show trace`.

### Base comum (printf), para referência

- **FATO:** printf (0x20F38) formata o texto (rotinas da biblioteca C em 0xBE280.., que têm chamadas indiretas e mexem no `errno` em 0x61140), grava no anel de saída 0x23318 e nos ponteiros 0x33438/0x3343C/0x33440, e manda pelas portas 0xF8F8/0xF8FD. Todos os 25 comandos da lista branca usam isso. Não foi tratado como "mudar estado".

---

## O que isso muda para a CAMP

1. **Lista branca (quando o Rafael decidir mexer no repositório):**
   - `show readjust` → descomentar. Nota: "FATO (relatório 80): árvore 0x4B32C → 0x79EBC, 0xA699C rastreada até o fim; só leitura e printf".
   - `pcd status` → pode descomentar. Nota: "lê portas de contador 0x220/0x230/0x2F0 (também lidas pelo módulo de varredura); rodar com o scanner parado".
   - `show lm` → manter comentado. Trocar a nota para: "escreve 0x250 bits 7..5 e 0x8080 bit 11 e faz troca de 12 bits pelo enlace 0x2C0/0x280/0x8080 (relatório 80)".
2. **Roteiro de bancada, fase B:** acrescentar `show readjust` no fim (útil para o erro de câmera: ganhos, offsets e DACs por câmera). `pcd status` só se houver suspeita no caminho de dados.
3. Para ver a placa LM sem `show lm`: procurar "LM board" no log da partida ou em `show trace`.

---

## Fontes

- Firmware local `/home/claude/fw/out/6G_1094.bin` (arquivo do fabricante, não publicar): tabela de comandos HEX 0xCD4B0, 0xCDC90, 0xCDE1C; funções citadas acima; vtables HEX 0xCC57C e 0xCC584; `initLmBoard` HEX 0x44348.
- `/home/claude/agents/noite/56-testes-so-leitura.md`: classificação anterior (este relatório completa a seção C).
- `/home/claude/repo/analysis/links/02-fpga-registers-peripherals.en.md`, seções 2.2, 2.8 e tabela da porta 0x8080: significado dos bits de 0x250, 0x8080 e das portas de contador.
- `/home/claude/repo/tools/console/comandos_seguros.txt`: lista branca atual (não editada).
