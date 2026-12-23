# Scanners de grande formato Contex / HP: engenharia reversa e notas de reparo

> **Antes de trocar placas ou firmware:** o boot pode restaurar parâmetros automaticamente por incompatibilidade de formato do PMB ou mudança de ID do painel. Preservar calibração e usar o painel original; não basta evitar comandos de escrita.

Notas abertas, medições e ferramentas do reparo e da engenharia reversa de scanners de grande formato fabricados pela Contex, começando pelo **scanner HP Designjet 815mfp** (família Contex Cougar/Chameleon, placas `SUCF00`/`SUCF01`; análise inicial do pacote `6G_1094`, Executable `1335` observado no console em 7/dez).

English version: [README.en.md](README.en.md)

## HD Ultra i3650s · Full Calibration R07

[Prova A4](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Prova_Grafica_A4_R07.pdf?raw=true) · [Folha inteira](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Full_Calibration_R07.pdf?raw=true) · [Bobina de 24″](models/hd-ultra-i3650s/R07/folhas/CAMP_HD_Ultra_Plotter_24_R07.pdf?raw=true) · [Papel, impressão e controle](models/hd-ultra-i3650s/R07/IMPRESSAO.md)

A R07 amplia a moldura da carta IT8 para 0,75 mm e mantém o formato de 1.105 × 593 mm. A emulação do WIDEsystem concluiu o ajuste e a verificação de cor em 40 de 45 cenários. A validação física continua pendente. Comece pela prova A4 em escala de 100%.

[Relatório](models/hd-ultra-i3650s/R07/CAMP_HD_Ultra_Validacao_R07.pdf?raw=true) · [Código e ensaios](models/hd-ultra-i3650s/R07/) · [Pacote R07](models/hd-ultra-i3650s/pacotes/CAMP_HD_Ultra_Validacao_R07.zip?raw=true) · [Histórico das revisões](models/hd-ultra-i3650s/) · [Ensaios R04B](models/hd-ultra-i3650s/R04/estresse/)

## HP 815mfp · Folhas para impressão e manual técnico

[Abrir o kit completo](HP-815mfp/) · [Português](HP-815mfp/pt-BR/) · [English](HP-815mfp/en/)

| Português / PDF | English / PDF | Impressão |
|---|---|---|
| [**M03 · Manual técnico**](HP-815mfp/pt-BR/815-M03_Manual_A4.pdf?raw=true) | [**M03 · Technical manual**](HP-815mfp/en/815-M03_Manual_A4_EN.pdf?raw=true) | A4 · 9 páginas |
| [01 · R03 · Ajuste óptico](HP-815mfp/pt-BR/815-01-R03.pdf?raw=true) | [01 · R03 · Optical adjustment](HP-815mfp/en/815-01-R03_EN.pdf?raw=true) | 1100 × 120 mm |
| [02 · R01 · Foco fino](HP-815mfp/pt-BR/815-02-R01.pdf?raw=true) | [02 · R01 · Fine focus](HP-815mfp/en/815-02-R01_EN.pdf?raw=true) | 1066,8 × 240 mm |
| [03 · R24 · Alinhamento e cor](HP-815mfp/pt-BR/815-03-R24.pdf?raw=true) | [03 · R24 · Alignment and color](HP-815mfp/en/815-03-R24_EN.pdf?raw=true) | 1066,8 × 600 mm · 42″ |

**Imprima as três folhas em escala de 100%.** A R24 de 42″ é a prova selecionada. A R25 serve apenas para comparação. Monte a R03 no suporte. Nunca a introduza solta. Os testes foram simulados e as cores impressas ainda precisam de medição.

## Por que isto existe

Estes scanners têm 20 anos, o fabricante não tem caminho prático de suporte e quem os possui (aqui: uma instituição sem fins lucrativos de acervos de arquitetura, em São Paulo) não consegue comprar placa de reposição nem manual de serviço com esquemas. Quando um quebra, ou vai para o lixo, ou alguém aprende como ele funciona. Este repositório é a opção "aprender como funciona", escrita para o próximo dono não começar do zero.

Situação de suporte, família de modelos e anos de fabricação estão em [docs/pt-BR/modelos-e-suporte.md](docs/pt-BR/modelos-e-suporte.md). Parte é documentada pelo fabricante, parte é relato do dono e não foi verificada de forma independente; cada afirmação tem um rótulo.

## Como ler

| Rótulo | Significado |
|---|---|
| **FATO** | Lido em foto, no manual ou no código do firmware, com fonte ou endereço |
| **MEDIDO** | Leitura de multímetro ou osciloscópio na máquina real, com data |
| **RELATO** | Dito pelo dono ou por terceiro; não conferido |
| **DEDUÇÃO** | Inferência. Marcada para ninguém construir em cima por engano |
| **NÃO VERIFICADO** | Procuramos e não confirmamos |

## Comece aqui

| Arquivo | Para quê |
|---|---|
| [docs/pt-BR/estado-atual.md](docs/pt-BR/estado-atual.md) | Onde o reparo parou: configuração montada, falhas, descobertas e próximos três testes |
| [hardware/inventario-placas.md](hardware/inventario-placas.md) | Cada placa e computador, com versões, onde está e histórico de testes |
| [docs/pt-BR/hipoteses.md](docs/pt-BR/hipoteses.md) | Hipóteses do FireWire e da câmera A, com evidência a favor, contra e teste que distingue |
| [experiments/2026-12-07/README.md](experiments/2026-12-07/README.md) | Índice dos ensaios de 7/dez, um por linha, com link para o log |

## Conteúdo

| Caminho | O que tem |
|---|---|
| [docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md](docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md) | Revisão atual: documentação TI, fonte, reset, limites do DSO152 e testes A–B–A; ainda não executados |
| [docs/pt-BR/modelos-e-suporte.md](docs/pt-BR/modelos-e-suporte.md) | Família, modelos parecidos, anos, suporte |
| [docs/pt-BR/hp815mfp-achados.md](docs/pt-BR/hp815mfp-achados.md) | O que sabemos do 815mfp: hardware, fonte, LEDs, FireWire, console serial, firmware |
| [docs/pt-BR/hp815mfp-registro-de-testes.md](docs/pt-BR/hp815mfp-registro-de-testes.md) | Tudo que foi testado, com resultados |
| [docs/pt-BR/hp815mfp-roteiro-de-bancada.md](docs/pt-BR/hp815mfp-roteiro-de-bancada.md) | Passo a passo de bancada (osciloscópio, FireWire no macOS e Linux) |
| [docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md](docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md) | Atualização de 5/dez: etiqueta, nomes dos LEDs, chave de configuração, ligação firmware ↔ componentes |
| [docs/pt-BR/solucao-barata-fonte.md](docs/pt-BR/solucao-barata-fonte.md) | Proposta não validada, com proteção em revisão (~R$ 120 antes da revisão): ATX só no 12 V + módulos redutores ajustáveis para 5,3 V e 3,3 V, com fusível e TVS |
| [docs/pt-BR/equivalentes-e-erros.md](docs/pt-BR/equivalentes-e-erros.md) | Parentes do scanner (família Tx com FireWire; o Cougar 36 não é equivalente) e tudo que se sabe sobre os dois erros: fonte e FireWire Código 10 |
| [research/equivalentes-erros/](research/equivalentes-erros/README.md) | Busca em dez idiomas sobre os dois erros: síntese e plano de bancada |
| [research/j12-console/](research/j12-console/README.md) | Console serial pelo J12: ligação, adaptador, comandos seguros e programa de log |
| [research/projetos-abertos/hackaday.md](research/projetos-abertos/hackaday.md) | Projetos parecidos no hackaday.io: FireWire no Raspberry Pi, placas com fontes Mean Well |
| [research/projetos-abertos/catalogo.md](research/projetos-abertos/catalogo.md) | Catálogo de 43 ferramentas, conectores (Flux MCP, KiCad, SPICE) e projetos de referência |
| [research/foruns](research/foruns/README.md) | Pesquisa em fóruns (Copytechnet, Elforum, Elektroda): casos parecidos, fonte recondicionada LPS, Hawk = HC68A |
| [docs/pt-BR/sem-firewire.md](docs/pt-BR/sem-firewire.md) | Como tirar a FireWire do caminho: posições SCSI vazias na IMDB01, estação dedicada, peças na LPS |
| [docs/pt-BR/kit-xp-imac.md](docs/pt-BR/kit-xp-imac.md) | Windows XP no iMac (Boot Camp): WIDEsystem 3.9.1, driver "Contex A/S – HP Scanner (1394)", links e o que não fazer |
| [docs/pt-BR/compras-domingo.md](docs/pt-BR/compras-domingo.md) | Compras: cabo FTDI para o J12, DB9 com borne |
| [docs/pt-BR/perguntas-em-aberto.md](docs/pt-BR/perguntas-em-aberto.md) | O que ainda não sabemos |
| [design/psu-v2/](design/psu-v2/) | Estudo de uma fonte nova (fonte certificada de 24 V + placa própria), pausado até os testes baratos |
| [research/psu/](research/psu/) | Pesquisa sobre a fonte PPQ-1003D: folhas de dados, relatos de reparo, plano de teste, compra no Brasil |
| [models/](models/) | Uma pasta por modelo que possuímos; o 815mfp é o primeiro |
| [hardware/maps/](hardware/maps/) | Fotos anotadas: pontos de teste, conectores, pinos da CPU |
| [tools/](tools/) | Scripts de análise de firmware, leitor de FPGA, monitor de trilhos com ESP32, gerador de mapas |
| [analysis/pt-BR-raw/](analysis/pt-BR-raw/) | Notas detalhadas do firmware (tabela de erros, comandos, mapa de E/S, módulos, componentes). **Só em português por enquanto** |
| [checksums/](checksums/) | SHA-256 dos arquivos proprietários usados, para reproduzir sem redistribuí-los |
| [backups/](backups/) | Onde ficam os backups de parâmetros do scanner (privados) |

## O que de propósito não está aqui

Imagens de firmware, instaladores do fabricante, arquivos de FPGA, PDFs de manual de serviço e qualquer coisa extraída deles são **protegidos por direitos autorais** e não são redistribuídos. `checksums/SHA256SUMS-proprietary.txt` lista exatamente os arquivos usados. Backups de parâmetros (`backup.pmb` etc.) trazem número de série e calibração de fábrica de uma máquina específica e ficam fora do git por padrão. Veja [NOTICE.md](NOTICE.md).

## Segurança

A fonte tem primário de ~400 V. Meça só o secundário e, se precisar tocar no primário, só com transformador de isolamento. Não rode comandos de escrita, apagar ou calibrar enquanto a causa da falha for desconhecida: alguns apagam dados de fábrica que não se recriam.

## Situação

Em andamento. **Código 10 resolvido no Windows XP (15/dez/2026):** o scanner não responde a S400 e o `SidSpeed` da Microsoft só valia para 1394b; com 4 bytes alterados numa cópia do `ohci1394.sys` o XP passa a S100 e comunica. Como chegamos lá: [docs/pt-BR/firewire-codigo-10-como-resolvemos.md](docs/pt-BR/firewire-codigo-10-como-resolvemos.md); correção: [tools/xp-ohci1394-s100](tools/xp-ohci1394-s100/). Seguem em aberto o erro de stitching (pouca luz nas câmeras) e a fonte PPQ-1003D, que vai ser substituída ([fonte nova](docs/pt-BR/fonte-nova-12v-250w.md)).

## Contribuir

Se você tem um Cougar, Chameleon, Hawk-Eye ou HD Ultra, fotos das placas, versões de firmware (`hello`, `show status` no console serial) e medições ajudam muito. Abra uma issue e diga o que mediu e o que foi palpite.

## Licença

Código: MIT ([LICENSE-CODE](LICENSE-CODE)). Textos, tabelas e imagens anotadas: CC BY 4.0 ([LICENSE-DOCS](LICENSE-DOCS)). O dono pode mudar isso antes de publicar.

HP, Designjet, Contex e outros nomes são marcas de seus donos. Este projeto não é afiliado a eles nem endossado por eles.
