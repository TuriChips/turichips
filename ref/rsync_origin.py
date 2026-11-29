#!/usr/bin/env python3
"""Beru: RSYNC origin sweep with the RSYN strobe LAGGING the HPHI ring step (turichips#77, review of #75).

Question: a write in CPU cycle c has Phi2 fall at CLK 3c+3 = half h0 = 6c+6 after the line origin
(even h = CLK = 1 half, section 4.2). That is the same CLK rising edge that steps the HPHI ring.
RSYN is caused by that edge (CLK -> divider slave -> NOR -> PP -> Phi0/Phi2 -> Phi0-gated pull-down), so
the ring settles FIRST and RSYN forces it afterwards. For c = 3 mod 4 the edge steps the ring into 11,
so a runt HPHI2 exists before the force. What does it do, and where do SHB / RESPHI0 land?

Gate level: the FI ring comes from ref/hphi_ring.py (settle at CLK, THEN settle with R = 1). The counter
is written from spec 4.1 (XNOR(Q5, Q6) feedback, END = Q1..Q6 010100, ERR = 111111, HPHI1 samples RSYND,
HPHI2 updates the counter), not from div3_sim.py. The Phi0 divider is ref/div3_netlist.py run_lag.

Modes (a runt HPHI2 is the ring in state 11 after the CLK edge settled and before R acts):
  win    RSYN forces 00 in the same instant as the edge (what #75's rsync_origin() models)
  lagA   ring steps first; the runt HPHI2 completes its pass-gate transfer (counter steps / resets, RESPHI0 1 half)
  lagB   ring steps first; the runt is too short to transfer anything (counter does not see it)
Strobe = halves h0 .. h0+2 (Phi2 low, 1.5 CLK), released at h0+3 (Phi0 rise, a CLK falling edge).
RSYNL: set by RSYN, cleared by ring state 11. RSYND = NOR(ERR, RSYNL, END) sampled in HPHI1; counter reset
and SHB at HPHI2 when RSYND = 1; RESPHI0 = RSYND . HPHI2.

Caveat: the runt RESPHI0 (c = 75, lagA) is modelled as one full half in div3_netlist.run_lag; its real width is sub-half
(edge to RSYN arrival), so "Phi0 half-periods 3" for that case is an upper bound on the pulse.

usage: rsync_origin.py     (needs ref/hphi_ring.py and ref/div3_netlist.py next to it) > ref/rsync_origin.log
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hphi_ring as hr
import div3_netlist as nl

L = 456
END_Q, ERR_Q = (0, 1, 0, 1, 0, 0), (1,) * 6


def nxt(q):
    return (int(q[4] == q[5]),) + q[:5]          # Q1' = XNOR(Q5, Q6), shift toward Q6


def ring_state(s):
    return (s['Q1'], s['Q2'])


def fresh_ring():
    """Ring such that HPHI2 (state 11) is entered at h = 0 on a CLK = 1 half; found by running the gate model."""
    for q0 in [(0, 0), (1, 0), (1, 1), (0, 1)]:
        s = {}
        for i, v in ((1, q0[0]), (2, q0[1])):
            s.update({'Q%d' % i: v, 'Qb%d' % i: 1 - v, 'MU%d' % i: v, 'ML%d' % i: 1 - v, 'a%d' % i: 0, 'b%d' % i: 0})
        hs = []
        for h in range(-16, 1):
            hr.ring_settle(s, int((h + 1) & 1), 0)
            hs.append(hr.nor(s['Qb1'], s['Qb2']))
        if hs[-1] and not hs[-2]:
            s2 = {}
            for i, v in ((1, q0[0]), (2, q0[1])):
                s2.update({'Q%d' % i: v, 'Qb%d' % i: 1 - v, 'MU%d' % i: v, 'ML%d' % i: 1 - v, 'a%d' % i: 0, 'b%d' % i: 0})
            return s2
    raise RuntimeError


def sim(c, mode, lines=4):
    """Returns (events, res_w); halves from the origin of line 0, the write is in line 2.
    events: shb = halves where the counter resets with RSYND = 1, runt = halves with a runt HPHI2,
    res = (half, width) RESPHI0 pulses, ring_after = ring state after RSYN acted at h0."""
    base = 2 * L
    h0 = base + 6 * c + 6
    s = fresh_ring()
    for h in range(-16, 0):                      # same pre-roll as fresh_ring()
        hr.ring_settle(s, int((h + 1) & 1), 0)
    q, master, rsynd, rsynl = (0,) * 6, (0,) * 6, 0, 0
    ev = dict(res=[], shb=[], runt=[], ring_after=None, q_at_runt=None)
    res_w = {}
    h2_prev = 1                                   # ring is in 11 entering h = 0 (HPHI2 rises at h = 0)
    h2_prev = 0
    for h in range(0, lines * L):
        ck = (h + 1) & 1
        strobe = h0 <= h < h0 + 3
        if mode == 'win' and h == h0:
            hr.ring_settle(s, ck, 1)              # RSYN wins instantly
            pre = (s['Q1'], s['Q2'])
        else:
            hr.ring_settle(s, ck, int(h0 < h < h0 + 3))   # edge first, R still low at h0
            pre = (s['Q1'], s['Q2'])
            if h == h0:
                hr.ring_settle(s, ck, 1)          # then RSYN arrives
        fin = (s['Q1'], s['Q2'])
        if h == h0:
            ev['ring_after'] = fin
        # sample RSYND while HPHI1 (state 00) is high, at either settle point of this half
        if pre == (0, 0) or fin == (0, 0):
            master = nxt(q)
            rsynd = int(q in (END_Q, ERR_Q) or rsynl)
        # HPHI2 rising edges: the runt (pre-R at h0) and the normal one (final state)
        edges = []
        if pre == (1, 1) and fin != (1, 1) and h == h0:
            edges.append(('runt', 1))
        elif fin == (1, 1) and not h2_prev:
            edges.append(('h2', 2))
        h2_prev = int(fin == (1, 1))
        for kind, w in edges:
            if kind == 'runt':
                ev['runt'].append(h); ev['q_at_runt'] = q
                if mode == 'lagB':
                    continue
            if kind == 'h2':
                rsynl = 0                         # RSYNL cleared by ring state 11
            if rsynd:
                ev['shb'].append(h); ev['res'].append((h, w)); res_w[h] = w
                q = (0,) * 6
            else:
                q = master
        if h == h0:
            rsynl = 1                              # RSYN sets RSYNL (after any runt)
    return ev, res_w


def phi0_segs(res_w, lines=4):
    pulses = set()
    for h, w in res_w.items():
        for k in range(w):
            pulses.add(h + k + 1)                  # t = h + 1
    o = nl.run_lag(lines * L + 8, pulses, (0, 1, 0, 1))
    segs, n = [], 1
    for a, b in zip(o[L:], o[L + 1:]):
        if a == b: n += 1
        else: segs.append(n); n = 1
    return set(segs[1:-1])


def main():
    base = 2 * L
    bad = 0
    for mode in ('win', 'lagA', 'lagB'):
        print('mode %s:' % mode)
        print('  c   h0 mod 8  runt?  SHB (CLK from write-line origin)    RESPHI0 starts (CLK, width halves)   Phi0 half-periods')
        for c in range(76):
            ev, rw = sim(c, mode)
            shb = [(h - base) / 2 for h in ev['shb'] if h >= base + 6 * c + 6 - 1 and h <= base + 6 * c + 40]
            res = [((h - base) / 2, w) for h, w in ev['res'] if h >= base + 6 * c + 6 - 1 and h <= base + 6 * c + 40]
            rn = bool(ev['runt'])
            exp = 3 * c + 6
            flag = ''
            if not rn and (not shb or shb[0] != exp):
                flag = '  <-- differs from 3c+6'
            if rn and mode == 'lagA' and (not shb or shb[0] != exp):
                flag = '  <-- differs from 3c+6'
            if mode == 'lagB' and shb != [exp]:
                flag = '  <-- differs from 3c+6'
            segs = phi0_segs(rw)
            if flag or rn or c in (0, 1, 2, 74):
                print('  %2d  %d         %-5s %-36s %-36s %s%s' % (c, (6 * c + 6) % 8, rn, shb, res, sorted(segs), flag))
            bad += bool(flag)
        print()
    print('summary: the runt exists exactly for c = 3 mod 4:',
          [c for c in range(76) if sim(c, 'lagA')[0]['runt']] == list(range(3, 76, 4)))
    print('ring after RSYN acts (gate level), all c, all modes: 00 =',
          all(sim(c, m)[0]['ring_after'] == (0, 0) for c in range(76) for m in ('win', 'lagA', 'lagB')))


if __name__ == '__main__':
    main()
