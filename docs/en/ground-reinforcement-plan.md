# HP 815mfp ground reinforcement — plan (15 Dec 2026)

*Translated from [docs/pt-BR/terra-reforco-plano.md](../pt-BR/terra-reforco-plano.md).*

Already done (test log): IMDB screwed and grounded to the chassis (7 Dec; GND_T1 × chassis fell from 20–70 mV and voltages stabilised, but the login did not appear); PC and scanner on the same power strip (14 Dec); new 1.5 m FireWire cable.

## 1. Measure before touching anything (scanner on and in NOT_READY, multimeter on mV DC and then mV AC)
| # | Between | Expected | Note |
|---|---|---|---|
| A | "G" of the supply's CN3 × chassis (near the supply) | < 10 mV | |
| B | J18 blue wire (main-board side) × chassis (near the board) | < 10 mV | |
| C | IMDB GND_T1 × chassis | < 10 mV (before the screw: 20–70 mV) | |
| D | J701 pin 3/4 of each camera × J18 blue wire | < 10 mV | |
| E | Scanner FireWire connector shell × PC case (cable connected) | < 10 mV; also note AC | |
| F | Socket earth × neutral (only if you know how to measure it safely) | a few V AC | |
Any pair showing tens of mV points to where reinforcement is needed.

## 2. Reinforcement (reversible), everything unplugged and C5 discharged
1. **Supply → chassis:** check the PPQ's mounting screws (FG earth goes through the case). Scrape paint/oxide under the heads, use a toothed washer.
2. **Main board:** all screws and standoffs in place, clean contact.
3. **Supply common → chassis:** a 1.5–2.5 mm² wire from CN3's "G" (or J18's common) to a chassis screw near the main board, with a ring terminal and toothed washer.
4. **J18:** measure each blue wire in ohms (end to end). If any is above ~0.1 Ω or the crimp is loose, redo it or add a parallel wire.
5. **Cameras:** check the CBI board screws and the earth contact of the flat cables.
6. **Socket:** use a 3-pin socket with real earth; PC and scanner on the same strip (done).

## 3. After the reinforcement
Repeat measurements A–E. Then: cold start (PPQ supply) and FireWire test on XP with the J12 console logging. Note whether any login line appears.

Safety: never touch the supply's primary; DSO152 on battery only (no USB) whenever the clip is not on the common.

*Dec 2026: FireWire was solved by speed (S100), not grounding — see [how we solved Code 10](firewire-code-10-how-we-solved-it.md).*
