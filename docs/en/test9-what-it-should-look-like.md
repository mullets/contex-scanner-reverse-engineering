# SCANtest 6, Test 9: what it should look like (HP 815mfp)

*Translated from [docs/pt-BR/test9-como-deve-ficar.md](../pt-BR/test9-como-deve-ficar.md).*

15 Dec 2026. Quick guide to check the stitch between cameras A and B.

![Cameras A and B in the scanner and on screen](../../hardware/maps/cameras/cameras-a-b-scanner-e-tela.png)

![Test 9: right and wrong](../../hardware/maps/cameras/test9-certo-e-errado.png)

## Which camera is which

- **[fact, manual FSG/MTM/002 and Test 9]** Camera **A**: operator-panel side, **motorised** (in Test 9 the motor buttons are only enabled with A). Camera **B**: opposite side, **fixed**.
- **[fact]** In Test 9 the upper trace shows A on the left and B on the right, with a gap without data between them. The lower frames show the end of A and the start of B.

## What to look for (without the optical target)

1. Lamp on and warmed up (1 h).
2. Test 9 → Corrected → green → Light Profile.
3. Right: a high, flat trace on both cameras, with **one** narrow notch (3–4 px) at the end of A and **one** at the start of B. Those notches are the stitch wire.
4. Wrong: B shows the notch and A does not. **[deduction]** The wire fell into A's mask (pixel > 9714) or outside the search window; the fix is camera A's centre lever (see the [step-by-step](camera-alignment-step-by-step.md), 3.4).
5. Three notches on B (as in boot 7) point to a bad background behind the wire (white plate bent or with a seam).

## Numbers

| Item | Camera A | Camera B | Source |
|---|---|---|---|
| Useful pixels | 676–9713 | 965/966–10002 | log 1627 and SCANtest reference |
| Wire, factory reference | ~9620 | ~1080 | SCANtest 6 file `G6C2W42_OpticalAdjustpattern.CON` (2 cameras, 42") |
| Wire, PMB default | 9600 | 1250 | log 1627 |
| Wire found on this unit | none (7 Dec, probably without a good lamp) | 1088 | logs of 7 Dec |
| Adjust level / wire threshold | 230 / 170 | 230 / 170 | log 1627 |

**[fact]** In the reference file, A's wire sits only ~90 px from the mask: little margin.

## Save and Load in Test 9

- **Save** (Save Light Profile File): writes the screen to a `*_LPF.CON` file on the computer. Safe; save before and after each adjustment.
- **Load / Reference Image**: only opens a file to compare on screen. The `*_OpticalAdjustpattern.CON` files are traces **with the optical target** on the bed; without the target, the bars do not appear. For this scanner the right one is **G6C2W42**.
- **Careful (another test, Basic Calibration):** "Restore Light Profiles to scanner" and "Save to Flash" write to the scanner's flash. Do not use without a decision.

The reference file belongs to Contex/HP and is not published here; only the positions were noted.

## More drawings (15 Dec, 19:33)

- Who is who, what each camera sees and how it shows in Test 9: ![](../../hardware/maps/cameras/cameras-a-b-tudo.png)
- Camera adjustments and what each one changes: ![](../../hardware/maps/cameras/ajustes-da-camera.png)
- Effect of camera A's centre lever in Test 9: ![](../../hardware/maps/cameras/test9-efeito-do-centro.png)
- Parallax: why A and B see the wire against different points of the background: ![](../../hardware/maps/cameras/paralaxe-fio-fundo.png)

Facts: side, motor, connector, serial number, useful pixels, wire position. Deductions: field of ~640 mm, overlap of ~140 mm, pixel direction, centre-lever effect and parallax (from manual §5.1).

*Drawing labels are in Portuguese.*
