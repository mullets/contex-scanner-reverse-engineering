# 50 — Open.NEXT (Axotopia/contex_scanner_open): avaliação a fundo

Data: madrugada de 6/dez/2026. Só leitura. Li o código (clone local em /tmp, nada foi executado contra scanner), o README, o CHANGELOG, a página de issues e a ficha técnica oficial do HD Ultra.
Não repito o que os relatórios 04 e 17 já disseram (o que é o projeto, folha 6779G014, lote R170829, ideia de reaproveitar `ctx/proto/` no 815mfp).

## Resumo

1. O HD Ultra **i3650s tem Gigabit Ethernet de fábrica** (ficha oficial). Então o Open.NEXT pode, em tese, falar com o scanner da CAMP.
2. O teste **só de leitura existe de verdade**: `ctx discover` e `ctx info` mandam apenas TEST UNIT READY, INQUIRY e páginas VPD. Já uma digitalização **não é só leitura**: grava buffers na RAM do scanner, envia SEND, reserva a unidade e move o papel.
3. A trava de segurança é **mais estreita do que o README diz**: só bloqueia WRITE BUFFER perigoso. SEND (de qualquer tipo), SEND DIAGNOSTIC e MODE SELECT não passam pela trava. Hoje o programa não envia esses comandos perigosos, mas nada impede.
4. A geometria está **fixa para 42"** (13.640 px brutos, 12.600 px úteis), apesar de o README falar em leitura automática. Se o i3650s mandar outra largura, o processamento quebra. NÃO VERIFICADO.
5. O próprio Rafael abriu o issue #1 (6/nov) pedindo exportar calibração para o WIDEsystem e o fechou no dia seguinte como "not planned", **sem resposta do autor**. Não há sinal público de que o autor aceite colaboração, nem de que recuse.

## Achados

### A. O que o Open.NEXT faz hoje (versão 0.2.0, 5/nov/2026)

- **FATO.** Controla o HD Ultra pela rede: descoberta por UDP 58169, comandos por TCP 58170, imagem por UDP 58171. Recebe os dados **brutos de 16 bits** das 5 câmeras e faz tudo no PC: preto, branco por coluna, cor IT8, costura, correção de deriva térmica. Fonte: README, seções "Architecture" e "Reverse-Engineering Summary".
- **FATO.** Testado em **uma única máquina**, um i4250s com módulo de cor e 42" ativados. README, "Hardware Baseline".
- **FATO.** Extras: interface web, servidor MCP para agentes de IA, modo documento longo (até ~30 pés), nomeação automática por IA de visão (Ollama local), exportação TIFF 8/16 bits, JPG, PDF. README e CHANGELOG.
- **FATO.** Câmeras 4 e 5 do HD Ultra têm sensibilidade ao vermelho cerca de 2,6 vezes menor que as câmeras 1 a 3; o programa corrige isso por câmera no PC. README, "Camera Geometry & Colour".
- **DEDUÇÃO.** Isso conversa direto com o defeito que o Rafael descreveu no issue #1 (faixa amarela numa região de câmera, cor desigual): uma correção por câmera feita no PC pode resolver sem a folha oficial. Mas a imagem sai do Open.NEXT, não do WIDEsystem/Nextimage.
- **FATO.** Código feito com agentes de IA (DeepSeek/GLM no "DSH", Gemini). 14 commits, de 31/out a 5/nov/2026; nada depois. 254 testes automáticos, todos sem variedade de hardware. README "Credits" e `git log`.

### B. O i3650s da CAMP tem Ethernet?

- **FATO.** A ficha técnica oficial do HD Ultra marca "Gigabit Ethernet with xDTR2" como **incluído** no i3650s (e no i4250s, i3690s, i4290s). Também diz que o i3650s tem as mesmas 5 câmeras e o mesmo total de pixels do i4250s, e que é "upgradable" para 42". https://www.scantastik.com/hardware/contex-scanners/old-models/pdfs/ContexDatasheet_HD_ultra.pdf
- **FATO.** O guia da Contex manda ligar primeiro por USB e ativar o Gigabit depois, pelo WIDEsystem ("Refresh Scanner List"). https://contex.com/wp-content/uploads/2018/06/UG12198.pdf
- **NÃO VERIFICADO.** Se a porta de rede do scanner da CAMP já está ativa e qual IP ela tem. Dá para ver na aba "Network" do WIDEsystem.

### C. Riscos, lidos no código

1. **Trava de gravação na flash.** **FATO** (`ctx/proto/cdb.py`, função `assert_safe`): bloqueia WRITE BUFFER nos buffers 0xA0, 0xA1, 0xA3, 0xBF, bloqueia modos que "salvam", e só permite os buffers 0x48, 0xA2 e 0x95. Para SEND o código diz literalmente que não é verificado ("pass"). SEND DIAGNOSTIC (1Dh) e MODE SELECT (15h) não são checados.
   **FATO** (relatório 04, pelo ICD da Contex): SEND FDh salva ou zera calibração na FLASH; SEND 8Bh muda o IP; SEND DIAGNOSTIC 02h entra em modo de programação.
   **DEDUÇÃO.** No uso normal o programa não manda esses comandos (a sequência de digitalização usa só SEND 0x84). O risco aparece se alguém mexer no código ou usar a camada de baixo nível sem cuidado.
2. **Digitalizar não é só leitura.** **FATO** (`ctx/engine.py`, sequência de "arming", linhas ~380–420): WRITE BUFFER 0x48, 0xA2 e 5 vezes 0x95 (tabelas), SEND 0x84, RESERVE, OBJECT POSITION LOAD (move o papel), SET WINDOW, START. Os dados vêm de `ctx/data/oem_recipe.json`, capturado **do i4250s do autor**.
   **DEDUÇÃO.** No i3650s, tabelas de outro aparelho podem gerar imagem errada. O autor diz que esses buffers ficam na RAM; desligar e ligar o scanner deve limpar. NÃO VERIFICADO no i3650s.
3. **Geometria fixa.** **FATO** (`ctx/calibration.py`, linhas 62–63): `RAW_WIDTH_PX = 13_640` e `WINDOW_PX_300DPI = 12_600` são constantes. O README diz que o modelo é lido automaticamente pelas páginas VPD, mas o processamento de imagem não usa isso.
   **NÃO VERIFICADO.** Se o i3650s (limitado por licença a 36") manda a linha inteira de 42" ou uma linha menor. O `ctx info` mostra a largura máxima na página de capacidades.
4. **Papel.** **FATO** (README): em 2/nov/2026 o comando "unload" rasgou uma folha longa do autor; por isso o programa nunca move o papel sozinho. Nos testes, usar **papel de teste**, nunca prancha do acervo.
5. **Número de série.** **FATO**: a descoberta e a página VPD 0xC7 devolvem o número de série (o autor teve de apagá-lo de uma captura de tela, commit "Redact the scanner serial"). Apagar antes de compartilhar qualquer saída.
6. **Calibração sem a folha oficial.** **FATO** (`ctx/calibration.py`, ~linha 1424): o modo "white_flatfield" calcula branco e preto por coluna a partir de "uma digitalização de referência branca"; há também a auto-correção pelas margens brancas do papel. **NÃO VERIFICADO:** se aceita uma folha branca comum ou exige a geometria da folha 6779G014 (a função chama `sheet_geometry_for_dpi`). O IT8 completo precisa de alvo com tabela de referência.

### D. O autor aceitaria ajuda?

- **FATO.** Único issue do projeto: #1, aberto por "mullets" (Rafael/CAMP) em 6/nov/2026, pedindo exportar a calibração para um backup do WIDEsystem e oferecendo dumps, digitalizações e testes no i3650s. **Fechado pelo próprio autor do issue em 7/nov como "not planned", sem nenhum comentário do mantenedor.** https://github.com/Axotopia/contex_scanner_open/issues/1
- **FATO.** Não há arquivo CONTRIBUTING. Licença GPL-3.0 (pode copiar e modificar, desde que mantenha aberto). O autor se apresenta pela AxoWorks (artigo de 29/out/2026), que trata o projeto como estudo de caso de "tirar equipamento do lixo eletrônico". https://axoworks.com/articles/ai-and-the-ecology-of-e-waste
- **DEDUÇÃO.** O pedido do issue #1 (formato do WIDEsystem) era grande e fora do foco do projeto. Uma contribuição pequena e concreta tem mais chance: "rodei `ctx info` num i3650s, aqui está a saída (sem número de série)" e, se possível, uma captura de tráfego WIDEsystem↔i3650s. Isso é exatamente o que falta ao projeto (segundo modelo).

## O que isso muda para a CAMP

1. **Confirmar a rede** no WIDEsystem do PC do HD Ultra: aba Network, se o Gigabit está ativo e qual IP. Custo zero.
2. **Teste só de leitura** (meia hora, PC Linux qualquer ou um pendrive Ubuntu, cabo de rede direto PC↔scanner, WIDEsystem fechado):
   - `python3 -m ctx plan --dpi 300 --width-in 36` (não toca no scanner; só mostra a sequência).
   - `python3 -m ctx discover`
   - `python3 -m ctx info --ip <IP> --hex --json > i3650s-info.json`
   - Guardar o resultado. Ele responde: o protocolo é o mesmo? quantas câmeras? qual largura máxima?
   - **Não** rodar `ctx scan`, `ctx app` em modo "Live", nem botões de papel nesta etapa.
3. **Antes de qualquer digitalização com o Open.NEXT**, numa cópia local: ampliar a trava para recusar SEND com tipo diferente de 0x80/0x81/0x84, e recusar 1Dh e 15h. São poucas linhas em `assert_safe`. Depois, digitalizar só papel de teste, e desligar/ligar o scanner ao terminar.
4. **Se o `info` mostrar largura diferente de 42"**, o processamento precisa de ajuste (as constantes do item C3). Isso vira a contribuição natural ao projeto.
5. **Contato com o autor:** não reabrir o pedido do WIDEsystem. Abrir um issue novo, curto, com a saída do `info` (sem número de série) e a pergunta "o i3650s manda 13.640 px?". Não é para hoje: a regra da noite proíbe postar; fica como sugestão para o Rafael.
6. **Para o defeito da faixa amarela:** o Open.NEXT é um caminho de **teste paralelo**, não substituto do fluxo de produção. Se der certo, as imagens podem ir direto para o QNAP e entrar no CAMP Vision (DEDUÇÃO).
7. **Para o 815mfp:** nada novo além do relatório 04. O Open.NEXT é rede e 9ª geração; o 815mfp é FireWire e 6ª geração.

## Fontes

- Open.NEXT, código e README (lidos em 6/dez/2026, commit 9ecc5b4): https://github.com/Axotopia/contex_scanner_open — arquivos `ctx/proto/cdb.py`, `ctx/engine.py`, `ctx/session.py`, `ctx/calibration.py`, `ctx/cli.py`, `CHANGELOG.md`.
- Issue #1: https://github.com/Axotopia/contex_scanner_open/issues/1
- Ficha técnica oficial HD Ultra (i3650s/i4250s/i3690s/i4290s): https://www.scantastik.com/hardware/contex-scanners/old-models/pdfs/ContexDatasheet_HD_ultra.pdf
- Guia do usuário Contex (ativação do Gigabit): https://contex.com/wp-content/uploads/2018/06/UG12198.pdf
- AxoWorks, artigo do autor: https://axoworks.com/articles/ai-and-the-ecology-of-e-waste
- Relatórios locais 04-sem-windows.md e 17-folha-hd-ultra.md (comandos perigosos do ICD; folha e lote).
