# Independent LD s4 transcription of the TIA audio (turichips#66)

Beru, 2026-11-29. Source: AtariAge `TIA_1A_400dpi_4.zip` (`https://atariage.com/2600/archives/schematics_tia/TIA_1A_400dpi_4.zip`), 14400 × 9845 px, sheet 4 "AUDIO CIRCUITS (2 REQD.)", rev E. Read with PIL crops. Not read from Towers or any emulator. Pixel coordinates are full-resolution (x, y). Model: `ref/tia_audio.py`, log `ref/tia_audio.log`.

**Status: PARTIAL. The netlist below does not close into the SPG mode table (see §6). Treat §6.10's three [check] items as still open.**

## 0. Reading conventions found on this sheet
- Every gate in the noise generator faces **left**: the rounded/bubbled side is the output, inputs are on the right (flat/concave) side. Bubble = inversion. NOR shapes with a bubble at the pointed side.
- **Plane wires** (long horizontal or vertical wire, resistor `A` at one end, arrow at the other): a NOR of the lines that cross it at a ⊕. Rule used: the line that carries the ground tick (⊥) is the gate. A dashed ⊕ is read like a solid one (size difference, not logic).
- `D1` boxes = the LD s1 D1 cell (one bit through both clock phases). `S̄/R̄/Q/Q̄` boxes = the LD s1 DL set/reset latch.
- Open-circle feet on a wire (e.g. (8590,4107)) are read as connections. Unverified.

## 1. Clock path (AUDIO FREQUENCY DIVIDER, x 3000–8200, y 700–2300)
- AΦ1 → inverter (A) → NOR B (output **TΦ1**); AΦ2 → inverter → NOR B (**TΦ2**) (≈(3950,1300) to (4500,1500)). Each NOR has a second input from the AUDF counter block through a pass transistor and a keeper inverter (*), at (≈4450–5200, 1500–1750). **Which counter signal gates TΦ1/TΦ2: unread.**
- TΦ2 runs to x≈7050, down to y≈2134 and right (clock line "2"); TΦ1 to y≈2254 (clock line "1"). Each D1 cell takes both lines (pins at the cell tops).
- **AUDF register + counter** (blocks at x≈3350–4350, y≈1800–4200): the drawing shows a 5-row × 2-column box with **no internals**. The only gate-level content is the "TYPICAL CELLS BOTH 5 PLACES (×2)" at (1300–4400, 7550–8300): a register cell (write pass transistor, inverter latch, Q and Q̄) and a counter cell (series pull-down stacks from the register bit and vertical bus lines, two NOR gates, three pass transistors, a keeper inverter). **The carry/compare/reload wiring between the 5 cells is not drawn: UNREAD.** So the AUDF reset/compare and the phase of its output vs the audio clock cannot be read from LD s4. The model assumes ÷(AUDF+1) only for the output column of the table.

## 2. Five-stage shift chain "n1…n5" (D1 cells, y≈2490)
Cells at x ≈ 7276, 7684, 8092, 8488, 8896; outputs (taps) n1…n5 at x ≈ 7485, 7893, 8284, 8704, 9112. Data runs left to right. Input of D1#1 = inverter output of **G0** (below).
- N5 = inverter of n5 taken through a TΦ1 pass transistor at (9400–9500, 2440) (so N5 is a sampled copy of ¬n5, valid in TΦ1).
- Inverters: ¬n3 (T1, vertical x≈8428 down to ≈ (8428,4410)), ¬n4 (to plane wire UP1).

## 3. Feedback logic (all left-facing; AUDC nets a = upper output of the D0 register box at (6834, 5263), b = upper output of the D1 box at (6973, 5380); both also feed row lines of the decode plane)
- **M2 = NOR(a, b)** (NC1 at ≈(8550,3600)).
- **NB1 = NOR(¬n3, M2)**; **AND2 = M2 · Q9**; **M = NOR(NB1, AND2)** (NA1 ≈ (8000,3600)). AND2's second input is the long line from Q9 (y≈4412, to (12750,5030)).
- **NOR1 = NOR(n5, M)**; **AND1 = n5 · M** (x≈7050–7300, y≈3330–3400).
- **UP2** (lower plane wire, arrow ←, resistor at right, y≈3160): NOR of ⊕ gated by n1, n2, n3, n4, n5 and G3. **G3 = NOR(a, b, UW1)** (up-facing, output at the top at (9120,3420), ⊕ on UP2; its third input is the line (9190,3590)→(10066,3590)→ down to UW1).
- **G0** (up-facing, wavy input edge, ≈(6700–6950, 3300–3500)) = NOR of four legs: L1 = C1 (long line at x≈6752 → (7000,4210)… → plane column C1), L2 = NOR1, L3 = AND1, L4 = UP2. Output → inverter → D1#1. So **n1_next = C1 + NOR1 + AND1 + UP2**, and NOR1 + AND1 = XNOR(n5, M).
- **UP1** (upper plane wire, arrow →, y≈3052): NOR of ⊕ gated by n1, n2, n3, ¬n4, a, ¬b (a: vertical x≈9570; ¬b: inverter K at ≈(9700,3380)).
- **G1 = NOR(N5, ¬a, ¬b)** (J1 inverter of a at ≈(9570,2790)), at (9500–9700, 2600–2800).
- **G2 = NOR(G1, ¬b, UP1)** at (9900–10300, 2780–2900); output → TΦ1 pass transistor (≈(10970,2850)) → NOR with the inverse of TΦ2 (vertical x≈11000 from the TΦ2 line) → inverter **E** at (≈11300,2850) → clock bus of the Q6…Q9 boxes (y≈4650, x 10300–12400). Whether Q6…Q9 advance on G2 high or low: **UNREAD** (box clock polarity; model parameter `qclk`).

## 4. Four-stage SR chain Q6…Q9 (DL boxes, x≈10800–12400, y≈4570–4790)
- Q6: S̄ = ¬P (inverter at (10300,4640)), R̄ = P (P = plane wire at y≈4835, NOR of C1…C5). So Q6 = P when clocked.
- Q7 box S̄ ← Q6 pin Q, R̄ ← Q6 pin Q̄ (and likewise Q8 ← Q7, Q9 ← Q8). Nets: top row (y≈4620) carries Q, bottom row (y≈4760) carries Q̄; Q̄6 and Q̄8 are tapped.
- **UW1** (y≈4920, ←, resistor at right): NOR of ⊕ gated by Q̄6, Q7, Q̄8, Q9. **UW2** (y≈5000, ←): NOR of ⊕ gated by Q6, Q7, Q8.
- **GE = NOR(Q8, Q9)**, **AND3 = Q8 · Q9**, **GF = NOR(UW1, GE, AND3)** (left-facing, ≈(10100–10500,5320–5450)); output → row **R_a** → column C2.
- **GD = NOR(UW2, Q8)** (≈(10300–10500,5190–5330)); output → row → column C3.
- Q9 Q̄ pin → vertical x≈12750 up to the four AUDV gates (x≈12630, y 2540–3250 region); each AUDV gate = NOR(L-latch output, that line). Polarity of the L latches' output: **UNREAD**. The model takes `aud = AUDV when Q9 = 1`.

## 5. AUDC decode plane (x 9500–9900, y 5690–6450; column pull-ups at y≈6600)
Columns C1…C5 at x ≈ 9565, 9655, 9730, 9810, 9890; each = NOR of the rows with a ⊕ in that column. Rows and their ⊕ (read at 1:1, `p3.png`):
| Row | y | Source | Columns |
|-----|---|--------|---------|
| D0 | 5808 | D0 box upper output | C1 |
| D1 | 5925 | D1 box upper output | C1 |
| D2u | 6035 | D2 box upper output | C1, C2, C5 |
| D2l | 6162 | D2 box lower output | C3, C4 |
| D3u | 6318 | D3 box upper output | C1, C2, C4 |
| D3l | 6440 | D3 box lower output | C3, C5 (the line may also touch C1's lower segment: unread) |
| R_a | 5690 | GF | C2 |
| (row) | 5450 | GD | C3 |
| (row) | 5200 | Q̄6 | C4 |
| (row) | 5065 | N5 (via (10455,2475)→(10455,4680)→row) | C5 |
**P = NOR(C1…C5)** (plane wire, y≈4835) → Q6.
**Unread: which AUDC register output (upper/lower) is Q and which is Q̄.** Only the D2 and D3 boxes use both. The model assumes upper = Q (parameter `pol`).

## 6. Result of the model and what is not closed
`ref/tia_audio.log` (pol 0, qclk 0) period per AUDC code (shift ticks, before the AUDF divider):
see PR description for the table. Under none of the four (pol, qclk) combinations does the transcription give SPG's 4-bit poly (15) or 9-bit poly (511). **So at least one gate, tap or polarity above is misread or an input I marked unread matters.** Not fixed by tuning.

## 7. Unread list
1. AUDF counter internals (carry, compare, reload) and its output phase vs AΦ1/AΦ2.
2. Which counter signal gates TΦ1/TΦ2.
3. Polarity of the AUDC register outputs (upper = Q or Q̄) and of the AUDV latch outputs.
4. Clock polarity/phase of the Q6…Q9 DL boxes and of E.
5. The open-circle feet (NC1, NB1) and the D3l/C1 junction.
6. Where the left-going wire at (10066,3707) ends (read as UW1 → G3 third input).
