# Are CKC and BSS decomposition biased against older adults? How to test it

Written 2026-12-15. Scope: Holobar's CKC (Holobar & Zazula 2007) and Negro et al. 2016 BSS
(fastICA + CKC refinement), as used on 13x5 HD-sEMG grids over VL/VM.

## Short answer
Nobody has tested this directly. The methods were built and validated on simulations and on healthy
adults, not on older adults specifically. Ageing breaks several of the methods' assumptions. The few
studies that report yield by age find similar or slightly lower MU counts in older adults. Fat
thickness, not age, is the strongest known predictor of yield. Yield is the wrong thing to measure on
its own anyway. The more likely bias is in **which** MUs are found and **how accurate** their spike
trains are, and it could hide behind normal-looking yields. That matters most for jitter work.

## 1. Where bias could enter

| Ageing change | Method assumption it strains | Expected effect |
|---|---|---|
| Fewer MUs, larger reinnervated MUs: MUP amplitude +23%, area +29%, more phases/turns in older VL [1] | Each MU has a distinct spatio-temporal MUAP across the grid | Large MUs are easier to separate, so detection shifts toward large/superficial MUs; small surviving MUs are missed |
| NMJ instability: higher near-fibre jiggle [1], jitter, impulse blocking | MUAP is fixed from one discharge to the next (shift-invariant convolutive model) [2,3] | Lower SIL/PNR for unstable MUs, so they are rejected at SIL ≥ 0.9 / PNR ≥ 30 dB, or kept with missed/extra spikes. **Selection bias against exactly the MUs with abnormal transmission** |
| Lower, more variable discharge rates [1] | Sparse, regular discharges; CKC/BSS refinement and editors favour regular trains (MAXDR, CoV checks) | Missed spikes look like long ISIs and duplicates look like short ISIs, so CoV ISI is inflated. Quality filters that reject irregular trains remove true irregular MUs |
| More intramuscular fat and connective tissue, smaller muscle; often more subcutaneous fat | Enough spatial detail at the skin to tell MUAPs apart | Larger muscle-electrode distance low-pass filters MUAPs and makes them more alike, so yield falls (shown in young and old [4,5]) |
| Lower absolute force at the same %MVC | Same | Fewer active MUs, fewer to find. Confounds age with force |

Note on the validation papers: CKC and BSS accuracy has been shown with simulations and with
two-source (surface + intramuscular) recordings in healthy adults [2,3,6]. Before we cite this
claim, check each paper's methods for participant ages when we rebuild the methods from them.

## 2. Evidence so far

- **Fat/distance is the main driver.** In VL, young (19–30 y, n=33) and older (66–82 y, n=28), using
  CKC/DEMUSE with PNR > 28 dB: muscle-electrode distance correlated with yield (rs −0.58 to −0.72).
  Yield dropped from about 10 to about 5 MUs above ~0.73 cm. Mean yield was the same for both ages
  (8 ± 5 each), and the groups had similar distance [4]. Casolo et al. found the same in young adults
  (subcutaneous thickness predicted yield at low forces) [5].
- **Ages compared directly:** in VL, CKC with manual editing, men aged 18–40 vs 55–85 had about
  18–19 MUs per contraction in both groups [7]. In a VL study across the lifespan, yield was
  "somewhat reduced" in older participants, with similar SIL. The authors say residual detection
  bias "cannot be fully excluded" [8].
- **Gaps:** no study reports accuracy against a reference (two-source or simulated) by age, nor the
  size or recruitment-threshold spread of the MUs found by age. Matching yield does not rule out
  biased selection or biased accuracy.
- Comparing CKC with BSS tests agreement, not accuracy. The two share the same convolutive model, so
  both can fail the same way. FastICA peel-off and CKC agreed on about 98% of discharges for shared
  units, yet about 5 units per trial were found by only one method [9]. When matching is only partial,
  the unit should be rejected or checked [10].

## 3. How to test for bias

Define bias as an **age effect on detection or accuracy that remains after adjusting for
muscle-electrode distance and absolute force**. Test three outcomes:
(a) yield, (b) selection (which MUs are found), (c) accuracy (spike-train errors and bias in derived
metrics such as mean discharge rate, CoV ISI, and MUAP variability).

### A. Simulation with known ground truth (do first; cheapest and most decisive)
- Simulator: `emgforge` (MRI-based finite-element volume conductor, MIT licence; fat 1–18 mm, MU
  pool size and fibre count adjustable) [11]. A layered cylindrical analytical model is an alternative.
  Use the recordings' 13x5 grid and its real electrode spacing (8 mm if it is the standard 13x5 grid; to confirm).
- Factorial design, varying one ageing factor at a time and then all together ("young" vs "old" profile):
  1. Subcutaneous fat: 2, 5, 8, 12 mm.
  2. MU number and size: young pool vs 40–50% fewer MUs with reinnervated (larger, wider) territories [1].
  3. MUAP variability across discharges: add per-discharge fibre jitter (e.g. 20–60 µs) and random
     fibre blocking (0–10%). This needs code added to the simulator.
  4. Discharge statistics: mean rate 8 vs 10 pps, CoV ISI 15% vs 25%.
  5. Force: 10, 20, 40 %MVC, matched on relative and on absolute force.
- Run our CKC and BSS rebuilds with identical parameters (extension factor 16, SIL 0.9, etc.).
- Metrics per simulated MU: detected yes/no, RoA, sensitivity, false-alarm rate, and error in
  mean rate and CoV ISI. Per pool: yield, and detection probability as a function of MU size, depth,
  recruitment threshold and per-discharge MUAP variability (logistic regression).
- Result we are looking for: is detection probability or RoA lower under the "old" profile at
  equal fat? Does the SIL/PNR threshold reject jittery MUs more than stable ones?

### B. Experimental two-source validation (gold standard, needs new data)
- About 12 young and 12 older adults, matched on ultrasound muscle-electrode distance. Concurrent
  HD-sEMG plus intramuscular fine-wire EMG in VL, decomposed independently (e.g. EMGLAB).
- Outcomes: proportion of intramuscular MUs also found in the surface decomposition, RoA of matched
  MUs, and SIL/PNR of matched vs unmatched MUs. All of these by age group.

### C. Analysis of existing or ongoing data (can start now)
For each participant and trial, record yield, SIL/PNR distribution, MUAP peak-to-peak amplitude and
spatial spread, recruitment threshold of identified MUs, number of manual edits, and CKC–BSS agreement.
Also record covariates: age, sex, ultrasound fat or muscle-electrode distance, MVC, absolute force.
- Model: mixed-effects regression `outcome ~ age_group + MED + abs_force + sex + (1|participant)`.
  Use Poisson or negative binomial for yield.
- Selection check: in older adults, are identified MUs shifted toward larger amplitude or higher
  recruitment threshold, beyond what the ~30% larger MUPs [1] would explain?
- Threshold sensitivity: repeat the analysis at SIL 0.85/0.90/0.95. If the age difference changes with
  the threshold, the quality filter is the source of the bias.
- Report "no bias" only with equivalence tests (TOST, e.g. ±20% of young yield), not with a
  non-significant p.

## 4. If bias is found
Correct for or report muscle-electrode distance. Use age-specific SIL/PNR thresholds checked against
simulation. Weight findings by detection probability. Report results only for the MU size range that
both age groups detect equally well. Add a time-varying MUAP model (relevant for jitter) to the
decomposition.

## What I need from Greg
Ages, sex and (if collected) ultrasound fat/muscle-electrode distance for the 065_620 participant
and the rest of the cohort, plus MVC values. With these, analysis C can run once our CKC/BSS rebuild
exists.

## References
1. Piasecki M, Ireland A, Stashuk D, Hamilton-Wright A, Jones DA, McPhee JS. Age-related neuromuscular
   changes affecting human vastus lateralis. J Physiol 2016;594:4525–36. https://pmc.ncbi.nlm.nih.gov/articles/PMC4983624
2. Holobar A, Zazula D. Multichannel blind source separation using convolution kernel compensation.
   IEEE Trans Signal Process 2007;55:4487–96.
3. Negro F, Muceli S, Castronovo AM, Holobar A, Farina D. Multi-channel intramuscular and surface EMG
   decomposition by convolutive blind source separation. J Neural Eng 2016;13:026027. doi:10.1088/1741-2560/13/2/026027
4. Sampieri A, Spinello G, Franchi MV, Campa F, Paoli A, Moro T, Casolo A. Greater muscle electrode
   distance and fat mass affect motor units identification from HD-sEMG in the vastus lateralis.
   Sci Rep 2025. https://www.nature.com/articles/s41598-025-24966-w
5. Casolo A, et al., Del Vecchio A. Neural decoding from surface high-density EMG signals: influence of
   anatomy and synchronization on the number of identified motor units. J Neural Eng 2023. https://pubmed.ncbi.nlm.nih.gov/37657923/
6. Holobar A, Minetto MA, Farina D. Accurate identification of motor unit discharge patterns from
   high-density surface EMG and validation with a novel signal-based performance metric (PNR).
   J Neural Eng 2014;11:016008.
7. Guo Y, Jones EJ, Škarabot J, et al. Common synaptic inputs and persistent inward currents of vastus
   lateralis motor units are reduced in older male adults. GeroScience 2024;46:3249–61. https://link.springer.com/article/10.1007/s11357-024-01063-w
8. Carbonaro M, Boccardo M, Brusco CM, et al., Botter A. Motor unit behavior adaptations across lifespan:
   sex differences in young, middle-aged and old adults. NPJ Aging 2026;12:175. https://pmc.ncbi.nlm.nih.gov/articles/PMC13796882/
9. Chen M, Holobar A, Zhang X, Zhou P. Progressive FastICA peel-off and convolution kernel compensation
   demonstrate high agreement for HD-sEMG decomposition. Neural Plast 2016:3489540. https://pmc.ncbi.nlm.nih.gov/articles/PMC5015010
10. Chen M, Zhou P. Caution is necessary for acceptance of motor units with intermediate matching in
    surface EMG decomposition. Front Neurosci 2022;16:876659. https://pmc.ncbi.nlm.nih.gov/articles/PMC9199354/
11. Halatsis D, Ezaz-Nikpay N, Mamidanna P, Farina D. emgforge: an automated end-to-end pipeline for
    simulating surface EMG on MRI-based volume conductors. arXiv:2609.17216 (2026). https://github.com/dhalatsis/emgforge
