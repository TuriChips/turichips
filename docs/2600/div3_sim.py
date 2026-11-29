#!/usr/bin/env python3
"""Gate-level reading of the TIA's Phi0 divide-by-3 (LD s1 C6-D7), simulated.

Transcribed by Igris from the 400-dpi scan of the TIA-1A logic diagram sheet 1
(spec docs/2600/spec.md section 4.2). One character = one half CLK period.
CLK = the divider's top bus. Masters are transparent at CLK=0, slaves at CLK=1.

  master1: L1t = Q2        (gating NORs take Q2 / Q2b, the slave-2 outputs)
  slave1 : Q1b = L1t       (RESPHI0 is a 3rd input of the Q1b NOR -> forces Q1b=0)
  n      = NOR(Q1b, Q2)
  master2: M2  = n
  slave2 : Q2  = M2        (RESPHI0 is a 3rd input of the Q2b NOR -> Q2=1 while CLK=0)
  phi0n  = NOR(Q2, L1t)    (into the PP pad driver; PP's polarity is still [check])

Usage: python3 div3_sim.py      (prints the free run, a RESPHI0 sweep, and the per-line sweep)

q1_force: the value RESPHI0 forces on Q1b. 0 is the transcription; 1 is the variant
in which RESPHI0 forces the other slave-1 output (Beru's review of turichips#58, [check]).
"""

def run(halves, res_at=None, res_len=2, state=(0, 0, 0, 0), res_set=None, q1_force=0):
    l1t, q1b, m2, q2 = state
    out = []
    for t in range(halves):
        clk = t & 1
        res = (t in res_set) if res_set is not None else (
            res_at is not None and res_at <= t < res_at + res_len)
        for _ in range(3):  # let the combinational paths settle
            if clk == 1:
                q1b, q2 = l1t, m2
            if res:
                q1b = q1_force
                if clk == 0:
                    q2 = 1
            if clk == 0:
                l1t, m2 = q2, int(not (q1b or q2))
        out.append(int(not (q2 or l1t)))
    return out


def show(o):
    return ''.join('#' if v else '.' for v in o)


if __name__ == '__main__':
    print('free run ', show(run(40)))
    for s in [(0, 0, 0, 0), (1, 1, 1, 1), (0, 1, 0, 1), (1, 0, 1, 0)]:
        print('start', s, show(run(40, state=s)))
    for r in range(8, 20):
        o = run(40, res_at=r)
        rise = next(t for t in range(r + 3, 40) if o[t] and not o[t - 1])
        print(f'RESPHI0 at half {r:2d} (CLK={r & 1})', show(o), ' next rise +', rise - r)


def per_line(width=2, q1_force=0, lines=6, line=456):
    """RESPHI0 once per line (width halves, at every start offset in one 6-half
    period, every start state). Returns {start parity: (min, max segment length
    in halves of Phi0 after line 1)}; a segment of 1 half is a runt."""
    res = {}
    for off in range(12):
        pulses = {l * line + off + i for l in range(lines) for i in range(width)}
        for st in [(0, 0, 0, 0), (1, 1, 1, 1), (0, 1, 0, 1), (1, 0, 1, 0), (0, 0, 1, 0), (1, 0, 0, 1)]:
            o = run(lines * line, state=st, res_set=pulses, q1_force=q1_force)[line:]
            segs, n = [], 1
            for a, b in zip(o, o[1:]):
                if a == b:
                    n += 1
                else:
                    segs.append(n); n = 1
            lo, hi = min(segs[1:]), max(segs[1:])
            k = off & 1
            old = res.get(k, (99, 0))
            res[k] = (min(old[0], lo), max(old[1], hi))
    return res


if __name__ == '__main__':
    print('per-line RESPHI0 sweep: start CLK -> (min, max) Phi0 segment, halves; 3 = clean')
    for qf in (0, 1):
        for w in (1, 2, 3, 4):
            print(f'  Q1b forced to {qf}, pulse {w} half(s):', per_line(w, qf))


# ---------------------------------------------------------------------------
# Section 4.2 Phi2 edge: the whole END -> RSYND -> RESPHI0 -> divider chain.
# Read from LD s1 400-dpi (Igris, turichips#67, 2026-11-29):
#   * DIR counter stages: first pass gate on HPHI1, second on HPHI2 (input-side
#     tap on the HPHI1 line), so the counter state Q changes in HPHI2.
#   * Reset NOR(ERR, RSYNL, END) -> HPHI1 pass gate + inverter = RSYND
#     -> HPHI2 pass gate + inverter -> latch = counter reset (DIR NOR input).
#   * RESPHI0 = RSYND . HPHI2.
#   * HPHI1/HPHI2: FI twisted ring on the divider's CLK bus, each high 1 CLK
#     in 4, starting in a CLK = 1 half, 2 CLK apart (ref/hphi_ring.log).
#   * PP pad driver: input -> A -> G -> pull-up gate, input -> G -> pull-down
#     gate, so Phi0 = PP input (non-inverting); D3: Phi2 = Phi0.
# Half numbering as in run(): CLK = t & 1.

def nxt(q):
    """One HSync counter step, Q1..Q6 as a tuple; new Q1 = XNOR(Q5, Q6)."""
    return (int(q[4] == q[5]),) + q[:5]


def _state(count):
    q = (0,) * 6
    for _ in range(count):
        q = nxt(q)
    return q


END_Q, ERR_Q = _state(56), (1,) * 6
assert END_Q == (0, 1, 0, 1, 0, 0)  # LD label 12 octal, section 4.1


def chain(halves=4 * 456, q0=(0,) * 6, ring_off=0, div_state=(0, 0, 0, 0)):
    """Returns (q per half, RESPHI0 set, Phi0 per half)."""
    q, master, rsynd, rst = q0, q0, 0, 0
    qs, res = [], set()
    for t in range(halves):
        ph = (t - ring_off) % 8
        h2, h1 = ph in (1, 2), ph in (5, 6)       # each starts in a CLK = 1 half
        if h1:
            master = nxt(q)
            rsynd = int(q in (END_Q, ERR_Q))      # RSYNL = 0: no RSYNC write here
        if h2:
            rst = rsynd
            q = (0,) * 6 if rst else master
            if rsynd:
                res.add(t)
        qs.append(q)
    return qs, res, run(halves, state=div_state, res_set=res)


def phi2_table():
    """Origin = first half of counter state 000000 (CLK-bus rising edge).
    Returns the Phi0 fall and rise halves within one line, checked for every
    ring phase (ring offsets 0,2,4,6: HPHI2 starts in a CLK = 1 half), counter start
    state and divider start state."""
    seen = set()
    for ring_off in (0, 2, 4, 6):
        for c in (0, 5, 30, 56):
            for ds in [(0, 0, 0, 0), (1, 1, 1, 1), (0, 1, 0, 1), (1, 0, 1, 0)]:
                qs, res, o = chain(q0=_state(c), ring_off=ring_off, div_state=ds)
                zeros = [t for t in range(1, len(qs)) if qs[t] == (0,) * 6 and qs[t - 1] != (0,) * 6]
                org = zeros[1]                     # line 2
                assert zeros[2] - org == 456       # 57 states x 8 halves
                assert org in res and org + 1 in res and org & 1 == 1
                assert qs[org - 1] == END_Q and len({qs[t] for t in range(org, org + 456)}) == 57
                falls = tuple(t - org for t in range(org, org + 456) if o[t - 1] and not o[t])
                rises = tuple(t - org for t in range(org, org + 456) if o[t] and not o[t - 1])
                seen.add((falls, rises))
    assert len(seen) == 1, seen
    return seen.pop()


if __name__ == '__main__':
    falls, rises = phi2_table()
    print('Phi2 edges from the SHB origin (counter reset), all ring/counter/divider start states agree:')
    print('  falls (halves):', falls[:4], '...', falls[-2:], ' count', len(falls))
    print('  rises (halves):', rises[:4], '...', rises[-2:], ' count', len(rises))
    assert falls == tuple(range(0, 456, 6)) and rises == tuple(range(3, 456, 6))
    print('  => Phi2 falls on the CLK rising edge that starts colour clock 3k (k = 0..75),')
    print('     rises at the middle of colour clock 3k + 1; high for colour clock 3k + 2.')


# ---------------------------------------------------------------------------
# Section 4.2 / 6.2: the line origin after an RSYNC write (Igris, turichips#67).
# Halves h relative to the current origin; even h = CLK = 1 half (section 4.2).
# HPHI ring (ref/hphi_ring.py reading): state (Q1, Q2) steps on each CLK rising
# edge (even h) as Q1' = ~Q2, Q2' = Q1, i.e. 00 -> 10 -> 11 -> 01 -> 00;
# HPHI1 = state 00, HPHI2 = state 11. RSYN (write decode 03) forces 00 while
# high: halves 6c+6 .. 6c+8 for a write in cycle c (Phi2 low after the fall),
# released at the Phi0 rise. RSYNL is set by RSYN and cleared at ring state 11.
# Reset NOR(ERR, RSYNL, END) -> RSYND in HPHI1 -> counter reset / SHB / RESPHI0
# in HPHI2 (section 4.1).

def rsync_origin(c, halves=4 * 456):
    """Return (new origin half relative to the line's origin, Phi0 falls after it
    relative to it, set of Phi0 half-period lengths from line 0 on)."""
    ring = (1, 1)                        # at h = 0 the ring is in 11 (HPHI2, origin)
    q, master, rsynd, rsynl = (0,) * 6, (0,) * 6, 0, 0
    base = 2 * 456                       # write in line 2; the END at 456 has line-locked Phi0
    strobe = {base + 6 * c + 6, base + 6 * c + 7, base + 6 * c + 8}
    res, origin = set(), None
    for h in range(halves):
        if h > 0 and h % 2 == 0:
            ring = (1 - ring[1], ring[0])
        if h in strobe:
            ring, rsynl = (0, 0), 1
        h1, h2 = ring == (0, 0), ring == (1, 1)
        if h2:
            rsynl = 0
        if h1:
            master = nxt(q)
            rsynd = int(q in (END_Q, ERR_Q) or rsynl)
        if h2:
            if rsynd:
                res.add(h)
                if origin is None and h > base + 6 * c + 6:
                    origin = h
            q = (0,) * 6 if rsynd else master
    # run() has CLK = 1 on odd halves, so shift by one half (t = h + 1).
    o = run(halves + 457, res_set={t + 1 for t in res}, state=(0, 1, 0, 1))
    falls = [t - origin - 1 for t in range(origin + 1, origin + 457) if o[t - 1] and not o[t]]
    segs, n = [], 1
    for a, b in zip(o[500:], o[501:]):
        if a == b:
            n += 1
        else:
            segs.append(n); n = 1
    return origin - base, falls, set(segs[1:])


if __name__ == '__main__':
    print('RSYNC written in cycle c (Phi2 fall at CLK 3c+3): new origin, all c = 0..75')
    seen = set()
    for c in range(76):
        org, falls, segs = rsync_origin(c)
        assert org == 6 * c + 12, (c, org)
        assert all(f % 6 == 0 for f in falls) and len(falls) >= 75, (c, falls[:5])
        assert segs == {3}, (c, segs)
        seen.add(org - (6 * c + 6))
    print('  new origin = write fall + %s halves (= CLK 3c + 6); Phi2 falls stay at new origin + 3k, every Phi0 half-period 1.5 CLK: ok' % seen)
