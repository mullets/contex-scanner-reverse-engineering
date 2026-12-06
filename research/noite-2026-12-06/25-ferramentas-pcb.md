# 25 — Ferramentas grátis ou baratas para desenhar e revisar placas com IA (no lugar do Flux)

Pesquisa feita em 5–6/dez/2026. Só leitura. Datas de commit e número de estrelas lidos no GitHub nesse dia.

## Resumo

- Dá para trocar o Flux por um conjunto de custo zero: **KiCad 10 + Claude (já pago) + um servidor MCP para KiCad + ngspice + Freerouting**. Tudo roda no Mac mini M4.
- O servidor MCP mais maduro é o **mixelpixx/KiCAD-MCP-Server** (3,8 mil estrelas, versão de 3/dez). Para só **revisar**, o **Seeed-Studio/kicad-mcp-server** é mais simples. O **fsbondtec/kicad-mcp** hoje só instala no Windows.
- Para simulação no Mac: **ltspice-mcp (Cognitohazard) com ngspice**. O LTspice no Mac está numa versão sem o servidor MCP próprio.
- A checagem "pino × pad" que existe (KiCad, MCPs) confere **números**, não **função**. Erro de pinagem (ex.: G/D/S de MOSFET) só aparece comparando com o datasheet: **Traceformer** (1 revisão grátis por mês, até 200 peças) faz isso.
- Como a placa própria (psu-v2) está **pausada** e o caminho atual é a solução barata, a recomendação é **não assinar nada** agora.

## Achados

### Ponto de partida (FATO, arquivos do repositório)

- O Flux gastou 15,9 ACUs em pesquisa e planejamento e parou sem desenhar nada: 0 componentes, 0 redes (`/home/claude/repo/design/psu-v2/flux/README.md`).
- Já existe um esquema rascunho em KiCad gerado por script: 9 folhas, 199 peças, só símbolos oficiais (`design/psu-v2/kicad/README.md`). O ERC **não foi rodado**, porque o KiCad do ambiente de nuvem não tem ERC pela linha de comando. O próprio README pede para rodar no KiCad do Mac.
- Preço do Flux: ACU extra custa US$ 2 ([docs.flux.ai](https://docs.flux.ai/account/copilot-credits)). O plano Teams dá 100 ACUs por editor por mês ([anygen.io](https://www.anygen.io/showcase/fluxai-review/index.html), página de terceiros, ago/2026).

### Base: KiCad

| Item | FATO |
|---|---|
| Versão | 10.0.8 estável. Exige macOS 12 ou mais novo. Instalador universal (Intel e Apple Silicon) ([kicad.org/download/macos](https://www.kicad.org/download/macos/)) |
| Custo | Grátis, código aberto |
| Simulação embutida | O KiCad 10 vem com o ngspice (o build do 10.0.0 lista "ngspice: 42") ([fórum KiCad](https://forum.kicad.info/t/stable-release-10-0-0-available/67741)) |
| Pino × pad no esquema (ERC) | Avisa quando o footprint ligado ao símbolo não existe na biblioteca ("Footprint link issue") e quando ele não bate com os filtros do símbolo ([manual do esquema, KiCad 10](https://docs.kicad.org/10.0/en/eeschema/eeschema.html)) |
| Pino × pad na placa (DRC) | "Pad net doesn't match schematic" avisa quando um pad não tem pino correspondente, quando um pino não tem pad, ou quando a rede é diferente ([manual da placa, KiCad 10](https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html)) |

- **DEDUÇÃO:** essas checagens comparam **números** de pino e de pad. Um símbolo com pino 1 = Gate ligado a um footprint SOT-23 em que o pad 1 é Source passa limpo. É o erro mais comum e o mais caro.
- **NÃO VERIFICADO:** a documentação de código do KiCad cita checagens novas de "mapa pino-pad" (pad inexistente, dois pinos no mesmo pad) ([doxygen ERC_TESTER](https://docs.kicad.org/doxygen/classERC__TESTER.html)). Não consegui confirmar se já estão no 10.0.8 ou só na versão em desenvolvimento.

### Servidores MCP para KiCad

| | **mixelpixx/KiCAD-MCP-Server** | **Seeed-Studio/kicad-mcp-server** | **unmateria/MCP-Kicad** | **fsbondtec/kicad-mcp** |
|---|---|---|---|---|
| O que faz de verdade | Desenha e edita: projeto, esquema, posicionamento, roteamento, ERC/DRC, cria símbolo e footprint, chama o Freerouting, exporta Gerber | Analisa: lista peças e redes, rastreia ligação pino a pino, ERC/DRC via `kicad-cli`, conflitos de pino, estatísticas da placa. Edição só "experimental" | Gera esquema a partir de uma descrição em texto, confere a netlist, roda ERC; faz placa de 2 camadas com roteador próprio e DRC; exporta arquivos de fabricação | Analisa esquema, roda DRC, busca em datasheets, destaca caminhos, simula um trecho com ngspice. **Não edita** |
| Pino × pad | Não diz | Só via ERC/DRC do KiCad | **Sim, ao importar peça:** compara os pinos do símbolo com os pads do footprint e não instala se falhar | Só via DRC |
| Roda no Mac | Sim (script `setup-macos.sh`); suporte "testado pela comunidade" | Sim (instala no Python do KiCad no Mac) | Sim (binário pronto para Apple Silicon; sem assinatura, precisa liberar com `xattr`) | **Não hoje:** README pede Windows 10/11; instalador `.exe`. A descrição diz Mac, mas as instruções não |
| Instalação | KiCad + Node.js 18 + Python 3.11; `git clone`, `npm install`, `npm run build`, `setup-macos.sh --apply` | `pip install` dentro do Python do KiCad; registrar no Claude | Baixar `mcp-kicad.mcpb` e dar dois cliques (Claude Desktop) | Instalador Windows |
| Exige | KiCad 9 ou 10 | KiCad 8+ (9 ou 10 recomendado) | KiCad 10 | KiCad 9+ e ~3 GB de memória por instância |
| Custo / licença | Grátis, MIT | Grátis; README diz MIT, mas o GitHub não acha arquivo de licença | Grátis para uso **não comercial**, inclui entidades sem fins lucrativos (PolyForm Noncommercial) | Grátis, MIT |
| Maturidade | 3.807 estrelas, 504 forks, 1.532 commits, 101 contribuidores, 11 issues/PRs abertos, último push 6/dez/2026, versão 2.10.0 de 3/dez | 231 estrelas, 96 commits, 8 abertos, último commit 22/out/2026, sem versões publicadas | 4 estrelas, 76 commits, 2 contribuidores, 0 abertos, versão 0.2.8 de 11/nov/2026 | 3 estrelas, 251 commits, issues desligadas, versão 0.1.0 de 2/dez/2026 |
| Fonte | [GitHub](https://github.com/mixelpixx/KiCAD-MCP-Server), [guia de plataformas](https://github.com/mixelpixx/KiCAD-MCP-Server/blob/main/docs/PLATFORM_GUIDE.md) | [GitHub](https://github.com/Seeed-Studio/kicad-mcp-server) | [GitHub](https://github.com/unmateria/MCP-Kicad) | [GitHub](https://github.com/fsbondtec/kicad-mcp) |

Observações:
- **FATO:** o fsbondtec começou como cópia do **lamaalrajih/kicad-mcp** (540 estrelas), que está parado: último push em 17/out/2025, 24 issues/PRs abertos ([GitHub](https://github.com/lamaalrajih/kicad-mcp)). Não vale começar por ele.
- **FATO:** o Seeed avisa que editar esquema é experimental: fios podem não formar ligação elétrica e é preciso fechar e reabrir o KiCad. Ele recomenda desenhar no KiCad e usar o MCP para analisar.
- **FATO:** o unmateria avisa que só faz placas de 2 camadas (ou face simples) e que não serve para alta velocidade, RF ou **alta tensão**. Ele também diz que não confere as peças físicas.
- **FATO:** o mixelpixx aponta o **Konnect-EDA** (mesmo autor), plugin fechado com 228 ferramentas para KiCad 10. É grátis no beta e, depois da versão 1.0, grátis para pessoas físicas; empresas pagam. **NÃO VERIFICADO:** como uma associação sem fins lucrativos seria classificada.
- **DEDUÇÃO:** o mixelpixx usa a API Python antiga do KiCad (SWIG), com a API nova (IPC) ainda experimental. Pode quebrar numa versão futura do KiCad.

### Simulação

| | **ltspice-mcp (Cognitohazard)** | **spicelib-mcp** | **ngspice** (simulador) | **LTspice** (simulador) |
|---|---|---|---|---|
| O que faz | 8 ferramentas: roda circuito, varredura, cantos e Monte Carlo em segundo plano; mede margem de fase, degrau, tempos; edita `.asc`; compara esquema com netlist | 4 ferramentas: AC, transiente, ponto de operação, varredura. Camada fina sobre a biblioteca spicelib | Simulador livre; é o que o KiCad usa por dentro | Simulador grátis da Analog Devices |
| Mac | "Suporte a macOS experimental". Edição de `.asc` exige LTspice; com ngspice simula sem LTspice | Sim, com ngspice no PATH | `brew install ngspice` (versão 47, pacote pronto para Apple Silicon e Intel) | Mac: versão **26.0.2**; Windows: 26.1.1 |
| Instalação | `uv tool install ltspice-mcp` ou plugin do Claude Code | `uvx spicelib-mcp` | Homebrew | Instalador `.pkg` |
| Custo | Grátis, GPL-3.0 | Grátis, GPL-3.0 | Grátis | Grátis |
| Maturidade | 99 estrelas, 2.702 commits, 1 issue aberto, último push 1/dez/2026; o README avisa "trabalho em andamento, espere mudanças incompatíveis" | 8 estrelas, 12 commits, parado desde 21/abr/2026 | — | — |
| Fonte | [GitHub](https://github.com/cognitohazard/ltspice-mcp) | [GitHub](https://github.com/lucasgerads/spicelib-mcp) | [Homebrew](https://formulae.brew.sh/formula/ngspice) | [Analog Devices](https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html) |

- **FATO:** o LTspice 26.1 em diante traz um servidor MCP próprio, que controla a janela do LTspice; o ltspice-mcp diz que esse modo ("mesma janela") é do LTspice 26.1 **no Windows** ([USAGE.md](https://github.com/cognitohazard/ltspice-mcp/blob/master/docs/USAGE.md)).
- **DEDUÇÃO:** como o Mac está no 26.0.2, o servidor MCP do próprio LTspice não está disponível no Mac mini hoje. No Mac, o caminho é ngspice.
- **NÃO VERIFICADO:** um post no Reddit diz que o LTspice para Mac é binário só Intel (rodaria via Rosetta no M4).
- Existe também o **xuio/ltspice-mcp**, feito para macOS (22 estrelas, sem licença declarada, parado desde mai/2026) ([GitHub](https://github.com/xuio/ltspice-mcp)). Mais arriscado.
- **DEDUÇÃO, importante para a psu-v2:** os conversores escolhidos (LM3150, LMR33630, LM5060) são da TI; os modelos SPICE deles nem sempre rodam no ngspice. Antes de confiar na simulação, conferir se há modelo compatível. Laços de controle e partida de chaveadas são justamente onde a simulação mais ajuda e onde os modelos mais faltam.

### Autoroteador: Freerouting

- **FATO** ([GitHub](https://github.com/freerouting/freerouting)): roteia placas a partir de arquivo Specctra `.dsn` e devolve `.ses`; integra com KiCad. Instaladores para Windows, Linux e macOS; no Mac, abrir pelo Terminal (pelo Finder não funciona). Também roda como `.jar` com Java 25.
- **FATO:** tem servidor MCP próprio (`npx -y @freerouting/freerouting-mcp-server`), que usa a API pública online, ou modo local sem internet. A API pública está em beta e pede cadastro para uso completo.
- **FATO:** plugin novo para KiCad 10 (commit de out/2026, "IPC plugin").
- Maturidade: 2.325 estrelas, 4.049 commits, 55 issues/PRs abertos, versão 2.6.0 de 25/nov/2026. Grátis, GPL-3.0.
- **FATO:** o mantenedor avisou que agora dedica só ~4 horas por semana; dá prioridade a PRs e patrocinadores, não a suporte. Também há alerta de segurança do Java só para quem expõe a API em rede; uso local não é afetado.
- **DEDUÇÃO:** para uma fonte chaveada de 10 A, roteamento automático só serve para sinais lentos (comparadores, LEDs, trava). Os laços de potência (MOSFET, indutor, capacitores de entrada) precisam ser posicionados e roteados à mão, seguindo o datasheet.

### Verificação de símbolo × footprint (pino contra pad)

Resumo do que cada ferramenta confere de fato:

| Ferramenta | Confere número pino = pad? | Confere função do pino contra o datasheet? |
|---|---|---|
| KiCad ERC/DRC | Sim (DRC com paridade do esquema) | Não |
| unmateria/MCP-Kicad (ao importar peça) | Sim | Não ("não confere as peças na sua mão") |
| Seeed / mixelpixx / fsbondtec | Via ERC/DRC do KiCad | Não |
| Traceformer | — | Sim, com página do datasheet citada |

- **FATO:** o rascunho da psu-v2 usa só símbolos oficiais do KiCad, justamente "para não haver pinagem desenhada à mão" (`kicad/README.md`). Isso reduz o risco no símbolo, mas a ligação símbolo → footprint ainda precisa ser conferida peça a peça (pads expostos, MOSFETs, SCR TIC106, conectores ainda provisórios).

### Serviços de revisão

| Serviço | O que faz | Custo | Fonte |
|---|---|---|---|
| **Traceformer** | Revisão do esquema por IA contra os datasheets; cada achado cita a página; o que não tem prova vai para "Falta informação". Plugin para KiCad. Diz que não substitui ERC/DRC nem simulação | **Grátis: 1 revisão/mês, até 200 peças e 10 datasheets.** Starter US$ 20/mês | [traceformer.io](https://traceformer.io/) |
| Trace (buildwithtrace) | Editor grátis; revisão por IA de projetos KiCad importados | 7 dias de teste, depois US$ 29,99/mês | [protoflow.ai](https://www.protoflow.ai/compare/ai-schematic-review-tools) (terceiro, out/2026) |
| PCBWay | Visualizador online de projeto KiCad e Gerber antes de mandar fabricar | Grátis | [pcbway.com](https://www.pcbway.com/tool/ElectronicDesignViewer) |
| Revisão dentro do Claude | Nesta sessão existe a skill `partsplan:circuit-review`, que revisa esquema/placa com o datasheet e a página como prova | Sem custo extra além do Claude | lista de skills da sessão |

- **DEDUÇÃO:** o esquema da psu-v2 tem 199 peças, logo abaixo do limite de 200 do plano grátis do Traceformer. Mas o limite de 10 datasheets cobre só parte das peças: escolher os 10 CIs mais críticos.
- **NÃO VERIFICADO:** se os engenheiros da PCBWay revisam os arquivos de graça depois do pedido. Não achei página oficial que confirme.
- Outros nomes citados em listas (BV Circuits, Cherry Blossom, galvano.ai): não verifiquei preço nem o que fazem.

## O que isso muda para a CAMP

**Conjunto mínimo recomendado (custo R$ 0 além do Claude):**

1. **KiCad 10.0.8 no Mac mini M4.** Abrir `design/psu-v2/kicad/psu-v2.kicad_pro` e rodar o **ERC**, que ficou pendente. É a primeira revisão real do rascunho e não custa nada.
2. **Um único MCP para KiCad**, conforme o uso:
   - Só revisar o que já existe: **Seeed-Studio/kicad-mcp-server** (instalação curta, só lê e checa).
   - Quando for desenhar e rotear a placa com ajuda do Claude: **mixelpixx/KiCAD-MCP-Server**. É o mais ativo e já chama o Freerouting.
   - Não usar o fsbondtec no Mac por enquanto. Se quiser testá-lo, só no notebook HP com Windows.
3. **ngspice** (`brew install ngspice`) + **ltspice-mcp** (Cognitohazard), para simular blocos isolados: divisores, comparadores de sobretensão, trava, rampas. Laço dos conversores só com modelo SPICE confirmado.
4. **Freerouting**, apenas para sinais lentos; potência à mão.
5. **Antes de encomendar na PCBWay:** uma revisão grátis no **Traceformer** (os 10 CIs mais críticos) e a skill `partsplan:circuit-review` no Claude. Depois, conferir os Gerbers no visualizador da PCBWay.

**Ações concretas, em ordem:**
- Cancelar ou não renovar o Flux. Ele não entregou nada e cada ACU extra custa US$ 2.
- Não instalar nada disso antes de passar os portões 0–2 da fonte (medir correntes, testar carga mínima, testar fontes prontas). O README da psu-v2 diz que a placa própria está pausada e que o caminho atual é a solução barata (~R$ 120). Ferramenta de placa só faz sentido se o portão 2 mostrar que a placa é necessária.
- Se a placa voltar: rodar ERC → conferir à mão cada footprint de MOSFET, SCR, CI com pad exposto e conectores contra o datasheet → Traceformer → simulação dos comparadores → layout → DRC com paridade do esquema.

## Fontes

- Repositório local: `/home/claude/repo/design/psu-v2/README.md`, `flux/README.md`, `flux/03-executor-report.en.md`, `kicad/README.md`
- KiCad: https://www.kicad.org/download/macos/ · https://docs.kicad.org/10.0/en/eeschema/eeschema.html · https://docs.kicad.org/10.0/en/pcbnew/pcbnew.html · https://docs.kicad.org/doxygen/classERC__TESTER.html · https://forum.kicad.info/t/stable-release-10-0-0-available/67741
- MCP KiCad: https://github.com/mixelpixx/KiCAD-MCP-Server · https://github.com/mixelpixx/KiCAD-MCP-Server/blob/main/docs/PLATFORM_GUIDE.md · https://github.com/Seeed-Studio/kicad-mcp-server · https://github.com/unmateria/MCP-Kicad · https://github.com/fsbondtec/kicad-mcp · https://github.com/lamaalrajih/kicad-mcp
- Simulação: https://github.com/cognitohazard/ltspice-mcp · https://github.com/cognitohazard/ltspice-mcp/blob/master/docs/USAGE.md · https://github.com/lucasgerads/spicelib-mcp · https://github.com/nunobrum/spicelib · https://github.com/xuio/ltspice-mcp · https://formulae.brew.sh/formula/ngspice · https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html
- Roteamento: https://github.com/freerouting/freerouting
- Revisão: https://traceformer.io/ · https://www.protoflow.ai/compare/ai-schematic-review-tools · https://www.pcbway.com/tool/ElectronicDesignViewer
- Flux: https://docs.flux.ai/account/copilot-credits · https://www.anygen.io/showcase/fluxai-review/index.html
- Números de estrelas, issues e último push: API pública do GitHub, lida em 6/dez/2026.
