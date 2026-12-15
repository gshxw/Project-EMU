# HANDOFF: MU decomposition pipeline (Python)

Readable by humans and AI agents. Update after every work session. Newest status first.

## Goal
Re-create Greg's current HD-sEMG workflow (now done with other labs' MATLAB tools) as one Python program:
1. Check provided .mat files against their CHECK PDFs. **(DONE 2026-12-15)**
2. `.otb+` -> EMG .mat (`EMG`, `EMGall`, `Torque`, `allbadchan`), with automated bad-channel rejection
   based on parameters / deviation from the norm (currently channels are picked by hand).
3. EMG .mat -> `*_v23decomposed.mat` (decomposition).
4. Run both major decomposition methods (Francesco Negro's, and a second one: TBD, see Open questions)
   on the same data and compare MU yield.
5. Human-in-the-loop decomposition checker/editor (add/remove spikes, accept/reject MUs).
6. Later: train a model from screen recordings of Greg editing spike trains, to pre-clean MUs before a
   final human pass.

## Project rules (from Greg)
- Keep this handoff doc current.
- Code lives in a PRIVATE GitHub repo (not created yet: GitHub not linked in the Claude session as of
  2026-12-15; code currently lives at `/mnt/project-files/mu-decomp/` as a local git repo).
- GPL/MIT code may be reused; attribute it (add to `ATTRIBUTION.md` when used).

## Status log
### 2026-12-15 — Step 1 done
- Wrote `mudecomp/io.py` (readers), `mudecomp/checkplot.py` (re-creates CHECK figure),
  `scripts/check_against_pdf.py`. Output in `reports/step1/`.
- Result: for the 3 trials that have both a decomposed .mat and a PDF (15_VM, 16_VL, 16_VM), the
  re-drawn figure matches the PDF: same MU count (4 each), same discharge-rate bands, same time span,
  same torque trace, same red/black colouring.
- Not checkable (files missing): 14_VL, 14_VM (no .mat at all), 15_VL (no decomposed .mat).

## Data formats (verified)
### Trial EMG file `<subj>_<session>_<trial>_<muscle>_<n>.mat` (e.g. 065_620_15_VM_5.mat)
| var | type/shape | meaning |
|---|---|---|
| fsamp | uint16, 2048 | sampling rate (Hz) |
| EMGall | int16 (64, N) | all 64 channels of this muscle's grid |
| EMG | int16 (n_kept, N) | EMGall with bad channels removed (row order preserved) |
| Torque | int16 (1, N) | torque, negative = force produced; trapezoid ~10 s ramp, ~35 s plateau |
| allbadchan | uint8 (70-71,) | channels excluded, in the recording's GLOBAL channel numbering |

`allbadchan` decoding: the .otb+ recording has >=129 channels. VL grid = global 1-64, VM grid = 65-128,
129 = aux (torque). For a VL file allbadchan = [bad VL chans] + [65..128] + [aux]; for VM it is
[bad VM chans] + [1..64] + [129]. Bad channels in grid numbering:
- VL (trials 15, 16): 3, 9, 15, 16, 17, 64
- VM (trials 15, 16): 28, 29, 31, 63, 64

### Decomposed file `*_v23decomposed.mat`
Parameters (same in all files): FACTOR 16 (extension factor), COST_FUN 1, COST_FUN_PARAMETER 0,
NITER 200, TH 0.83, HP 20, LP 900 (band-pass Hz), FREQ 60 (line notch?), FLAGC 0, MAXDR 100,
THDUPLICATE 30, PEREIG 10. fsamp 2048.
Results: `MUPulses` (1 x nMU cell, sample indices, 1-based MATLAB), `IPTs` (1 x nMU cell, length N-1),
`SIL` (1 x nMU cell, scalar). Format matches Negro et al. 2016 (J Neural Eng) / DEMUSE conventions.

### CHECK PDF layout (inferred, verified on 3 files)
Top: Torque vs time. Bottom: instantaneous discharge rate (fsamp/ISI) of MU i plotted at
`rate - 20*i`; black if SIL >= 0.90, red if SIL < 0.90. Thick orange horizontal line in the torque
panel: source unknown (not in .mat). These PDFs show RAW decomposer output (not yet manually edited:
red MUs show doubled/missed-spike scatter).

## Answers from Greg (2026-12-15)
- Step 4 = compare **CKC** (Holobar & Zazula 2007) vs **BSS** (Negro et al. 2016 fastICA + CKC refinement).
  Open references: MUedit (Avrillon et al., eLife 2024, GPL-3), Holobar/Negro comparison PMC5015010,
  arXiv 2502.04065 (convolutive BSS theory to practice).
- Current tool producing v23 files is an internal MATLAB program. Greg says he shared its scripts, but
  none were found in project files as of 18:25 UTC.
- No .otb+ sample available yet.
- Repo: private `Project-EMU` on Greg's personal GitHub (gshxw). The Claude integration cannot create repos
  (403 "Resource not accessible by integration"), so Greg must create it empty; then push this local repo.

## Open questions for Greg
1. Re-upload the MATLAB scripts (not found).
2. Need a sample `.otb+` file (step 2) and the trial-14 / 15_VL decomposed files to finish step 1.
3. What is the orange line in the CHECK torque panel (target trace?)
4. Grid model and amplifier (Quattrocento? 13x5 grid GR08MM1305?) - needed for channel layout / neighbours.
5. Is the Negro MATLAB code that produced v23 available to read (for a faithful port)?

## Repo layout
- `mudecomp/io.py` readers; `mudecomp/checkplot.py` CHECK figure
- `scripts/check_against_pdf.py` step-1 script
- `reports/step1/` PDF renders (`*_PDF.png`), re-drawn figures (`*_recreated.png`), `summary.txt`
