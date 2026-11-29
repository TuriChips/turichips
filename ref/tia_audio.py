#!/usr/bin/env python3
"""Cycle model of one TIA audio channel, transcribed from LD s4 (TIA 1A rev E).
Source of every equation: ref/tia_audio_transcription.md (read from the 400 dpi scan,
NOT from Towers/emulators). Items the drawing does not settle are PARAMETERS here:
  pol   : 0 = the upper AUDC register output is Q, 1 = it is Qbar (cell polarity unread)
  qclk  : which G2 level advances the Q6..Q9 chain (clock-box polarity unread). DEFAULT 0 WAS PICKED
          AFTER LOOKING AT THE SPG MODE NAMES (qclk=1 gives no 31/2 periods at all): not independent.
  outbit: which Q node drives the audio output ('q9' = Q pin of Q9; 'nq9' = its Qbar)
One 'tick' = one TPhi1+TPhi2 pair (abstract); phases inside a tick are not modelled.
Usage: tia_audio.py [--pol 0|1] [--qclk 0|1] [--out q9|nq9]
"""
import sys, itertools

def NOR(*a): return int(not any(a))

def step(n, q, d, pol, qclk):
    """n = [n1..n5], q = [q6..q9]; d = AUDC bits [D0..D3]. Returns next (n, q)."""
    u = [b ^ pol for b in d]                     # upper register outputs
    a, b, u2, u3 = u[0], u[1], u[2], u[3]        # nets H_a, H_b, row D2u, row D3u
    n1, n2, n3, n4, n5 = n
    q6, q7, q8, q9 = q
    N5 = 1 - n5
    G1 = NOR(N5, 1 - a, 1 - b)
    UP1 = NOR(n1, n2, n3, 1 - n4, a, 1 - b)
    UW1 = NOR(1 - q6, q7, 1 - q8, q9)
    UW2 = NOR(q6, q7, q8)
    G3 = NOR(a, b, UW1)
    UP2 = NOR(n1, n2, n3, n4, n5, G3)
    G2 = NOR(G1, 1 - b, UP1)
    M2 = NOR(a, b)
    NB1 = NOR(1 - n3, M2)
    AND2 = M2 & q9
    M = NOR(NB1, AND2)
    NOR1 = NOR(n5, M)
    AND1 = n5 & M
    # AUDC decode plane (columns C1..C5 are NORs of the rows with a transistor)
    GE = NOR(q8, q9); AND3 = q8 & q9
    Ra = NOR(UW1, GE, AND3)
    GD = NOR(UW2, q8)
    C1 = NOR(u[0], u[1], u2, u3)
    C2 = NOR(u2, u3, Ra)
    C3 = NOR(1 - u2, 1 - u3, GD)
    C4 = NOR(1 - u2, u3, 1 - q6)
    C5 = NOR(u2, 1 - u3, N5)
    P = NOR(C1, C2, C3, C4, C5)
    G0 = NOR(C1, NOR1, AND1, UP2)
    nn = [1 - G0, n1, n2, n3, n4]
    if G2 == qclk:
        qn = [P, q6, q7, q8]
    else:
        qn = [q6, q7, q8, q9]
    return nn, qn

def seq(code, pol, qclk, outbit, start, ticks):
    d = [(code >> i) & 1 for i in range(4)]
    n, q = list(start[0]), list(start[1])
    out = []
    seen = {}
    for t in range(ticks):
        out.append(q[3] if outbit == 'q9' else 1 - q[3])
        key = (tuple(n), tuple(q))
        if key in seen:
            t0 = seen[key]
            return out[t0:t], t0
        seen[key] = t
        n, q = step(n, q, d, pol, qclk)
    return None, None

def minper(s):
    L = len(s)
    for p in range(1, L + 1):
        if L % p == 0 and all(s[i] == s[i % p] for i in range(L)):
            return p
    return L

STARTS = [([0]*5, [0]*4), ([1]*5, [1]*4), ([1,0,1,0,1], [0,1,0,1])]

def main(argv):
    pol = int(argv[argv.index('--pol')+1]) if '--pol' in argv else 0
    qclk = int(argv[argv.index('--qclk')+1]) if '--qclk' in argv else 0
    outbit = argv[argv.index('--out')+1] if '--out' in argv else 'q9'
    print(f"# pol={pol} qclk={qclk} out={outbit}; period = output-bit period in shift ticks (before the AUDF divider)")
    print("# column 'F+1' multiplies it: period in audio-clock ticks = period * (AUDF+1) (AUDF divider internals UNREAD, assumed /(F+1))")
    for code in range(16):
        res = []
        for st in STARTS:
            c, t0 = seq(code, pol, qclk, outbit, st, 5000)
            if c is None: res.append(None); continue
            res.append((minper(c), c))
        pers = sorted({r[0] for r in res if r})
        print(f"AUDC={code:2d} periods(from 3 starts)={pers}")
        r = next((r for r in res if r), None)
        if r:
            p, c = r
            s = ''.join(map(str, c[:p] * 2))[:64]
            for F in (0, 1, 31):
                full = ''.join(str(b) * (F + 1) for b in c[:p]) * 2
                print(f"   AUDF={F:2d}: period={p*(F+1):4d} ticks; first 2 periods: {full[:96]}{'...' if len(full)>96 else ''}")
if __name__ == '__main__':
    main(sys.argv)
