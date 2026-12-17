# 04 – O que os contatos disseram sobre o G36

Resumo dos e-mails (texto próprio, não cópia). Endereços não vão para o git.

## Graham Healing — Reprotec (Reino Unido), conserta Contex desde 1995

**13/nov/2026** (de memória, em resposta sobre o 815mfp e o Hawk):
- O G36 substituiu o C36: mesmo corpo, mas outra placa de câmera, outra controladora e outra fonte.
- Controladora, placa da lâmpada e fonte ficam numa caixa de lata cortante com muitos parafusos.
- A fonte do G36 era **mais confiável** que a do C36, mas havia **um chicote que dava problema** (não lembrava se da fonte à placa principal ou à LMF). Lembra do **ventilador parado** quando isso acontecia.
- As **placas de câmera do G36 falhavam mais** que as do C36: um erro de câmera pode ser defeito real.
- Conselho: **resolver primeiro a partida**, conferir todos os cabos por queimado ou mau contato, medir com multímetro. Depois olhar as saídas da câmera com SCANtest e osciloscópio (placa de câmera ruim dá traço feio).
- Guarda muitas peças usadas e testadas.

**17/nov/2026**:
- O cabo que eles compravam e mantinham em estoque para os Hawk-Eye com problema é o **6833A106**, que liga a **LMF** à **placa de controle** e à **placa de interface**. **Tem um em estoque** e ofereceu.

**17/dez/2026**: avisamos que o 815mfp funcionou e que vamos focar no G36, começando pelo cabo dele.

## Henrik Rasmussen — ex-Contex/Global Scanning (35 anos)

**8 e 9/dez/2026** (dicas do pessoal dele):
- Windows suportado + WIDEsystem; alguns modelos antigos precisavam de um arquivo **.ini**.
- FireWire/SCSI exigentes com marca de placa; cabo de no máximo **1,8 m**.
- PC e scanner na **mesma tomada** (terra).
- Mandou o link da folha 42" HD Ultra na contexparts.com (é do HD Ultra, não do G36).

**17/dez/2026**: avisamos do 815mfp e pedimos lembranças de problemas de partida ou cabo no G36.

## Global Scanning (dona da Contex) — Mads Anders Bergmann, gerente de suporte global

**16/dez/2026** (via Lars Bo Hansen, ex-gerente de projetos da Contex):
- Atendimento ao usuário é pelos distribuidores; no Brasil é a **Scan Systems**.
- Não vendem peças fora de linha; modelos antigos não têm suporte.
- Datas: **Hawk-Eye vendido até 2008**; HP 815 parecido com o Contex HD 42, até ~2011; HD Ultra até 2017.
- Sugere comprar um scanner novo.
- Citou o artigo "Buying a Used Large Format Scanner? 11 Things to Check" (contex.com/insights/used-large-format-scanner).

**17/dez/2026**: avisamos, só para registro.

## Brian Miles — Global Scanning (EUA), 24/nov/2026

- Tinha oferecido uma folha de calibração usada (36") e depois voltou atrás por ordem de vendas. Não trata do G36.

## No Brasil

- **AKAD** (São Paulo, revenda Contex): autora do procedimento de calibração do G36. Candidata a ter folha, arquivo .it8 ou técnico.
- **Scan Systems**: distribuidora oficial Contex no Brasil.

## Relatos públicos de usuários (busca de 17/dez/2026)

- **Atualização 17/dez 00h31 (segunda busca, mais ampla, incluindo outras línguas e modelos irmãos):**
  - **G36 com defeito no eBay (Irlanda, item 351193183881)**: vendido "para peças"; o WIDEsystem mostrava **100-50053 "SUx, DB 0 data error"** (erro da placa controladora SUF); o vendedor disse que "talvez precise de placa nova". Único relato de usuário achado com o G36.
  - **Chameleon (mesma família)**, fixya: **100-40047 "CBx, Camera A"** (RAM de linha ímpar da câmera); sem solução útil no tópico.
  - **HD3630 (usa a mesma placa de câmera CBMA)**, manual do usuário: "Correction of Camera X failed" costuma vir de vidro ou fundo branco sujo; Wait + Diagnostic piscando = limpar e rodar o Scanner Maintenance.
  - Guia de serviço do HD Ultra: 100-40035 "Camera A not found" → componentes prováveis CBx, SUx, cabo; antes de trocar placa, apagar o bloco de parâmetros e calibrar.
  - **Erros mais comuns na família (G36, G600, HD, 815mfp)**: perfil de luz/correção da câmera (30-140/30-240, sujeira, lâmpada, posição), placa da câmera (40-xxx), controladora (50-xxx), instalação ("Unknown device found" por ligar antes de instalar o WIDEsystem), FireWire Código 10, e fonte/partida (o nosso caso, e o do 815mfp).
- Buscas por "Hawk-Eye G36", "HawkEye", "Nova 36e", "HC68A", "Camera A not found", "40-76/40076", "FPGA CB done error", no Copytechnet e em fóruns gerais: **nenhum relato público de usuário** com defeito no G36. O mesmo resultado da busca de 6/dez.
- O que existe publicamente: o guia técnico (que lista 40-76 e 40-35 como "erros da placa CBx", ordem de suspeita CBx → SUx → cabos), análises de lançamento (Cadalyst testou o G36 junto do Chameleon G600; preço de lançamento US$ 10.890 com WIDEimageNET) e lojas de peças.
- **Os únicos relatos de campo são os do Graham** (Reprotec), acima: chicote problemático, ventilador parado, placas de câmera do G36 falhando mais que as do C36.
- O guia de serviço do HD Ultra (pdfcoffee) também lista 100-40035 com "componentes prováveis: CBx; SUx; cabo".
