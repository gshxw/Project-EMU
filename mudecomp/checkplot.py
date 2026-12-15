"""Re-creates the lab's *_CHECK.pdf figure from a decomposed file.

Layout inferred from the PDFs (verified on 3 trials, Dec 2026):
  top    : Torque vs time (s)
  bottom : instantaneous discharge rate of MU i, offset by -20*i (i = 0..nMU-1)
           black if SIL >= 0.90, red if SIL < 0.90
The thick orange line in the PDF's torque panel is not in any .mat file (unknown source).
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIL_OK = 0.90
OFFSET = 20.0


def check_plot(dec, torque, title, out_path):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7, 6), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1, 4]))
    a1.plot(np.arange(len(torque)) / dec.fsamp, torque)
    a1.set_title(title)
    for i in range(dec.n_mu):
        t, dr = dec.discharge_rates(i)
        a2.plot(t, dr - OFFSET * i, ".", ms=3, color="k" if dec.sil[i] >= SIL_OK else "r")
    a2.set_ylim(-OFFSET * (dec.n_mu - 1) - 20, 40)
    a2.grid(axis="y")
    a2.set_xlabel("Time (s)")
    fig.savefig(out_path, dpi=100)
    plt.close(fig)
