Draft reply for the Copytechnet thread "HP Designjet 815mfp Wide Format Scanner WON'T TURN ON! HELP!"
(https://www.copytechnet.com/forum/technical-forums/fax-printer-technical-discussion/hp/70307-hp-designjet-815mfp-wide-format-scanner-won-t-turn-on-help)
Status: waiting for Rafael's approval of the text. Not posted.

---

Hi Plotterguy, Kiran and all,

Reviving this one because we have the same machine with the same two symptoms, and this thread is where we got the "unplug and replug the main board power" trick.

On our 815mfp (Contex GB67M) the original supply (Mean Well PPQ-1003D, already recapped) often does not start the scanner. Unplugging and replugging the main board power connector (J18) with AC on gets it to boot, like post #10 describes. With a PC ATX supply it started first time. Our rails measure inside the manual limits on a good start (+3 = 3.23 V, +5 = 5.03 V, 5V_CAM = 5.27 V, 12V_CAM = 12.19 V), so we think it is a start-up/load-sequence problem in the supply, not a wrong DC level. We have not scoped the start-up or the ripple yet.

Separately, the panel never sees the scanner: Code 10 in Windows, on three PCs, two FireWire interface boards, Win2000 and XP. The scanner itself boots, the FireWire board is detected and the PC reads the device name, but the SBP-2 login never succeeds.

A colleague's 815mfp worked fine, sat unused for a while, and then would not start, the same start-up problem as ours. One of his interface boards also had corrosion on its connector.

Questions:
1. Plotterguy, did you ever find the cause on your two units? Was it the supply, the SUC (main) board, or the interface board?
2. Kiran, when you replaced the supply on these, did it also cure "No scanner found", or only the start-up?
3. Has anyone measured the PPQ-1003D start-up on a scope, or knows which parts usually fail in it?

Everything we have (service console wiring, logs, measurements) is in https://github.com/mullets/contex-scanner-reverse-engineering. Thanks!
