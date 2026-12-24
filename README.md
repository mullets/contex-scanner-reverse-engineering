# Scanners de grande formato Contex / HP — engenharia reversa, recuperação e calibração

Projeto independente da **CAMP — Casa da Arquitetura Moderna Paulista**, associação sem fins lucrativos dedicada à preservação, pesquisa e difusão dos acervos de arquitetura, em São Paulo, Brasil.

[English version](README.en.md) · [Continuidade do projeto](CONTINUIDADE.md) · [Instruções de trabalho](AGENTS.md)

## Objetivo

Recuperar três scanners de grande formato fundamentais à digitalização de desenhos, plantas e outros documentos de arquitetura. A indisponibilidade de peças, documentação de serviço e recursos de calibração para equipamentos antigos dificulta a manutenção. Em vez de descartar máquinas ainda recuperáveis, a CAMP investiga seu funcionamento, documenta os reparos e compartilha os resultados para que outros proprietários possam continuar o trabalho.

A engenharia reversa combina identificação de placas e conectores, medições elétricas e ópticas, análise de firmware e interfaces, reconstrução de alvos de calibração e ensaios reproduzíveis. O objetivo não é apenas fazer o scanner ligar: é restabelecer a comunicação, a estabilidade mecânica e elétrica e a qualidade geométrica e colorimétrica necessária à preservação digital.

O contexto de descontinuação, a disponibilidade de suporte e as famílias de equipamento estão documentados em [modelos e suporte](docs/pt-BR/modelos-e-suporte.md). Os relatos de proprietários e fabricantes são distinguidos das verificações independentes.

## Equipamentos

| Scanner | Índice do modelo | Hardware / software | Calibração e ensaios |
|---|---|---|---|
| **HP Designjet 815mfp** | [Documentação](models/hp-designjet-815mfp/) | **Funciona (18/dez/2026)**: FireWire em S100 no XP, fonte ATX, JETimage digitalizando. Pendentes: emenda e brilho entre câmeras, recalibração, montagem definitiva da fonte ([estado atual](docs/pt-BR/estado-atual.md)) | [Kit M03 / R03 / R01 / R24](HP-815mfp/); testes simulados, validação física das folhas pendente |
| **Contex Hawk-Eye G36** | [Documentação](models/hawkeye-g36/README.md) | USB reconhecida; erros de câmera 100-40076/40035 e partida difícil em diagnóstico. Em 23/dez o Scanner Maintenance reconheceu o scanner (aviso 55-105); fotos confirmam **uma** câmera (CBMB01) | [Calibração](models/hawkeye-g36/03-calibracao.md); [R08 — Teste 9](models/hawkeye-g36/calibracao/R08/) e [Full Calibration R09–R12 LAB](models/hawkeye-g36/calibracao/Full-Calibration/R12/), só ensaios digitais; validação física pendente |
| **Contex HD Ultra i3650s** | [Documentação](models/hd-ultra-i3650s/) | Pesquisa concentrada na geometria óptica e no ciclo de calibração | [Full Calibration R08](models/hd-ultra-i3650s/R08/); ensaios digitais disponíveis, validação física pendente |

Cada equipamento tem características próprias; placas, fontes, firmware e cartas não devem ser considerados intercambiáveis sem evidência. Os caminhos históricos continuam disponíveis. Consulte os índices e os registros de bancada antes de intervir.

> **Antes de trocar placas, firmware ou iniciar calibração:** preserve os parâmetros de fábrica e confirme uma forma de restauração. O boot pode redefinir parâmetros automaticamente por incompatibilidade de formato PMB ou mudança de ID do painel. Preserve o painel original; evitar comandos explícitos de escrita não é garantia de segurança.

## 1. HP Designjet 815mfp

[Índice do modelo](models/hp-designjet-815mfp/) · [Estado do reparo](docs/pt-BR/estado-atual.md) · [Registro de testes](docs/pt-BR/hp815mfp-registro-de-testes.md)

Scanner da família Contex Cougar/Chameleon Tx, etiqueta GB67M, duas câmeras, controladora SUCF01 e interface FireWire IMDB01 (TSB43AA82). As notas históricas também incluem a SUCF00. Firmware estudado: `6G_1094`; Executable `1335` observado no console em 7/dez. O Cougar 36 (GB67D) não é equivalente a esta unidade.

### Hardware

- [Achados técnicos](docs/pt-BR/hp815mfp-achados.md), [inventário de placas](hardware/inventario-placas.md) e [mapas de hardware](hardware/maps/): fonte PPQ-1003D, placas, conectores, LEDs, câmeras e pontos de teste.
- [Alimentação e FireWire — 7/dez](docs/pt-BR/hp815mfp-firewire-alimentacao-2026-12-07.md): documentação TI, reset, limites do DSO152 e testes A–B–A propostos, ainda não executados naquele registro.
- [Fonte alternativa de 12 V](docs/pt-BR/fonte-nova-12v-250w.md), [proposta de baixo custo](docs/pt-BR/solucao-barata-fonte.md), [estudo de fonte V2](design/psu-v2/) e [pesquisa PPQ-1003D](research/psu/). A partida difícil foi resolvida com fonte ATX; a montagem definitiva (ATX + conversor 12→24 V + módulos LM2596) é a [placa de reguladores v5](design/suporte-reguladores/), ainda não montada. O estudo V2 está pausado no registro histórico.
- [Atualizações de 5/dez](docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md): etiqueta, LEDs, chave de configuração e relação firmware/componentes.

### Software e firmware

- [FireWire Código 10 — diagnóstico e solução](docs/pt-BR/firewire-codigo-10-como-resolvemos.md) · [Correção S100 para XP](tools/xp-ohci1394-s100/): em 15/dez/2026, foi registrada comunicação no Windows XP após modificar quatro bytes de uma cópia de `ohci1394.sys` para operar em S100; o scanner não respondia em S400 e o `SidSpeed` da Microsoft não resolvia o caso 1394a. Isso não comprova calibração óptica ou estabilidade em todos os computadores.
- [Estação Windows XP / iMac](docs/pt-BR/kit-xp-imac.md): Boot Camp, WIDEsystem 3.9.1 e driver Contex A/S – HP Scanner (1394).
- [Alternativas ao FireWire](docs/pt-BR/sem-firewire.md) · [Console serial J12](research/j12-console/README.md): interface, adaptador, comandos e registro.
- [Equivalentes e erros](docs/pt-BR/equivalentes-e-erros.md) · [Pesquisa em dez idiomas](research/equivalentes-erros/README.md).

### Calibração

[Kit completo](HP-815mfp/) · [Português](HP-815mfp/pt-BR/) · [English](HP-815mfp/en/)

| Português / PDF | English / PDF | Impressão |
|---|---|---|
| [**M03 · Manual técnico**](HP-815mfp/pt-BR/815-M03_Manual_A4.pdf?raw=true) | [**M03 · Technical manual**](HP-815mfp/en/815-M03_Manual_A4_EN.pdf?raw=true) | A4 · 9 páginas |
| [01 · R03 · Ajuste óptico](HP-815mfp/pt-BR/815-01-R03.pdf?raw=true) | [01 · R03 · Optical adjustment](HP-815mfp/en/815-01-R03_EN.pdf?raw=true) | 1100 × 120 mm |
| [02 · R01 · Foco fino](HP-815mfp/pt-BR/815-02-R01.pdf?raw=true) | [02 · R01 · Fine focus](HP-815mfp/en/815-02-R01_EN.pdf?raw=true) | 1066,8 × 240 mm |
| [03 · R24 · Alinhamento e cor](HP-815mfp/pt-BR/815-03-R24.pdf?raw=true) | [03 · R24 · Alignment and color](HP-815mfp/en/815-03-R24_EN.pdf?raw=true) | 1066,8 × 600 mm · 42″ |

Imprimir as três folhas a 100% de escala. A R24 de 42″ é a prova selecionada; a R25 serve apenas para comparação. Montar a R03 no suporte, nunca introduzi-la solta.

**Validação:** testes das folhas simulados; conformidade física, cores impressas e calibração completa na máquina não demonstradas pelo kit.

### Ensaios e próximos passos

[Hipóteses](docs/pt-BR/hipoteses.md) · [Roteiro de bancada](docs/pt-BR/hp815mfp-roteiro-de-bancada.md) · [Ensaios de 7/dez](experiments/2026-12-07/README.md)

Desde 18/dez o scanner digitaliza de ponta a ponta pelo JETimage ([registro](docs/pt-BR/hp815mfp-registro-de-testes.md)). Pendentes, em ordem ([estado atual](docs/pt-BR/estado-atual.md)): medir o TIF da 1ª digitalização (emenda vertical e brilho entre câmeras), ajustar a inclinação da câmera A, recalibrar com a folha certa do 815 (a do Hawk não serve), confirmar a versão do firmware e onde ficou o `backup.pmb`, e montar a [placa de reguladores v5](design/suporte-reguladores/). Digitalizar funcionando não é o mesmo que calibração validada.

## 2. Contex Hawk-Eye G36 / Vidar Nova 36e (HC68A)

[Índice do modelo](models/hawkeye-g36/README.md) · [Contatos e relatos](models/hawkeye-g36/04-contatos-e-relatos.md) · [Fontes](models/hawkeye-g36/fontes.md)

Scanner da 6ª geração Contex, descrito no folheto como equipado com uma câmera CCD quadrilinear A (a configuração SCANtest estudada menciona duas; as fotos de 23/dez mostram **uma** montagem óptica e uma placa CBMB01(C) nesta unidade, confirmado pelo operador), leitura de 36″, interfaces USB 2.0 e FireWire 400. O modelo foi vendido também como Vidar Nova 36e (HC68A). Não confundir com o Hawk-Eye Cx 36 (HA68A).

### Hardware

- [Mapas anotados e chicotes](models/hawkeye-g36/hardware/mapas/) · [Placas, alimentação e chicote](models/hawkeye-g36/01-hardware.md): SUF, LMF, CBM, IMG, SKD, CRB e fonte SMPS tipo 2.
- A documentação registra saídas da fonte de 5,3 V, 12,5 V e 24 V; o 3,3 V é gerado pela LMF. **Não é a PPQ-1003D do HP 815mfp.**
- O reencaixe do conector Molex da SUF para conseguir iniciar o scanner é um relato de campo. A investigação do chicote 6833A106 (LMF ↔ SUF ↔ IMG), das alimentações e do caminho SUF ↔ CBM é prioritária; a causa raiz ainda não foi confirmada.

### Software e firmware

- [Drivers, interfaces e firmware](models/hawkeye-g36/02-software.md) · [Pacote de obtenção dos drivers](tools/pacote-hawkeye-g36/) · [Auditoria R02/R03](models/hawkeye-g36/software/auditoria/) · [XP32 R04](models/hawkeye-g36/software/XP32/R04/).
- WIDEsystem reconheceu por USB o HAWK-EYE G36, mas registrou os erros `100-40076` (FPGA CB done error) e `100-40035` (Camera A not found). Esse reconhecimento não comprova funcionamento da câmera.
- Firmware disponibilizado para o modelo: v79 build 1345. A versão efetivamente gravada nesta unidade ainda não foi confirmada no registro.
- 23/dez: o Scanner Maintenance reconheceu o scanner (aviso 55-105, aquecer 1 h). Isso não prova que os erros de câmera sumiram; falta a aba Status do WIDEsystem depois do aquecimento.

### Calibração

[Documentação de calibração](models/hawkeye-g36/03-calibracao.md) — folha de referência 6799D171 (SM Calibration Sheet 42″), arquivo IT8, procedimento e alvos mecânicos.

**Revisões recuperadas:** [R05](models/hawkeye-g36/calibracao/R05/) · [R06](models/hawkeye-g36/calibracao/R06/) · [R07](models/hawkeye-g36/calibracao/R07/) · [R08 — Teste 9](models/hawkeye-g36/calibracao/R08/).

**Full Calibration 6799D171 (LAB, 23/dez):** [R09](models/hawkeye-g36/calibracao/Full-Calibration/R09/) · [R10](models/hawkeye-g36/calibracao/Full-Calibration/R10/) · [R11](models/hawkeye-g36/calibracao/Full-Calibration/R11/) · [R12](models/hawkeye-g36/calibracao/Full-Calibration/R12/) (atual). Folha reconstruída e testada só em emulação do Scanner Maintenance 3185 (R12: 19/19 positivos, 2/2 negativos); não é referência certificada, e nada foi gravado no scanner. A R08 contém ZIP original, relatório, scripts, resultados e padrões experimentais de MTF/geometria. Não constitui validação física nem aprovação da G02 R07 para produção. A R08 do HD Ultra é uma revisão distinta. O [índice do Hawk](models/hawkeye-g36/README.md#revisões-e-pacotes-recuperados) explica a recuperação dos arquivos grandes e a verificação SHA-256.

### Ensaios e próximos passos

[Registro de testes](models/hawkeye-g36/registro-de-testes.md) · [Plano de diagnóstico](models/hawkeye-g36/05-plano-de-diagnostico.md)

O diário registra a detecção real por USB e os dois erros de câmera em 17/dez. A falha de configuração do FPGA, suas possíveis causas e a relação com a alimentação são hipóteses de diagnóstico, não reparos confirmados. Prioridades: avaliar chicote e alimentação, verificar a versão do firmware, realizar os testes físicos previstos e confrontar os resultados digitais da R08 e da R12 LAB com o equipamento, mantendo simulações separadas dos ensaios físicos.

## 3. Contex HD Ultra i3650s

[Índice do modelo](models/hd-ultra-i3650s/) · [Histórico de revisões R01–R08](models/hd-ultra-i3650s/README.md#histórico-e-reprodução)

Modelo de 36″ da família RA67G. A documentação concentra-se na recuperação da carta de calibração, estudada a partir da referência 6779G014 e do código comercial de reposição 6798G016 (42″).

### Hardware

- O estudo publicado abrange a geometria óptica de cinco câmeras, quatro emendas e os alvos de alinhamento, esquadro e reprodução de linhas. Os parâmetros geométricos e suas limitações constam do [índice do modelo](models/hd-ultra-i3650s/) e da [R07](models/hd-ultra-i3650s/R07/).
- A documentação consultada não comprova um reparo elétrico ou mecânico concluído neste equipamento. Os ensaios digitais da geometria não equivalem à medição das câmeras reais.

### Software e firmware

- [Reprodução e histórico técnico](models/hd-ultra-i3650s/) · [R07 — ensaios e ferramentas](models/hd-ultra-i3650s/R07/) · [R08 — geração e conferência](models/hd-ultra-i3650s/R08/).
- Estudo do marcador de identificação, referências Lab do lote IT8 R220702, emulação da leitura pela DLL x86 e ferramentas Python para gerar, verificar e comparar os alvos.
- O reconhecimento do marcador na emulação não comprova aceitação da folha pelo WIDEsystem na máquina real.

### Calibração

| Material | Acesso |
|---|---|
| **R08 — folha integral com seta central** | [PDF para impressão](models/hd-ultra-i3650s/R08/CAMP_HD_Ultra_Full_Calibration_R08.pdf?raw=true) · [Conferência e instruções](models/hd-ultra-i3650s/R08/) |
| Papel, tinta, escala e controle de impressão | [Especificação](models/hd-ultra-i3650s/R07/IMPRESSAO.md) · [Análise da P8000](models/hd-ultra-i3650s/R07/p8000/) |
| Provas anteriores, arquivos e medições | [Revisões anteriores](models/hd-ultra-i3650s/) · [Centros dos campos](models/hd-ultra-i3650s/R07/medicao/centros.csv) |

Imprimir **uma folha de 1.105 × 593 mm**, em peça única, a 100% de escala. A mesma folha é relida durante o ciclo completo. A R08 acrescenta a seta central na borda de entrada e preserva os alvos técnicos da R07. Conferir orientação, dimensões e cor antes de usar o assistente; a prova A4 é apenas para teste de impressão.

### Ensaios e próximos passos

[Ensaios R08](models/hd-ultra-i3650s/R08/ensaios/) · [Relatório de testes R08](models/hd-ultra-i3650s/R08/ensaios/CAMP_HD_Ultra_Testes_R08.pdf)

A conferência digital registrou reconhecimento dos 800 módulos do marcador e da referência IT8 em emulação. Foram repetidos dez cenários da calibração básica e 45 casos principais de cor; na série ampliada de cor, 93 de 125 casos completaram o ensaio. O alinhamento preservou quatro emendas nas 475 leituras simuladas com desalinhamento inicial.

**Validação:** R08 documentada no GitHub, com resultados digitais parciais e controles. Ainda faltam impressão física, medição dos campos de cor e validação no equipamento. A folha é experimental, não homologada pelo fabricante. Sem uma forma de restaurar os parâmetros anteriores, limitar o ensaio a uma digitalização comum.

## Recursos técnicos e documentação transversal

| Área | Recursos |
|---|---|
| Organização por scanner | [models/](models/) |
| Hardware e eletrônica | [Inventário](hardware/inventario-placas.md) · [Mapas e fotos anotadas](hardware/maps/) · [Projetos de fonte](design/psu-v2/) · [Pesquisa de fontes](research/psu/) |
| Software e engenharia reversa | [Ferramentas](tools/) — scripts de firmware, leitor de FPGA, monitor de trilhos com ESP32 e gerador de mapas · [Análise detalhada de firmware e E/S (PT-BR)](analysis/pt-BR-raw/) |
| Pesquisas e referências | [Fóruns](research/foruns/README.md) · [Hackaday](research/projetos-abertos/hackaday.md) · [Catálogo de 43 ferramentas e projetos](research/projetos-abertos/catalogo.md) |
| Rastreabilidade | [SHA-256 de arquivos de referência](checksums/) · [Histórico de backups](backups/) |
| Histórico operacional do HP | [Compras e adaptadores](docs/pt-BR/compras-domingo.md) · [Perguntas em aberto](docs/pt-BR/perguntas-em-aberto.md) |

Os recursos compartilhados e históricos podem referir-se ao HP 815mfp ou a uma família específica; confirme a compatibilidade em cada índice.

## Como interpretar os resultados

| Rótulo | Significado |
|---|---|
| **FATO** | Informação observada em foto, manual, código, registro ou documento identificado |
| **MEDIDO** | Medição na máquina ou em material físico, com método e condições registrados |
| **RELATO** | Informação comunicada pelo proprietário ou por terceiros, não verificada independentemente |
| **DEDUÇÃO** | Inferência ou hipótese a testar, não uma conclusão comprovada |
| **NÃO VERIFICADO** | Informação ainda sem confirmação |

Um teste de software, simulação ou emulação pode comprovar o comportamento do modelo digital sob determinadas condições, mas **não certifica uma impressão nem demonstra que a máquina foi calibrada**. Registre separadamente as condições, falhas, controles e resultados de testes físicos e digitais. Para cartas destinadas à impressão, registre revisão, dimensões, orientação, escala, material, medições e SHA-256 quando disponíveis.

## Segurança e preservação de parâmetros

- Há fontes com tensões perigosas (primário da fonte do HP da ordem de 400 V). Desenergize o equipamento antes de intervenções e não reencaixe conectores sob tensão. Medições energizadas e intervenções no primário exigem procedimento apropriado e profissional qualificado.
- Preserve backups, calibração, identificação de placas e configuração do painel antes de trocar componentes ou firmware. Não execute comandos de gravação, apagamento ou calibração enquanto a falha ou a possibilidade de restauração não estiver esclarecida.
- Não publique credenciais, números de série privados ou dados pessoais desnecessários.

## Continuidade e contribuições

A fonte de continuidade do projeto é o GitHub, na branch `main`. Consulte [CONTINUIDADE.md](CONTINUIDADE.md), [AGENTS.md](AGENTS.md) e o índice do modelo. Novas investigações devem registrar evidências, arquivos, revisões, testes, respectivas limitações e próximos passos.

Se você possui um Cougar, Chameleon, Hawk-Eye ou HD Ultra, contribua com fotos de placas, versões de firmware, logs, medições e documentação de reparo. Abra uma issue identificando o modelo e a revisão de hardware, e separe observações confirmadas de hipóteses. Não confunda materiais de calibração de modelos diferentes.

## Licença e independência

Código: MIT ([LICENSE-CODE](LICENSE-CODE)). Textos, tabelas e imagens anotadas: CC BY 4.0 ([LICENSE-DOCS](LICENSE-DOCS)).

HP, Designjet, Contex e outras marcas pertencem a seus respectivos titulares. Este é um projeto independente da CAMP, sem afiliação, endosso ou homologação dos fabricantes. A disponibilização de uma revisão experimental não implica validação para uso em produção.
