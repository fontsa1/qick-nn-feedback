"""Holm over every p-value printed in the draft after pass 25 (rule 6: the Appendix B sentence is recomputed, not copied).

Family = holm_pass18.json's 59 tests less the 11 whose p-values pass 25 stops printing:
  - Sec. VIII-B (R7 cut #33, the boxcar p-values): boxcar vs FIR on 19,400 and on 99,400 rows, and LDA boxcar-576 vs
    LDA FIR-576 (the boxcar path's cost to LDA);
  - Appendix C (R7 cut #3, the 15,000-row arms and the zero-gain detail): the six pulse-gain arms on 15,000 rows and
    zero vs nominal pulse gain on 99,400 rows, both boards.
Exact two-sided McNemar p, as holm_pass18.py. Writes holm_pass25.json, with the adjusted p of board B's in-loop run
against its gate-idle run (the one adjusted p Appendix C still prints).

  PYTHONIOENCODING=utf-8 python campaign_v144/final/analysis/stats/holm_pass25.py
"""
import json
from math import comb
from pathlib import Path


def mcn(b, c):
    """Exact two-sided McNemar p (as holm_pass18.py)."""
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def holm(ps):
    """Holm step-down adjusted p (as holm_pass18.py)."""
    o = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); adj[i] = run
    return adj


HERE = Path(__file__).parent
old = json.load(open(HERE / "holm_pass18.json"))["tests"]
assert len(old) == 59
DROP = {
    "Boxcar vs FIR: Boxcar vs FIR, 19,400",
    "Boxcar vs FIR: Boxcar vs FIR, 99,400",
    "LDA boxcar-576 vs LDA FIR-576, headline 99,400",
    "zero vs nominal pulse gain, board A, 99,400",
    "zero vs nominal pulse gain, board B, 99,400",
} | {f"pulse-gain arm {a} vs nominal, board {b}, 15,000" for a in ("zero", "max", "gateoff") for b in "AB"}
dropped = [t for t in old if t["test"] in DROP]
assert len(dropped) == len(DROP) == 11, [t["test"] for t in dropped]
tests = [{k: v for k, v in t.items() if k not in ("p", "holm")} for t in old if t["test"] not in DROP]
for t in tests:
    t["p"] = mcn(t["b"], t["c"])
for t, h in zip(tests, holm([t["p"] for t in tests])):
    t["holm"] = h
surv = sorted([t for t in tests if t["holm"] < 0.05], key=lambda t: t["holm"])
gi = [t for t in tests if t["test"] == "In the loop: Board B, vs its gate-idle run"]
assert len(gi) == 1
out = dict(n=len(tests), n_before=len(old), n_dropped=len(dropped), dropped=[t["test"] for t in dropped],
           nominal=sum(t["p"] < 0.05 for t in tests), survivors=len(surv),
           max_surviving_adjusted=max(t["holm"] for t in surv), board_b_inloop_vs_gate_idle_holm=gi[0]["holm"],
           survivor_tests=[t["test"] for t in surv], tests=tests)
(HERE / "holm_pass25.json").write_text(json.dumps(out, indent=1))
print(f"{len(tests)} tests ({len(old)} - {len(dropped)}), nominal {out['nominal']}, Holm survivors {len(surv)}, "
      f"max surviving adjusted {out['max_surviving_adjusted']:.4f}; board B in-loop vs gate-idle adjusted p "
      f"{gi[0]['holm']:.4f} (p {gi[0]['p']:.4f})")
for t in surv:
    print(f"  {t['paragraphs']:<10} {t['test'][:95]:<95} p {t['p']:.3g}  Holm {t['holm']:.3g}")
