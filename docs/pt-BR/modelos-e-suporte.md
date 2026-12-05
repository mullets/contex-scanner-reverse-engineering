# Modelos, anos e situação de suporte

## O scanner HP Designjet 815mfp é um scanner Contex

- **FATO** (firmware): o firmware `6G_1094` identifica o hardware como scanner ID `1B`, placa `SUCF`. Pertence à família Contex **Cougar / Chameleon**, de duas câmeras. A placa de interface é a `IMDB01` (só FireWire).
- **FATO** (suporte HP): a HP agrupa "Designjet cc800ps, 815mfp e Scanner 4200" nos mesmos artigos, então o 815mfp e o Scanner 4200 avulso têm o mesmo motor de scanner.
- **FATO** (Contex Technical Overview 2004, no manualzilla): a linha da época listava Cougar Tx 36", Chameleon Tx 36" e Hawk-Eye Cx 36", todos com FireWire + SCSI Ultra-fast.

## Modelos parecidos

| Modelo | Relação | Confiança |
|---|---|---|
| HP Designjet Scanner 4200 | Mesmo scanner, sem a impressora no mesmo gabinete | FATO (artigos HP compartilhados) |
| Contex Cougar Tx 36 (Base / Plus) | Mesma família | FATO (overview 2004; tabela de modelos do firmware) |
| Contex Chameleon Tx 36 (Base / Plus) | Mesma família, 400 dpi óptico | FATO (overview 2004) |
| Contex Hawk-Eye Cx 36 | Parente; o dono tem um Hawk-Eye G36 cuja família de placa (HC68A) difere da 67D | **DEDUÇÃO**: compatibilidade de peças não foi demonstrada. Usar só como referência de medida |
| Contex HD Ultra (RA67G) | Geração bem mais nova (Gigabit Ethernet + USB2) | Projeto diferente; está aqui porque o dono tem um |

O pacote 1094 contém também imagens de FPGA de outras variantes (`SUCA00_0007`, `SUCA00_0026`, `SUCA09_0018`, `SUCA0A_0007`, `SUCA_05_0014`, `SUEA0C_0003`, `SUEA0C_0005`). Qual revisão de placa usa qual imagem é **DEDUÇÃO** a partir dos nomes.

## Anos

| Item | Valor | Fonte |
|---|---|---|
| Linha Cougar/Chameleon/Hawk-Eye publicada | 2004 | Contex Technical Overview |
| Arquivos dentro do pacote 1094 (`6G_1094.fir`, FPGAs) | datas de arquivo set/2005 | timestamps do pacote (FATO; data de build não é data de lançamento) |
| Scanner Maintenance 2.1 (build 3185) | out/2005 | timestamp do instalador |
| Instalador `fw60060-1094.exe` | 7/jun/2018 | timestamp (data de reempacotamento) |
| Fim de linha do 815mfp | 21/jun/2006 | catálogo Icecat; **fonte de terceiros, só indicativo** |
| **Ano de fabricação da unidade do dono** | **não registrado** | Ler na etiqueta de série/potência do scanner e preencher em [models/hp-designjet-815mfp/README.md](../../models/hp-designjet-815mfp/README.md). A foto da fonte que temos não mostra código de data legível |

## Situação de suporte

- **RELATO** (dono): o fabricante se recusa a dar suporte e não oferece caminho de reparo, esquemas nem placas de reposição. É a experiência do dono, não verificada de forma independente aqui.
- **FATO**: a página pública de suporte da HP para o 815mfp ainda existe e lista artigos antigos (kit de manutenção preventiva, alinhamento da tela de toque, "Scanner not found"), mas são de nível usuário, não de reparo de placa.
- **FATO**: a Contex diz em sua página de serviço que se compromete a fornecer peças por no mínimo 5 anos após anunciar o fim de um produto, e publica uma "Scanner Spares Termination List". A família Cougar/Chameleon está muito fora dessa janela.
- **FATO**: a HP anunciou descontinuação de suprimentos da série de plotters DesignJet 100/500/800 (outro produto, a metade impressora do conjunto 815mfp).
- **FATO**: uma discussão na HP Support Community descreve o mesmo sintoma ("dispositivo reconhecido mas não funciona", Windows 2000, software HP 3.0.1 e WIDEsystem), de uma instituição de acervos de São Paulo. Acreditamos ser a discussão deste dono (**DEDUÇÃO**); não verificamos se foi resolvida.

Por isso o plano é fazer engenharia reversa do scanner inteiro e, depois, dos outros modelos Contex do dono, e publicar os resultados.
