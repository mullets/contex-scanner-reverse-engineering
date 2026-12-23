# Hawk-Eye G36 — Full Calibration 6799D171 — R09 LAB

23/12/2026 | CAMP | Primeira reconstrução geométrica integral experimental (distinta da R08 de ajuste óptico/Teste 9 e da R08 HD Ultra).
**Não calibrar, não gravar parâmetros e não imprimir como substituto certificado.**

- [PDF vetorial em tamanho provisório](CAMP_Hawk_G36_Full_Calibration_R09.pdf?raw=true)
- [Prévia](CAMP_Hawk_G36_Full_Calibration_R09_Preview.png)
- [Código de geração e ensaios](build.py), [resultados brutos](qa.json).

## Evidência documental e engenharia reversa

1. A família Hawk usa SM Calibration Sheet 42", p/n 6799D171; FSH/TSG/001 de 10/07/2006, seção 4.1.3, desenho 4-1 p.47 e lista de ferramentas p.77. O desenho indica alvo AGFA IT8 no alto à esquerda, identificação no alto à direita, branco, preto, três cinzas e escala/traços na parte inferior. O FSK/TSG/001 figura 5-2 p.93 confirma a topologia da folha 36/40/42. A AKAD ilustra centralização pela seta. O folheto G36 confirma leitura nominal 36" (914,4 mm) e mídia máxima de 44". Os manuais não forneceram cotas completas, valores de reflectância, estrutura ou posição precisa dos campos. Não usar dimensão da HD Ultra como dado do G36.
2. O instalador ScannerMaintenance21-3185.exe do kit Hawk foi recuperado do remoto e o SHA-256 confirmado: `8b5c915ddc61558afa5d9f1ab7c380c6482b362530774a27a18d2bf05ff34aaa`. Extração passiva do CAB externo via libarchive, offset 296485, comprimento 12036331 bytes. Data1.hdr SHA-256 `750c20b271d5cf7da4d97dcfbaf69b5c7a0035bf88c9c53e3292a759eab7977c`; nomes localizados em offsets decimais: SM.exe 14777 e 36015, c90701xx.it8 35025, it8data.it8 35545, IT8sheet.bmp 35627. ReadMe.htm SHA-256 `6cbcc50bbae3fbd738582e0b6ae8d7ff9349d9a54d4ec4bb47086c900e392a0d`; confirma melhorias do reconhecimento IT8, remoção de referências inválidas e suporte a calibração de cinza a partir do firmware 41. CAB interno InstallShield extraído em segunda etapa com parser próprio (ver abaixo); nenhum binário executado.
3. [R03 Hawk](../../../software/auditoria/R03/RELATORIO_R03.md) inventariou 58 arquivos IT8, cada um com 288 amostras. O alias numérico 0x47 do SCANtest aponta para monocâmera e não carrega Stitch.dll; alias textual HC68A conflita. Não se deve projetar emendas de duas câmeras como exigência comprovada; confirmar identificação da unidade.
4. O mesmo SM 2.1 build 3185 foi estudado no [HP R19](../../../../../analysis/hp815-1335/historico/R19.txt) e [HP R20](../../../../../analysis/hp815-1335/historico/R20.txt). Evidência prévia: UseDefaultCalibrationParameterValues em 0x4208E0 fornece IT8DATA.it8 (Agfa C40209xx) e Lab branco 95/0/0, preto 21/0/0; rotina 0x40DFA0 lê versão, branco, preto e nome. 24 ensaios de leitura R19 entre 0x425729 e 0x425AD3 em aquisição simulada a 200 dpi, janela direita 8", alturas/deslocamentos/desfoque variados, retornaram versão 3 e o nome IT8DATA.it8. **Esses são ensaios anteriores da R19 do HP, não resultados do PDF Hawk R09.** A versão 3 foi selecionada no projeto anterior com base em formato observado no Hawk, sem confirmar o lote físico da unidade da CAMP.
5. A referência IT8 deve corresponder à medição do lote físico. C40209xx é apenas fallback do software; o desenho do manual menciona C90701xx como exemplo, não comprova lote obrigatório. A conversão de XYZ em RGB não é equivalência colorimétrica da impressão.

## Decisões do protótipo

| Elemento | R09 | Estado |
|---|---|---|
| Tamanho | 1066,8 × 600 mm | largura nominal 42", altura assumida; medir original |
| Área ativa (centro) | X 76,2–990,6 mm | hipótese 36" centralizadas |
| Seta | centro X 533,4 mm, borda superior | orientação segundo AKAD |
| IT8 | X 105–301,6; Y 55–167,64 mm | recorte vetorial da carta provisória HP 815-03-R24, 264 cores + 24 cinzas; não medido |
| Marcador | X 900–960; Y 65–95 mm | matriz V3 40×20 de 1,5 mm extraída do PDF HP R19, reposicionada para ficar na janela direita de 8" da leitura de 36" |
| Branco/preto | Y 185–305 e 305–385 mm | bandas de largura integral, posições estimadas |
| Cinzas | Y 390–408, 411–429, 432–450 mm | cinzas nominais digitais .35/.55/.75, não valores OEM |
| Régua e hachura | Y 518–574 mm | padrões diagnósticos CAMP de 10 mm; não reproduzem codificação OEM confirmada |
| Cotas | 914,4 mm entre cruzes, escala lateral 100 mm | metas dimensionais CAMP |

Não há emendas de câmeras no protótipo. Os padrões inferiores são somente marcadores geométricos de pesquisa. Coordenadas referem-se à face da folha, origem no canto superior esquerdo. Lab codificado não é medição da impressão; não modificar arquivos OEM nem instalar a folha no assistente.

## Ensaios executados nesta etapa

- PDF reaberto e renderizado; escala 100% 1066,8 × 600 mm, ambos os alvos no campo ativo nominal.
- 7 rasterizações a 100, 150, 200, 300, 400, 600 e 1200 dpi: 800 módulos do marcador V3 comparados em cada uma com R19, 0 diferenças e 0 erros de controle por resolução.
- 18 leituras com ROI conhecida, janela direita de 8" a 200 dpi, deslocamentos X -80/0/+80 px, Y -20/0/+20 px, desfoque sigma 0/1,5 px: 0 divergências. A posição foi informada ao leitor CAMP e corrigida explicitamente; não testa localização automática do SM.
- 288 centros de campos IT8 comparados a 300 dpi com R24, diferença máxima RGB digital 0/255.
- Cinco bandas uniformes no raster a 100 dpi sem variação interior; níveis 255, 0, 89, 140, 191 (8 bits). Branco liso e inversão rejeitados pela comparação de matriz. Não são medidas de reflectância, MTF ou cor física.
- A análise estática posterior é registrada abaixo. Não houve emulação nova do SM.exe, leitura física, calibração básica, cinza, cor ou gravação. Os testes R19 são somente evidência de compatibilidade do formato.

## Segunda etapa — engenharia reversa do pacote e dos campos do marcador

Extração própria e verificável do CAB InstallShield v6: assinatura ISc(, base da tabela de nomes 0x437d, descritor com flag 4, tamanho descompactado, comprimido e offset Data2.cab (três uint64 little-endian), MD5 no descritor; os blocos têm prefixo uint16 de comprimento seguido de DEFLATE cru. Os quatro arquivos foram recuperados, todos com tamanho e MD5 do cabeçalho corretos:

| Arquivo | Tamanho | Blocos |
|---|---:|---:|
| SM.exe | 630784 | 20 |
| IT8sheet.bmp | 7718 | 1 |
| it8data.it8 | 20231 | 1 |
| c90701xx.it8 | 20232 | 1 |

O SM.exe é PE32 i386, base 0x400000, data PE 07/10/2005, SHA256 aa18b952b3f8cb5307de1ee82ab98610ad8e21bcb1a8f80802984aa39e4385cc. A bitmap IT8sheet.bmp é uma ilustração de 145 × 100 px de 4 bits do alvo de cores, **não** um desenho completo da folha 6799D171 nem uma referência colorimétrica. O arquivo padrão declara Agfa C40209xx (1994:02); a referência c90701xx declara lote 2000.

Disassembly x86 da função 0x4208e0 confirma leitura de constantes em 0x4742f0 (95.0), 0x46cce0 (0.0), 0x4742e8 (21.0) e nome em 0x4742d8 (IT8data.it8). Em 0x40dfa0, leitura da versão via campo 2, branco via campos 3–5 (0x40dee0), preto via 6–8 (0x40df40), nome via 0x40dd60, para versão >=2 caracteres dos campos 22–29. 0x40dc70 armazena sinal no bit 15 e parte fracionária multiplicada por 1/256 (constante 0x46e650). O campo V1 seleciona o lote por código (13 C90540xx; 18 C90458xx; padrão C90701xx), enquanto V3 possui também ramo condicionado a estado do scanner.

O leitor **independente** implementou a ordenação de palavras inferida em 0x40d9e0 (linha i%20; metade i//20) e controle numérico; aplicado ao raster da R09 retorna V3, branco 95/0/0, preto 21/0/0, IT8DATA.it8, campo 9 = 1. Três controles negativos (inversão de bit de versão, bit de controle e janela branca) rejeitados. Não é execução original do x86 nem teste do localizador/assistente.

Comparação C40209xx versus C90701xx: 288 IDs iguais, Delta E76 médio 3,286, máximo 12,054 na amostra L19; 34 amostras do C40209xx fora da gama sRGB antes do recorte. Isso demonstra quantitativamente por que não se pode substituir o lote por uma tabela diferente nem tratar RGB impresso como calibrador medido.

Arquivos adicionais: [extrator](extract_sm.py), [hashes e offsets](extraction_evidence.json), [auditoria estática](audit_sm.py) e [resultados](static_audit.json). Para repetir, extraia o CAB MS externo do instalador no offset 296485, tamanho 12036331, com libarchive/cabextract; depois:
```sh
python extract_sm.py /caminho/CAB_externo /caminho/extraidos
python audit_sm.py /caminho/extraidos CAMP_Hawk_G36_Full_Calibration_R09.pdf
```
Binários originais não foram copiados nesta revisão. Nenhuma modificação no PDF R09: evidência adicional confirma coerência estática do formato, não geometria OEM, posição física, lote ou execução completa.

## Próxima etapa de engenharia reversa

- Com SM.exe, IT8sheet.bmp e IT8DATA.it8 já extraídos e verificados, repetir as rotinas nativas do build 3185 com aquisições sintéticas de 7200 pixels ativos, testar janelas e offsets reais, controles negativos/marcador ausente, e reconstruir sequência de posicionamento e limites dos campos. Não executar os instaladores no scanner.
- Confirmar a folha mencionada no registro CAMP usando fotografia frontal ortogonal com régua e lote legível, medidas externas X/Y, seta, coordenadas do marcador e alvo, regiões de branco/preto/cinza e padrões inferiores. Digitalizar em RGB sem ajustes, reconciliar coordenadas e medir reflectâncias.
- Gerar uma R10 somente após evidência da geometria e validação de identificação em código nativo. Para cor, medir os 288 campos da impressão com espectrofotômetro e validar o arquivo de referência correspondente; não usar o arquivo de fábrica como perfil de um impresso arbitrário.
- Resolver falhas de câmera/FPGA e alimentação, preservar backups restauráveis e realizar ensaios físicos passivos antes de qualquer assistente.

Reprodução na raiz do repositório: Python 3 com reportlab, PyMuPDF, numpy e scipy; executar:

```sh
python models/hawkeye-g36/calibracao/Full-Calibration/R09/build.py HP-815mfp/pt-BR/815-03-R24.pdf models/hp-designjet-815mfp/calibracao/provas-historicas/CAMP_HP815_4200_Contex_R19.pdf
```

Os hashes Git dos dois PDFs de entrada são verificados. O resultado QA registra o SHA-256 da saída; a serialização PDF pode variar entre versões de bibliotecas.

## Fontes externas
- https://manualzilla.com/doc/7248806/fsh-tsg-001-prepared-by (FSH/TSG/001, pp.46–47 e 77)
- https://s3.eu-central-1.amazonaws.com/contexwebsite/supportfiles/Scanner/HDSeries/FSKTSG1%281.7%29.pdf (FSK/TSG/001, pp.91–93)
- https://suporte.akad.com.br/suporte/procedimentos/contex/Como-calibrar-e-alinhar-HAWK-EYE-G36-CHAMELEON-G600-COUGAR-G600.pdf
- https://www.cadservices.co.uk/moreinfo/contex-hawk-eye-g36-flyer.pdf
- https://contex.com/support/it8-data-files/
