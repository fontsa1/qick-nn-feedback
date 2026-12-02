"""Data behind paper Fig. 3 (the recorded readout data and its noise), from the public dataset of [16].

Reads training rows 10,000-29,999 of `0528_X_train_0_770.npy` / `0528_y_train_0_770.npy` (Zenodo record 14427490,
in the repository root). These rows lie in the synthetic generator's fit pool and are never a classifier's training
or test rows. Each trace is 770 (I, Q) pairs at 3.25 ns per recorded sample; the residual of a shot is the shot minus
its class mean.

Writes, next to this script:
  fig3_data_noise.npz   the panels' arrays:
                        (a) class-mean trajectories mI0, mQ0, mI1, mQ1 (ADC units, 770 samples);
                        (b) per-shot window means bI0, bQ0, bI1, bQ1 of the first 2,000 shots of each state;
                        (c) noise power spectrum P of the residual I + iQ over frequency f (MHz), normalized so that
                            white noise is 1; plus the residual autocorrelation acI, acQ at lags 0-12.
  fig3_values.json      summary values of these rows: the residual autocorrelation at lags 1-3 (quoted in Appendix B),
                        the spectrum at 0 MHz and at the band edge, and the pooled residual s.d. of I and Q.

Run from the repository root:  python campaign_v144/final/analysis/fig3_data_noise.py
"""
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
TS = 3.25                              # ns per recorded sample
ROWS = slice(10_000, 30_000)
LAGS = 12
N_SCATTER = 2000


def main():
    X = np.load(ROOT / "0528_X_train_0_770.npy", mmap_mode="r")
    y = np.load(ROOT / "0528_y_train_0_770.npy", mmap_mode="r")
    x = np.asarray(X[ROWS], dtype=np.float64)
    lab = np.asarray(y[ROWS]).reshape(-1).astype(int)
    I, Q = x[:, 0::2], x[:, 1::2]
    m = {c: (I[lab == c].mean(0), Q[lab == c].mean(0)) for c in (0, 1)}
    rI = I - np.where(lab[:, None] == 1, m[1][0], m[0][0])
    rQ = Q - np.where(lab[:, None] == 1, m[1][1], m[0][1])
    ac = {}
    for name, r in (("I", rI), ("Q", rQ)):
        v = np.mean(r * r)
        ac[name] = np.array([1.0] + [np.mean(r[:, :-k] * r[:, k:]) / v for k in range(1, LAGS + 1)])
    z = rI + 1j * rQ
    P = np.mean(np.abs(np.fft.fftshift(np.fft.fft(z, axis=1), axes=1)) ** 2, axis=0)
    P /= P.mean()
    f = np.fft.fftshift(np.fft.fftfreq(z.shape[1], d=TS * 1e-3))     # MHz
    i0 = np.flatnonzero(lab == 0)[:N_SCATTER]
    i1 = np.flatnonzero(lab == 1)[:N_SCATTER]
    np.savez(HERE / "fig3_data_noise.npz", mI0=m[0][0], mQ0=m[0][1], mI1=m[1][0], mQ1=m[1][1],
             bI0=I[i0].mean(1), bQ0=Q[i0].mean(1), bI1=I[i1].mean(1), bQ1=Q[i1].mean(1),
             acI=ac["I"], acQ=ac["Q"], f=f, P=P, n=len(lab))
    vals = dict(rows=[ROWS.start, ROWS.stop], n_rows=int(len(lab)),
                ac_I_lags1_3=[round(float(v), 3) for v in ac["I"][1:4]],
                ac_Q_lags1_3=[round(float(v), 3) for v in ac["Q"][1:4]],
                psd_at_band_edge=round(float(P[0]), 4), psd_at_dc=round(float(P[len(P) // 2]), 3),
                sigma_pooled_I=round(float(rI.std()), 1), sigma_pooled_Q=round(float(rQ.std()), 1))
    (HERE / "fig3_values.json").write_text(json.dumps(vals, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(vals))


if __name__ == "__main__":
    main()
