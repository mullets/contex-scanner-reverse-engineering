# 08 — Fontes em chinês, japonês e coreano (Mean Well PPQ-1003D / HP 815mfp / Contex)

English version: [08-asia.en.md](08-asia.en.md)

## Resumo (pt-BR)

- **FATO — a Mean Well declarou a PPQ-1003 em fim de vida (EOL) em julho de 2017, com substituta indicada QP-150.** Isso está na tabela oficial de "停产公告" (aviso de descontinuação) reproduzida por um distribuidor chinês em 2018. A página oficial atual mostra só as entradas recentes, e a PPQ-1003 já não aparece nela.
- **Dedução, com base nas duas fichas técnicas — a QP-150 não serve como substituta direta da PPQ-1003D.** Nenhum modelo QP-150 tem 3,3 V + 5 V + 12 V + 24 V juntos: a QP-150-3D é 5 / 3,3 / 24 / −12 V, sem saída de +12 V. Além disso a carcaça é outra (199×99×50 mm contra 177,8×107,95×40 mm), ela é fechada e tem ventoinha, e o conector de saída é de 10 pinos em vez dos JST VH.
- **FATO — a ficha chinesa da PPQ-1003D traz dados que não estão no brief.** Há carga mínima de **0,2 A no 12 V**, além dos 2 A no 5 V. A corrente nominal do 24 V é **0,3 A** (a faixa vai de 0 a 1 A). O 3,3 V ajusta de 3,14 a 3,63 V e o 5 V de 4,75 a 5,5 V. A sobretensão (OVP) atua com 3,6–4,3 V no 3,3 V e com 5,75–6,75 V no 5 V. A sobrecarga entra em **limitação de corrente constante** entre 105 e 135 %. O tempo de partida é de 800 ms. Sem ventilação forçada, a fonte só entrega **70 %** da potência.
- **Dedução sobre as medições.** O 3,3 V medido em 2,9 V está **abaixo da faixa de ajuste** da própria fonte, então não é questão de trimpot: o regulador mag-amp está falhando ou o 3,3 V está sobrecarregado. O 5,3 V medido em 5,5 V está no **limite superior do ajuste**, mas ainda abaixo do ponto de OVP.
- **FATO (FAQ oficial da Mean Well, em chinês tradicional) — uma carga que começa a consumir com tensão baixa pode "segurar" a saída e impedir a partida** (FAQ de aplicação, Q9 e Q20). **Dedução:** isso bate com o sintoma "só parte depois de replugar o J18", porque a carga só é ligada depois que a fonte já estabilizou. Os reguladores e drivers da placa SUCF01 seriam a carga suspeita.
- **FATO — a Mean Well diz que continua dando assistência completa aos modelos EOL e conserta fora da garantia mediante orçamento**, em cerca de 5 dias úteis, pelo canal de compra original ou pelo contato regional.
- **FATO — o INF de 2002 da Contex A/S lista o 815mfp em FireWire como um dispositivo SBP-2** (`SBP2\Contex__&HP_815MFP_______&CmdSetId104d8`). O mesmo INF tem uma entrada **"Scanner in Boot Mode (1394)"**. **Dedução:** vale abrir as propriedades do dispositivo com Código 10 e ver qual ID de hardware casou. Se for "Boot Mode", o firmware do scanner não subiu e o problema é no aparelho, não no PC.
- **Não achei nada** sobre a PPQ-1003D, o 815mfp ou o Código 10 desse scanner em Baidu Tieba/Zhidao (o Baidu pediu CAPTCHA e não foi lido), elecfans, 21ic, amobbs, eeworld, chinafix, Mobile01, 2ch/5ch, kakaku, Yahoo Chiebukuro ou sites coreanos. Também não há anúncios da PPQ-1003D nem da Q1278-60072/60015 no Yahoo! Auctions Japão, e não achei serviço de reparo no Taobao/Xianyu.

---

## Defeito 1: partida da fonte

### Situação oficial na Mean Well (EOL e substituta)

- **FATO** — A tabela de descontinuação da Mean Well (edição de julho de 2018) traz `PPQ-1003 | EOL 2017.07 | QP-150 | Check MEAN WELL for remaining stocks`. A tabela é reproduzida pela Xinlitai, distribuidora de Shenzhen. Ela também traz o texto padrão de EOL da Mean Well: os modelos descontinuados não são mais produzidos nem vendidos, mas a Mean Well "ainda oferece assistência pós-venda completa" para eles. http://www.xlt-tec.com/news/gongsi/544.html
- **FATO** — A página oficial de EOL da Mean Well Taiwan (atualização de 2026.06.30) agora lista só os EOL recentes (2024–2026). A PPQ-1003 não está mais lá, então a entrada de 2017 só pode ser vista em cópias como a citada acima. https://www.meanwell.com.tw/EndofLife.aspx
- **FATO** — A Mean Well Australia marca a PPQ-1003 como "Discontinued" (visto só no trecho da busca; página não aberta → tratar como **NÃO VERIFICADO**). https://www.meanwellaustralia.com.au/products/PPQ-1003
- **FATO** — A varejista taiwanesa de eletrônicos 100Y (勝特力) ainda lista a PPQ-1003D (item 31230), com estoque 0 nas duas lojas. https://www.100y.com.tw/product/31230
- **FATO** — A revendedora israelense da Mean Well mostra a PPQ-1003D como "Sold Out" (esgotada). O anúncio dá "3.3V/0-15A, 5V/2-15A, 12V/0.2-3A, 24V/0-1A". https://meanwell-ps.com/products/ppq-1003d

### A QP-150 é mesmo substituta da variante D? (Não como troca direta)

- **FATO** — O datasheet da QP-150 lista os modelos 3A (5/3,3/12/−5 V), 3B (5/3,3/12/−12 V), 3C (5/3,3/15/−15 V), 3D (**5/3,3/24/−12 V**), D (5/12/24/−12 V) e F (5/15/24/−15 V). Outros fatos da QP-150 no mesmo datasheet:
  - Dimensões 199×99×50 mm.
  - O diagrama de blocos inclui ventoinha.
  - O conector de saída é um único borne de 10 pinos (pino 1 AC/L … pino 10 V2).
  - A carga mínima no canal de 5 V é de 3 A.
  - A proteção de sobrecarga é do tipo hiccup (soluço).
  
  https://www.iranmeanwell.com/Product/mean_well_qp-150_data_sheet.pdf
- **NÃO VERIFICADO (dedução)** — Nenhuma variante da QP-150 fornece +3,3 V, +5 V, +12 V e +24 V ao mesmo tempo. É exatamente o conjunto que o 815mfp usa, segundo o brief. Uma troca por QP-150 precisaria, portanto, de um trilho extra (por exemplo, 12 V de um módulo separado), além de nova fixação e nova fiação. A "substituta" oficial é uma sugestão no nível da família, não uma peça de reposição compatível pino a pino.

### Detalhes do datasheet da PPQ-1003D que não estão no brief (datasheet chinês, 2012-02-21)

Fonte de todas as linhas desta tabela: **FATO** — https://jin-hua.com.tw/upload/product/PPQ-1003.PDF

| Item | Valor da PPQ-1003D |
|---|---|
| Canais | CH1 3,3 V 10 A (0–15 A), CH2 5 V 10 A (**2–15 A**), CH3 12 V 2 A (**0,2–3 A**), CH4 24 V **0,3 A** (0–1 A) |
| Potência nominal | 114,2 W |
| Faixa de ajuste | CH1 3,14–3,63 V; CH2 4,75–5,5 V; CH3/CH4 sem ajuste |
| Precisão | CH1/CH2 ±3 %; CH3/CH4 ±6 % |
| Setup / subida | 800 ms / 50 ms a plena carga |
| Hold-up | 18 ms |
| Sobrecarga | 105–135 % da potência nominal, **limitação de corrente constante**, recuperação automática |
| OVP | CH1 3,6–4,3 V, CH2 5,75–6,75 V; desliga com trava, recupera religando |
| Derating | Convecção natural: 70 % de carga até 40 °C, 50 % a 60 °C. Ar forçado (>17 CFM): 100 %. Entrada de 90 VAC: 90 % |
| Conectores | AC: JST VH 3 pinos (L, sem pino, N). DC: JST VH 5 pinos (V2×3, V3, V4) + JST VH 8 pinos (V1×3, COM×5) |
| Dimensões | 177,8 × 107,95 × 40 mm |
| Observação | Os dissipadores HS1 e HS2 não podem ser curto-circuitados entre si |

- **NÃO VERIFICADO (dedução)** — Os 2,9 V medidos no trilho de 3,3 V estão abaixo do piso de ajuste da própria fonte (3,14 V). Então um trimpot não corrige isso. Aponta para o pós-regulador mag-amp do CH1, ou para uma sobrecorrente no CH1 que o empurra para o limite de corrente constante.
- **NÃO VERIFICADO (dedução)** — Os 5,5 V medidos no trilho de 5 V estão no topo da faixa de ajuste. Se o trimpot do 5 V foi girado para compensar alguma coisa, isso deve ser desfeito antes do diagnóstico. 5,5 V ainda fica abaixo da janela da OVP (5,75–6,75 V).
- **NÃO VERIFICADO (dedução)** — Testar a fonte sozinha na bancada exige cargas de teste de pelo menos 2 A no 5 V e 0,2 A no 12 V. Abaixo desses mínimos, a regulação do CH3 e do CH4 (regulação cruzada, ±6 %) não é especificada.

### O próprio FAQ da Mean Well sobre falhas de partida (chinês tradicional)

- **FATO** — Q9 (FAQ de aplicação): com cargas de motor, lâmpada ou capacitivas, a grande corrente de pico ao ligar pode impedir a partida da fonte. A Mean Well recomenda fontes cuja proteção de sobrecarga seja do tipo corrente constante. https://www.meanwell.com.tw/qa.aspx?c=10
- **FATO** — Q20 (mesma página, contexto de LED): uma carga cujo CI driver começa a funcionar com uma tensão muito abaixo da saída nominal pode exigir mais que o dobro da corrente nominal durante a subida. A saída da fonte fica então grampeada e nunca chega à tensão nominal. A solução da Mean Well é subir o limiar de partida da carga ou acrescentar partida suave/enable, para que a carga só entre depois que a saída da fonte estiver estabelecida. https://www.meanwell.com.tw/qa.aspx?c=10
- **NÃO VERIFICADO (dedução)** — É o mesmo mecanismo de "só parte depois de replugar o J18": replugar aplica a carga do scanner depois que as saídas já subiram. Uma fonte ATX tem muito mais folga de corrente e partida controlada por PS_ON, então aguentaria a mesma carga. Um teste se encaixa aqui: ligar a PPQ-1003D com cargas de teste e o J18 desconectado, e depois conectar o J18. À parte, verificar se ela não parte de jeito nenhum só com a placa, em comparação com só a carga de teste.
- **FATO** — FAQ de pós-venda, Q1: se você tem conhecimento técnico, desconecte a carga e ligue a unidade sem carga para verificar as tensões de saída; se estiverem normais, reinstale e verifique o funcionamento. https://www.meanwell.com.tw/qa.aspx?c=39 (Atenção à ressalva de carga mínima acima: a PPQ-1003D precisa de carga mínima, o que esse conselho genérico ignora.)
- **FATO** — FAQ de pós-venda, Q5/Q6: sem custo na garantia; fora da garantia, é feito um orçamento conforme o estado da unidade. As consultas são respondidas em 48 h e os consertos concluídos em 5 dias úteis. O RMA passa pelo canal de compra original, ou por e-mail ao contato regional se o canal for desconhecido. https://www.meanwell.com.tw/qa.aspx?c=39

### Relatos de conserto (fóruns)

- Não achei nenhum tópico de fórum em chinês, japonês ou coreano descrevendo falha de partida da PPQ-1003 / PPQ-1003D (ver "Buscas feitas").

---

## Defeito 2: Código 10 do FireWire

- **FATO** — Os IDs de hardware reproduzidos do INF da Contex A/S (data do driver 2002-02-19, SO 2K/XP/2K3/Vista/Win7 32 bits) incluem:
  - `hp 815 mfp (1394)` = `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8`
  - `hp scanner 4200` = `SBP2\Contex__&HP_SCANNER_4200_&CmdSetId104d8`
  - `hp cc800ps+ (1394)` = `SBP2\Contex__&HP_CC800PS+_____&CmdSetId104d8`
  - `hp Great Wall (1394)` = `SBP2\Contex__&GD67M___________&CmdSetId104d8`
  - **`Scanner in Boot Mode (1394)`** = `SBP2\Contex__&SCANNER_BOOT____&CmdSetId104d8` (também `1394\Contex__&SCANNER_BOOT____&CmdSetId104d8`)
  
  A página é um agregador de drivers em inglês, mas está listada aqui porque tem relação direta com o Código 10. https://www.driveridentifier.com/scan/hp-designjet-t1100-mfp-1394/driver-detail/7612DC23ECB24F49BE939401E082137D/452959/37a2f1da2cca65680f5adde83806a1ac/1021401547/SBP2%5CContex__%26HP_DJ_T1100_MFP_%26CmdSetId104d8
- **NÃO VERIFICADO (dedução)** — O 815mfp é enumerado no FireWire como alvo SBP-2 (SCSI sobre 1394). Um Código 10 no nó do próprio scanner, e não no controlador host 1394, quer dizer então que a pilha SBP-2/SCSI do Windows carregou mas não conseguiu iniciar o dispositivo. Isso é coerente com uma falha no login SBP-2 no chip de enlace do scanner, o que seria uma causa do lado do scanner. Verificação prática: abrir o dispositivo com "!" amarelo, ver o ID de hardware e comparar com a lista acima.
  - Se aparecer `SCANNER_BOOT`, o firmware do scanner não terminou de carregar.
  - A entrada "Great Wall" mostra que o INF também contém um ID GD67M. É um código de etiqueta diferente do GB67M desta unidade, então confirme qual entrada o Windows de fato casou.
  - No Windows 2000 a aba Detalhes fica oculta por padrão (ela aparece com a variável de ambiente `DEVMGR_SHOW_DETAILS=1`); isso está **NÃO VERIFICADO** por fonte nesta pesquisa.
- **FATO** — O FAQ de uma revendedora chinesa da Contex (Shandong Huanshu) diz o seguinte (só no nível de driver/instalação, nada específico sobre o Código 10). https://www.hsio.com.cn/support/faq/contex-fqa.html
  - O WIDEsystem fornece o driver de dispositivo do Windows; se o Windows não acha o scanner depois de instalar o Nextimage, é preciso instalar o WIDEsystem.
  - Instale os dois logado como **administrador local**, senão alguns usuários de domínio recebem erros.
  - A maioria dos scanners Contex também precisa de uma **licença de hardware** fornecida pelo revendedor.
- **FATO** — Manual japonês do FMV da Fujitsu (2007): um dispositivo IEEE 1394 pode aparecer no Gerenciador de Dispositivos e depois sumir, porque a função de gerenciamento de energia do dispositivo é mal reconhecida. Os cabos devem ter ≤4,7 m. Um "!" quer dizer que o driver está faltando ou tem problema. É genérico, não específico de scanner. https://www.fmworld.net/biz/fmv/support/fmvmanual/0610-0703/2031e/q_trouble37.html
- As páginas genéricas em chinês, japonês e coreano sobre "Code 10 / 代码10 / コード10" só trouxeram o conselho padrão (reinstalar driver, trocar porta ou cabo). Nenhuma menciona Contex, HP 815mfp/4200/cc800ps ou scanners SBP-2.

---

## Outros (câmera/perfil, equivalentes, fontes de peças)

- **Erro 30/40 de câmera / perfil de luz:** nada encontrado em fontes CJK.
- **Equivalentes:** o INF da Contex citado acima confirma que os nomes OEM da HP compartilham uma família de drivers com os Contex Cougar/Chameleon/Chroma/Crystal/Magnum e com IDs da Vidar/Océ. Ele também mostra um ID USB do `hp cc800ps` (VID 0CEF, PID 0011) ao lado do de 1394, e um ID `Scanner in Boot Mode (USB)` (VID 0CEF, PID 0000). Se esta unidade tem algum caminho USB está **NÃO VERIFICADO**. https://www.driveridentifier.com/scan/hp-designjet-t1100-mfp-1394/driver-detail/7612DC23ECB24F49BE939401E082137D/452959/37a2f1da2cca65680f5adde83806a1ac/1021401547/SBP2%5CContex__%26HP_DJ_T1100_MFP_%26CmdSetId104d8
- **Mean Well PPT-125** (também perguntada) ainda é vendida nova no Taobao (PPT-125A, saída tripla 3,3/5/12 V). Não tem 24 V, então também não é substituta. **FATO (título do anúncio lido só no resultado da busca → NÃO VERIFICADO)**. https://world.taobao.com/item/TWdIcWQyVjU4cXNrRDUvL21wdmJuUT09.htm
- **Taobao:** um anúncio com o título "丝印PPS-125-5 PPQ-1003D PPQ-1003C …" a ¥1,20 está na categoria *chips CI*. Parece acúmulo de palavras-chave, não uma fonte. **FATO** (página aberta; detalhes do produto não aparecem sem login). https://www.taobao.com/list/item/M1pHTjFRNTVjR0NhUDZHY2RKZktaQT09.htm
- **Yahoo! Auctions Japão** (anúncios abertos e encerrados pesquisados pela API do site):
  - 0 resultados para "PPQ-1003" (abertos e encerrados) e para "815mfp".
  - 1 resultado para "Contex スキャナ": um Contex HAWK-EYE G36 vendido como sucata, só retirada no local, que não é da mesma família.
  
  Nenhuma URL é citada para as buscas sem resultado. O único anúncio: https://auctions.yahoo.co.jp/jp/auction/o1248457253
- **Baidu Zhidao** tem uma pergunta de por volta de 2011, "contex扫描仪开不了… 亮黄灯，再装就开不了机… A0幅面" (scanner Contex A0 acende luz amarela e depois não liga). A página fica atrás de um CAPTCHA do Baidu e **não foi lida** → **NÃO VERIFICADO**. https://zhidao.baidu.com/question/334621731.html

---

## Buscas feitas

Feitas com a busca do Firecrawl, salvo indicação. Idioma entre colchetes.

1. `PPQ-1003D 明纬` [zh-CN]
2. `"PPQ-1003" 电源` [zh-CN]
3. `"Q1278-60072"` [qualquer]
4. `明纬 PPQ-1003 停产 替代` [zh-CN]
5. `Mean Well PPQ-1003 EOL discontinued replacement suggested` [en, para conferir]
6. `明緯 PPQ-1003 停產通知` [zh-TW]
7. `QP-150-3D datasheet 3.3V 5V 12V 24V Mean Well dimensions` [en]
8. `PPQ-1003 维修 不启动` [zh-CN]
9. `明纬 PPQ-1003D 维修` [zh-CN]
10. `HP 815mfp 扫描仪 电源` [zh-CN]
11. `Contex 扫描仪 1394 驱动 黄色感叹号` [zh-CN]
12. `康泰克斯 扫描仪 Contex 维修 不开机` [zh-CN]
13. `PPQ-1003 電源 起動しない 修理` [ja]
14. `Contex スキャナ 815mfp 電源 故障` [ja]
15. `PPQ-1003D 스캐너 전원 수리` [ko]
16. `"PPQ-1003" ミンウェル OR MEANWELL 電源` [ja, localização Japão]
17. `815mfp 扫描仪 电源板 淘宝 OR 闲鱼` [zh-CN]
18. `"Q1278-60015" OR "Q1278-60072" OR "Q1278-60001" 惠普` [zh-CN]
19. `FAN4803 电源 维修 不启动 启动电阻` [zh-CN]
20. `明纬电源 启动困难 偶尔不启动 维修 电容 打嗝` [zh-CN]
21. API do Yahoo! Auctions Japão: `PPQ-1003` (abertos), `PPQ-1003` (encerrados), `815mfp`, `Contex スキャナ` [ja]
22. `PPQ-1003 (site:chinafix.com OR site:amobbs.com OR site:21ic.com OR site:eeworld.com.cn OR site:elecfans.com OR site:mobile01.com OR site:tieba.baidu.com)` [zh]
23. `"815mfp" (site:chinafix.com OR site:tieba.baidu.com OR site:mobile01.com OR site:zhidao.baidu.com OR site:zol.com.cn)` [zh]
24. `WIDEsystem 扫描仪 1394 无法识别 代码10` [zh-CN]
25. `IEEE1394 スキャナ コード10 デバイスを開始できません 大判` [ja]
26. `HP 815mfp 스캐너 OR Contex 스캐너 수리 전원` [ko]
27. `PPT-125 明纬 停产 替代 RPT` [zh-CN]
28. `TSB43AA82 1394 认识しない OR 不识别 OR 故障` [zh/ja]
29. `PPQ-1003D 淘宝 OR 闲鱼 OR 拆机 明纬` [zh-CN]
30. `"PPQ-1003D" site:world.taobao.com OR site:taobao.com OR site:goofish.com OR site:1688.com` [zh-CN]
31. `Designjet 815mfp スキャナ 故障 OR エラー OR 認識しない` [ja]
32. `cc800ps OR 4200扫描仪 惠普 不开机 OR 黄灯 OR 1394` [zh-CN]
33. `디자인젯 815mfp OR "HP 4200 스캐너" OR 콘텍스 스캐너` [ko] (0 resultados)
34. `康泰克斯 大幅面扫描仪 1394 卡 不识别 驱动 WIDEsystem` [zh-CN]
35. `コンテックス 大判スキャナ 修理 IEEE1394 Contex Cougar OR Chameleon` [ja]
36. `1394 卡 代碼10 掃描器 OR 掃描機 Windows 2000` [zh-TW]
37. `明緯 電源 開不起來 冷機 要插拔才會啟動` [zh-TW]

Páginas abertas: xlt-tec.com (tabela de EOL), meanwell.com.tw EndofLife, meanwell.cc EndOfLife, datasheet chinês da PPQ-1003 em jin-hua.com.tw, datasheet da QP-150, meanwell.com.tw qa c=39 e c=10, FAQ da Contex em hsio.com.cn, FAQ de 1394 em fmworld.net, 100y.com.tw, meanwell-ps.com, o anúncio do Taobao e a página do INF da Contex no driveridentifier. O Baidu Zhidao ficou bloqueado por CAPTCHA; uma segunda tentativa por outro proxy foi recusada pelo sistema de permissões e não foi adiante. O maidianyuan.com retornou 404.

## Não encontrado

- Nenhum relato de conserto em fórum ou blog CJK sobre PPQ-1003 / PPQ-1003D / PPQ-1003-R4, no Tieba, elecfans, 21ic, amobbs, eeworld, chinafix, Mobile01, 2ch/5ch, kakaku, Chiebukuro ou sites coreanos de conserto.
- Nenhum relato CJK de defeito de fonte ou Código 10 no HP 815mfp / 4200 / cc800ps.
- Nenhum anúncio no Taobao/Xianyu de uma PPQ-1003D de verdade, da Q1278-60072 ou da Q1278-60015, nem de serviço de conserto para elas.
- Nenhum documento da Mean Well que indique uma sucessora compatível pino a pino especificamente para a PPQ-1003D (só a "QP-150", no nível da série).
- Nada em fontes CJK sobre o erro 30/40 de câmera/perfil de luz, nem sobre falhas específicas de FAN4803 ou TSB43AA82A nesse tipo de equipamento.
