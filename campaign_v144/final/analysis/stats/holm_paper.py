"""Holm correction over the 47 paired-comparison p-values the paper prints (Appendix B).

Inputs:
  holm_family.json                           44 comparisons: test name, discordant counts b and c, source file
  ../offline/lda_99400.json (sets A_full, B_full)   NN_live vs LDA FIR-576 on boards A and B, and vs LDA FIR-770 on
                                                    board B, each on the replayed test split (99,400 shots)
Each p is the exact two-sided McNemar p of its discordant counts. Writes holm_paper.json: the family, the number of
nominally significant tests, the Holm survivors, the largest surviving adjusted p, and the adjusted p of board B's
in-loop run against its gate-idle run (the one adjusted p Appendix C prints).

  python campaign_v144/final/analysis/stats/holm_paper.py
"""
import json
from math import comb
from pathlib import Path


def mcn(b, c):
    """Exact two-sided McNemar p."""
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


def holm(ps):
    """Holm step-down adjusted p."""
    o = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0.0] * len(ps); run = 0.0
    for r, i in enumerate(o):
        run = max(run, min(1.0, (len(ps) - r) * ps[i])); adj[i] = run
    return adj


HERE = Path(__file__).parent
ROOT = HERE.parents[3]
tests = json.load(open(HERE / "holm_family.json"))["tests"]
assert len(tests) == 44
lda = json.load(open(ROOT / "campaign_v144/final/analysis/offline/lda_99400.json"))["sets"]
for board, mk in (("A", "fir576"), ("B", "fir576"), ("B", "fir770")):
    pr = lda[f"{board}_full"][f"NN_live_vs_{mk}"]
    tests.append(dict(test=f"NN_live vs LDA FIR-{mk[3:]}, board {board}, 99,400", b=pr["A_only"], c=pr["B_only"],
                      source="campaign_v144/final/analysis/offline/lda_99400.json"))
for t in tests:
    t["p"] = mcn(t["b"], t["c"])
for t, h in zip(tests, holm([t["p"] for t in tests])):
    t["holm"] = h
surv = sorted([t for t in tests if t["holm"] < 0.05], key=lambda t: t["holm"])
gi = [t for t in tests if t["test"] == "In the loop: Board B, vs its gate-idle run"]
assert len(gi) == 1
out = dict(n=len(tests), nominal=sum(t["p"] < 0.05 for t in tests), survivors=len(surv),
           max_surviving_adjusted=max(t["holm"] for t in surv), board_b_inloop_vs_gate_idle_holm=gi[0]["holm"],
           survivor_tests=[t["test"] for t in surv], tests=tests)
(HERE / "holm_paper.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
print(f"{len(tests)} tests, nominal {out['nominal']}, Holm survivors {len(surv)}, max surviving adjusted "
      f"{out['max_surviving_adjusted']:.4f}; board B in-loop vs gate-idle adjusted p {gi[0]['holm']:.4f} (p {gi[0]['p']:.4f})")
