# 58 – O que o firmware faz sem a placa de interface (IMDB01)

Base: firmware 6G_1094 (análise estática, nada executado no scanner) e relatórios 03, 06 e 14 do repositório. Endereços "HEX" = endereço no mapa do arquivo (offset = HEX − 0x20000).

## Resumo

1. Sem a IMDB, o firmware **não trava no barramento**: os acessos à placa usam "ready interno" e terminam sozinhos. O console deve funcionar.
2. A falta da placa **não** dá erro na checagem do modelo (`mml`). Ela só imprime "IM board NOT present" (ou "NOT known").
3. **Achado novo:** quando o ID da placa não é reconhecido, o `sci` cai num caso padrão e cria **drivers SCSI nos dois slots** (como numa placa SCSI antiga). O autoteste desses chips SCSI, que não existem, deve gerar **ERROR 60-29 e 60-32** (ou 60-30 e 60-33).
4. Com erro ativo, a inicialização para no laço "ini system failed to initialize" (relatório 06). O scanner fica "meio ligado": painel e console vivos, sem papel, sem calibração e sem FireWire.
5. Conclusão: tirar a IMDB é **seguro** (com tudo desligado) e serve **para um único teste**: saber se a placa ou o cabo FireWire têm a ver com o defeito de partida. Para o Código 10 não ajuda.

## Achados

### 1. Os acessos à placa não travam a CPU
- **FATO** (`analysis/pt-BR-raw/portas.md` §1.2 e `links/01-cpu-pins-chip-selects.md` linha 38): CS0 (E/S 0x1000–0x17FF, placa IM) tem ADL = 0x0206 e CS3 (E/S 0x300–0x33F) tem ADL = 0x0202. Nos dois, o bit 7 (RDY, "exige READY# externo") está em 0. Então o ciclo termina pelos wait states internos, com ou sem placa.
- **DEDUÇÃO**: sem a placa, as leituras devolvem lixo do barramento flutuante (0xFF, 0x00 ou o último valor escrito), mas a CPU não congela.

### 2. Checagem do modelo (`mml`, HEX 0x378BF–0x37A9D)
- **FATO**: `mml` chama 0x5503C (lê o ID da placa e imprime a linha "IM board ..."). Depois procura a tabela de modelos (HEX 0xCAE38, entradas de 0x40 bytes). A primeira busca (0x378FE–0x37934), que dá "tudo certo", compara só tipo do cartão, valor do smart card, chave de ID e tipo da placa SU. **O ID da placa IM não entra.**
- **FATO**: o ID da IM só é usado se essa primeira busca falhar, para escolher qual erro mostrar: 88 (SU errada), novo download (chave), 149 (cartão errado), 83 "IMx, wrong board version installed" (tipo certo, IM diferente) ou 147 (tipo desconhecido). Tabela de saltos em HEX 0x384E4.
- **FATO**: as duas entradas do "hp 815mfp" (tipo 0x1B) pedem IM = 0x402 (IMDB). Nenhuma entrada aceita IM = 0.
- **DEDUÇÃO**: com o cartão e a chave corretos, tirar a IMDB **não** gera o erro 83. O 83 só apareceria se houvesse outro problema junto.

### 3. `sci initializing` sem placa (HEX 0x54BBC)
- **FATO** (relatório 03 §2.1; HEX 0x54A1C, 0x550A5): se o teste do registrador REG00 (0x17FE) falhar, o ID vira 0 e o console mostra "IM board NOT present". Se o teste passar por acaso (barramento "segurando" o valor escrito), o ID lido é lixo e aparece "IM board NOT known (xxxxh)".
- **FATO, achado novo** (HEX 0x54D2F): ID 0 ou ID desconhecido caem no caso padrão. Ele chama 0x44748(0, −1) e cria objeto do **tipo 0 nos slots 0 e 1** (0x54D9C). O tipo 0 (construtor 0xAED1C, init 0xAED3C) cria um driver de chip SCSI com base de E/S 0x300 (slot 0) ou 0x320 (slot 1), dentro do CS3. Isso explica o "CS3 sem uso encontrado" do relatório 01: o endereço é calculado, não fixo.
- **FATO** (cadeia 0x54F1D → 0xAED3C → 0xAEF65 → 0xB4D7C → 0xB4E5C → 0xB99EC → 0xB62CC → 0xB64CC): a inicialização do driver SCSI roda **na hora**, durante o `sci`. Em 0xB64CC o firmware escreve 0xAA num registrador do chip, dá reset e espera ler 0. Se não ler 0, gera o erro 0x1D + 3×slot: **"ERROR 60-29: IMx, SCSI 0 reset error"** (slot 0) ou **"ERROR 60-32: IMx, SCSI 1 reset error"** (slot 1). Se passar, vem um teste de registradores (walking 1) que gera **60-30 / 60-33** (HEX 0xB65AA–0xB66B7). Teste de FIFO (60-31/60-34) em 0xB6AAC.
- **DEDUÇÃO**: sem chip nenhum, um desses testes falha quase com certeza. Esperado: dois erros IMx SCSI no boot. O erro 204 " (IM%c)" **não** deve aparecer, porque os objetos são criados.
- **FATO** (`erros.md`): esses erros têm a flag 1 (contam como erro de hardware), como o 60-85.

### 4. O que acontece depois
- **FATO** (relatório 06, HEX 0x430BF): com qualquer erro ativo e modo de teste normal, o firmware imprime "ini system failed to initialize", a lista de erros e as estatísticas, e entra num laço sem fim que pisca o bit 10 da porta 0x260. O fim normal (papel, ajuste das câmeras, aviso ao `pss`) não roda.
- **FATO** (relatório 06): `selftest noerr` pula esse laço, mas **grava** o modo de teste e reinicia. Não usar sem o backup duplo.
- **NÃO VERIFICADO**: se o driver SCSI destrava a interrupção do slot (vetores 0x0D/0x70). Se destravar e a linha ficar solta sem a placa, pode haver interrupções falsas. Só o console mostra.

### 5. O que deve aparecer no console J12 (DEDUÇÃO montada com o relatório 14)
"... Smart card scanner type: X" → "IM board NOT present" (1ª vez, em `mml`) → ... → "sci initializing..." → "IM board NOT present" (2ª vez) → mensagens do driver SCSI (ID do chip desconhecido) → "ERROR 60-29 ..." e "ERROR 60-32 ..." (ou 30/33) → "ini system failed to initialize" + lista de erros → laço. Nenhuma linha "1394 chip TSB43AA82 ... found" nem "pfi".

## O que isso muda para a CAMP

1. **Tirar a IMDB é seguro**, se feito com o scanner **desligado da tomada**, pulseira antiestática e sem forçar o J21 (manual §9.9: 3 parafusos, sai puxando; relatório 39). O firmware não trava e não grava nada por causa disso.
2. **Para que serve**: só para o defeito de partida. Roteiro barato, em ordem:
   - a) Antes de tudo, **só desligar o cabo FireWire** do PC e testar a partida algumas vezes. Custa zero e testa realimentação pelo cabo.
   - b) Depois, **sem a IMDB** (e sem o cabo J2 de 3,3 V dela, se ele sair junto), repetir 10 partidas com a fonte original.
   - Critério de "ligou": o console chega até "sci initializing" e mostra os erros 60-29/60-32 e "ini system failed to initialize". **Não** esperar o scanner ficar pronto: sem a placa ele nunca fica.
   - Se a partida ficar boa sem a IMDB: suspeitar da IMDB (carga ou pico no 3,3 V, que já mede 2,9 V) ou da realimentação pelo cabo. Se continuar ruim: a IMDB está inocente e o foco volta à fonte e ao reset da SUC (relatórios 23, 24, 48).
3. **Não serve** para o Código 10 (sem a placa não há FireWire) e não precisa de `selftest noerr`.
4. Ao montar de novo: conferir que o console volta a mostrar "IMDB board with IEEE1394 present" e "1394 chip TSB43AA82 (...) found" sem 60-85. Isso prova que o J21 voltou bem encaixado.
5. Achado lateral útil para os relatórios 05/42 (caminho SCSI): o firmware ainda tem o driver SCSI completo, com chips em 0x300 e 0x320 (CS3). Uma placa IMDA (ID que leva ao tipo 0) deve ser aceita pelo código.

## Fontes

- Firmware 6G_1094 (arquivo do fabricante, não publicado), desmontado nesta noite: HEX 0x378BF–0x37A9D e 0x384C8–0x384E4 (`mml`), 0xCAE38 (tabela de modelos), 0x54BBC–0x54F2F (`sci`), 0x5503C (ID da placa), 0xAED1C–0xAEF67 (objeto tipo 0), 0xB4D7C, 0xB99EC, 0xB62CC, 0xB64CC–0xB66B7 (autoteste SCSI). Textos dos erros 60-29/60-32 em `fw/out/fir_strings.txt`.
- `/home/claude/repo/analysis/links/03-firewire-imdb-sbp2.md` (§2.1), `06-falha-de-inicializacao.md`, `01-cpu-pins-chip-selects.md`; `/home/claude/repo/analysis/pt-BR-raw/portas.md`, `erros.md`.
- Relatórios desta pasta: 14 (sequência do console), 39 (como a placa sai), 06 (alimentação da IM).
