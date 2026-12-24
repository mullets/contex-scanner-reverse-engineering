# Schematic request for the rom.by forum (thread "Розыск схем БП")

*Translated from [docs/pt-BR/pedido-esquema-romby-ru.md](../pt-BR/pedido-esquema-romby-ru.md). The post itself is in Russian and is kept as written.*

Draft ready. Post only after the owner approves (needs a rom.by account; the owner creates the password).
Request thread: search for "Розыск схем БП" in the power-supply section of the rom.by forum.

**English meaning of the post:** Looking for the schematic of the **Mean Well PPQ-1003D** (board **PPQ-1003-R4**, 2001), fitted in HP Designjet 815mfp (Contex) wide-format scanners. Outputs 3.3 / 5 / 12 / 24 V, PFC and PWM on a **FAN4803**, switches 2SK1940 and 2SK2850. Fault (on two identical units): the scanner almost never starts on the first power-up, but starts normally on the second. If only the 3.3 V comes from a PC ATX supply and the rest from the PPQ, the scanner always starts first time — so the problem is in the 3.3 V channel: mag-amp from the 5 V winding, TL431 + 2SA1020, trimmer SVR2, diodes D21/D22, resistors R76–R85. Already replaced without result: all small electrolytics, output capacitors, FAN4803, LM358, 2SA1020, both TL431, 2SK1940, 2SK2850, both SBL3040PT. Any schematic (even partial, at least the 3.3 V channel with values) or repair experience is welcome; willing to pay for help.

*Status, Dec 2026: the PPQ-1003D was replaced by an ATX supply; the scanner starts every time on it.*

---

**Тема:** Mean Well PPQ-1003D (плата PPQ-1003-R4) — ищу схему, особенно канал 3,3 В (mag-amp)

Здравствуйте! Пишу из Бразилии, извините за машинный перевод.

Ищу схему блока питания **Mean Well PPQ-1003D** (плата **PPQ-1003-R4**, 2001 г.), он стоит в широкоформатных сканерах HP Designjet 815mfp (Contex). Выходы 3,3 В / 5 В / 12 В / 24 В, ККМ и ШИМ на **FAN4803**, ключи 2SK1940 и 2SK2850.

Неисправность (на двух одинаковых блоках): сканер почти никогда не запускается с первого включения, со второго — запускается нормально. Если подать только 3,3 В от компьютерного блока ATX, а остальное от PPQ, сканер стартует с первого раза всегда. Значит, проблема в канале 3,3 В: магнитный усилитель (mag-amp) от обмотки 5 В, TL431 + 2SA1020, подстроечник SVR2, диоды D21/D22, резисторы R76–R85.

Уже заменено без результата: все мелкие электролиты, выходные конденсаторы, FAN4803, LM358, 2SA1020, оба TL431, 2SK1940, 2SK2850, оба SBL3040PT.

Буду благодарен за схему (даже частичную, хотя бы канал 3,3 В с номиналами) или за опыт ремонта этих блоков. Готов заплатить за помощь.

Спасибо!
Rafael, Сан-Паулу, Бразилия — rafael@camp.arq.br
