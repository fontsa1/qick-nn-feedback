"""Holm over every p-value printed in the draft after pass 29 (rule 6: the Appendix B sentence is recomputed, not copied).

Family = holm_pass25.json's 48 tests, with the comparisons pass 29 moves from the 19,400-row development subset and the
run-1 board mix to each board's replayed test split (99,400 shots):
  dropped  NN_axi vs NN_live on the 19,400 rows of board A; LDA 576 and LDA 770 vs NN_live on the run-1 board mix; the
           fixed-ridge LDA vs NN_live on the same mix;
  added    NN_live vs LDA FIR-576 on board A and on board B, and NN_live vs LDA FIR-770 on board B
           (campaign_v144/final/analysis/offline/lda_99400.json, sets A_full / B_full; board A's FIR-770 test is already in).
Exact two-sided McNemar p, as holm_pass18.py. Writes holm_pass29.json, with the adjusted p of board B's in-loop run
against its gate-idle run (the one adjusted p Appendix C prints).

  python campaign_v144/final/analysis/stats/holm_pass29.py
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
ROOT = HERE.parents[3]
old = json.load(open(HERE / "holm_pass25.json"))["tests"]
assert len(old) == 48
DROP = {
    "NN_axi: Board A, vs NN_live run on the same rows",
    "Linear baselines: LDA, window 576, run 1, 99,400 rows, vs NN_live on the same shots",
    "Linear baselines: LDA, window 770, run 1, 99,400 rows, vs NN_live on the same shots",
    "LDA fixed ridge 1e-2, 770 samples, vs NN_live, headline 99,400",
}
dropped = [t for t in old if t["test"] in DROP]
assert len(dropped) == len(DROP), [t["test"] for t in dropped]
tests = [{k: v for k, v in t.items() if k not in ("p", "holm")} for t in old if t["test"] not in DROP]
lda = json.load(open(ROOT / "campaign_v144/final/analysis/offline/lda_99400.json"))["sets"]
for board, mk in (("A", "fir576"), ("B", "fir576"), ("B", "fir770")):
    pr = lda[f"{board}_full"][f"NN_live_vs_{mk}"]
    tests.append(dict(test=f"NN_live vs LDA FIR-{mk[3:]}, board {board}, 99,400", b=pr["A_only"], c=pr["B_only"],
                      paragraphs="VIII-C"))
for t in tests:
    t["p"] = mcn(t["b"], t["c"])
for t, h in zip(tests, holm([t["p"] for t in tests])):
    t["holm"] = h
surv = sorted([t for t in tests if t["holm"] < 0.05], key=lambda t: t["holm"])
gi = [t for t in tests if t["test"] == "In the loop: Board B, vs its gate-idle run"]
assert len(gi) == 1
out = dict(n=len(tests), n_before=len(old), n_dropped=len(dropped), n_added=3, dropped=[t["test"] for t in dropped],
           nominal=sum(t["p"] < 0.05 for t in tests), survivors=len(surv),
           max_surviving_adjusted=max(t["holm"] for t in surv), board_b_inloop_vs_gate_idle_holm=gi[0]["holm"],
           survivor_tests=[t["test"] for t in surv], tests=tests)
(HERE / "holm_pass29.json").write_text(json.dumps(out, indent=1))
print(f"{len(tests)} tests ({len(old)} - {len(dropped)} + 3), nominal {out['nominal']}, Holm survivors {len(surv)}, "
      f"max surviving adjusted {out['max_surviving_adjusted']:.4f}; board B in-loop vs gate-idle adjusted p "
      f"{gi[0]['holm']:.4f} (p {gi[0]['p']:.4f})")
for t in tests[-3:]:
    print(f"  added: {t['test']}: {t['b']} vs {t['c']}, p {t['p']:.3g}")
