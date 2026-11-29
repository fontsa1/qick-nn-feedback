"""Table II on the replayed test split: every classifier scored per board on the same 99,400 replayed shots.

The v1.44 NN_live campaign stored, for every replayed test row on both boards, the FIR stream ('fir') next to NN_live's
decision. NN_live, NN_axi's bit-accurate model and LDA on those shots are in t2346_paired.json (fidelity.all.<board>:
nn, axi770, fir770L). This script adds the matched filter on the same shots and collects all four per board.

  Matched filter  linear_v144.py recipe (a) with N = 200,000: rows [0, 200k) of 0528_X_train_0_770 through (k2, c2) and
                  hw_raw_transform, w = mu1 - mu0, threshold chosen on the training scores (Table II's earlier matched
                  filter, 95.33% on board A's 19,400 rows of the NN_axi replay).
  Check           on board A rows 0-19,999 (map rows excluded) the matched filter here is compared with linear_v144's
                  lb_mf_200000 on the NN_axi replay of the same rows (a different replay session).
Sets: <board>_full = run 1 + run 2 of that board, every test row once, map rows 1,000-1,599 excluded (99,400).

  python campaign_v144/final/analysis/stats/table2_99400.py
Writes table2_99400.json next to this script.
"""
import glob
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "audit_fixes" / "R3_R2")); sys.path.insert(0, str(ROOT / "analysis_scripts" / "analysis"))
import task33_three_way_comparison as T  # noqa: E402
from r3_stats import fstats, paired  # noqa: E402

CH, N = 10000, 200000
t0 = time.time()


def fid(pred, y):
    return 100 * (1 - 0.5 * (np.mean(pred[y == 0] != 0) + np.mean(pred[y == 1] != 1)))


def best_thr(s, y):
    o = np.sort(s); cand = o[::max(1, len(o) // 4000)]
    return cand[int(np.argmax([fid((s > t).astype(int), y) for t in cand]))]


# ---- matched filter, recipe (a), N = 200,000
k2 = complex(np.load(ROOT / "calibration/k2_loopback.npy")); c2 = complex(np.load(ROOT / "calibration/c2_loopback.npy"))
Xm = np.load(ROOT / "0528_X_train_0_770.npy", mmap_mode="r"); ytr = np.load(ROOT / "0528_y_train_0_770.npy")[:N].astype(int)
X = np.empty((N, Xm.shape[1]), np.float32)
for i in range(0, N, CH):
    X[i:i + CH] = T.hw_raw_transform(T.apply_affine(np.asarray(Xm[i:i + CH]).astype(np.float32), k2, c2))
s1 = {0: np.zeros(X.shape[1]), 1: np.zeros(X.shape[1])}; n = {0: 0, 1: 0}
for i in range(0, N, CH):
    A = X[i:i + CH].astype(np.float64); yy = ytr[i:i + CH]
    for c in (0, 1):
        s1[c] += A[yy == c].sum(0); n[c] += int((yy == c).sum())
w = s1[1] / n[1] - s1[0] / n[0]
thr = best_thr(np.concatenate([X[i:i + CH].astype(np.float64) @ w for i in range(0, N, CH)]), ytr)
del X
print(f"matched filter trained ({time.time()-t0:.0f}s)", flush=True)

# ---- the stored v1.44 NN_live captures, FIR stream
y100 = np.load(ROOT / "data/test100k_real_y.npy").astype(int)
sets = {}
for b in ("A", "B"):
    rows, dec, mf = [], [], []
    for f in sorted(glob.glob(str(ROOT / f"campaign_v144/final/live/{b}_run*_*.npz"))):
        z = np.load(f); r = z["rows"]; keep = ~((r >= 1000) & (r < 1600))
        Z = T.hw_raw_transform(z["fir"][keep].astype(np.float64)).astype(np.float64)
        rows.append(r[keep]); dec.append(z["live_rec"][keep, 7] & 1); mf.append((Z @ w > thr).astype(int))
        assert np.array_equal(z["y"][keep], y100[r[keep]]), f
    rows, dec, mf = np.concatenate(rows), np.concatenate(dec), np.concatenate(mf)
    assert len(rows) == 99400 and len(np.unique(rows)) == 99400, (b, len(rows))
    y = y100[rows]
    sets[b] = dict(rows=rows, y=y, dec=dec, mf=mf)
    print(f"{b}: {len(rows)} rows, NN_live {fid(dec, y):.3f}, MF {fid(mf, y):.3f} ({time.time()-t0:.0f}s)", flush=True)

# ---- collect
t2 = json.loads((ROOT / "campaign_v144/final/analysis/stats/t2346_paired.json").read_text())
lda = json.loads((ROOT / "campaign_v144/final/analysis/offline/lda_99400.json").read_text())
res = dict(note=__doc__.split("\n")[0], boards={})
for b in ("A", "B"):
    s = sets[b]; fa = t2["fidelity"]["all"][b]
    nn_self = fstats(s["dec"], s["y"])
    assert abs(nn_self["fid"] - fa["nn"]["fid"]) < 1e-9, (b, nn_self["fid"], fa["nn"]["fid"])
    assert abs(lda["sets"][f"{b}_full"]["fir770"]["fid"] - fa["fir770L"]["fid"]) < 1e-9
    res["boards"][b] = dict(
        NN_live=nn_self, NN_axi_model=fa["axi770"], LDA_770=lda["sets"][f"{b}_full"]["fir770"], MF=fstats(s["mf"], s["y"]),
        MF_vs_NN_live=paired(s["mf"], s["dec"], s["y"]),
        NN_axi_model_vs_NN_live=t2["NN_axi_emu-NN_live"]["all"][b],
        NN_axi_model_vs_LDA_770=t2["NN_axi_emu-LDA_fir770"]["all"][b],
        NN_live_vs_LDA_770=lda["sets"][f"{b}_full"]["NN_live_vs_fir770"])

# ---- check against the paper's 19,400-row matched filter (board A, NN_axi replay of the same rows)
lp = np.load(ROOT / "campaign_v144/final/analysis/linear_preds_A.npz")
s = sets["A"]; m = s["rows"] < 20000
theirs = lp["lb_mf_200000"][s["rows"][m]]
res["check_A_rows0_19999_vs_linear_v144_mf200000"] = dict(
    n=int(m.sum()), agree=float(np.mean(s["mf"][m] == theirs)), fid_here=fid(s["mf"][m], s["y"][m]),
    fid_nn_axi_replay=fid(theirs, s["y"][m]))
print("check:", res["check_A_rows0_19999_vs_linear_v144_mf200000"], flush=True)
(OUT / "table2_99400.json").write_text(json.dumps(res, indent=1, default=float))
for b in ("A", "B"):
    r = res["boards"][b]
    print(b, {k: round(v["fid"], 3) for k, v in r.items() if isinstance(v, dict) and "fid" in v})
print(f"done ({time.time()-t0:.0f}s)")
