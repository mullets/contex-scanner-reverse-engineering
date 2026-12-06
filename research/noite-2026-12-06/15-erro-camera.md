# 15 — Erro de câmera nos scanners Contex (815mfp/4200, família Tx, Hawk-Eye G36)

Pesquisa da noite de 5→6/dez/2026. Só leitura. Rótulos: **FATO** (com fonte), **DEDUÇÃO**, **NÃO VERIFICADO**.

## Resumo

1. No 815mfp ainda não há prova de um erro de câmera real. O 30-141 do scan-dump é artefato. Sobra só o painel: Diagnostic + 2 piscadas, sem saber se pisca o **Wait** (correção da câmera B, erro 30) ou o **Ready** (placa de câmera, erro 40). Isso vem antes de tudo.
2. Os manuais Contex e HP dão a mesma ordem de causas: sujeira no vidro e no fundo branco, lâmpada, posição vertical da câmera, calibração corrompida, cabos, tensões e, por último, a placa CBE/CBF.
3. O "o-ring" é a correia do motor de alinhamento vertical. Há boletim Contex (TSB/001, 2003) dizendo que ela racha e quebra. Inspecionar é grátis. Trocar já mexe na mecânica da câmera.
4. O Hawk-Eye G36 tem **uma só câmera**, outra placa (CBM/CBK), lâmpada em cartucho e firmware de outra geração (79). Peças e números do 815mfp não valem para ele. Se o erro do Hawk também veio do mesmo programa de teste, pode ser o mesmo artefato.
5. O roteiro abaixo vai do grátis e reversível ao arriscado. Fica de fora tudo que move câmera ou grava calibração: Scanner Maintenance, Erase Parameter Blocks, ajuste de câmera e o DIP de Scanner ID.

---

## Achados

### A. O que o painel quer dizer (815mfp e Hawk-Eye)

- **FATO** (manual Contex FSG/MTM/001, tab. 7.3.1, p.147-148; manual HP cc800/815/4200, tabela de LEDs): Diagnostic piscando + **Wait** 1x/2x = falha na correção da câmera A/B (erros 30-140/141). Diagnostic + **Ready** 2x = erro na placa de câmera CBE/CBF (erros 40-xx).
- **FATO** (manual HP, mesma tabela): **Diagnostic apagado + Wait piscando + Ready vermelho** = conjunto da placa-guia fora de posição. O remédio é empurrar a guia para a posição normal ("step 0: 2 mm").
- **FATO** (manual HP, fluxograma P21a): com Diagnostic piscando, o primeiro passo é baixar a guia de originais para a posição normal e só então ler o código.
- **FATO** (FAQ Contex #0269 e #0270, arquivadas): Wait piscando costuma ser a guia ou a fenda de entrada levantada para mídia grossa. Isso suspende a correção automática. A FAQ do erro 30 manda baixar a guia dos dois lados.
- **FATO** (firmware 6G_1094, análise estática, `analysis/links/04-cameras-image-path.md` §5): o LED mostra só a **classe** do último erro, não a câmera. Uma câmera desconectada gera 40-35/36 (classe placa de câmera → Ready 2x). A contagem continua "2"; o que muda é o LED.
- **FATO** (`analysis/links/02-fpga-registers-peripherals.md`): o firmware lê um sensor de espessura estendida (guia levantada) na porta 0x280, bit 8.
- **DEDUÇÃO, fraca**: o dono viu que desligar cada câmera "não muda o piscar" (registro de testes, linha 8). Se o erro de base fosse Wait 2x, desligar uma câmera trocaria para Ready 2x, ou seja, outro LED e outra cor. Se não mudou, há duas leituras. Ou o erro já era da classe placa de câmera (Ready 2x, por exemplo 40-75/76, carga do FPGA das câmeras, que é **compartilhada** pelos slots), ou ninguém reparou na troca de LED. Só o vídeo decide.
- **Correção de uma dedução anterior**: a nota 04 dizia que "30-141 sozinho indica que a câmera A passou, então a lâmpada não está toda apagada". Essa conclusão vinha do scan-dump, que agora se sabe ser artefato. **Ela deixa de valer.**

### B. Causas, em grupos

**1. Óptica e limpeza (a causa mais comum)**
- **FATO** (manual Contex §7.4, p.152; guia Hawk-Eye §5.4; manual HP): o erro 30 aparece quando mais de 200 pixels seguidos, ou 1500 no total, não chegam ao branco. "Most often" é sujeira no vidro ou no fundo branco.
- **FATO** (manual HP, limpeza): use pano sem fiapos e **nada de solvente**, que dissolve a tinta das máscaras pretas do vidro. Não empurre o fio de costura (stitching wire) que fica sob o vidro.
- **FATO** (Kiran Otter, Copytechnet 2016): conferir se o fio de costura está inteiro, acima da lâmpada, no centro.
- **FATO** (manual HP): espelhos sujos só se limpam tirando o chassi dos espelhos, e depois é preciso conferir o ajuste das câmeras. **Fora do escopo.**

**2. Lâmpada (fluorescente no 815mfp; cartucho calibrado no Hawk)**
- **FATO** (manual Contex §7.4): "lâmpada não acende" está entre as causas do erro 30. Para os erros 40-35..84, o primeiro item é conferir se a lâmpada está acesa.
- **FATO** (firmware, nota 04 §4): a correção **não confere** se a lâmpada acendeu. Lâmpada apagada só produz perfis escuros e erro 30.
- **FATO** (manual Contex §3.4.3, p.31): na placa LME, os LEDs LED3 e LED4 acesos indicam lâmpada dentro da faixa de regulação. **LED4 apagado = lâmpada perto do fim.**
- **FATO** (manual Contex §3.4.2; manual HP): o trimpot P2 do driver de lâmpada **só** se ajusta com lâmpada nova. Mexer com lâmpada velha piora a cor.
- **FATO** (Kiran Otter, Copytechnet 2016): com mais de ~18 mil horas, ele troca a lâmpada. **FATO** (manual HP): o aviso "Maintenance Advised" sai às 4000 h; a lâmpada do kit é a Q1261-60027.
- **FATO** (guia Hawk-Eye §2.5): no Hawk a lâmpada é um cartucho calibrado, sem ajuste de driver. O erro 08-220 = cartucho solto; basta reencaixá-lo. O conector do cartucho fica na tensão da rede.
- **FATO** (manual Contex §3.4, jumper SR1 da LME): posição A = lâmpada comandada pela SUC; B = sempre acesa; sem jumper = sempre apagada.

**3. Guia de originais / tampa (sensor de espessura)**
- **FATO**: veja a seção A. Com a guia levantada, a correção fica suspensa e o Wait pisca.
- **DEDUÇÃO**: no 815mfp, o L4 vermelho fixo sem papel e o aviso de guia (mesmo vindo do artefato) apontam para conferir o sensor e a mecânica da guia antes de qualquer coisa de câmera. Já está como hipótese em `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md` §2.

**4. Cabos flat J13–J16**
- **FATO** (manual Contex §7.4; manual HP, erro 40-84): conferir se os conectores estão encaixados e se **nenhum cabo foi trocado de lugar**. O 40-84 é "câmeras em conectores errados".
- **FATO** (fotos, `analysis/pt-BR-raw/componentes.md`): J13–J16 são quatro IDC empilhados, **cerca de 2x20 (estimado, contagem não confirmada)**. No 815mfp só J13 e J14 têm cabo. Qual é a câmera A: **NÃO VERIFICADO**.
- **FATO** (firmware, nota 04 §1–2): a detecção é um teste de eco por slot. A carga do FPGA das câmeras usa uma linha de dado por slot, mas status e done são **comuns**.
- **FATO** (relato, Copytechnet, HP 4500, 2020; resumo em `research/foruns/README.md` F10): o autor trocou várias placas e depois achou **pinos de câmera tortos** e passou a suspeitar de conexões intermitentes.
- "40 vias" é a hipótese de trabalho. A pinagem não está no manual nem no firmware: **NÃO VERIFICADO**.

**5. Alimentação 5V_CAM e 12V_CAM**
- **FATO** (manual Contex §3.5.1, p.35): na CBE, C46 = +5,3 V (+0/-0,2); C125 = +4,85 V (+0,1/-0,2), gerado na própria placa; C14 = +12,0 V (+1/-0), que alimenta o CCD e o motor da câmera; C32 = +3,3 V ±0,1. O §3.3.3 pede **no mínimo 5,1 V em C46**.
- **FATO** (manual Contex §3.3.7): o 12 V alimenta a CBE/CBF e o **motor da câmera**, além da LME e da ventoinha.
- **MEDIDO** (registro de testes, 4/dez): na **SUC**, 5V_CAM = 5,27 V e 12V_CAM = 12,19 V com a PPQ; 5V_CAM = 4,98 V com a ATX. **Nada foi medido nas CBE.**
- **RELATO** (registro, linha 13): o erro aparece com as duas fontes. **DEDUÇÃO** (já no registro): o nível da fonte fica improvável como causa. A queda no cabo entre SUC e CBE continua sem medida.
- **FATO** (guia Hawk-Eye §2.7): no Hawk os pontos de teste da placa de câmera ficam **sob a gaiola EMC** e não dá para alcançá-los com a placa montada.

**6. Placa de câmera CBE/CBF e FPGA**
- **FATO** (manual Contex §7.4): trocar a CBE/CBF é o **último** item da lista, tanto para o erro 30 quanto para o 40.
- **FATO** (manual Contex §9.7, p.164): a placa de câmera vem com placa de montagem e CCD, que nunca se desmontam. Depois de trocar é preciso centrar o CCD, ajustar a posição vertical e rodar o Scanner Maintenance. **Fora do escopo.**
- **FATO** (manual HP, fluxograma 40-xxx): erros 40-136, 138 e 174-187 → trocar a lâmpada; os demais 40-xx → trocar as placas de câmera.
- **FATO** (manual Contex): placa CBE = modelos "não Tx"; CBF = Tx e XL. **FATO** (foto do dono, 5/dez): a etiqueta da placa do 815mfp diz CBE. **DEDUÇÃO**: o 815mfp é parente da família Tx, mas usa câmera tipo CBE. Valem os pontos de teste da CBE (§3.5), não os da CBF (§3.6).

**7. Calibração (dados na flash)**
- **FATO** (manual Contex §7.4): "calibração básica corrompida" é causa do erro 30. O remédio do manual é Erase Parameter Blocks + Scanner Maintenance, que **apaga** a calibração.
- **FATO** (firmware, nota 04 §3.3): a flash guarda os blocos PMB0/PMB1 (parâmetros), PFB (perfis) e LPB (gravação de perfil de luz). Há um erro 50-206 "Light profile flash space overrun".
- **NÃO VERIFICADO**: se a correção automática da partida **grava** perfil na flash. As chamadas existem, mas não foram rastreadas até o caminho da correção. Por isso a troca de cabos entre J13 e J14 é tratada abaixo como risco médio.
- **FATO** (manual Contex §6.1.7): o Scanner Maintenance primeiro **move as câmeras** (alinhamento vertical por motor), depois costura e só então calibra. Ou seja, ele mexe na posição e na calibração ao mesmo tempo.
- **FATO** (relato, `research/foruns/README.md` F10): apagar parâmetros e recalibrar "resolveu" um caso que depois voltou. Prova pouco.

**8. Mecânica: o-ring (correia) e posição vertical**
- **FATO** (boletim Contex FSG/TSB/001, 15/out/2003, no fim do manual): a correia do motor da câmera, em scanners feitos até meados de out/2003, "may crack and eventually break". Com isso, o alinhamento das câmeras falha. Todos os GB67D (Cougar 36) saíram com a correia antiga, 1 por scanner; o Chroma Tx 40 usa 2. Peça Contex 6775D226.
- **FATO** (Kiran Otter, Copytechnet 2016 e 2018): é um o-ring de borracha usado como correia, que resseca e quebra. Acha-se em loja de ferragens; ele não lembrava a medida. Num 4200 com "stitching failed", recomendou checar isso antes de tudo.
- **FATO** (mesmo tópico de 2018): "almost never a reason to loosen the cameras". Depois de mexer, recolocar no lugar é um caminho longo e exige padrões de ajuste (Q1261-60037/60038, citados em Elektroda 2019).
- **FATO** (manual Contex §4.2.7 e §9.6): o motor gira um fuso que move o braço de alinhamento vertical. Ao remontar, a porca cilíndrica tem de assentar no recorte do braço e o suporte do motor vai para cima, para tensionar a correia. Depois roda-se Test 11 ou Scanner Maintenance.
- **FATO** (manual HP 4500/T1100, erro 55-203): "nenhum movimento da câmera detectado no alinhamento vertical" é o sintoma típico de motor ou correia.
- **DEDUÇÃO**: correia quebrada derruba sobretudo **alinhamento e costura** (erros 32, 50-195, diferença de brilho entre câmeras). Ela só causa erro 30 se a posição vertical já tiver saído do lugar. É causa provável de erro de costura, menos provável de erro 30 ou 40 na partida.
- **DEDUÇÃO**: o Hawk-Eye tem uma câmera só, com roda manual de posição vertical (guia §3.2) e sem alinhamento motorizado. **A hipótese do o-ring não vale para ele.**
- **FATO** (foto `hardware/photos/2026-12-05_camera-board-CBE.jpg`): dá para ver o motor cilíndrico ligado à CBE por um cabo de 2 fios e uma mola no lado oposto. A correia não aparece com clareza.

**9. Firmware**
- **FATO** (FAQ Contex #0288): Cougar e Chameleon atualizados para o firmware "release 17" ou mais novo podem não conseguir ajustar câmeras; o remédio é ajuste pelo distribuidor. **NÃO VERIFICADO**: se isso tem relação com o 6G_1094.

### C. Hawk-Eye G36 (HC68A): o que muda

- **FATO** (contex.com/support/hawkeye): o G36 = Vidar Nova 36e (HC68A). O firmware publicado é o 79 build 1345 (2008), da geração G600/HD Ultra, não o 6G do 815mfp.
- **FATO** (guia técnico Hawk-Eye FSH/TSG/001): placas SUF, LMF e câmera CBM (o texto também diz CBK para o HC68A; o guia se contradiz). Os erros de câmera só citam a **câmera A**. Na placa de câmera: D3 = +5,3 V (mínimo 5,1 V), D4 = +12 V, C301 = +3,3 V. Painel: Diagnostic + Wait 1x = correção da câmera A; Ready 2x = placa de câmera; Wait piscando sozinho = tampa em espessura estendida. Pressionar Forward + Reverse durante o aquecimento **pula** o aquecimento de ~3 min.
- **DEDUÇÃO**: pular o aquecimento faz a correção rodar com a lâmpada fria, o que pode gerar erro 30. Não aperte essas teclas na partida.
- **DEDUÇÃO**: se o "mesmo erro de câmera" do Hawk foi lido no mesmo programa de teste que gerou o artefato do 815mfp, não há prova de erro real nele também. Vale filmar o painel do Hawk da mesma forma.

### D. O que não se achou

- Nenhum relato de fórum sobre erro de câmera em Hawk-Eye G36 ou Vidar Nova 36e.
- Nenhum relato de conserto de erro 30 ou 40 em 815mfp com causa comprovada.
- Nenhuma pinagem pública dos cabos de câmera.
- O tamanho do o-ring não aparece em nenhuma fonte pública.

---

## Roteiro de testes (do mais barato e reversível ao mais arriscado)

**Proibido em todo o roteiro:** soltar parafusos da câmera, da trava de foco ou do braço de alinhamento vertical; girar o fuso ou a polia; trocar câmeras de lugar; mexer no DIP de Scanner ID ou no Boot Mode; Erase Parameter Blocks; Scanner Maintenance; SCANtest Test 11 ou 27; ajuste do P2 do driver de lâmpada; comandos de console que gravam (lista em `analysis/links/04-cameras-image-path.md` §7). Fotografe antes de cada passo e anote no registro de testes.

**Nível 0 — só olhar (grátis, zero risco)**
1. Filme o painel desde o ligar por 5 min, com a guia **baixada**. Anote qual LED pisca (Wait = âmbar ou Ready = verde/vermelho) e quantas vezes. Coloque uma folha para ver se o L4 muda de cor (é o Ready?).
2. Repita no Hawk-Eye. Lá, Wait 1x = câmera A; Ready 2x = placa.
3. Veja se a lâmpada acende uns 2 s depois do ligar, se fica estável, sem piscar, e se as pontas estão escuras.
4. Se o padrão for "Diagnostic apagado, Wait piscando, Ready vermelho": é a guia (manual HP). Siga para o passo 6 e pare a parte de câmera.

**Nível 1 — limpeza e mecânica externa (centavos, reversível)**
5. Limpe as duas faces do vidro e o fundo branco com detergente neutro em pano sem fiapos. Nada de solvente. Não empurre o fio de costura. Confira se o fio está inteiro.
6. Guia/tampa: baixe nos dois lados até a posição normal. Veja se o sensor de espessura é acionado (alavanca e mola livres). Religue e filme de novo.
7. Hawk: tire e recoloque o cartucho da lâmpada **com o scanner fora da tomada** (o conector fica na tensão da rede).

**Nível 2 — inspeção com a tampa aberta, desligado (grátis, reversível)**
8. Correia ou o-ring do motor da câmera (só no 815mfp): procure correia ausente, rachada, frouxa ou ressecada. **Só olhe**: não tire o motor, não gire a polia. Fotografe de perto.
9. Cabos de câmera: marque a veia 1 e fotografe as duas pontas. Procure pino torto no conector da CBE, crimpagem IDC aberta ou cabo vincado. Reencaixe **no mesmo lugar** (J13 → J13, J14 → J14).
10. Continuidade de cada via com o cabo solto nas duas pontas, flexionando perto dos conectores. Compare os dois cabos.
11. Placa LME: localize o LED3 e o LED4 para olhar no próximo passo. Não toque no P2.

**Nível 3 — medidas com o scanner ligado (multímetro, reversível, pede cuidado)**
12. Cuidado: a saída da lâmpada na LME tem alta tensão. Meça só nos capacitores indicados, com uma ponta presa no GND da placa, sem pontear pinos de conector.
13. Em **cada** CBE: C46 (≥5,1 V e ≤5,3 V), C125 (4,65–4,95 V), C14 (12–13 V) e C32 (3,2–3,4 V). Compare a placa A com a B. Calcule a queda SUC→CBE no 5 V: acima de ~0,2 V sugere resistência no cabo ou no conector (critério da nota 04, dedução).
14. Repita o passo 13 com a ATX só para comparar. Com a ATX, C46 deve ficar abaixo de 5,1 V. Se ficar, a ATX não serve nem para teste de câmera.
15. LED3 e LED4 da LME com a lâmpada acesa: os dois acesos = regulação OK; LED4 apagado = lâmpada no fim.
16. Osciloscópio, quando chegar: ripple em C46 e C14 durante a partida e o aquecimento.

**Nível 4 — diagnóstico com software ou console (reversível se só ler)**
17. Console serial (J12 é o candidato, nível RS-232 por causa dos −5,6 V: use adaptador RS-232, nunca TTL ou ESP32 direto). Grave o log da partida e procure "CBs found / CBs missing", "Loading FPGA CB", "ERROR 30/40..." com o final "(… saturated … gain values …)", "Using reference light profile" ou "Using current light profile" e o status da LM. Comandos só de leitura: `show errors`, `show status`, `show lm`, `show adjust`, `adjmethod`.
18. Quando houver comunicação pelo PC (Windows XP no iMac, por exemplo): SCANtest 6 Test 7 (teste de hardware), Test 5 (lâmpada) e Test 9 (**só ver** perfis de luz, sem mexer no motor nem nos ajustes). Salve o scan-dump dos perfis, que a Contex pede em qualquer chamado.

**Nível 5 — risco médio (fazer só depois de ter backup e o log do console)**
19. Backup antes: EEPROM SafeRam (24C16, IC12 candidato) e flash IC5 (parâmetros em 0x000000/0x010000, perfis perto de 0x180000), lidos com programador. Este relatório não verificou se a leitura dentro do circuito é segura.
20. Troca J13 ↔ J14, desligado, sem mexer nas câmeras, por **uma partida só**. Veja se o Wait 2x vira 1x (o defeito acompanha a placa) ou continua (acompanha o slot ou o cabo). Volte ao original em seguida. Risco: não se sabe se a correção grava perfil na flash (seção B7).
21. Jumper SR1 da LME em B (lâmpada sempre acesa), só para testar se a lâmpada acende sem a SUC. Volte para A.

**Fora deste roteiro (mexe em posição ou calibração)**
- Trocar a correia. Exige soltar o suporte do motor e depois realinhar (Test 11 ou Scanner Maintenance).
- Trocar lâmpada nova com ajuste do P2.
- Trocar CBE (exige centragem, posição vertical, padrões e Scanner Maintenance).
- Erase Parameter Blocks e Scanner Maintenance (exigem a folha de calibração e regravam tudo).

---

## O que isso muda para a CAMP

1. **Antes de comprar qualquer peça de câmera**, faça o vídeo do painel (passo 1) nos dois scanners. Ele decide se há erro real e de qual classe.
2. Some ao roteiro de 7/dez os passos 6 (guia), 8 (correia, só olhar), 13 (tensões **nas CBE**, que ninguém mediu) e 15 (LEDs da LME). Tudo grátis.
3. Não use a ATX para diagnosticar câmera: o 5V_CAM dela já sai fora do mínimo na própria SUC.
4. Se a correia estiver rachada: meça a velha (diâmetro interno e espessura) e compre um o-ring igual em loja de vedação ou de ferragens no Brasil. Só troque quando houver folha de calibração e plano para o realinhamento. Até lá, deixe como está.
5. Pergunte ao dono como o "erro de câmera" do Hawk-Eye foi visto. Se foi pelo mesmo programa, ele não conta como evidência.
6. Corrigir em `analysis/links/04-cameras-image-path.md` e nos achados: a dedução "câmera A passou, lâmpada acesa" dependia do 30-141 do scan-dump e não vale mais. (Sugestão; não escrevi no repositório.)
7. Para o Hawk, use o guia técnico FSH/TSG/001, não o manual do 815mfp.

---

## Fontes

- Manual de manutenção Contex FSG/MTM/001 (06/05/11), arquivo local `/home/claude/agents/placa/man.txt` (arquivo do fabricante, não publicar). Seções 3.3.3, 3.3.7, 3.4.2-3.4.3, 3.5.1, 3.6, 4.2.7, 6.1.7, 7.3.1, 7.4, 9.6, 9.7; boletim FSG/TSB/001 (correia do motor da câmera).
- Contex, guia técnico de serviço Hawk-Eye (HA68A/HB68A/HC68A), FSH/TSG/001: https://www.scribd.com/document/272729363/FSHTSG1-1-0-contex-scanner-sm
- Contex, página de suporte do Hawk-Eye (modelos, firmware 79-1345): https://contex.com/support/hawkeye/
- HP Designjet cc800ps/815mfp/4200, manual de serviço (tabela de LEDs, fluxogramas 21a, 30/32/40-xxx, kit de manutenção): https://www.scribd.com/document/518970983/cc800-815-4200-series
- HP 4500/T1100/820 MFP, manual de serviço (erro 55-203): https://www.laserexpressinc.com/manuals/HP/hp-dsj-820-mfp-4500-mfp-t100-mfp-service-manual.pdf
- Copytechnet, 815mfp com câmeras de brilho diferente (Kiran: o-ring, fio de costura, horas de lâmpada): https://www.copytechnet.com/forum/tech-support/hp/107270-hp-designjet-815mfp-camera-darkness-differences
- Copytechnet, 4200 com erro 50-195 e falha de costura (o-ring; não soltar câmeras): https://www.copytechnet.com/forum/tech-support/hp/132620-system-error-50-195-on-hp-designjet-scanner-4200-and-sm-firmware-error-etc
- Copytechnet, HP 4500 (pinos de câmera tortos, conexões), resumido em `research/foruns/README.md` F10: https://www.copytechnet.com/forum/tech-support/hp/145990-hp-designjet-4500-scanner-after-a-while-starts-only-scanning-center-one-third-only/page2
- FAQs Contex arquivadas #0269, #0270, #0288 (links em `research/equivalentes-erros/04-nordicos.md`), por exemplo https://web.archive.org/web/20080209111025id_/http://support.contex.com/FAQ/0270.htm
- Repositório: `analysis/links/04-cameras-image-path.md`, `analysis/links/02-fpga-registers-peripherals.md`, `analysis/pt-BR-raw/erros.md`, `analysis/pt-BR-raw/componentes.md`, `docs/pt-BR/hp815mfp-achados.md`, `docs/pt-BR/hp815mfp-registro-de-testes.md`, `docs/pt-BR/hp815mfp-roteiro-de-bancada.md`, `docs/pt-BR/hp815mfp-atualizacoes-2026-12-05.md`, `hardware/photos/2026-12-05_camera-board-CBE.jpg`.
- `/home/claude/agents/cameras/dis.txt` (desmontagem do firmware): usado só para procurar chamadas às rotinas de gravação de perfil. O rastreamento ficou incompleto, por isso consta como NÃO VERIFICADO.
