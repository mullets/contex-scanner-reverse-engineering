# Open questions (815mfp)

1. Does the panel blink **Ready** 2x or **Wait** 2x? (decides camera board vs light profile)
2. What is the exact mechanism of the hard start with the original PSU: minimum load, ramp/sequence, J18 contact, ESR/VCC of the FAN4803, or heat damage? Candidates are plausible but none is proven.
3. Who generates the CPU reset (IC57, IC12, IC73, IC48 unread)? Is RESET pin 110 or 109?
4. Is the debug console on SIO0 (pins 129/131) or SIO1 (pins 112/118), and where is the physical connector?
5. Is J12 related to the console? (probably not)
6. Which camera header (J13-J16) is camera A, B, C, D?
7. Why does Windows report Code 10 on every PC and IM board? Scanner state, SBP-2 stack, or driver?
8. Real current per rail during operation.
9. Which firmware version is actually in the scanner's flash? All analysis was done on 6G_1094.
10. Year of manufacture of this unit (read the label).
11. Whether the Hawk-Eye G36 (HC68A) shares any interchangeable part with the 815mfp. No compatibility is shown.
12. The element between 5V_CAM and +5.
