# Cameras: step-by-step check and alignment (Contex manual)

*Translated from [docs/pt-BR/camera-alinhamento-passo-a-passo.md](../pt-BR/camera-alinhamento-passo-a-passo.md).*

Date: 7 Dec 2026. A summary, in our own words, of the procedures in Contex service manual FSG/MTM/001 (§4.1, §4.2, §5, §9.3, §9.6, §9.7, §10.1.8–10.1.14) and addendum FSG/MTM/002 (§4.1–4.3). The manual is not published here.

Problem at the time: **ERROR 32-144**, camera A does not find the stitch wire (0 wires); camera B finds the wire around pixel 1088. The PMB parameter expects the wires near pixel 1250. Camera A had already been removed and refitted once.

## 0. First of all: what the manual requires

- **A computer connected to the scanner with SCANtest 6 and Scanner Maintenance.** Every adjustment uses SCANtest 6's "software oscilloscope" (Test 9) and the automatic stitching (Test 11). **Without the FireWire link you cannot follow the manual.** That is why communication comes first.
- Our scanner's family in the manual: **Tx 36** (Cougar/Chameleon/Premier Tx 36). Paper targets:
  - Optical Adjustment Pattern **6779D127** (width, centre and vertical);
  - Focus Pattern **6779D216**;
  - SM Calibration Sheet **6799D116** (sheet 6779D126), for automatic stitching and calibration.
- The manual warns: **do not loosen any camera screw without the targets at hand.**
- Target scan width of each camera on the Tx 36: **466.7 mm**.

## 1. How the camera is mounted (to understand what may have moved)

- The camera sits on a base plate, held by **3 fixing screws** to a platform welded to the chassis.
- Two **guide pins** under the base plate go into two slots in the platform; springs pull the camera forward and to the left, pressing the pins against the left edge of the slots.
- **Scan Width Adjustment Screw**: pushes the camera forward and back.
- **Back-Plate** (with the CBI board and the CCD): 3 screws of its own; the **CCD Centering Lever** moves the CCD sideways; the **Vertical Tilt Levers** set the height of each end of the line.
- **Vertical position wheel** + **vertical alignment arm** moved by the **camera motor** (only camera A has a motor; B is fixed).
- **Focus**: ring or locking screw on the lens tube.

If camera A was removed and refitted without the targets, any of these may have changed: pins off their stop, width, centre, tilt or focus.

## 2. Check without a computer (can be done now, scanner off)

Just look and check, without loosening adjustment screws:
1. Are camera A's 3 fixing screws tight? Is the camera pushed forward and to the left, like B?
2. Are the guide pins inside the slots and against the left edge?
3. Is camera A's flat cable well seated at both ends?
4. Is the vertical alignment arm roughly parallel to the back-plate? Is the spindle's cylindrical nut in the arm's cut-out? Is the motor belt taut?
5. The stitch wire: intact, seated in the notches of both springs, with 2–2.5 mm deflection on each spring (§9.3). Glass and mirrors clean.
6. Photograph both cameras from above, from the same angle, to compare A with B.

## 3. The manual's sequence with the computer connected

Mandatory order, because the adjustments interfere with each other: **focus → width → centre → vertical → final check → Scanner Maintenance.** SCANtest 6 Test 27 is a wizard that walks through this same sequence.

### 3.1 Light profiles (check only)
SCANtest 6 → Test 9 → "Uncorrected" profile → green channel → Detail View "Light Profile" → choose the camera. Compare with the manual's figure for the Tx 36. The "Light Profile" view also **shows the image of the stitch wire**: this is where you see whether camera A sees the wire.

### 3.2 Focus (§4.2.4)
- Do not loosen the camera.
- Test 9 → "Corrected" (if the camera is far off, use "Uncorrected" and first do a rough focus and width adjustment with the optical target) → blue channel → "Light Profile".
- Feed the Focus Pattern until the 3.3 line-pairs/mm band shows.
- Loosen the focus lock and turn the lens adapter to the largest amplitude (about 5 divisions peak to peak).
- Criterion: minimum/maximum > 0.7 on each camera and > 0.8 at the seam between cameras.
- Addendum FSG/MTM/002 says: focus is optimised at the factory for all three colours; **only touch it if the width cannot be brought into tolerance.** After replacing the CBx board, check width first.

### 3.3 Scan width (§4.2.5)
- Optical target 6779D127, sub-pattern A, against the panel side and the back.
- Test 9 → "Uncorrected" → green → Detail View "Scan Width".
- Loosen just enough the camera's 3 screws and the back-plate's 3 screws.
- Turn the width screw until the count of units (black bars + white gaps) at the start and end of the line totals **6 ± 0.5**. One turn ≈ 0.6 unit.
- Tighten while pushing the camera forward and to the left.
- Check focus again.

### 3.4 CCD centre (§4.2.6)
- Same target and same view.
- Loosen the back-plate's 3 screws and move the centre lever until there are **3 units at the start and 3 at the end** (± 1).
- Tighten and check vertical.

### 3.5 Vertical position (§4.2.7)
- Optical target, sub-pattern B; Detail View "Vertical Positioning".
- Loosen the back-plate's 3 screws and move the tilt levers until **8 black bars show at both ends** of the line, keeping the centre.
- If you cannot get 8 at both ends: levers at nominal position (the one on the connector side horizontal, the other vertical), loosen the vertical arm lock and turn the vertical position wheel until 8 bars.
- Tighten and leave the vertical arm parallel to the back-plate: in Test 9, motor Forward/Reverse buttons (slow), or by hand on the spindle pulley with the motor removed.
- Maintenance tolerance: 4 to 12 bars in green; difference between ends less than 2 bars.
- If that still fails: addendum §4.1 (recentre the spindle nut) and §4.2 (camera tilt, aiming at 16 bars summing both ends).

### 3.6 Final check and stitching (§4.2.8, §5.2)
- Repeat the checks from 3.2 to 3.5.
- SCANtest 6 → Test 11 → insert the SM Calibration Sheet → "Vertical Alignment" → then "Horizontal Stitching".
- Run the full **Scanner Maintenance** (it also does vertical alignment, stitching and calibration).

## 4. What to do while there is no connection

- The mechanical check in section 2.
- Get the targets (6779D127, 6779D216) and sheet 6799D116, or note the manual's dimensions to reproduce the targets accurately at a print shop. This still needs study.
- The firmware has console commands with names related to camera and stitching: `show stitchwires`, `show adjust`, `get bgr line`, `osc view`, `cam param`, `motor start stop`. **Their effects have not yet been checked in the firmware** (they may move the motor or change parameters). Do not use them before analysis. If any is read-only, it could serve as an "oscilloscope" over the console and unlock the camera without SCANtest.

*Update (Dec 2026): the FireWire link now works (see [how we solved Code 10](firewire-code-10-how-we-solved-it.md)), so this sequence can be followed with SCANtest.*
