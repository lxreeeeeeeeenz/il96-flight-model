# Sources and status

Status: **calculated only. Nothing here has been flight-tested in the simulator yet.** Simulator use only.

| Item | Value | Source | Trust |
|---|---|---|---|
| Approach speed / max landing mass | 140 kt / 175 t | [Civil Jet Aircraft Design data tables](https://booksite.elsevier.com/9780340741528/appendices/data-a/table-7/table.htm) | Good: gives CLmax 2.33, the same as the table lists |
| Take-off / landing field length | 2760 m / 1980 m | same | Good |
| Max cruise / long-range cruise | 486 kt / 459 kt | same | Good |
| Wing area, quarter-chord sweep | 391.6 m2, 30 deg | same | Good |
| Landing flaps / slats | 40 / 25 deg | [Ulyanovsk aviation school, aerodynamics course](https://lib.ulstu.ru/venec/2014/Starikov_4.pdf) | Good |
| Glide path sink rate | 2.5 to 3.5 m/s | same | Good |
| Flap/slat settings and speeds (KIAS) | 2/3 275, 3/25 264, 10/25 243, 25/25 210, 40/25 189 | [Baidu Baike](https://baike.baidu.com/en/item/%D0%98%D0%BB-96/1446067) | Weak: no citation. Treated as limits, which the page does not say |
| Fuel flow | 6700 kg/h | [ATO.ru](https://www.ato.ru/guide/aircraft/il-96-300) | Fair |

## Our assumptions
- Take-off CLmax 2.0 at 25/25, slat lift share, VR = 1.10 Vs, V2 = 1.20 Vs, V1 = VR - 4 kt.
- Clean CLmax is still the donor aircraft's. No IL-96 figure was found.
- Mass limit used for checks: 250 t.

## Open
- No flight manual found: real V1/VR/V2, VMO, MMO and flap retraction speeds are unknown.
- Cruise drag and fuel flow need an in-sim measurement before changing.
- Minimum control speeds are unknown: the FMC script uses low placeholders (V1 100 kt, VR and V2 105 kt).

## FMC
The 747-8 FMC keeps its speeds in its own code. `tools/il96_fmc.js` loads first and replaces those numbers when the aircraft is an IL-96; `tools/make_fmc_data.py` fills in the values. Tested outside the simulator against the FMC code, not yet in flight.

Flap angles must stay at the 747 values, because the FMC works out the lever position from them. The lift and drag scalars carry the IL-96 settings instead.
