# HANDOFF: MU decomposition pipeline (Python)

Readable by humans and AI agents. Update after every work session. Newest status first.

## Goal
Re-create Greg's current HD-sEMG workflow (now done with other labs' MATLAB tools) as one Python program:
1. Check provided .mat files against their CHECK PDFs. **(DONE 2026-12-15)**
2. `.otb+` -> EMG .mat (`EMG`, `EMGall`, `Torque`, `allbadchan`), with automated bad-channel rejection
   based on parameters / deviation from the norm (currently channels are picked by hand).
3. EMG .mat -> `*_v23decomposed.mat` (decomposition).
4. Run both major decomposition methods (Francesco Negro's, and CKC vs BSS, see Answers)
   on the same data and compare MU yield.
5. Human-in-the-loop decomposition checker/editor (add/remove spikes, accept/reject MUs).
6. Later: train a model from screen recordings of Greg editing spike trains, to pre-clean MUs before a
   final human pass.

## Project rules (from Greg)
- Keep this handoff doc current.
- Code lives in PRIVATE GitHub repo `gshxw/project-emu` (pushed 2026-12-15). A working copy is also at
  `/mnt/project-files/mu-decomp/` (shared project folder).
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
  Open references: MUedit (Avrillon et al., eLife 2024, GPL-3), PMC5015010 (= Chen, Holobar et al. 2016, FastICA peel-off vs CKC agreement; not Negro 2016),
  arXiv 2502.04065 (convolutive BSS theory to practice).
- Current tool producing v23 files is an internal MATLAB program (not shared). Greg shared the cleaning
  caller scripts, now in `matlab_reference/`:
  - `to_improve_CALLER_v27_MUC2024.m`: loops over `*_v23decomposed.mat`, loads the matching trial .mat,
    builds the 13x5 grid map `pchanNM2` (top-left corner empty), makes `SIG1` (grid cell array of
    EMGall rows), `AUX` = [scaled -Torque (0..25 + 20), ch1/std*10], saves `*_MUCLEANED.mat` (v7.3), then
    calls `improve_decomposition_V31(DECOMPOSED)` (protected .p editor, not available) with
    DMODE 'LSD', DRMAX 50 (red-line threshold 50 pps), LOCAL_OPT 0.
  - `updateAllMatFilePaths.m`: rewrites the `PathName` variable in every .mat in a folder to pwd.
  Grid map pchanNM2 (rows 1..13, cols 1..5, channel numbers within the 64-ch grid):
  [nan 1 2 3 4; 16 8 7 6 5; 15 14 13 12 11; 19 18 17 9 10; 20 21 22 23 24; 28 29 30 31 32;
   25 26 27 33 34; 35 36 37 38 39; 45 46 47 48 40; 44 43 42 41 49; 54 53 52 51 50; 55 56 64 63 62;
   57 58 59 60 61]  -> use for neighbour-based bad-channel detection (step 2) and the editor (step 5).
- No .otb+ sample available yet.
- Repo: private `gshxw/project-emu` (Greg created it; the Claude integration cannot create repos).

- 18:29 UTC: Rebuild decomposition (CKC, BSS) and the editor FROM THE PAPERS (internal code not shared).
  Hold off on step 4 for now. Step 2 waits for a sample .otb+ file.
- Bias of decomposition methods against older adults: evaluated in `docs/ageing_bias_evaluation.md`
  (2026-12-15). Short version: no direct test exists; the likely bias is in which MUs are found and spike-train
  accuracy (NMJ jitter breaks the fixed-MUAP assumption), not only yield. Plan: simulation first (emgforge, MIT),
  then analysis of existing data with fat/MED covariates. Needs participant ages, sex, ultrasound MED, MVC.

## Open questions for Greg
1. Ages, sex, ultrasound fat / muscle-electrode distance and MVC per participant (for the ageing-bias analysis).
2. Need a sample `.otb+` file (step 2) and the trial-14 / 15_VL decomposed files to finish step 1.
3. What is the orange line in the CHECK torque panel (target trace?)
4. Amplifier model (grid is 13x5, see pchanNM2).

## Repo layout
- `docs/ageing_bias_evaluation.md` ageing-bias evaluation and test plan
- `mudecomp/io.py` readers; `mudecomp/checkplot.py` CHECK figure
- `scripts/check_against_pdf.py` step-1 script
- `reports/step1/` PDF renders (`*_PDF.png`), re-drawn figures (`*_recreated.png`), `summary.txt`
