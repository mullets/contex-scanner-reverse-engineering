# English print masters compared with the Portuguese originals

The three English sheets retain the original page sizes, vector paths and non-text page commands. R24 also retains all 149 numeric text positions and the embedded sRGB profile of the IT8 artwork. The English captions change raw pixels inside the marker and IT8 acquisition windows. Those differences did not change the decoded marker, sampled color grids or simulated adjustments in the cases below.

| Sheet | Check | Result |
|---|---|---|
| R03, 1,100 × 120 mm | 118 drawings and a 20 mm strip centered at 60 mm, rendered at 1,200 ppi | Identical |
| R01, 1,066.8 × 240 mm | 17 drawings, 3,480 central bars and a 20 mm strip centered at 120 mm, rendered at 1,200 ppi | Identical |
| R24, 1,066.8 × 600 mm | 4,595 drawings and 20 central windows covering both positions and all ten counter phases at 424 ppi | Identical |
| R24, dynamic camera projection | 156 frame references in the main run and 156 in the extra acquisition control | All 312 match the original frame hashes |
| R24, marker | Eight geometries, each with and without prior Test 11 adjustment | 16/16 returned class 2, version 2 and `IT8DATA.it8` |
| R24, native color routines | Cases `050pp` and `100np`, with both adjustment histories | Four runs reached state `0x16`. Both modes matched in each run |

The frame count includes repeated observations of the same buffer. It covers 105 distinct combinations of geometry, position and window. The English Test 11 comparison reprojects the recorded camera states and checks what the algorithm would receive. Only the marker and color comparisons rerun original Scanner Maintenance 02747 x86 routines on the English PDF.

The English marker window differs by 31,158 grayscale pixels and the IT8 source region by 35,121 RGB pixels. The 3,393-column IT8 source includes the fractional edge column before sampling to the 3,392-column input. The automatic locator and extraction used both translated captions. In the four simulated color runs, both initial and verification grid hashes, float and quantized matrices, device requests and final RAM contents matched the original results. ALE was 2.060695 in mode 1 and 9.015840 in mode 2, below the simulated limit of 20. The test uses modeled optical and color response. It cannot establish physical feed, printed color accuracy or acceptance by a real scanner.

## Checking the records

From the comparison root, run `python -B bilingual/verificar.py`. This standard-library check reads the three print masters in each of `kit/` and `en/`, the Portuguese records in `r42/`, and the saved English evidence. It requires no executable from the manufacturer.

## Repeating the comparison

Keep the original folder structure. The first two commands need PyMuPDF, NumPy and SciPy. The last two also require the local firmware, Scanner Maintenance, IT8 reference and Unicorn environment used by `kitSM/ensaio.py`. The scripts write records only to this directory. Device calls and persistence are simulated in memory.

```sh
python -B bilingual/comparar.py
python -B bilingual/projecoes.py
python -B bilingual/marcadores.py
python -B bilingual/conferir_sm.py
python -B bilingual/verificar.py
```

`geometria.csv` and `rasters.csv` hold the document and window hashes. `projecoes.csv` lists frame comparisons. `marcadores.csv` records native identification results. `sm.csv` summarizes the four English color runs in `sm_en.jsonl`. The code `hp` indicates direct maintenance and `todos` includes the preceding Test 11 adjustment.
