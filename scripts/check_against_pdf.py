"""Step 1: summarize each decomposed file and re-draw its CHECK figure for comparison with the PDF.
Usage: python scripts/check_against_pdf.py OUT_DIR TRIAL_MAT DECOMP_MAT [TRIAL_MAT DECOMP_MAT ...]
"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from mudecomp.io import load_emg, load_decomposition
from mudecomp.checkplot import check_plot

out = sys.argv[1]; os.makedirs(out, exist_ok=True)
pairs = sys.argv[2:]
for raw_p, dec_p in zip(pairs[::2], pairs[1::2]):
    name = os.path.basename(dec_p).replace(".mat", "")
    raw, dec = load_emg(raw_p), load_decomposition(dec_p)
    print(f"## {name}")
    print(f"fsamp={dec.fsamp:.0f} Hz, length={raw.emg.shape[1]/raw.fsamp:.1f} s, "
          f"channels kept={raw.emg.shape[0]}/64, removed (1-based)={[int(x) for x in raw.removed_idx+1]}")
    print(f"params: {dec.params}")
    for i in range(dec.n_mu):
        t, dr = dec.discharge_rates(i)
        isi = 1 / dr
        print(f"  MU{i+1}: n={len(dec.pulses[i])}, {dec.pulses[i][0]/dec.fsamp:.1f}-{dec.pulses[i][-1]/dec.fsamp:.1f} s, "
              f"median DR={np.median(dr):.1f} Hz, CoV ISI={isi.std()/isi.mean()*100:.0f}%, SIL={dec.sil[i]:.3f}")
    check_plot(dec, raw.torque, name, os.path.join(out, name + "_recreated.png"))
