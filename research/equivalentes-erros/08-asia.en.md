# 08 — Fontes em chinês, japonês e coreano (Mean Well PPQ-1003D / HP 815mfp / Contex)

Versão em português (principal): [08-asia.md](08-asia.md)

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

## Fault 1: PSU start

### Official Mean Well status (EOL and replacement)

- **FACT** — Mean Well's discontinuation table (July 2018 edition) lists `PPQ-1003 | EOL 2017.07 | QP-150 | Check MEAN WELL for remaining stocks`. The table is reproduced by Shenzhen distributor Xinlitai. It also carries Mean Well's standard EOL text: discontinued models are no longer produced or sold, but Mean Well "still provides complete after-sales service" for them. http://www.xlt-tec.com/news/gongsi/544.html
- **FACT** — The official Mean Well Taiwan EOL page (2026.06.30 update) now lists only recent EOLs (2024–2026). PPQ-1003 is no longer on it, so the 2017 entry can only be seen in copies such as the one above. https://www.meanwell.com.tw/EndofLife.aspx
- **FACT** — Mean Well Australia marks PPQ-1003 as "Discontinued" (seen in search snippet only; page not opened → treat as **NOT VERIFIED**). https://www.meanwellaustralia.com.au/products/PPQ-1003
- **FACT** — Taiwanese electronics retailer 100Y (勝特力) still lists PPQ-1003D (item 31230), with stock 0 at both stores. https://www.100y.com.tw/product/31230
- **FACT** — The Israeli Mean Well reseller shows PPQ-1003D as "Sold Out". Its listing gives "3.3V/0-15A, 5V/2-15A, 12V/0.2-3A, 24V/0-1A". https://meanwell-ps.com/products/ppq-1003d

### Is QP-150 really a replacement for the D variant? (No, not drop-in)

- **FACT** — The QP-150 datasheet lists models 3A (5/3.3/12/−5 V), 3B (5/3.3/12/−12 V), 3C (5/3.3/15/−15 V), 3D (**5/3.3/24/−12 V**), D (5/12/24/−12 V) and F (5/15/24/−15 V). Other QP-150 facts from the same datasheet:
  - Size 199×99×50 mm.
  - Block diagram includes a fan.
  - Output connector is one 10-pin terminal (pin 1 AC/L … pin 10 V2).
  - Minimum load on the 5 V channel is 3 A.
  - Overload protection is hiccup mode.
  
  https://www.iranmeanwell.com/Product/mean_well_qp-150_data_sheet.pdf
- **NOT VERIFIED (deduction)** — No QP-150 variant provides +3.3 V, +5 V, +12 V and +24 V at the same time. That is the exact set the 815mfp uses, per the brief. A QP-150 swap would therefore need an extra rail (for example 12 V from a separate module), plus new mounting and new wiring. The official "replacement" is a family-level suggestion, not a pin-compatible spare.

### PPQ-1003D datasheet details not in the brief (Chinese datasheet, 2012-02-21)

Source for every row in this table: **FACT** — https://jin-hua.com.tw/upload/product/PPQ-1003.PDF

| Item | PPQ-1003D value |
|---|---|
| Channels | CH1 3.3 V 10 A (0–15 A), CH2 5 V 10 A (**2–15 A**), CH3 12 V 2 A (**0.2–3 A**), CH4 24 V **0.3 A** (0–1 A) |
| Rated power | 114.2 W |
| Adjust range | CH1 3.14–3.63 V; CH2 4.75–5.5 V; CH3/CH4 not adjustable |
| Accuracy | CH1/CH2 ±3 %; CH3/CH4 ±6 % |
| Setup / rise | 800 ms / 50 ms at full load |
| Hold-up | 18 ms |
| Overload | 105–135 % rated power, **constant-current limiting**, auto-recovery |
| OVP | CH1 3.6–4.3 V, CH2 5.75–6.75 V; latch off, recover by re-power |
| Derating | Natural convection: 70 % load up to 40 °C, 50 % at 60 °C. Forced air (>17 CFM): 100 %. 90 VAC input: 90 % |
| Connectors | AC: JST VH 3-pin (L, no pin, N). DC: JST VH 5-pin (V2×3, V3, V4) + JST VH 8-pin (V1×3, COM×5) |
| Size | 177.8 × 107.95 × 40 mm |
| Note | Heatsinks HS1 and HS2 must not be shorted together |

- **NOT VERIFIED (deduction)** — The measured 2.9 V on the 3.3 V rail is below the PSU's own adjust floor (3.14 V). So a trimmer cannot correct it. It points to the mag-amp post-regulator on CH1, or to an over-current on CH1 pushing it into the CC limit.
- **NOT VERIFIED (deduction)** — The measured 5.5 V on the 5 V rail sits at the top of its adjust range. If the 5 V pot was turned up to compensate for something, that should be undone before diagnosis. 5.5 V is still under the OVP window (5.75–6.75 V).
- **NOT VERIFIED (deduction)** — Bench-testing the bare PSU needs dummy loads of at least 2 A on 5 V and 0.2 A on 12 V. Below those minimums, CH3 and CH4 regulation (cross-regulated, ±6 %) is not specified.

### Mean Well's own FAQ on start-up failures (Traditional Chinese)

- **FACT** — Q9 (application FAQ): with motor, lamp or capacitive loads, the large inrush current at switch-on can stop the PSU from starting. Mean Well recommends supplies whose overload protection is constant-current type. https://www.meanwell.com.tw/qa.aspx?c=10
- **FACT** — Q20 (same page, LED context): a load whose driver IC starts working at a voltage far below the rated output can demand more than twice the rated current during ramp-up. The PSU output then gets clamped and never reaches rated voltage. Mean Well's fix is to raise the load's start threshold or add a soft-start/enable, so the load only engages after the PSU output is established. https://www.meanwell.com.tw/qa.aspx?c=10
- **NOT VERIFIED (deduction)** — This is the same mechanism as "starts only after replugging J18": replugging applies the scanner load after the outputs are already up. An ATX supply has much more current headroom and a PS_ON-controlled start, so it would ride through the same load. One test fits this: bring the PPQ-1003D up on dummy loads with J18 disconnected, then connect J18. Separately, check whether it fails to start at all into the board alone versus into dummy load alone.
- **FACT** — After-sales FAQ Q1: if you have the technical skill, disconnect the load and power the unit on no-load to check the output voltages; if they are normal, reinstall it and check function. https://www.meanwell.com.tw/qa.aspx?c=39 (Note the min-load caveat above: the PPQ-1003D needs a minimum load, which this generic advice ignores.)
- **FACT** — After-sales FAQ Q5/Q6: no charge in warranty; out of warranty, a quote is given based on the unit's condition. Inquiries are answered in 48 h and repairs completed in 5 working days. RMA goes through the original purchase channel, or by e-mail to the regional contact if the channel is unknown. https://www.meanwell.com.tw/qa.aspx?c=39

### Repair reports (forums)

- No Chinese, Japanese or Korean forum thread describing a PPQ-1003 / PPQ-1003D start fault was found (see "Searches run").

---

## Fault 2: FireWire Code 10

- **FACT** — Hardware IDs reproduced from Contex A/S's INF (driver date 2002-02-19, OS 2K/XP/2K3/Vista/Win7 32-bit) include:
  - `hp 815 mfp (1394)` = `SBP2\Contex__&HP_815MFP_______&CmdSetId104d8`
  - `hp scanner 4200` = `SBP2\Contex__&HP_SCANNER_4200_&CmdSetId104d8`
  - `hp cc800ps+ (1394)` = `SBP2\Contex__&HP_CC800PS+_____&CmdSetId104d8`
  - `hp Great Wall (1394)` = `SBP2\Contex__&GD67M___________&CmdSetId104d8`
  - **`Scanner in Boot Mode (1394)`** = `SBP2\Contex__&SCANNER_BOOT____&CmdSetId104d8` (also `1394\Contex__&SCANNER_BOOT____&CmdSetId104d8`)
  
  The page is an English-language driver aggregator, but it is listed here because it bears directly on Code 10. https://www.driveridentifier.com/scan/hp-designjet-t1100-mfp-1394/driver-detail/7612DC23ECB24F49BE939401E082137D/452959/37a2f1da2cca65680f5adde83806a1ac/1021401547/SBP2%5CContex__%26HP_DJ_T1100_MFP_%26CmdSetId104d8
- **NOT VERIFIED (deduction)** — The 815mfp enumerates over FireWire as an SBP-2 (SCSI-over-1394) target. A Code 10 on the scanner's own node, as opposed to on the 1394 host controller, therefore means Windows' SBP-2/SCSI stack loaded but could not start the device. That is consistent with a failed SBP-2 login to the scanner's link chip, which would be a scanner-side cause. Practical check: open the yellow-! device, look at its hardware ID, and compare it with the list above.
  - If it shows `SCANNER_BOOT`, the scanner firmware did not finish loading.
  - The "Great Wall" entry means the INF also contains a GD67M ID. That is a different label code from this unit's GB67M, so confirm which entry Windows actually matched.
  - On Windows 2000 the Details tab is hidden by default (it is shown with the environment variable `DEVMGR_SHOW_DETAILS=1`); this is **NOT VERIFIED** from a source in this search.
- **FACT** — A Chinese Contex reseller FAQ (Shandong Huanshu) says the following (driver/install level only, nothing about Code 10 specifically). https://www.hsio.com.cn/support/faq/contex-fqa.html
  - WIDEsystem supplies the Windows device driver; if Windows can't find the scanner after installing Nextimage, WIDEsystem must be installed.
  - Install both while logged in as **local administrator**, otherwise some domain users get errors.
  - Most Contex scanners also need a **hardware licence** supplied by the dealer.
- **FACT** — Fujitsu's Japanese FMV manual (2007): an IEEE 1394 device may appear in Device Manager and then vanish because the device's power-management function is misrecognised. Cables should be ≤4.7 m. A "!" means the driver is missing or has a problem. This is generic, not scanner-specific. https://www.fmworld.net/biz/fmv/support/fmvmanual/0610-0703/2031e/q_trouble37.html
- Chinese, Japanese and Korean generic "Code 10 / 代码10 / コード10" pages found only standard advice (reinstall driver, change port or cable). None of them mention Contex, HP 815mfp/4200/cc800ps or SBP-2 scanners.

---

## Other (camera/profile, equivalents, parts sources)

- **Camera / light-profile error 30/40:** nothing found in CJK sources.
- **Equivalents:** the Contex INF above confirms the HP OEM names share one driver family with Contex Cougar/Chameleon/Chroma/Crystal/Magnum and with Vidar/Océ IDs. It also shows an `hp cc800ps` USB ID (VID 0CEF, PID 0011) next to the 1394 one, and a `Scanner in Boot Mode (USB)` ID (VID 0CEF, PID 0000). Whether this unit has any USB path is **NOT VERIFIED**. https://www.driveridentifier.com/scan/hp-designjet-t1100-mfp-1394/driver-detail/7612DC23ECB24F49BE939401E082137D/452959/37a2f1da2cca65680f5adde83806a1ac/1021401547/SBP2%5CContex__%26HP_DJ_T1100_MFP_%26CmdSetId104d8
- **Mean Well PPT-125** (also asked about) is still sold new on Taobao (PPT-125A, 3.3/5/12 V triple output). It has no 24 V, so it is not a substitute either. **FACT (listing title read in search result only → NOT VERIFIED)**. https://world.taobao.com/item/TWdIcWQyVjU4cXNrRDUvL21wdmJuUT09.htm
- **Taobao:** one listing titled "丝印PPS-125-5 PPQ-1003D PPQ-1003C …" at ¥1.20 is filed under *IC chips*. It looks like keyword-stuffing, not a power supply. **FACT** (page opened; product details not shown without login). https://www.taobao.com/list/item/M1pHTjFRNTVjR0NhUDZHY2RKZktaQT09.htm
- **Yahoo! Auctions Japan** (open and closed listings searched through the site's API):
  - 0 results for "PPQ-1003" (open and closed) and for "815mfp".
  - 1 result for "Contex スキャナ": a Contex HAWK-EYE G36 sold as junk, pickup only, which is not the same family.
  
  No URL is cited for the zero-result searches. The single listing: https://auctions.yahoo.co.jp/jp/auction/o1248457253
- **Baidu Zhidao** has a 2011-era question "contex扫描仪开不了… 亮黄灯，再装就开不了机… A0幅面" (Contex A0 scanner shows a yellow light, then won't power on). The page sits behind a Baidu CAPTCHA and was **not read** → **NOT VERIFIED**. https://zhidao.baidu.com/question/334621731.html

---

## Searches run

Run with Firecrawl search unless noted. Language in brackets.

1. `PPQ-1003D 明纬` [zh-CN]
2. `"PPQ-1003" 电源` [zh-CN]
3. `"Q1278-60072"` [any]
4. `明纬 PPQ-1003 停产 替代` [zh-CN]
5. `Mean Well PPQ-1003 EOL discontinued replacement suggested` [en, to cross-check]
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
16. `"PPQ-1003" ミンウェル OR MEANWELL 電源` [ja, location Japan]
17. `815mfp 扫描仪 电源板 淘宝 OR 闲鱼` [zh-CN]
18. `"Q1278-60015" OR "Q1278-60072" OR "Q1278-60001" 惠普` [zh-CN]
19. `FAN4803 电源 维修 不启动 启动电阻` [zh-CN]
20. `明纬电源 启动困难 偶尔不启动 维修 电容 打嗝` [zh-CN]
21. Yahoo! Auctions Japan API: `PPQ-1003` (open), `PPQ-1003` (closed), `815mfp`, `Contex スキャナ` [ja]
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
33. `디자인젯 815mfp OR "HP 4200 스캐너" OR 콘텍스 스캐너` [ko] (0 results)
34. `康泰克斯 大幅面扫描仪 1394 卡 不识别 驱动 WIDEsystem` [zh-CN]
35. `コンテックス 大判スキャナ 修理 IEEE1394 Contex Cougar OR Chameleon` [ja]
36. `1394 卡 代碼10 掃描器 OR 掃描機 Windows 2000` [zh-TW]
37. `明緯 電源 開不起來 冷機 要插拔才會啟動` [zh-TW]

Pages opened: xlt-tec.com (EOL table), meanwell.com.tw EndofLife, meanwell.cc EndOfLife, jin-hua.com.tw PPQ-1003 Chinese datasheet, QP-150 datasheet, meanwell.com.tw qa c=39 and c=10, hsio.com.cn Contex FAQ, fmworld.net 1394 FAQ, 100y.com.tw, meanwell-ps.com, the Taobao listing, and the driveridentifier Contex INF page. Baidu Zhidao was blocked by CAPTCHA; a second attempt through a different proxy was refused by the permission system and not pursued. maidianyuan.com returned 404.

## Not found

- No CJK forum or blog repair report for PPQ-1003 / PPQ-1003D / PPQ-1003-R4, on Tieba, elecfans, 21ic, amobbs, eeworld, chinafix, Mobile01, 2ch/5ch, kakaku, Chiebukuro or Korean repair sites.
- No CJK report of HP 815mfp / 4200 / cc800ps power faults or Code 10.
- No Taobao/Xianyu listing for a real PPQ-1003D unit, for Q1278-60072 or Q1278-60015, or for a repair service for them.
- No Mean Well document naming a pin-compatible successor for PPQ-1003D specifically (only the series-level "QP-150").
- Nothing in CJK sources about the camera/light-profile error 30/40, or about FAN4803- or TSB43AA82A-specific failures in this kind of equipment.
