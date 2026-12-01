#!/usr/bin/env python3
"""TIA audio, one channel (spec section 6.10), from Igris's reading of LD s4
(TIA 1A rev E, AtariAge TIA_1A_400dpi_4.zip, 14400 x 9845 px), turichips#84,
2026-12-01.  Gate list: Beru's transcription ref/tia_audio_transcription.md
(turichips#66), with ONE correction read from the scan (LD s4 C2-B2):

  The four Q6..Q9 boxes are INVERTING stages.  Each box is S/R with active-low
  inputs; box k+1 takes S-bar from box k's Q pin and R-bar from its Q-bar pin,
  so box k+1's Q = NOT box k's Q.  The drawing's labels alternate pins
  accordingly: "Q6" sits on box 6's Q-bar pin, "Q7" on box 7's Q, "Q8" on
  box 8's Q-bar, "Q9" on box 9's Q.  The labelled nodes s6..s9 therefore form a
  plain shift register:  s6 <- NOT P,  s7 <- s6,  s8 <- s7,  s9 <- s8.
  (#66's model shifted the box Q pins non-inverting: that is why it did not close.)

Every tap below is written on the labelled nodes s6..s9 (box pin in brackets):
  UW1 = NOR(s6 [Qb6], s7 [Q7], s8 [Qb8], s9 [Q9])        = 1 iff s6..s9 = 0000
  UW2 = NOR(~s6 [Q6], s7 [Q7], ~s8 [Q8])
  GE  = NOR(~s8 [Q8], s9 [Q9]),  AND3 = ~s8 & s9,  GF = NOR(UW1, GE, AND3)
  GD  = NOR(UW2, ~s8 [Q8])
  plane row "Q6" = s6 [Qb6] (column C4);  AND2 and the output use s9 [Q9 / Qb9].

Two polarities #66 left open are settled here:
  qclk : the Q-chain clock E = inverting superbuffer of NOR(G2s, NOT T-phi2), G2s =
         G2 through a T-phi1 pass gate.  E has an edge only in a T-phi2 with G2s = 0,
         so the chain steps iff G2 = 0: read from the drawing, not fitted.
  pol  : the AUDC register's upper output is the true bit.  Settled by SPG p.43:
         the complement reading maps the mode table onto the wrong codes (run with
         --variants).

Run: python3 docs/2600/audio_sim.py [--variants]
"""
import sys


def NOR(*a):
    return int(not any(a))


def nets(n, s, audc, pol=0):
    """Combinational nets of one channel.  n = [n1..n5], s = [s6..s9], audc = 0..15.
    Returns (n1_next, G2, P).  N5 is NOT n5 (n5 -> T-phi1 pass gate -> inverter)."""
    u = [((audc >> i) & 1) ^ pol for i in range(4)]   # AUDC register upper outputs
    a, b, u2, u3 = u
    n1, n2, n3, n4, n5 = n
    s6, s7, s8, s9 = s
    N5 = 1 - n5
    # five-bit side (#66 section 3; closure-checked)
    G1 = NOR(N5, 1 - a, 1 - b)
    UP1 = NOR(n1, n2, n3, 1 - n4, a, 1 - b)
    G2 = NOR(G1, 1 - b, UP1)
    UW1 = NOR(s6, s7, s8, s9)
    G3 = NOR(a, b, UW1)
    UP2 = NOR(n1, n2, n3, n4, n5, G3)
    M2 = NOR(a, b)
    M = NOR(NOR(1 - n3, M2), M2 & s9)                 # M = NOT(M2 ? s9 : n3)
    C1 = NOR(a, b, u2, u3)
    G0 = NOR(C1, NOR(n5, M), n5 & M, UP2)
    # four-bit side and the AUDC plane (LD s4 B3-B2)
    UW2 = NOR(1 - s6, s7, 1 - s8)
    GF = NOR(UW1, NOR(1 - s8, s9), (1 - s8) & s9)
    GD = NOR(UW2, 1 - s8)
    C2 = NOR(u2, u3, GF)
    C3 = NOR(1 - u2, 1 - u3, GD)
    C4 = NOR(1 - u2, u3, s6)
    C5 = NOR(u2, 1 - u3, N5)
    P = NOR(C1, C2, C3, C4, C5)
    return 1 - G0, G2, P


def shift_q(s, P, chain_inverting=True):
    if chain_inverting:
        return [1 - P, s[0], s[1], s[2]]
    # #66 reading, kept only to show that it fails: box Q pins T shifted non-inverting
    t = [1 - s[0], s[1], 1 - s[2], s[3]]
    t2 = [P, t[0], t[1], t[2]]
    return [1 - t2[0], t2[1], 1 - t2[2], t2[3]]


def step(n, s, audc, chain_inverting=True, pol=0, qclk=0):
    """One noise-clock step (one divider match).  Returns (n', s', qstep)."""
    n1n, G2, P = nets(n, s, audc, pol)
    nn = [n1n] + list(n[:4])
    if G2 != qclk:
        return nn, list(s), False
    return nn, shift_q(s, P, chain_inverting), True


def run(audc, n, s, steps, **kw):
    out, qs = [], []
    for _ in range(steps):
        out.append(s[3])                              # output bit = s9 (box 9 Q pin)
        n, s, q = step(n, s, audc, **kw)
        qs.append(q)
    return out, qs, n, s


def cycle(audc, n, s, **kw):
    """Run to the terminal cycle; return (transient, list of (out, qstep) in the cycle)."""
    seen, trace = {}, []
    t = 0
    while True:
        key = (tuple(n), tuple(s))
        if key in seen:
            t0 = seen[key]
            return t0, trace[t0:], key
        seen[key] = t
        o = s[3]
        n, s, q = step(n, s, audc, **kw)
        trace.append((o, q))
        t += 1


def runs(bits):
    """Number of runs (maximal blocks of equal bits) around one period."""
    p = len(bits)
    return sum(1 for i in range(p) if bits[i] != bits[i - 1]) or 1


def canon(bits):
    p = len(bits)
    return min(tuple(bits[i:] + bits[:i]) for i in range(p))


# SPG p.43 (AUDC0/AUDC1 table), the mode names, and what each name requires.
SPG = {
    0: "set to 1", 1: "4 bit poly", 2: "div 15 -> 4 bit poly",
    3: "5 bit poly -> 4 bit poly", 4: "div 2 : pure tone", 5: "div 2 : pure tone",
    6: "div 31 : pure tone", 7: "5 bit poly -> div 2", 8: "9 bit poly (white noise)",
    9: "5 bit poly", 10: "div 31 : pure tone", 11: "set last 4 bits to 1",
    12: "div 6 : pure tone", 13: "div 6 : pure tone", 14: "div 93 : pure tone",
    15: "5 bit poly div 6",
}


def minper(bits):
    L = len(bits)
    return next(q for q in range(1, L + 1) if L % q == 0 and bits == bits[:q] * (L // q))


def check_name(code, full, qs):
    """Failures of one state cycle against SPG's mode name.  full = output bit
    before each step around the state cycle, qs = whether the Q chain stepped."""
    L = len(full)
    p = minper(full)
    bits = full[:p]
    ones, r = sum(bits), runs(bits)
    rate = sum(qs) / L                                   # Q steps per noise clock
    qbits = [full[(i + 1) % L] for i in range(L) if qs[i]]   # s9 after each Q step
    name = SPG[code]
    bad = []

    def need(cond, what):
        if not cond:
            bad.append(what)
    if name.startswith("set"):
        need(set(bits) == {1}, "constant 1")
    elif name.endswith("pure tone"):
        N = int(name.split()[1])
        need(p == N and r == 2, f"pure tone of period {N} (got period {p}, {r} runs)")
    elif name in ("4 bit poly", "5 bit poly", "9 bit poly (white noise)"):
        k = int(name[0])
        need(p == 2 ** k - 1 and ones == 2 ** (k - 1) and r > 2,
             f"m-sequence of period {2**k-1} with {2**(k-1)} ones (got {p}, {ones}, {r} runs)")
    elif name.endswith("-> 4 bit poly"):
        # the 4-bit chain steps on a clock taken from the 5-bit counter, and its own
        # output sequence (one bit per Q step) is the 15-bit m-sequence
        qp = minper(qbits)
        need(qp == 15 and sum(qbits[:15]) == 8 and p == 465,
             f"4-bit poly on a 5-bit-derived clock, period 465 (got {p}, Q-seq period {qp})")
        want = 2 / 31 if name.startswith("div 15") else 16 / 31
        need(abs(rate - want) < 1e-9, f"Q-step rate {want:.4f} (got {rate:.4f})")
    elif name == "5 bit poly -> div 2":
        alt = all(qbits[i] != qbits[i - 1] for i in range(len(qbits)))
        need(p == 31 and alt and abs(rate - 16 / 31) < 1e-9,
             f"toggle once per 5-bit-poly Q step, period 31 (got {p}, rate {rate:.4f})")
    elif name == "5 bit poly div 6":
        qp = minper(qbits)
        need(p == 93 and abs(rate - 16 / 31) < 1e-9 and qp == 6 and runs(qbits[:6]) == 2,
             f"div-6 pure tone on the 5-bit-poly Q clock, period 93 (got {p}, Q-seq {qp})")
    return bad


def all_states():
    for x in range(512):
        yield [(x >> i) & 1 for i in range(5)], [(x >> (5 + i)) & 1 for i in range(4)]


def closure(verbose=True, **kw):
    """Check all 16 codes from all 512 (n, s) states.  Returns the failure count."""
    fails = 0
    for code in range(16):
        cycles, tmax = {}, 0
        for n, s in all_states():
            t0, tr, _ = cycle(code, n, s, **kw)
            tmax = max(tmax, t0)
            full = [o for o, _ in tr]
            p = minper(full)
            cycles.setdefault(canon(full[:p]), (full, [q for _, q in tr]))
        bad = []
        for full, qs in cycles.values():
            bad += check_name(code, full, qs)
        fails += bool(bad)
        if verbose:
            full, qs = next(iter(cycles.values()))
            p = minper(full)
            show = ''.join(map(str, full[:p]))[:40] + ('...' if p > 40 else '')
            print(f"AUDC {code:2d}  {SPG[code]:25s} period {p:3d}  ones {sum(full[:p]):3d}  "
                  f"Q steps/clock {sum(qs)}/{len(full)}  lead-in <= {tmax:2d}  "
                  f"{'OK ' if not bad else 'FAIL'} {show}")
            for b in bad:
                print("        ", b)
            if len(cycles) > 1:     # information, not a failure: every cycle passes above
                desc = []
                for full, _ in cycles.values():
                    b = full[:minper(full)]
                    desc.append(f"{sum(b)} ones / {len(b) - sum(b)} zeros")
                print(f"         {len(cycles)} output cycles depending on the start state "
                      f"(each passes): " + "; ".join(desc))
    return fails


# ---------------------------------------------------------------------------
# Colour-clock schedule (spec 6.10).  A-phi pulses on a line without RSYNC
# (section 4.1 table): A-phi1 high CLK 4-8 and 76-80, A-phi2 high CLK 36-40 and
# 148-152.  Events are (clk, 'A1'|'A2').
LINE_EVENTS = [(4, 'A1'), (36, 'A2'), (76, 'A1'), (148, 'A2')]


class Channel:
    """Event model of one channel; spec 6.10 'Timing' bullets, in order."""

    def __init__(self, audc=0, audf=0, audv=15):
        self.audc, self.audf, self.audv = audc, audf, audv
        # reset state (spec section 5, Decision): all poly nodes 0, divider 0,
        # match latches 0, T-phi1 samples = what a T-phi1 would sample now.
        self.n, self.s, self.v, self.Y, self.Z = [0] * 5, [0] * 4, 0, 0, 0
        self.sample()

    def sample(self):                       # T-phi1: D1 inputs, N5, G2 through pass gates
        n1n, G2, _ = nets(self.n, self.s, self.audc)
        self.n_in = [n1n] + self.n[:4]
        self.N5 = 1 - self.n[4]
        self.qstep_s = (G2 == 0)

    def event(self, kind):
        """Returns True if the output may change at the end of this pulse."""
        if kind == 'A1':
            if self.Z:                      # T-phi1 = A-phi1 . (match latched at last A-phi2)
                self.sample()
            self.Y = int(self.v == self.audf)   # compare sampled in A-phi1
            return False
        # A-phi2
        self.Z = self.Y                     # match -> second stage; R = Z
        X = self.Z
        self.v = 0 if X else (self.v + 1) & 31
        if not X:
            return False
        # T-phi2 = A-phi2 . X.  Five-bit chain: outputs take the T-phi1 samples.
        # Q chain: box clock E has its edge at the end of T-phi2 iff G2 sampled 0;
        # P uses N5 (T-phi1 sample) and s as they stand.
        self.n = self.n_in
        if self.qstep_s:
            # P: N5 is the T-phi1 sample; s and AUDC as they stand at the clock edge
            _, _, P = nets([0, 0, 0, 0, 1 - self.N5], self.s, self.audc)
            self.s = shift_q(self.s, P)
        return True

    def out(self):
        return self.audv if self.s[3] else 0


def clk_trace(audc, audf, lines):
    """Per-CLK output bit (s9) for `lines` plain lines from reset.  The Q chain
    changes at the END of the T-phi2 pulse (box clock E rises then), 4 CLK after
    the A-phi2 start; the five-bit chain changes at its start."""
    ch = Channel(audc, audf)
    trace, hold, until = [], None, -1
    for ln in range(lines):
        for c in range(228):
            for t, k in LINE_EVENTS:
                if t == c:
                    before = ch.s[3]
                    ch.event(k)
                    if k == 'A2':
                        hold, until = before, c + 4
            trace.append(hold if c < until else ch.s[3])
        until -= 228
    return trace


def clk_vs_ticks():
    """The event model, read once per noise clock, equals the step() sequence."""
    bad = 0
    for code in range(16):
        for F in (0, 1, 5, 31):
            ch = Channel(code, F)
            n, s = [0] * 5, [0] * 4
            ref, _, _, _ = run(code, n, s, 600)
            got = []
            while len(got) < 600:
                for t, k in LINE_EVENTS:
                    if k == 'A2' and ch.Y:
                        got.append(ch.s[3])
                    ch.event(k)
            if got[:600] != ref:
                bad += 1
                print(f"  clk model != step model: AUDC {code} AUDF {F}")
    return bad


def rsync_events(c):
    """A-phi pulses for a line in which RSYNC is written in CPU cycle c (spec 4.2:
    write Phi2 falls at CLK 3c+3, new origin at N = 3c+6).  A pulse whose decode
    state (pulse start - 4) is reached by CLK 3c+3 happens; later ones are lost;
    the new line's A-phi1 comes at N+4.  Returned events are in the OLD line's
    clock and may exceed 228 (they belong to the next line's start)."""
    N = 3 * c + 6
    evs = [(t, k) for t, k in LINE_EVENTS if t - 4 <= 3 * c + 3 and t <= N + 3]
    return evs, N


def rsync_check():
    """Every RSYNC cycle c: the event sequence never has two A-phi2 without an
    A-phi1 between them, and a doubled A-phi1 changes nothing (state after the
    line equals the state with the duplicate A-phi1 removed), for every AUDC,
    AUDF 0/1/31, starting from 40 different channel states."""
    bad = doubled = 0
    import random
    rnd = random.Random(84)
    for c in range(76):
        evs, N = rsync_events(c)
        seq = [k for _, k in evs] + ['A1']            # the new line's A-phi1 at N+4
        if any(seq[i] == seq[i + 1] == 'A2' for i in range(len(seq) - 1)):
            bad += 1
        dedup = [k for i, k in enumerate(seq) if not (k == 'A1' and i and seq[i - 1] == 'A1')]
        if dedup != seq:
            doubled += 1
        for code in range(16):
            for F in (0, 1, 31):
                for _ in range(40):
                    a, b = Channel(code, F), Channel(code, F)
                    st = (rnd.choices((0, 1), k=5), rnd.choices((0, 1), k=4),
                          rnd.randrange(32), rnd.randrange(2), rnd.randrange(2))
                    for ch in (a, b):
                        ch.n, ch.s, ch.v, ch.Y, ch.Z = list(st[0]), list(st[1]), st[2], st[3], st[4]
                        ch.sample()
                    for k in seq:
                        a.event(k)
                    for k in dedup:
                        b.event(k)
                    if (a.n, a.s, a.v, a.Y, a.Z, a.n_in, a.N5, a.qstep_s) != \
                       (b.n, b.s, b.v, b.Y, b.Z, b.n_in, b.N5, b.qstep_s):
                        bad += 1
    return bad, doubled


def main(argv):
    print("# SPG p.43 closure, LD s4 reading of spec 6.10 (all 512 start states per code)")
    f = closure()
    print(f"# closure failures: {f} of 16 codes")
    if '--variants' in argv:
        for label, kw in (("#66 non-inverting Q chain", dict(chain_inverting=False)),
                          ("AUDC upper output = complement (pol 1)", dict(pol=1)),
                          ("Q chain steps on G2 = 1 (qclk 1)", dict(qclk=1))):
            print(f"# variant: {label}: {closure(verbose=False, **kw)} of 16 codes fail")
    b = clk_vs_ticks()
    print(f"# colour-clock event model vs step model (16 codes x AUDF 0,1,5,31, 600 steps): "
          f"{b} differences")
    r, d = rsync_check()
    print(f"# RSYNC in cycle c = 0..75: {d} of 76 give a doubled A-phi1; "
          f"double A-phi2 or state difference from dropping the duplicate: {r}")
    for code, F in ((4, 0), (4, 1)):
        tr = clk_trace(code, F, 4)
        edges = [i for i in range(1, len(tr)) if tr[i] != tr[i - 1]]
        print(f"# AUDC {code}, AUDF {F} from reset: s9 changes at CLK {edges} "
              f"(CLK from the first origin after rst; line L = 228L..228L+227)")
    return 1 if (f or b or r) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
