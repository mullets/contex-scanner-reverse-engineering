# Retrospective — PPQ-1003D supply recap (8 Dec 2026)

*Translated from [docs/pt-BR/fonte-retrospectiva-2026-12-08.md](../pt-BR/fonte-retrospectiva-2026-12-08.md).*

Result: the supply went from "turns on and trips" to "stays on, with a hiss"; the scanner **still does not start first time**. *(Dec 2026: the PPQ was later retired and an ATX supply starts the scanner every time.)*

## Process mistakes
1. **No "came out × went back" list during disassembly.** On the first reassembly the leg of ZD8, R17 and C43 were missing, and the supply turned on and tripped. Claude went as far as stating that every part removed had a new one, which was wrong.
2. **The 8th capacitor at the output end was not checked.** Rafael counted 8 and only 7 were noted. The difference was not checked at the time: it is the Ketuo next to the heatsink, which stayed on the board unmeasured.
3. **First power-up without prior checks:** no series lamp, no check for shorts on input and outputs, no measurement of 5 V and 3.3 V. Worse: Claude suggested connecting it to the scanner "as a load" while the supply was tripping, and the scanner blinked. A supply that trips must never go to the scanner.
4. **Instrument not validated before condemning parts.** A bad crocodile clip and wrong insertion in the hFE socket made R17 look damaged and the 2SC4242 look gainless. Claude called one a "strong finding" and the other "bad" before repeating the measurement. Both were good.
5. **The ESR reading of the 2200 µF parts was not confirmed.** All three read 1.1–1.2 Ω, too alike, and no new low-ESR capacitor was measured for comparison. It may be the tester's limit.
6. **Purchase out of spec.** The output capacitors came as HYNCDZ (generic) and the 220 µF as Ketuo (the same brand as the bad ones). The invoice shows no brand or series. The new ones were not measured before soldering.
7. **Polarity and orientation not rechecked before power-up** (C5 of another size; SCR1 and 2SC4242 resoldered following the silkscreen).
8. **Lifted pads and the ZD8 splice without a continuity test.**
9. **Everything replaced at once, with no baseline.** The 5 V/3.3 V rise was not captured on the DSO152 beforehand (it was in the plan), nor was the A–B–A with the ATX done. Now it is impossible to know what each change did, or whether the bad start is really the supply. The evidence of 7–8 Dec also pointed to the scanner side: Vagner's PPQ also fails, the Hawk also fails and the ATX always starts.
10. **References swapped during the voice call** (D9→D6, C34↔C44, "sem"/"cem" — Portuguese "without"/"hundred"). They were corrected, but cost time.

## What went right
- Measurement of each capacitor (capacitance, Vloss, ESR), identifying C19, C32, C40, C34 and C9 (cracked solder).
- Comparison with Vagner's supply: found the forgotten C43 and showed that the empty ZD1 is factory.
- Purchase made on the same day, with quantities for both supplies.

## Corrections for 9 Dec (before any power-up)
1. Read and measure the Ketuo next to the heatsink (the 8th) and the blue part next to L5. Replace the Ketuo with a spare 2200 µF if the value matches.
2. Measure a new HYNCDZ 2200 µF and an old one: that settles the ESR question.
3. Check the polarity of every new electrolytic, the orientation of SCR1 and 2SC4242, the continuity of repaired pads and the absence of solder bridges.
4. Measure resistance between outputs and ground (no short) and, if possible, power up the first time with a series lamp.
5. Supply alone, with the minimum 2 A load on 5 V (power resistor), **never on the scanner first**: measure 5 V on CN2 (target 5.22–5.25 V) and 3.3 V, and find the hiss.
6. Only then on the scanner: 10 starts, counting how many succeed first time, and capture the rise on the DSO152; repeat with the ATX (A–B–A).
