"""Readers for the lab's current MATLAB file formats.

Formats observed (see HANDOFF.md, "Data formats"):
  * <trial>.mat               : fsamp, EMGall (64 x N), EMG (kept channels x N), Torque (1 x N), allbadchan
  * <trial>_v23decomposed.mat : decomposition params + MUPulses, IPTs, SIL (1 x nMU cell arrays)
"""
from dataclasses import dataclass, field
import numpy as np
import scipy.io as sio

PARAM_KEYS = ["FACTOR", "COST_FUN", "COST_FUN_PARAMETER", "NITER", "TH", "HP", "LP",
              "FREQ", "FLAGC", "MAXDR", "THDUPLICATE", "PEREIG"]


@dataclass
class EMGRecording:
    fsamp: float
    emg_all: np.ndarray          # (64, N) all grid channels
    emg: np.ndarray              # (n_kept, N) channels kept after manual bad-channel removal
    torque: np.ndarray           # (N,)
    allbadchan: np.ndarray       # raw list as stored (global OTB channel numbers)
    kept_idx: np.ndarray = field(default=None)  # 0-based rows of emg_all that form emg

    @property
    def removed_idx(self):
        return np.setdiff1d(np.arange(self.emg_all.shape[0]), self.kept_idx)


def load_emg(path) -> EMGRecording:
    d = sio.loadmat(path)
    emg_all, emg = d["EMGall"], d["EMG"]
    kept = []
    for row in emg:
        hit = np.where((emg_all == row).all(axis=1))[0]
        kept.append(int(hit[0]) if hit.size else -1)
    return EMGRecording(float(d["fsamp"].squeeze()), emg_all, emg,
                        d["Torque"].ravel(), d["allbadchan"].ravel(), np.array(kept))


@dataclass
class Decomposition:
    fsamp: float
    params: dict
    pulses: list      # list of 1-D int arrays (sample indices, as stored by MATLAB)
    ipts: list        # list of 1-D float arrays (innervation pulse trains)
    sil: np.ndarray   # (nMU,)

    @property
    def n_mu(self):
        return len(self.pulses)

    def discharge_rates(self, i):
        """Instantaneous discharge rate (Hz) at each pulse after the first."""
        p = self.pulses[i].astype(float)
        return p[1:] / self.fsamp, self.fsamp / np.diff(p)


def load_decomposition(path) -> Decomposition:
    d = sio.loadmat(path)
    n = d["MUPulses"].shape[1]
    return Decomposition(
        fsamp=float(d["fsamp"].squeeze()),
        params={k: float(d[k].squeeze()) for k in PARAM_KEYS if k in d},
        pulses=[d["MUPulses"][0, i].ravel().astype(np.int64) for i in range(n)],
        ipts=[d["IPTs"][0, i].ravel().astype(float) for i in range(n)],
        sil=np.array([float(np.ravel(d["SIL"][0, i])[0]) for i in range(n)]),
    )
